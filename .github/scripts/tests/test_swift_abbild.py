"""Tests für .github/scripts/swift_abbild.sh (Befund Z605): Lehnt eine Quelle das Swift-Abbild ab, kommt es aus der nächsten.

`docker` ist hier ein kleines Skript, das mitschreibt; die Ablehnung ist die echte Meldung aus Lauf 52096511512.
"""
import os
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SKRIPT = REPO / ".github" / "scripts" / "swift_abbild.sh"
AWS, HUB, GOOGLE = "public.ecr.aws/docker/library/swift", "docker.io/library/swift", "mirror.gcr.io/library/swift"

DOCKER = r"""#!/usr/bin/env bash
echo "$*" >> "$DOCKER_LOG"
case "$1" in
  pull) for q in $ABLEHNEN; do [[ "$*" == *" $q@"* ]] && { echo "Error response from daemon: toomanyrequests: Data limit exceeded" >&2; exit 1; }; done
        echo "${@: -1}" ;;
  run) echo container ;;
  exec) shift
        while [[ "$1" != swift ]]; do
          case "$1" in
            --workdir) cd "$2"; shift 2 ;;
            --env) echo "ENV $2=${!2}" >> "$DOCKER_LOG"; shift 2 ;;
          esac
        done
        shift; "$@" ;;
esac
"""


class SwiftAbbild(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.ordner = Path(tmp.name)
        docker = self.ordner / "bin" / "docker"
        docker.parent.mkdir()
        docker.write_text(DOCKER, encoding="utf-8")
        docker.chmod(docker.stat().st_mode | stat.S_IXUSR)
        self.log = self.ordner / "docker.log"

    def lauf(self, *args, ablehnen=(), cwd=None, **env):
        umgebung = dict(os.environ, PATH=f"{self.ordner / 'bin'}:{os.environ['PATH']}", DOCKER_LOG=str(self.log), ABLEHNEN=" ".join(ablehnen),
                        SWIFT_ABBILD_PAUSE="0", GITHUB_WORKSPACE="/arbeit", RUNNER_TEMP="/zwischen", **env)
        return subprocess.run(["bash", str(SKRIPT), *args], capture_output=True, text=True, env=umgebung, cwd=cwd or self.ordner, timeout=30)

    def befehle(self, anfang):
        return [z for z in self.log.read_text(encoding="utf-8").splitlines() if z.startswith(anfang)]

    def test_die_erste_quelle_reicht(self):
        r = self.lauf("holen")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(self.befehle("pull")), 1)
        self.assertIn(f"SWIFT_ABBILD von {AWS} (Runde 1)", r.stdout)

    def test_lehnt_sie_ab_kommt_dasselbe_abbild_aus_der_naechsten(self):
        r = self.lauf("holen", ablehnen=[AWS])
        self.assertEqual(r.returncode, 0, r.stderr)
        aws, hub = (z.split()[-1].split("@") for z in self.befehle("pull"))
        self.assertEqual((aws[0], hub[0]), (AWS, HUB))
        self.assertEqual(aws[1], hub[1])
        self.assertRegex(hub[1], r"^sha256:[0-9a-f]{64}$")
        self.assertIn(f"::warning title=Swift-Abbild::{AWS}", r.stdout)
        (start,) = self.befehle("run")
        self.assertIn(f"--volume /arbeit:/arbeit --volume /zwischen:/zwischen {HUB}@{hub[1]} sleep infinity", start)

    def test_auch_die_dritte(self):
        self.assertIn(f"SWIFT_ABBILD von {GOOGLE}", self.lauf("holen", ablehnen=[AWS, HUB]).stdout)

    def test_lehnen_alle_ab_ist_der_schritt_rot_und_nichts_laeuft(self):
        r = self.lauf("holen", ablehnen=[AWS, HUB, GOOGLE])
        self.assertEqual(r.returncode, 1)
        self.assertIn("::error title=Swift-Abbild::Keine der 3 Quellen", r.stdout)
        self.assertEqual(len(self.befehle("pull")), 9)
        self.assertEqual(self.befehle("run"), [])

    def test_ein_schritt_laeuft_in_seinem_ordner_mit_seiner_umgebung(self):
        unter = self.ordner / "app"
        unter.mkdir()
        (self.ordner / "schritt.sh").write_text('echo "in $PWD, $STARTWERTE"; echo "x=1" >> "$GITHUB_OUTPUT"\n', encoding="utf-8")
        ausgabe = self.ordner / "ausgabe"
        r = self.lauf(str(self.ordner / "schritt.sh"), cwd=unter, STARTWERTE="1-5 und\nmehr", GITHUB_OUTPUT=str(ausgabe), SWIFT_PATH="/usr/share/swift")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(f"in {unter}, 1-5 und\nmehr", r.stdout)
        self.assertEqual(ausgabe.read_text(encoding="utf-8"), "x=1\n")
        namen = {z.split("=")[0] for z in self.befehle("ENV")}
        self.assertLessEqual({"ENV STARTWERTE", "ENV GITHUB_OUTPUT", "ENV GITHUB_WORKSPACE"}, namen)
        self.assertFalse({"ENV PATH", "ENV HOME", "ENV SWIFT_PATH"} & namen)

    def test_ein_roter_schritt_bleibt_rot(self):
        for skript, code in (("exit 7", 7), ("false\necho weiter", 1), ("false | true\necho weiter", 1)):
            with self.subTest(skript):
                (self.ordner / "schritt.sh").write_text(skript + "\n", encoding="utf-8")
                r = self.lauf(str(self.ordner / "schritt.sh"))
                self.assertEqual(r.returncode, code)
                self.assertNotIn("weiter", r.stdout)

    def test_ohne_auftrag(self):
        self.assertEqual(self.lauf().returncode, 2)


class Ablaeufe(unittest.TestCase):
    """Beide Abläufe holen das Abbild so, und was Swift braucht, läuft darin."""

    def schritte(self, pfad, einzug):
        text = (REPO / ".github" / pfad).read_text(encoding="utf-8")
        self.assertNotIn("\n    container:", text)
        return text.split(f"\n{einzug}- ")[1:]

    def test_jeder_schritt_mit_swift_laeuft_im_abbild(self):
        for pfad, einzug in (("workflows/referenz-vergleiche.yml", " " * 6), ("actions/kampagne-lauf/action.yml", " " * 4)):
            schritte = self.schritte(pfad, einzug)
            holen = [i for i, s in enumerate(schritte) if "swift_abbild.sh holen" in s]
            darin = [i for i, s in enumerate(schritte) if "swift_abbild.sh {0}" in s]
            self.assertEqual(len(holen), 1, pfad)
            self.assertGreaterEqual(len(darin), 3, pfad)
            self.assertLess(holen[0], darin[0], pfad)
            for i, s in enumerate(schritte):
                if any(w in s for w in ("swift build", "vergleiche.sh", "apt_install.sh", " rechnen --app")):
                    self.assertIn(i, darin, f"{pfad}: {s[:80]}")

    def test_die_kampagne_nennt_kein_eigenes_abbild_mehr(self):
        self.assertNotIn("container:", (REPO / ".github" / "workflows" / "kampagne-linux.yml").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
