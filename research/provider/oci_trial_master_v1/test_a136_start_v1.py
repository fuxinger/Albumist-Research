"""Tests für tasks/a136_start_v1.py (A136 B2): python3 -m unittest test_a136_start_v1 -v

Braucht dulwich (wie die Queue auf Oracle) und für die Git-Proben ein lokales git; ohne Netz. Listener- und Cron-Proben
laufen mit echten Prozessen (sh, flock, pkill) gegen einen nachgebauten Läufer-Ordner.
"""
import datetime as dt
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

HIER = Path(__file__).resolve().parent
# Wie auf Oracle: keine Git-Konfiguration des Nutzers (hier verlangt sie sonst signierte Commits).
os.environ.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1')
sys.path.insert(0, str(HIER / 'tasks'))
import a136_start_v1 as b2  # noqa: E402

APP = 'c923e8ee41671af56ebce31fcc3de66665365351'
APP2 = 'd' * 40
T0 = dt.datetime(2026, 12, 15, 4, 0, tzinfo=dt.timezone.utc)


def pkt(text: bytes) -> bytes:
    return b'%04x' % (len(text) + 4) + text


def refs_liste(main=APP) -> bytes:
    zeilen = [pkt(b'# service=git-upload-pack\n'), b'0000',
              pkt(b'%s HEAD\0multi_ack thin-pack side-band symref=HEAD:refs/heads/main\n' % main.encode()),
              pkt(b'%s refs/heads/mainx\n' % (b'1' * 40)),
              pkt(b'%s refs/heads/main\n' % main.encode()),
              pkt(b'%s refs/pull/1/head\n' % (b'2' * 40)), b'0000']
    return b''.join(zeilen)


class Refs(unittest.TestCase):
    def test_main_aus_der_ref_liste(self):
        self.assertEqual(b2.main_aus_refs(refs_liste()), APP)

    def test_fehlendes_main_und_kaputte_liste(self):
        ohne = b''.join([pkt(b'# service=git-upload-pack\n'), b'0000', pkt(b'%s refs/heads/dev\n' % (b'3' * 40))])
        with self.assertRaisesRegex(ValueError, 'APP_MAIN_FEHLT'):
            b2.main_aus_refs(ohne)
        with self.assertRaisesRegex(ValueError, 'APP_REFS_FORMAT'):
            b2.main_aus_refs(b'zz12kaputt')
        with self.assertRaisesRegex(ValueError, 'APP_REFS_FORMAT'):
            b2.main_aus_refs(b'00ff' + b'x' * 10)


class Schritt(unittest.TestCase):
    def setUp(self):
        self.meldungen = []

    def melden(self, app, versuch):
        self.meldungen.append((app, versuch))
        return 'c%d' % len(self.meldungen)

    def test_erster_lauf_meldet_und_gleicher_stand_nicht_noch_einmal(self):
        z = b2.waechter_schritt({}, APP, lambda: None, self.melden, T0)
        self.assertEqual((z['status'], z['versuch'], self.meldungen), ('GEMELDET', 1, [(APP, 1)]))
        z = b2.waechter_schritt(z, APP, lambda: self.fail('liest zu früh'), self.melden, T0 + dt.timedelta(minutes=10))
        self.assertEqual(len(self.meldungen), 1)

    def test_bestaetigt_wenn_angenommen(self):
        z = b2.waechter_schritt({}, APP, None, self.melden, T0)
        stand = {'app_main': {'angenommen': {'app_commit': APP}}, 'laeuft': None}
        z = b2.waechter_schritt(z, APP, lambda: stand, self.melden, T0 + dt.timedelta(minutes=31))
        self.assertEqual(z['status'], 'BESTAETIGT')
        z = b2.waechter_schritt(z, APP, lambda: self.fail('liest nach Bestätigung'), self.melden,
                                T0 + dt.timedelta(hours=5))
        self.assertEqual(len(self.meldungen), 1)

    def test_laufender_lauf_wartet_verwaister_nicht(self):
        z = b2.waechter_schritt({}, APP, None, self.melden, T0)
        t = T0 + dt.timedelta(minutes=31)
        frisch = {'app_main': {'angenommen': None},
                  'laeuft': {'run_id': '7', 'seit_utc': b2.iso(t - dt.timedelta(hours=2))}}
        z = b2.waechter_schritt(z, APP, lambda: frisch, self.melden, t)
        self.assertEqual((z['status'], z['wartet_auf_lauf'], len(self.meldungen)), ('GEMELDET', '7', 1))
        t2 = t + dt.timedelta(minutes=31)
        alt = {'app_main': {}, 'laeuft': {'run_id': '7', 'seit_utc': b2.iso(t2 - dt.timedelta(hours=14))}}
        z = b2.waechter_schritt(z, APP, lambda: alt, self.melden, t2)
        self.assertEqual((z['versuch'], self.meldungen[-1]), (2, (APP, 2)))
        self.assertNotIn('wartet_auf_lauf', z)

    def test_hoechstens_drei_meldungen_dann_unbestaetigt(self):
        z, t = {}, T0
        for _ in range(5):
            z = b2.waechter_schritt(z, APP, lambda: {'app_main': {}, 'laeuft': None}, self.melden, t)
            t += dt.timedelta(minutes=31)
        self.assertEqual([v for _, v in self.meldungen], [1, 2, 3])
        self.assertEqual((z['status'], z['grund']), ('UNBESTAETIGT', 'A136_AUSLOESER_UNBESTAETIGT'))

    def test_neuer_stand_waehrend_warten_meldet_neu_ab_eins(self):
        z = b2.waechter_schritt({}, APP, None, self.melden, T0)
        z = b2.waechter_schritt(z, APP2, None, self.melden, T0 + dt.timedelta(minutes=4))
        self.assertEqual((z['app_commit'], z['versuch'], self.meldungen[-1]), (APP2, 1, (APP2, 1)))

    def test_ausloeser_und_nachricht_ohne_sperrmarke(self):
        d = json.loads(b2.ausloeser(APP, 2, T0))
        self.assertEqual(d, {'schema': 'albumist-a136-ausloeser-v1', 'art': 'app-main', 'app_commit': APP,
                             'versuch': 2, 'gemeldet_utc': '2026-12-15T04:00:00Z'})
        self.assertNotIn(b'skip', b2.nachricht(APP, 1).lower())


def git(*args, cwd=None):
    subprocess.run(['git', *args], cwd=cwd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                   env=dict(os.environ, GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t', GIT_COMMITTER_NAME='t',
                            GIT_COMMITTER_EMAIL='t@t'))


@unittest.skipUnless(shutil.which('git'), 'git fehlt')
class LogsRepo(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)
        self.remote = self.d / 'logs.git'
        git('init', '-q', '--bare', str(self.remote))
        seed = self.d / 'seed'
        git('init', '-q', str(seed))
        (seed / 'stand.json').write_text('{"app_main":{"angenommen":null},"laeuft":null}\n')
        git('add', '.', cwd=seed)
        git('commit', '-q', '-m', 'start', cwd=seed)
        git('push', '-q', str(self.remote), 'HEAD:refs/heads/main', cwd=seed)
        self.seed = seed
        self.logs = b2.Logs(str(self.remote), None, self.d / 'arbeit', pause=lambda s: None)

    def tearDown(self):
        self.tmp.cleanup()

    def zeige(self, pfad):
        return subprocess.run(['git', '--git-dir', str(self.remote), 'show', 'main:' + pfad],
                              capture_output=True).stdout

    def test_schreiben_lesen_und_nachricht(self):
        commit = self.logs.schreiben(b2.AUSLOESER, b2.ausloeser(APP, 1, T0), b2.nachricht(APP, 1))
        self.assertEqual(json.loads(self.zeige(b2.AUSLOESER))['app_commit'], APP)
        log = subprocess.run(['git', '--git-dir', str(self.remote), 'log', '-1', '--format=%H%n%an <%ae>%n%s', 'main'],
                             capture_output=True, text=True).stdout.splitlines()
        self.assertEqual(log, [commit, 'Albumist Oracle Master <oracle-master@users.noreply.github.com>',
                               'A136 Wächter: App-main c923e8ee4167 (Meldung 1)'])
        self.assertEqual(json.loads(self.logs.lesen('stand.json'))['laeuft'], None)
        self.assertIsNone(self.logs.lesen('fehlt.json'))
        with self.assertRaisesRegex(ValueError, 'SPERRMARKE'):
            self.logs.schreiben('x.json', b'{}', b'A136 [skip ci]')

    def test_bewegtes_main_wird_neu_geholt_und_nichts_geht_verloren(self):
        from dulwich import porcelain
        echt = porcelain.commit
        fremd = []

        def dazwischen(*a, **k):
            c = echt(*a, **k)
            if not fremd:  # nach dem eigenen Commit schiebt ein anderer (Lebenszeichen) einen Commit auf main
                (self.seed / 'oracle-master-status.json').write_text('{"ok":true}\n')
                git('add', '.', cwd=self.seed)
                git('commit', '-q', '-m', 'Oracle master health status', cwd=self.seed)
                git('push', '-q', str(self.remote), 'HEAD:refs/heads/main', cwd=self.seed)
                fremd.append(1)
            return c
        with mock.patch.object(porcelain, 'commit', autospec=True, side_effect=dazwischen):
            self.logs.schreiben(b2.AUSLOESER, b2.ausloeser(APP, 1, T0), b2.nachricht(APP, 1))
        self.assertEqual(json.loads(self.zeige('oracle-master-status.json')), {'ok': True})
        self.assertEqual(json.loads(self.zeige(b2.AUSLOESER))['versuch'], 1)

    def test_waechter_ende_zu_ende(self):
        r = self.d / 'oci'
        (r / 'a136').mkdir(parents=True)
        b2.waechter(r, logs=self.logs, app_lesen=lambda: APP, t=T0)
        z = json.loads((r / 'a136' / 'waechter.json').read_text())
        self.assertEqual((z['status'], z['versuch'], z['fehler_folge']), ('GEMELDET', 1, 0))
        vorher = self.zeige(b2.AUSLOESER)
        b2.waechter(r, logs=self.logs, app_lesen=lambda: APP, t=T0 + dt.timedelta(minutes=2))
        self.assertEqual(self.zeige(b2.AUSLOESER), vorher)
        # der Ablauf nimmt den Stand an
        git('pull', '-q', '--rebase', str(self.remote), 'main', cwd=self.seed)
        (self.seed / 'stand.json').write_text(json.dumps({'app_main': {'angenommen': {'app_commit': APP}},
                                                          'laeuft': None}))
        git('commit', '-qam', 'A136 stand', cwd=self.seed)
        git('push', '-q', str(self.remote), 'HEAD:refs/heads/main', cwd=self.seed)
        b2.waechter(r, logs=self.logs, app_lesen=lambda: APP, t=T0 + dt.timedelta(minutes=32))
        self.assertEqual(json.loads((r / 'a136' / 'waechter.json').read_text())['status'], 'BESTAETIGT')

    def test_waechter_stopp_und_fehler(self):
        r = self.d / 'oci'
        (r / 'a136').mkdir(parents=True)
        (r / 'a136.stop').write_text('')
        b2.waechter(r, logs=self.logs, app_lesen=lambda: self.fail('liest trotz Stopp'), t=T0)
        self.assertTrue(json.loads((r / 'a136' / 'waechter.json').read_text())['angehalten'])
        self.assertEqual(self.zeige(b2.AUSLOESER), b'')
        (r / 'a136.stop').unlink()

        def kaputt():
            raise ValueError('APP_REFS_STATUS')
        for n in (1, 2):
            b2.waechter(r, logs=self.logs, app_lesen=kaputt, t=T0)
            z = json.loads((r / 'a136' / 'waechter.json').read_text())
            self.assertEqual((z['fehler'], z['fehler_folge']), ('APP_REFS_STATUS', n))
        self.assertNotIn('angehalten', z)
        b2.waechter(r, logs=self.logs, app_lesen=lambda: APP, t=T0)
        z = json.loads((r / 'a136' / 'waechter.json').read_text())
        self.assertEqual((z['status'], z['fehler_folge']), ('GEMELDET', 0))
        self.assertNotIn('fehler', z)


class Cron(unittest.TestCase):
    R = Path('/home/ocarun/.albumist-oci')
    PY = '/home/ocarun/.albumist-oci/venv/bin/python'

    def test_fremde_zeilen_bleiben_eigene_einmal(self):
        queue = ('1-59/2 * * * * /usr/bin/timeout --kill-after=5 240 %s %s/private_task_runner.py '
                 '>%s/private-task-last.log 2>&1 # albumist-private-task-v1' % (self.PY, self.R, self.R))
        alt = 'MAILTO=""\n' + queue + '\n'
        neu = b2.neue_crontab(alt, b2.cron_zeilen(self.R, self.PY))
        self.assertEqual(neu.splitlines()[:2], ['MAILTO=""', queue])
        self.assertEqual(len(neu.splitlines()), 5)
        self.assertEqual(b2.neue_crontab(neu, b2.cron_zeilen(self.R, self.PY)), neu)
        self.assertIn('*/2 * * * * /usr/bin/timeout --kill-after=10 110 %s %s/a136/waechter.py waechter'
                      % (self.PY, self.R), neu)

    def test_pfade_ohne_sonderzeichen(self):
        for schlecht in (Path('/home/x y/.albumist-oci'), Path('/home/x%y/.albumist-oci')):
            with self.assertRaisesRegex(ValueError, 'PFAD'):
                b2.cron_zeilen(schlecht, self.PY)
            with self.assertRaisesRegex(ValueError, 'PFAD'):
                b2.listener_sh(schlecht)


def warte(bedingung, sekunden=10):
    bis = time.monotonic() + sekunden
    while time.monotonic() < bis:
        if bedingung():
            return True
        time.sleep(0.1)
    return False


@unittest.skipUnless(all(Path(p).exists() for p in ('/usr/bin/flock', '/usr/bin/pkill', '/usr/bin/stat')),
                     'flock, pkill oder stat fehlen')
class Listener(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.r = Path(self.tmp.name) / 'oci'
        runner = self.r / 'a136-runner'
        (runner / 'bin').mkdir(parents=True)
        (self.r / 'a136').mkdir()
        (runner / 'bin' / 'Runner.Listener').symlink_to(shutil.which('sleep'))
        (runner / 'run.sh').write_text('#!/bin/sh\nexec "$(pwd)/bin/Runner.Listener" 60\n')
        (runner / 'run.sh').chmod(0o755)
        self.ziel = str(runner / 'bin' / 'Runner.Listener')
        self.prozesse = []

    def tearDown(self):
        for p in self.prozesse:
            if p.poll() is None:
                p.kill()
                p.wait()
        subprocess.run(['/usr/bin/pkill', '-KILL', '-f', '^' + self.ziel])
        self.tmp.cleanup()

    def skript(self, frist=None):
        text = b2.listener_sh(self.r)
        if frist is not None:
            text = text.replace(str(int(b2.DEADLINE.timestamp())), str(frist))
        p = self.r / 'a136' / 'listener.sh'
        p.write_text(text)
        return p

    def starte(self, skript):
        p = subprocess.Popen(['/bin/sh', str(skript)], stdin=subprocess.DEVNULL)
        self.prozesse.append(p)
        return p

    def listener_laeuft(self):
        return b2.listener_pid(self.r / 'a136-runner') is not None

    def test_ein_listener_zweiter_start_endet_stopp_beendet(self):
        s = self.skript()
        erster = self.starte(s)
        self.assertTrue(warte(self.listener_laeuft))
        zweiter = self.starte(s)
        self.assertEqual(zweiter.wait(timeout=10), 1)        # flock -n: schon belegt, kein zweiter Listener
        self.assertIsNone(erster.poll())
        (self.r / 'a136.stop').write_text('')
        dritter = self.starte(s)
        self.assertEqual(dritter.wait(timeout=10), 0)
        self.assertEqual(erster.wait(timeout=10), 143)        # flock meldet 128 + SIGTERM des Listeners
        self.assertFalse(warte(self.listener_laeuft, 1))
        (self.r / 'a136.stop').unlink()
        vierter = self.starte(s)                              # nach dem Stopp startet der nächste Takt neu
        self.assertTrue(warte(self.listener_laeuft))
        self.assertIsNone(vierter.poll())

    def test_nach_der_frist_kein_start(self):
        s = self.skript(frist=int(time.time()) - 5)
        p = self.starte(s)
        self.assertEqual(p.wait(timeout=10), 0)
        self.assertFalse(warte(self.listener_laeuft, 1))

    def test_lock_bleibt_nicht_bei_kindern(self):
        # -o: den Lock hält nur flock. Endet der Listener, ist er frei, auch wenn ein Kind des Läufers weiterlebt.
        (self.r / 'a136-runner' / 'run.sh').write_text(
            '#!/bin/sh\n/bin/sleep 6161 &\nexec "$(pwd)/bin/Runner.Listener" 60\n')
        s = self.skript()
        erster = self.starte(s)
        self.assertTrue(warte(self.listener_laeuft))
        try:
            os.kill(b2.listener_pid(self.r / 'a136-runner'), signal.SIGTERM)
            self.assertEqual(erster.wait(timeout=10), 143)
            self.assertEqual(subprocess.run(['/usr/bin/pgrep', '-f', '^/bin/sleep 6161$']).returncode, 0)
            zweiter = self.starte(s)
            self.assertTrue(warte(self.listener_laeuft))
            self.assertIsNone(zweiter.poll())
        finally:
            subprocess.run(['/usr/bin/pkill', '-KILL', '-f', '^/bin/sleep 6161$'])


class Installieren(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)
        self.r = self.d / 'oci'
        runner = self.r / 'a136-runner'
        (runner / 'bin').mkdir(parents=True)
        for n in ('run.sh', 'bin/Runner.Listener'):
            (runner / n).write_text('')
        (runner / '.runner').write_text('﻿' + json.dumps({'agentName': 'albumist-oracle-a136',
                                                                'gitHubUrl': 'https://github.com/x/y', 'poolId': 1}))
        (self.r / 'a136-registration.json').write_text('{"status":"CONFIGURED"}')
        self.ablage = self.d / 'crontab.txt'
        self.ablage.write_text('1-59/2 * * * * queue # albumist-private-task-v1\n')
        self.crontab = self.d / 'crontab'
        self.crontab.write_text('#!/bin/sh\nif [ "$1" = "-l" ]; then cat "%s"; else cat > "%s"; fi\n'
                                % (self.ablage, self.ablage))
        self.crontab.chmod(0o755)

    def tearDown(self):
        self.tmp.cleanup()

    def install(self):
        return b2.installieren(self.r, sys.executable, b'QUELLE', crontab=str(self.crontab), warte_listener=0)

    def test_installiert_wiederholbar_mit_sicherung(self):
        bericht = self.install()
        self.assertEqual((bericht['status'], bericht['runner_name']),
                         ('INSTALLED_LISTENER_NOT_SEEN', 'albumist-oracle-a136'))
        h = self.r / 'a136'
        self.assertEqual((h / 'waechter.py').read_bytes(), b'QUELLE')
        self.assertEqual(oct((h / 'listener.sh').stat().st_mode & 0o777), '0o700')
        self.assertIn("R='%s'" % self.r, (h / 'listener.sh').read_text())
        zeilen = self.ablage.read_text().splitlines()
        self.assertEqual(zeilen[0], '1-59/2 * * * * queue # albumist-private-task-v1')
        self.assertEqual(sum(z.endswith(b2.MARK) for z in zeilen), 3)
        self.install()
        self.assertEqual(self.ablage.read_text().splitlines(), zeilen)
        self.assertEqual((h / 'crontab-vor-a136-start-v1.txt').read_text(),
                         '1-59/2 * * * * queue # albumist-private-task-v1\n')

    def test_ohne_b1_oder_mit_fremdem_namen_nichts(self):
        (self.r / 'a136-registration.json').write_text('{"status":"REGISTRATION_UNCLEAR_RECONCILE"}')
        with self.assertRaisesRegex(ValueError, 'B1_NICHT_KONFIGURIERT'):
            self.install()
        (self.r / 'a136-registration.json').write_text('{"status":"CONFIGURED"}')
        (self.r / 'a136-runner' / '.runner').write_text(json.dumps({'agentName': 'anderer'}))
        with self.assertRaisesRegex(ValueError, 'B1_NAME'):
            self.install()
        self.assertFalse((self.r / 'a136').exists())
        self.assertNotIn(b2.MARK, self.ablage.read_text())


class Quelle(unittest.TestCase):
    def test_python39_und_keine_sperrmarke_in_nachrichten(self):
        import ast
        text = (HIER / 'tasks' / 'a136_start_v1.py').read_text()
        ast.parse(text, feature_version=(3, 9))
        self.assertLessEqual(max(len(z) for z in text.splitlines()), 120)
        self.assertNotIn('[skip ci]', text)


if __name__ == '__main__':
    unittest.main()
