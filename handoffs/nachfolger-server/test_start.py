"""Nur Sandbox. Kein Cloudzugang, Dienststart oder Download."""

from contextlib import ExitStack
from pathlib import Path
import tempfile, unittest, subprocess, os, secrets
from unittest.mock import patch
import bauen, selbsttest as s


class Probe(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.d = Path(stack.enter_context(tempfile.TemporaryDirectory()))
        stack.enter_context(patch.object(s, "RUN", self.d))
        self.info = ("VM.Standard.A1.Flex", "region", {"ocpus": 2, "memoryInGBs": 12})
        self.k = dict(
            heimat="region",
            gratis=True,
            kerne=2,
            ram=12,
            platten=200,
            sicherungen=5,
            ocpuh=1488,
            gbh=8928,
            ausgang_gb=1200,
        )

    def test_form(self):
        for size in (2, 8):
            f = lambda: s.size(
                self.info, "aarch64", size, 11 * s.G, [100 * s.G], 50 * s.G, 15
            )
            if size == 2:
                self.assertEqual(f(), "region")
            else:
                self.assertRaises(s.Halt, f)
        self.info[2]["memoryInGBs"] = 96
        with self.assertRaises(s.Halt):
            s.size(self.info, "aarch64", 2, 11 * s.G, [100 * s.G], 50 * s.G, 15)

    def test_konto(self):
        s.quota(self.k, "region")
        for k, w in dict(
            gratis=False,
            heimat="fremd",
            kerne=10,
            ram=108,
            platten=201,
            sicherungen=6,
            ocpuh=1501,
            gbh=9001,
            ausgang_gb=10001,
        ).items():
            with self.subTest(k=k), self.assertRaises(s.Halt):
                s.quota(dict(self.k, **{k: w}), "region")

    def test_platte(self):
        for disks, free in [([100], 1), ([100, 50], 50), ([250], 80)]:
            with self.assertRaises(s.Halt):
                s.size(
                    self.info,
                    "aarch64",
                    2,
                    11 * s.G,
                    [n * s.G for n in disks],
                    free * s.G,
                    15,
                )

    def test_kein_netz(self):
        with patch.object(s.http, "build_opener") as op:
            op.return_value.open.side_effect = TimeoutError
            self.assertRaises(TimeoutError, s.metadata)

    def test_anmeldung(self):
        wert = secrets.token_hex(18)

        def simulieren(cmd, **kw):
            self.assertNotIn(wert, str(cmd))
            self.assertEqual(kw["env"]["ACTIONS_RUNNER_INPUT_TOKEN"], wert)
            for name in (".runner", ".credentials", ".credentials_rsaparams"):
                (self.d / name).write_text("simuliert")

        with patch.object(s, "check"), patch(
            "sys.stdin.isatty", return_value=True
        ), patch("sys.stderr.isatty", return_value=True), patch(
            "builtins.input", return_value="https://github.com/probe/privat"
        ), patch.object(
            s.getpass, "getpass", side_effect=["", wert]
        ), patch.object(
            s.sp, "run", side_effect=simulieren
        ) as call:
            self.assertRaises(s.Halt, s.register)
            call.assert_not_called()
            s.register()
            s.register()
            self.assertEqual(call.call_count, 1)
            self.assertEqual(call.call_args.kwargs["env"], {})
            (self.d / ".credentials").unlink()
            self.assertRaises(s.Halt, s.register)

    def test_cloud_init(self):
        script = bauen.build()
        self.assertEqual(script, (bauen.root / "start.sh").read_text())
        self.assertNotIn("--token", script)
        for part in (
            script,
            bauen.read("setup.in"),
            *[
                script.split("<<'" + m + "'\n")[1].split("\n" + m + "\n")[0]
                for m in ["CTL", "VOR"]
            ],
        ):
            subprocess.run(["bash", "-n"], input=part, text=True, check=True)
        for line in [
            "CPUQuota=200%",
            "MemoryMax=9G",
            "NoNewPrivileges=yes",
            "ExecStartPre=",
        ]:
            self.assertIn(line, script)

    def shell(self, mode):
        # Originalablauf mit lokalen Attrappen für alle externen Befehle.
        test = bauen.read("setup.in").replace(
            "V=/opt/filmplatz/selbsttest.py", "V=$INPUT"
        )
        prefix = r"""
df(){ echo "Disk 0 0 ${FREE}"; }
curl(){ echo download >> "$HOME/z"; [[ "$MODE" != netz ]] || return 7; while [[ "$1" != -o ]]; do shift; done; touch "$2"; }
sha256sum(){ cat >/dev/null; [[ "$MODE" != falsch ]]; }
tar(){
 if [[ "$1" == -xOjf ]]; then
 cat <<'FAKE'
#!/bin/bash
mkdir -p "$HOME/.albumist-oci/werkzeuge/umgebung/"{bin,conda-meta}
[[ "$MODE" != reboot ]] || exit 99
printf '#!/bin/bash\nexit 0\n' > "$HOME/.albumist-oci/werkzeuge/umgebung/bin/python"
chmod 700 "$HOME/.albumist-oci/werkzeuge/umgebung/bin/python"
FAKE
 else
 mkdir -p "$R/bin"; printf '#!/bin/bash\nexit 0\n' > "$R/bin/Runner.Listener"; chmod 700 "$R/bin/Runner.Listener"
 fi
}
python3(){ if [[ "${3:-}" == werkzeuge ]]; then [[ -x "$R/bin/Runner.Listener" && -x "$T/umgebung/bin/python" ]]; else command python3 "$@"; fi; }
"""
        return subprocess.run(
            ["bash", "-c", prefix + test],
            cwd=self.d,
            env={
                "HOME": str(self.d),
                "PATH": os.environ["PATH"],
                "INPUT": str(bauen.root / "selbsttest.py"),
                "FREE": "1" if mode == "voll" else "75000000",
                "MODE": mode,
            },
            capture_output=True,
            timeout=10,
        )

    def test_abbrueche(self):
        for mode in ("voll", "netz", "falsch", "reboot"):
            self.assertNotEqual(self.shell(mode).returncode, 0)
            self.assertFalse((self.d / ".albumist-oci/werkzeuge/fertig.json").exists())
        run = self.shell("ok")
        self.assertEqual(run.returncode, 0, run.stderr)
        n = (self.d / "z").read_bytes()
        self.assertEqual(self.shell("netz").returncode, 0)
        self.assertEqual((self.d / "z").read_bytes(), n)


if __name__ == "__main__":
    unittest.main()
