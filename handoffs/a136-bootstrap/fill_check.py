"""Prüft, dass eine befüllte Anmeldeaufgabe sich von der geprüften Vorlage nur in der Zeile CIPHERTEXT unterscheidet.

Aufruf: python3 -I fill_check.py <vorlage> <befuellt>. Ausgabe OK und Exit 0, sonst FEHLER und Exit 1. So braucht das
Befüllen keine neue Claude-Runde."""
import base64
import re
import sys

LINE = re.compile(r'CIPHERTEXT = "([A-Za-z0-9+/=]{1,1024})"')


def check(template: str, filled: str) -> bool:
    a, b = template.splitlines(), filled.splitlines()
    if len(a) != len(b):
        return False
    diff = [(x, y) for x, y in zip(a, b) if x != y]
    if len(diff) != 1 or diff[0][0] != 'CIPHERTEXT = ""':
        return False
    m = LINE.fullmatch(diff[0][1])
    try:
        return bool(m) and len(base64.b64decode(m.group(1), validate=True)) == 384
    except ValueError:
        return False


if __name__ == "__main__":
    ok = check(open(sys.argv[1]).read(), open(sys.argv[2]).read())
    print("OK" if ok else "FEHLER")
    sys.exit(0 if ok else 1)
