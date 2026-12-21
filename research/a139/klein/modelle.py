#!/usr/bin/env python3
"""A139 klein: die eigenen Modelle über dieselben vorbereiteten Bilder rechnen wie Apple (GitHub-Linux, ohne Kosten; mit GPU auch Kaggle).

Eingabe ist der Ordner von bilder_holen.py; seine Prüfsummen belegen, dass jeder Teilnehmer dieselben Bildpunkte sieht. Je Modell:
Bild-Vektoren (und Text-Vektoren aus texte.json), Zeit, Fassung, Prüfsumme der Gewichte und des Lizenztexts. Ein Modell, dessen
Lizenztext nicht der geprüften Fassung entspricht, rechnet nicht.

Aufruf: python3 modelle.py <Bilderordner> <Ausgabeordner> [Modell ...]
"""
import csv, hashlib, json, sys, time
from pathlib import Path

HIER = Path(__file__).resolve().parent
# Name: (Art, Hugging-Face-Ablage, feste Fassung, Datei der Lizenz, erlaubte Prüfsummen des Lizenztexts)
MODELLE = {
    "siglip2": ("transformers", "google/siglip2-base-patch16-224", "75de2d55ec2d0b4efc50b3e9ad70dba96a7b2fa2", "README.md",
                {"39ac3705d62af9ffa1a14675b8ccb220a75f2d81acd530e564a3b1e3dfe418d8"}),
    "dinov2": ("dino", "facebook/dinov2-small", "ed25f3a31f01632728cabb09d1542f84ab7b0056", "README.md",
               {"4c20dca454a8e5c670e8de5c7e6040f512aeca5438516f7623eedc4e3b00599c"}),
    "pe": ("open_clip", "timm/PE-Core-S-16-384", "3249a38eb1c432ec19231c6fe1774acb6a4e4efe", "README.md",
           {"9f17b2b90c9d3a492ec2ed83234d21663d1514a999e2f03834748085b5bcec82"}),
}


def summe(pfad):
    h = hashlib.sha256()
    with open(pfad, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main():
    ordner, aus = Path(sys.argv[1]), Path(sys.argv[2])
    gewuenscht = sys.argv[3:] or list(MODELLE)
    aus.mkdir(parents=True, exist_ok=True)
    with open(ordner / "liste.tsv", newline="") as f:
        ids = [z["id"] for z in csv.DictReader(f, delimiter="\t")]
    (aus / "liste.tsv").write_bytes((ordner / "liste.tsv").read_bytes())
    import numpy as np
    import torch
    from huggingface_hub import HfApi, snapshot_download
    from PIL import Image
    geraet = "cuda" if torch.cuda.is_available() else "cpu"
    texte = json.loads((HIER / "texte.json").read_text())
    saetze = [s for thema in texte.values() for s in thema]
    import open_clip, transformers
    bericht = {"torch": torch.__version__, "transformers": transformers.__version__, "open_clip": open_clip.__version__, "geraet": torch.cuda.get_device_name(0) if geraet == "cuda" else "cpu", "bilder": len(ids), "modelle": {}}
    for name in gewuenscht:
        art, ablage, fassung, lizenzdatei, erlaubt = MODELLE[name]
        info = bericht["modelle"][name] = {"ablage": ablage}
        try:
            api = HfApi().model_info(ablage, revision=fassung)
            info |= {"fassung": api.sha, "lizenz_angabe": (api.card_data or {}).get("license") if api.card_data else None}
            pfad = Path(snapshot_download(ablage, revision=api.sha))
            info["lizenztext"] = {p.name: summe(p) for p in sorted(pfad.iterdir()) if p.name.upper().startswith(("LICENSE", "README"))}
            info["gewichte"] = {p.name: [p.stat().st_size, summe(p)] for p in sorted(pfad.iterdir()) if p.suffix in (".safetensors", ".bin", ".pt")}
            if erlaubt and info["lizenztext"].get(lizenzdatei) not in erlaubt:
                info["nicht_gerechnet"] = "Lizenztext ist nicht die geprüfte Fassung"
                kopf = pfad / lizenzdatei
                info["lizenz_anfang"] = kopf.read_text(errors="replace")[:1500] if kopf.exists() else sorted(p.name for p in pfad.iterdir())
                print("A139_MODELL", name, json.dumps(info, ensure_ascii=False)[:3500], flush=True)
                continue
            if art in ("transformers", "dino"):
                from transformers import AutoImageProcessor, AutoModel, AutoTokenizer
                modell = AutoModel.from_pretrained(pfad).eval().to(geraet)
                # DINOv2 schneidet sonst die Ränder ab; hier sieht wie bei den anderen jedes Modell das ganze Bild, auf das Quadrat gezogen
                ganz = {"do_center_crop": False, "size": {"height": 224, "width": 224}} if art == "dino" else {}
                vor = AutoImageProcessor.from_pretrained(pfad, **ganz)
                info["vorbereitung"] = {k: str(getattr(vor, k, None)) for k in ("size", "do_center_crop", "crop_size", "resample", "image_mean")}
                bildvektor = (lambda b: modell(**b).pooler_output) if art == "dino" else (lambda b: modell.get_image_features(**b))
                stapel = lambda bs: {k: v.to(geraet) for k, v in vor(images=bs, return_tensors="pt").items()}
                if art == "transformers":
                    tok = AutoTokenizer.from_pretrained(pfad)
                    textvektor = lambda s: modell.get_text_features(**{k: v.to(geraet) for k, v in tok(
                        [x.lower() for x in s], padding="max_length", max_length=64, truncation=True, return_tensors="pt").items() if k == "input_ids"})
                    info["skala"] = [float(modell.logit_scale.exp()), float(modell.logit_bias)]
            else:
                modell, _, vor = open_clip.create_model_and_transforms(f"local-dir:{pfad}")
                info["vorbereitung"] = str(vor)
                modell = modell.eval().to(geraet)
                tok = open_clip.get_tokenizer(f"local-dir:{pfad}")
                bildvektor = modell.encode_image
                stapel = lambda bs: torch.stack([vor(b) for b in bs]).to(geraet)
                textvektor = lambda s: modell.encode_text(tok(s).to(geraet))
            tensor = lambda v: v if torch.is_tensor(v) else v.pooler_output
            vektoren, start = [], time.time()
            with torch.inference_mode():
                for k in range(0, len(ids), 64):
                    bs = [Image.open(ordner / f"{i}.png").convert("RGB") for i in ids[k:k + 64]]
                    vektoren.append(torch.nn.functional.normalize(tensor(bildvektor(stapel(bs))).float(), dim=-1).cpu().numpy())
                info["sekunden"] = round(time.time() - start, 1)
                v = np.concatenate(vektoren)
                daten = {"bilder": v.astype(np.float16)}
                if art != "dino":
                    daten["texte"] = torch.nn.functional.normalize(tensor(textvektor(saetze)).float(), dim=-1).cpu().numpy()
                info["laenge"] = int(v.shape[1])
                info["mio_werte_bild"] = round(sum(p.numel() for n, p in modell.named_parameters() if "text" not in n and "transformer.resblocks" not in n) / 1e6, 1)
            np.savez_compressed(aus / f"{name}.npz", **daten)
            del modell
        except Exception as f:
            info["fehler"] = f"{type(f).__name__}: {f}"[:800]
        print("A139_MODELL", name, json.dumps(info, ensure_ascii=False)[:2500], flush=True)
    (aus / "bericht.json").write_text(json.dumps(bericht, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
