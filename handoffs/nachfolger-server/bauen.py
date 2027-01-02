"""Erzeugt das eigenständige cloud-init-Skript ohne Download eigenen Codes."""

from pathlib import Path

root = Path(__file__).resolve().parent


def read(name):
    return (root / name).read_text().rstrip()


def build():
    return (
        read("kopf.in")
        .replace("@TEST@", read("selbsttest.py"))
        .replace("@SETUP@", read("setup.in"))
        + "\n"
    )


if __name__ == "__main__":
    (root / "start.sh").write_text(build())
