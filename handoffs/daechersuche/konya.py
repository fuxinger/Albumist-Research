"""Nur das öffentliche Dateiverzeichnis zählen. Keine Mediendateien abrufen."""
import json
from urllib.request import urlopen


def katalog(url):
    with urlopen(url, timeout=30) as response:
        return json.loads(response.read(3_000_000))


def inventar(code):
    base = f"https://data.mendeley.com/public-api/datasets/{code}"
    gruppen = {}
    for ordner in katalog(f"{base}/folders/1"):
        url = f"{base}/files?folder_id={ordner['id']}&version=1&$start=0&$limit=1000"
        liste = katalog(url)
        if len(liste) >= 1000:
            raise ValueError("Seitenlimit erreicht, Ergebnis unvollständig")
        for datei in liste:
            kategorie = "JPG" if datei["filename"].lower().endswith(".jpg") else "GCP"
            gruppen.setdefault(kategorie, {})[datei["id"]] = datei["size"]
    for kategorie, daten in sorted(gruppen.items()):
        print(code, kategorie, len(daten), sum(daten.values()), "Byte")


if __name__ == "__main__":
    for datensatz in ("7r697sv2hf", "3m8jyjdtc3"):
        inventar(datensatz)
