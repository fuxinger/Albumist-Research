"""Tests für tasks/a136_start_v2.py (A136 B2 r2): python3 -m unittest test_a136_start_v2 -v

Die Git-Proben (Klasse LogsRepo) brauchen dulwich (wie die Queue auf Oracle) und ein lokales git; ohne dulwich werden
sie übersprungen, und übersprungen ist nicht grün. Die Regressionstests der r2-Befunde (Klassen StoppVorPush,
LaeuferRepo) laufen ohne dulwich: ein nachgebautes dulwich zählt die Push-Anfragen. Listener- und Cron-Proben laufen
mit echten Prozessen (sh, flock, pkill) gegen einen nachgebauten Läufer-Ordner. Ohne Netz.
"""
import datetime as dt
import importlib.util
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import types
import unittest
from pathlib import Path
from unittest import mock

HIER = Path(__file__).resolve().parent
# Wie auf Oracle: keine Git-Konfiguration des Nutzers (hier verlangt sie sonst signierte Commits).
os.environ.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1')
sys.path.insert(0, str(HIER / 'tasks'))
import a136_start_v2 as b2  # noqa: E402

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


DULWICH = importlib.util.find_spec('dulwich') is not None


@unittest.skipUnless(shutil.which('git') and DULWICH, 'git oder dulwich fehlt')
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
        self.runner_datei({'agentName': 'albumist-oracle-a136',
                           'gitHubUrl': 'https://github.com/fuxinger/Albumist-Research-Logs', 'poolId': 1})
        (self.r / 'a136-registration.json').write_text('{"status":"CONFIGURED"}')
        self.ablage = self.d / 'crontab.txt'
        self.ablage.write_text('1-59/2 * * * * queue # albumist-private-task-v1\n')
        self.aufrufe = self.d / 'crontab-aufrufe.txt'
        self.stopp_beim_lesen = self.d / 'stopp-beim-lesen'
        self.crontab = self.d / 'crontab'
        # zählt jeden Aufruf; legt auf Wunsch beim Lesen (-l) die Stopp-Datei an (Stopp kurz vor der Änderung)
        self.crontab.write_text(
            '#!/bin/sh\necho "$1" >> "%s"\n'
            'if [ "$1" = "-l" ]; then [ -e "%s" ] && : > "%s"; cat "%s"; else cat > "%s"; fi\n'
            % (self.aufrufe, self.stopp_beim_lesen, self.r / 'a136.stop', self.ablage, self.ablage))
        self.crontab.chmod(0o755)

    def runner_datei(self, info, roh=None):
        (self.r / 'a136-runner' / '.runner').write_text(roh if roh is not None else '\ufeff' + json.dumps(info))

    def crontab_aufrufe(self):
        return self.aufrufe.read_text().split() if self.aufrufe.exists() else []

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
        self.assertEqual((h / 'crontab-vor-a136-start-v2.txt').read_text(),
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


# ---------------------------------------------------------------- r2: Regressionstests zu Works Befunden

class FakeLogs:
    """Zählt Push-Anfragen. Prüft selbst nichts: so zeigt der Test, dass der Wächter vor dem Melden prüft."""

    def __init__(self, stand=None, beim_lesen=None):
        self.stand, self.beim_lesen, self.pushes = stand, beim_lesen, []
        self.vor_push = lambda: None

    def lesen(self, pfad):
        if self.beim_lesen:
            self.beim_lesen()                      # Klon dauert: währenddessen kommt der Stopp
        return json.dumps(self.stand).encode() if self.stand is not None else None

    def schreiben(self, pfad, inhalt, nachricht):
        self.pushes.append((pfad, json.loads(inhalt)['versuch']))
        return 'c%d' % len(self.pushes)


class StoppVorPush(unittest.TestCase):
    """F1: Stopp-Datei und frische Uhr vor jeder Push-Anfrage, auch nach Ref-Abruf, Klon und vor Wiederholungen."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.r = Path(self.tmp.name) / 'oci'
        (self.r / 'a136').mkdir(parents=True)

    def tearDown(self):
        self.tmp.cleanup()

    def stopp(self):
        (self.r / 'a136.stop').write_text('')

    def zustand(self):
        return json.loads((self.r / 'a136' / 'waechter.json').read_text())

    def test_stopp_waehrend_ref_abruf_kein_push_und_danach_neu(self):
        logs = FakeLogs()

        def abruf_mit_stopp():
            self.stopp()
            return APP
        b2.waechter(self.r, logs=logs, app_lesen=abruf_mit_stopp, t=T0)
        z = self.zustand()
        self.assertEqual(logs.pushes, [])
        self.assertEqual((z['angehalten'], z['halt']), (True, 'A136_STOP'))
        self.assertNotIn('app_commit', z)
        self.assertNotIn('fehler', z)
        (self.r / 'a136.stop').unlink()
        b2.waechter(self.r, logs=logs, app_lesen=lambda: APP, t=T0 + dt.timedelta(minutes=2))
        z = self.zustand()
        self.assertEqual((logs.pushes, z['status']), ([(b2.AUSLOESER, 1)], 'GEMELDET'))
        self.assertNotIn('angehalten', z)
        self.assertNotIn('halt', z)

    def test_stopp_waehrend_klon_kein_neues_melden(self):
        logs = FakeLogs(stand={'app_main': {'angenommen': None}, 'laeuft': None}, beim_lesen=self.stopp)
        b2.atomar(self.r / 'a136' / 'waechter.json', b2.json_bytes({
            'app_commit': APP, 'versuch': 1, 'status': 'GEMELDET', 'gemeldet_utc': b2.iso(T0),
            'naechste_pruefung_utc': b2.iso(T0 + dt.timedelta(minutes=30))}))
        b2.waechter(self.r, logs=logs, app_lesen=lambda: APP, t=T0 + dt.timedelta(minutes=31))
        z = self.zustand()
        self.assertEqual(logs.pushes, [], 'Meldung 2 wäre fällig, der Stopp kam während des Klons')
        self.assertEqual((z['versuch'], z['status'], z['angehalten']), (1, 'GEMELDET', True))

    def test_fristende_waehrend_abruf_kein_push(self):
        logs = FakeLogs()
        zeiten = iter([b2.DEADLINE - dt.timedelta(minutes=1), b2.DEADLINE, b2.DEADLINE])
        b2.waechter(self.r, logs=logs, app_lesen=lambda: APP, uhr=lambda: next(zeiten))
        z = self.zustand()
        self.assertEqual(logs.pushes, [])
        self.assertEqual((z['angehalten'], z['halt']), (True, 'DEADLINE'))

    def fake_dulwich(self, push_fehler=0, beim_klonen=None):
        """Ein nachgebautes dulwich für Logs.schreiben: zählt Klone und Push-Anfragen."""
        zaehler = {'klone': 0, 'pushes': 0, 'main': b'0' * 40}
        porcelain = types.ModuleType('dulwich.porcelain')
        client = types.ModuleType('dulwich.client')

        class Repo:
            def close(self):
                pass

        def clone(remote, ziel, branch='main', **kw):
            Path(ziel).mkdir(parents=True)
            zaehler['klone'] += 1
            if beim_klonen:
                beim_klonen(zaehler['klone'])
            return Repo()

        def push(repo, remote, refspecs=None, **kw):
            zaehler['pushes'] += 1
            if zaehler['pushes'] <= push_fehler:
                raise OSError('abgelehnt')
            zaehler['main'] = b'1' * 40

        class Client:
            def get_refs(self, path):
                return {b'refs/heads/main': zaehler['main']}
        porcelain.clone, porcelain.push = clone, push
        porcelain.add = lambda repo, paths=None: None
        porcelain.commit = lambda repo, message=None, author=None, committer=None: b'1' * 40
        client.get_transport_and_path = lambda remote, **kw: (Client(), '/logs')
        paket = types.ModuleType('dulwich')
        paket.porcelain, paket.client = porcelain, client
        module = {'dulwich': paket, 'dulwich.porcelain': porcelain, 'dulwich.client': client}
        return mock.patch.dict(sys.modules, module), zaehler

    def logs(self, pause=lambda s: None):
        return b2.Logs('ssh://x/logs.git', None, self.r / 'a136' / 'tmp', pause=pause,
                       vor_push=lambda: b2.halt_pruefen(self.r))

    def test_stopp_waehrend_klon_im_logs_repo_null_pushes(self):
        modul, zaehler = self.fake_dulwich(beim_klonen=lambda n: self.stopp())
        with modul, self.assertRaises(b2.Halt):
            self.logs().schreiben(b2.AUSLOESER, b2.ausloeser(APP, 1, T0), b2.nachricht(APP, 1))
        self.assertEqual((zaehler['klone'], zaehler['pushes']), (1, 0))

    def test_stopp_vor_wiederholung_null_weitere_pushes(self):
        modul, zaehler = self.fake_dulwich(push_fehler=1)
        with modul, self.assertRaises(b2.Halt):
            self.logs(pause=lambda s: self.stopp()).schreiben(b2.AUSLOESER, b2.ausloeser(APP, 1, T0),
                                                              b2.nachricht(APP, 1))
        self.assertEqual((zaehler['klone'], zaehler['pushes']), (1, 1))

    def test_ohne_stopp_wiederholt_und_liest_zurueck(self):
        modul, zaehler = self.fake_dulwich(push_fehler=1)
        with modul:
            commit = self.logs().schreiben(b2.AUSLOESER, b2.ausloeser(APP, 1, T0), b2.nachricht(APP, 1))
        self.assertEqual((commit, zaehler['klone'], zaehler['pushes']), ('1' * 40, 2, 2))

    def test_waechter_gibt_die_pruefung_an_logs_weiter(self):
        logs = b2.Logs('ssh://x/logs.git', None, self.r / 'a136' / 'tmp')
        modul, zaehler = self.fake_dulwich(push_fehler=1)
        with modul, mock.patch.object(logs, 'pause', lambda s: self.stopp()):
            b2.waechter(self.r, logs=logs, app_lesen=lambda: APP, t=T0)
        self.assertEqual(zaehler['pushes'], 1, 'nach dem Stopp in der Wartezeit keine zweite Push-Anfrage')
        self.assertEqual(self.zustand()['halt'], 'A136_STOP')


class LaeuferRepo(Installieren):
    """F2: der Läufer muss genau beim freigegebenen Repo angemeldet sein; sonst keine Datei, keine Crontab."""

    def nichts_angelegt(self):
        self.assertFalse((self.r / 'a136').exists())
        self.assertEqual(self.crontab_aufrufe(), [])
        self.assertNotIn(b2.MARK, self.ablage.read_text())

    def test_gleichnamiger_laeufer_mit_fremdem_repo(self):
        self.runner_datei({'agentName': 'albumist-oracle-a136', 'gitHubUrl': 'https://github.com/fuxinger/x'})
        bericht = {}
        with self.assertRaisesRegex(ValueError, '^B1_REPO$'):
            b2.installieren(self.r, sys.executable, b'QUELLE', crontab=str(self.crontab), warte_listener=0,
                            bericht=bericht)
        self.nichts_angelegt()
        self.assertEqual(bericht, {'runner_name': 'albumist-oracle-a136',
                                   'runner_repo': 'https://github.com/fuxinger/x'})

    def test_formatvarianten(self):
        gut = 'https://github.com/fuxinger/Albumist-Research-Logs'
        faelle = [
            ({'agentName': 'albumist-oracle-a136'}, 'B1_REPO'),
            ({'agentName': 'albumist-oracle-a136', 'gitHubUrl': None}, 'B1_REPO'),
            ({'agentName': 'albumist-oracle-a136', 'gitHubUrl': [gut]}, 'B1_REPO'),
            ({'agentName': 'albumist-oracle-a136', 'gitHubUrl': gut + '.git'}, 'B1_REPO'),
            ({'agentName': 'albumist-oracle-a136', 'gitHubUrl': gut.replace('https', 'http')}, 'B1_REPO'),
            ({'agentName': 'albumist-oracle-a136', 'gitHubUrl': gut.lower()}, 'B1_REPO'),
            ({'agentName': 'albumist-oracle-a136', 'gitHubUrl': gut + '/tree/main'}, 'B1_REPO'),
            ({'agentName': 'albumist-oracle-a136', 'gitHubUrl': gut + '//'}, 'B1_REPO'),
            ({'agentName': 'albumist-oracle-a136', 'gitHubUrl': ' ' + gut}, 'B1_REPO'),
            ({'agentName': 'albumist-oracle-a136', 'gitHubUrl': 'https://github.com/fuxinger'}, 'B1_REPO'),
            ({'agentName': 'anderer', 'gitHubUrl': gut}, 'B1_NAME'),
        ]
        for info, grund in faelle:
            with self.subTest(info=info):
                self.runner_datei(info)
                with self.assertRaisesRegex(ValueError, '^%s$' % grund):
                    self.install()
                self.nichts_angelegt()
        roh = [('{"agentName": "albumist-oracle-a136", "gitHubUrl": "%s", "gitHubUrl": "https://github.com/a/b"}' % gut,
                'B1_RUNNER_MEHRDEUTIG'),
               ('{"agentName": "x", "agentName": "albumist-oracle-a136", "gitHubUrl": "%s"}' % gut,
                'B1_RUNNER_MEHRDEUTIG'),
               ('{"agentName": "albumist-oracle-a136", "gitHubUrl": ', 'B1_RUNNER_UNLESBAR'),
               ('["albumist-oracle-a136"]', 'B1_RUNNER_UNLESBAR')]
        for text, grund in roh:
            with self.subTest(text=text):
                self.runner_datei(None, roh=text)
                with self.assertRaisesRegex(ValueError, '^%s$' % grund):
                    self.install()
                self.nichts_angelegt()
        self.runner_datei({'agentName': 'albumist-oracle-a136', 'gitHubUrl': gut + '/'})
        self.assertEqual(self.install()['runner_repo'], gut + '/')

    def test_stopp_kurz_vor_der_crontab_aenderung(self):
        self.stopp_beim_lesen.write_text('')
        with self.assertRaisesRegex(ValueError, '^A136_STOP$'):
            self.install()
        self.assertEqual(self.crontab_aufrufe(), ['-l'], 'gelesen, aber nie geschrieben')
        self.assertNotIn(b2.MARK, self.ablage.read_text())

    def test_frist_kurz_vor_der_crontab_aenderung(self):
        zeiten = iter([b2.DEADLINE - dt.timedelta(hours=1), b2.DEADLINE - dt.timedelta(minutes=5)])
        with mock.patch.object(b2, 'jetzt', lambda: next(zeiten)):
            with self.assertRaisesRegex(ValueError, '^DEADLINE$'):
                self.install()
        self.assertEqual(self.crontab_aufrufe(), ['-l'])
        self.assertNotIn(b2.MARK, self.ablage.read_text())

    def test_laeufer_gewechselt_kurz_vor_der_crontab_aenderung(self):
        echt = b2.crontab_lesen

        def lesen_und_wechseln(crontab, env):
            self.runner_datei({'agentName': 'albumist-oracle-a136', 'gitHubUrl': 'https://github.com/a/b'})
            return echt(crontab, env)
        with mock.patch.object(b2, 'crontab_lesen', lesen_und_wechseln):
            with self.assertRaisesRegex(ValueError, '^B1_REPO$'):
                self.install()
        self.assertEqual(self.crontab_aufrufe(), ['-l'])


class Quelle(unittest.TestCase):
    def test_python39_und_keine_sperrmarke_in_nachrichten(self):
        import ast
        text = (HIER / 'tasks' / 'a136_start_v2.py').read_text()
        ast.parse(text, feature_version=(3, 9))
        self.assertLessEqual(max(len(z) for z in text.splitlines()), 120)
        self.assertNotIn('[skip ci]', text)


if __name__ == '__main__':
    unittest.main()
