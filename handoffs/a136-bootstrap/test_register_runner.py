import base64
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("register_runner", HERE / "register-runner.py")
r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
import fill_check

TOKEN = "AABBCCDDEEFFGGHHIIJJKKLLMMNN0123456789"
CONFIG_OK = """#!/bin/sh
[ "$ACTIONS_RUNNER_INPUT_TOKEN" = "%s" ] || { echo "token missing"; exit 2; }
case "$*" in *disableupdate*|*%s*) echo "bad args"; exit 3;; esac
echo "Connected to GitHub token=$ACTIONS_RUNNER_INPUT_TOKEN"
echo '{"agentName":"x"}' > .runner
""" % (TOKEN, TOKEN)
CONFIG_FAIL = """#!/bin/sh
echo "Http response code: NotFound for $ACTIONS_RUNNER_INPUT_TOKEN"
exit 1
"""


class Register(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup)
        self.root = Path(t.name) / ".albumist-oci"; self.root.mkdir(mode=0o755); os.chmod(self.root, 0o755)
        old = os.umask(0o077); self.addCleanup(os.umask, old)
        job = self.root / "a136-prepare-runner-v1"; job.mkdir(mode=0o700)
        (job / "terminal.json").write_text(json.dumps(dict(r.EXPECTED, schema="albumist-a136-prepare-v1")))
        self.key = job / "registration-key.pem"
        subprocess.run(["/usr/bin/openssl", "genpkey", "-algorithm", "RSA", "-pkeyopt", "rsa_keygen_bits:3072",
                        "-out", str(self.key)], check=True, capture_output=True)
        pub = subprocess.run(["/usr/bin/openssl", "pkey", "-in", str(self.key), "-pubout"], check=True,
                             capture_output=True).stdout
        (Path(t.name) / "pub.pem").write_bytes(pub)
        ct = subprocess.run(["/usr/bin/openssl", "pkeyutl", "-encrypt", "-pubin", "-inkey", str(Path(t.name) / "pub.pem"),
                             "-pkeyopt", "rsa_padding_mode:oaep", "-pkeyopt", "rsa_oaep_md:sha256",
                             "-pkeyopt", "rsa_mgf1_md:sha256"], input=TOKEN.encode(), check=True,
                            capture_output=True).stdout
        self.ct = base64.b64encode(ct).decode()
        self.runner = job / "runner"; self.runner.mkdir(mode=0o700)
        self.gate = r.live_gate; r.live_gate = lambda root: None
        self.addCleanup(setattr, r, "live_gate", self.gate)

    def config(self, text):
        p = self.runner / "config.sh"; p.write_text(text); p.chmod(0o700)

    def test_success_token_only_in_env_redacted_key_removed(self):
        self.config(CONFIG_OK)
        r.register(self.root, self.ct)
        rep = json.loads((self.root / "a136-registration.json").read_text())
        self.assertEqual(rep["status"], "CONFIGURED")
        self.assertNotIn(TOKEN, json.dumps(rep)); self.assertIn("***", json.dumps(rep))
        self.assertTrue((self.root / "a136-runner" / ".runner").is_file())
        self.assertFalse(self.key.exists())
        self.assertTrue((self.root / "a136-registration-attempt.json").exists())

    def test_failure_keeps_key_and_reports_redacted_tail(self):
        self.config(CONFIG_FAIL)
        with self.assertRaisesRegex(ValueError, "REGISTRATION_UNCLEAR_RECONCILE"):
            r.register(self.root, self.ct)
        rep = json.loads((self.root / "a136-registration.json").read_text())
        self.assertEqual((rep["status"], rep["returncode"]), ("REGISTRATION_UNCLEAR_RECONCILE", 1))
        self.assertEqual(rep["tail"], ["Http response code: NotFound for ***"])
        self.assertTrue(self.key.exists())

    def test_empty_ciphertext_blocks_before_any_change(self):
        self.config(CONFIG_OK)
        with self.assertRaisesRegex(ValueError, "CIPHERTEXT_SIZE"):
            r.register(self.root, r.CIPHERTEXT)
        self.assertFalse((self.root / "a136-registration-attempt.json").exists())
        self.assertTrue(self.runner.is_dir())

    def test_group_writable_root_blocks(self):
        os.chmod(self.root, 0o775)
        with self.assertRaisesRegex(ValueError, "UNEXPECTED_FILE_PERMISSIONS"):
            r.register(self.root, self.ct)

    def test_prior_attempt_blocks(self):
        (self.root / "a136-registration-attempt.json").write_text("{}")
        with self.assertRaisesRegex(ValueError, "PRIOR_ATTEMPT_RECONCILE"):
            r.register(self.root, self.ct)

    def test_fill_check(self):
        tpl = (HERE / "register-runner.py").read_text()
        filled = tpl.replace('CIPHERTEXT = ""', 'CIPHERTEXT = "%s"' % self.ct)
        self.assertTrue(fill_check.check(tpl, filled))
        self.assertFalse(fill_check.check(tpl, filled.replace("--unattended", "--unattended --replace")))
        self.assertFalse(fill_check.check(tpl, tpl.replace('CIPHERTEXT = ""', 'CIPHERTEXT = "abc"')))


if __name__ == "__main__":
    unittest.main()
