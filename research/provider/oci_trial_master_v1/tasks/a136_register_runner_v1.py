"""A136 stage B1. Register only. Run under the reviewed Oracle control path."""
import base64
import datetime as dt
import fcntl
import json
import os
from pathlib import Path
import pwd
import re
import shutil
import stat
import subprocess
import sys

DEADLINE = dt.datetime(2027, 1, 6, 22, 59, tzinfo=dt.timezone.utc)
SOURCE = "dfd8b19a49c6e528eff43feaa06bf41b5e4a597647315d8c4fffe6a3c72e5d35"
ARCHIVE = "670adb2f268fe21dcbb58b3db0e0aa9d5b3bddfe2c651481336e561ff86de945"
REPO = "https://github.com/fuxinger/Albumist-Research-Logs"
NAME = "albumist-oracle-a136"
LABEL = "albumist-oracle-a136"
# Die Steuerung startet Aufgaben ohne stdin und lädt sie aus dem öffentlichen Research-Repo. Darum steht hier nur der mit
# dem Host-Schlüssel (Stufe A) verschlüsselte Code. Beim Befüllen ändert sich nur diese Zeile (fill_check.py prüft das).
CIPHERTEXT = "djIb2239/wydPiQEXIvBwymXCv2ghDNOuCkYNHtC8mzPepfyhRY46XIRm22tsdsog8PERyXaYunbYrANbJoGwTMaV4WSj10/OaMITczHij1F9Ezk6ch7UHk0wtMoFfF6a4sBN7Ntlx2mgtzalvE5/4sc2kbDCIyY8+Snl2pICdp17NyYiWfTCIs0hrG1h60siVM9Pjk49+sJ2fw59EfK1TkcGOAV68OGsalePgJW7TSum/WQAC+Pcv1n2P7tmrkgFcrIaTqMkQVOzNNC6UwiHGAqhUKjudqnev1ruV3CvvR8GT/OPZ0w2iAnTg1jhmkhYVc1litBC1MT0bFMXkrN94VfOBvWipsb/32usLiQVk7cDB9i3YM3ZzvUyJ8bEKDJk/FM7YwiRY/DchLMDmevxPtzfQYqnHHhNq3bmI/4GJ8jwaqYYsYEEcoMeYk8mXxctEC7vn4v73p8bUOxpwn5zv5CgPaxp1L7bcaZgswUSiSPmcpvCqlose4d/9uqAEf6"
EXPECTED = {"status": "PREPARED", "registered": False, "listener_started": False,
            "watcher_started": False, "dependencies_ok": True, "icu_present": True,
            "version": "2.338.2", "source_sha256": SOURCE, "archive_sha256": ARCHIVE}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def private_path(path, kind, mask=0o077):
    meta = path.lstat()
    require(kind(meta.st_mode) and meta.st_uid == os.getuid()
            and meta.st_mode & mask == 0, "UNEXPECTED_FILE_PERMISSIONS")
    return meta


def redacted_tail(output, secret):
    text = output.decode("utf-8", "replace")
    if secret:
        text = text.replace(secret, "***")
    return [line for line in text.splitlines() if line.strip()][-20:]


def decode(ciphertext):
    encoded = ciphertext.strip()
    require(0 < len(encoded) <= 1024, "CIPHERTEXT_SIZE")
    try:
        block = base64.b64decode(encoded, validate=True)
    except ValueError:
        raise ValueError("CIPHERTEXT_FORMAT") from None
    require(len(block) == 384, "CIPHERTEXT_SIZE")
    return block


def stage_gate(report):
    require(all(report.get(key) == value for key, value in EXPECTED.items()),
            "PREPARATION_NOT_VERIFIED")


def live_gate(root):
    require(not (root / "a136.stop").exists(), "A136_STOP")
    require(dt.datetime.now(dt.timezone.utc) + dt.timedelta(seconds=180) < DEADLINE,
            "DEADLINE")
    require(shutil.disk_usage(root).free >= 15 * (1024 ** 3), "DISK_RESERVE")


def register(root, ciphertext):
    os.umask(0o077)
    private_path(root, stat.S_ISDIR, 0o022)    # Wurzel: nur nicht fremd beschreibbar; Stufe A setzte keinen Modus
    with (root / "a136-registration.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        live_gate(root)
        job = root / "a136-prepare-runner-v1"
        private_path(job, stat.S_ISDIR)
        terminal = job / "terminal.json"
        require(private_path(terminal, stat.S_ISREG).st_size <= 65536, "TERMINAL_SIZE")
        stage_gate(json.loads(terminal.read_text()))
        key = job / "registration-key.pem"
        private_path(key, stat.S_ISREG)
        source = job / "runner"
        private_path(source, stat.S_ISDIR)
        destination = root / "a136-runner"
        attempt = root / "a136-registration-attempt.json"
        require(not os.path.lexists(destination) and not os.path.lexists(attempt)
                and not (source / ".runner").exists(), "PRIOR_ATTEMPT_RECONCILE")
        env = {"HOME": str(root.parent), "PATH": "/usr/bin:/bin", "LC_ALL": "C"}
        decrypt = subprocess.run(
            ["/usr/bin/openssl", "pkeyutl", "-decrypt", "-inkey", str(key),
             "-pkeyopt", "rsa_padding_mode:oaep", "-pkeyopt", "rsa_oaep_md:sha256",
             "-pkeyopt", "rsa_mgf1_md:sha256"],
            input=decode(ciphertext), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            timeout=10, env=env, check=False,
        )
        require(decrypt.returncode == 0 and
                re.fullmatch(rb"[A-Za-z0-9_-]{10,256}", decrypt.stdout), "DECRYPT_OR_TOKEN_FORMAT")
        live_gate(root)
        with attempt.open("x") as journal:
            journal.write('{"status":"ATTEMPT_RECONCILE"}\n')
            journal.flush()
            os.fsync(journal.fileno())
        source.rename(destination)
        token = decrypt.stdout.decode("ascii")
        env["ACTIONS_RUNNER_INPUT_TOKEN"] = token
        try:
            # Ohne --disableupdate: Der Läufer aktualisiert sich zwischen Jobs selbst; GitHub nimmt sonst 30 Tage nach
            # einer neuen Version keine Jobs mehr an, und eine Regel für Handupdates gibt es nicht.
            result = subprocess.run(
                ["./config.sh", "--unattended", "--url", REPO, "--name", NAME,
                 "--labels", LABEL, "--work", "_work"],
                cwd=destination, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT, timeout=100, check=False,
            )
        finally:
            env.pop("ACTIONS_RUNNER_INPUT_TOKEN", None)
        ok = result.returncode == 0 and (destination / ".runner").is_file()
        report = {"status": "CONFIGURED" if ok else "REGISTRATION_UNCLEAR_RECONCILE", "returncode": result.returncode,
                  "tail": redacted_tail(result.stdout, token),
                  "utc": dt.datetime.now(dt.timezone.utc).isoformat()}
        (root / "a136-registration.json").write_text(json.dumps(report, sort_keys=True) + "\n")
        print(json.dumps(report, sort_keys=True))   # Quittung im privaten Logs-Repo; der Code ist geschwärzt
        require(ok, "REGISTRATION_UNCLEAR_RECONCILE")
        key.unlink()   # erst nach Erfolg: so bleibt ein bewusster zweiter Versuch innerhalb der Stunde möglich
        print("A136_CONFIGURATION_REPORTED_SUCCESS_VERIFY_REPO")


def main():
    require(len(sys.argv) == 1, "UNEXPECTED_ARGUMENTS")
    account = pwd.getpwuid(os.getuid())
    require(os.getuid() != 0 and account.pw_name == "ocarun"
            and os.uname().machine == "aarch64", "UNEXPECTED_HOST")
    root = Path(account.pw_dir) / ".albumist-oci"
    require(root.resolve() == root, "UNEXPECTED_HOST_PATH")
    register(root, CIPHERTEXT)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        # Never output command arguments, process output, paths or secret material.
        print("A136_REGISTRATION_BLOCKED", type(exc).__name__, file=sys.stderr)
        sys.exit(75)
