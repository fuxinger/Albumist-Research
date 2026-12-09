"""CPU smoke only: no private media, no quality or product acceptance claim."""
import argparse
import hashlib
import json
import math
import os
import platform
import resource
import time
from pathlib import Path

MODELS = {
    "dinov2": {
        "id": "facebook/dinov2-small",
        "revision": "ed25f3a31f01632728cabb09d1542f84ab7b0056",
        "files": ["README.md", "config.json", "preprocessor_config.json", "model.safetensors"],
        "expected_weight_sha256": "ae1e99fcefd534ed978cdeb8326f08030c96e28b7a81ffcbc98a857c84d14be1",
    },
    "siglip2": {
        "id": "google/siglip2-base-patch16-224",
        "revision": "0ad8c6e0ff16615356a08a1ad8c8bbc8930c434e",
        "files": ["README.md", "config.json", "preprocessor_config.json", "special_tokens_map.json", "tokenizer.json", "tokenizer.model", "tokenizer_config.json", "model.safetensors"],
        "expected_weight_sha256": "612923381c76ec5a9bed335d1c48827e3f2e506ac31b044b63b2031fadee6a0b",
    },
}


def sha256_file(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def download(spec, directory):
    from huggingface_hub import HfApi, hf_hub_download
    start = time.perf_counter()
    info = HfApi().model_info(spec["id"], revision=spec["revision"], files_metadata=True, token=False)
    if info.sha != spec["revision"]:
        raise RuntimeError("model revision mismatch")
    card = info.card_data
    if card is None or card.get("license") != "apache-2.0":
        raise RuntimeError("expected Apache-2.0 model card metadata missing")
    siblings = {s.rfilename: s for s in info.siblings}
    directory.mkdir(parents=True, exist_ok=True)
    if any(directory.iterdir()):
        raise RuntimeError("model directory must be empty")
    manifest = {}
    for name in spec["files"]:
        entry = siblings[name]
        path = Path(hf_hub_download(spec["id"], filename=name, revision=spec["revision"], local_dir=directory, token=False))
        actual = sha256_file(path)
        size = path.stat().st_size
        if entry.size is not None and size != entry.size:
            raise RuntimeError("file size mismatch: " + name)
        expected = entry.lfs.sha256 if entry.lfs is not None else None
        if expected and actual != expected:
            raise RuntimeError("LFS digest mismatch: " + name)
        if name == "model.safetensors":
            if not expected:
                raise RuntimeError("pinned upstream LFS weight digest missing")
            pinned = spec["expected_weight_sha256"]
            if pinned and pinned != actual:
                raise RuntimeError("independently recorded weight digest mismatch")
        manifest[name] = {"sha256": actual, "bytes": size, "upstream_lfs_sha256": expected}
    return manifest, time.perf_counter() - start


def make_images():
    from PIL import Image, ImageDraw
    first = Image.new("RGB", (224, 224), "white")
    ImageDraw.Draw(first).rectangle((32, 40, 174, 180), fill="red")
    second = Image.new("RGB", (224, 224), "white")
    ImageDraw.Draw(second).ellipse((35, 35, 185, 185), fill="blue")
    third = Image.new("RGB", (224, 224), "white")
    ImageDraw.Draw(third).rectangle((42, 40, 184, 180), fill="red")
    return [first, second, third]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("model", choices=MODELS)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    spec = MODELS[args.model]
    manifest, download_s = download(spec, args.directory)
    # Load exclusively from verified local files; no remote code or pickle weights.
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    import torch
    import transformers
    import PIL
    from transformers import AutoImageProcessor, AutoModel, AutoProcessor
    torch.set_num_threads(2)
    torch.manual_seed(226230)
    start = time.perf_counter()
    model = AutoModel.from_pretrained(args.directory, local_files_only=True, trust_remote_code=False, use_safetensors=True).eval()
    processor = (AutoImageProcessor if args.model == "dinov2" else AutoProcessor).from_pretrained(args.directory, local_files_only=True, trust_remote_code=False, use_fast=False)
    load_s = time.perf_counter() - start
    images = make_images()
    labels = ["a red rectangle", "a blue circle", "ein rotes Rechteck", "ein blauer Kreis"]
    start = time.perf_counter()
    if args.model == "dinov2":
        inputs = processor(images=images, return_tensors="pt")
    else:
        inputs = processor(text=labels, images=images, padding="max_length", return_tensors="pt")
    preprocess_s = time.perf_counter() - start
    elapsed = []
    result = None
    with torch.inference_mode():
        for _ in range(3):
            start = time.perf_counter()
            result = model(**inputs)
            elapsed.append(time.perf_counter() - start)
        if args.model == "dinov2":
            features = result.last_hidden_state[:, 0, :]
        else:
            features = result.image_embeds
        if features.shape[0] != len(images) or not torch.isfinite(features).all() or not (features.norm(dim=-1) > 0).all():
            raise RuntimeError("invalid model features")
        normalized = torch.nn.functional.normalize(features.float(), dim=-1)
        similarity = normalized @ normalized.T
        if not torch.isfinite(similarity).all():
            raise RuntimeError("nonfinite similarities")
        if torch.allclose(normalized[0], normalized[1], atol=1e-6):
            raise RuntimeError("distinct synthetic inputs produce identical features")
        logits = None if args.model == "dinov2" else result.logits_per_image
        if logits is not None and (list(logits.shape) != [len(images), len(labels)] or not torch.isfinite(logits).all()):
            raise RuntimeError("invalid text-image logits")
    evidence = {
        "status": "smoke_pass_only",
        "model_id": spec["id"],
        "revision": spec["revision"],
        "source_commit": os.environ.get("GITHUB_SHA"),
        "run_id": os.environ.get("GITHUB_RUN_ID"),
        "input_kind": "three generated synthetic geometric shapes, not a benchmark",
        "input_rgb_sha256": [hashlib.sha256(im.tobytes()).hexdigest() for im in images],
        "file_manifest": manifest,
        "versions": {"python": platform.python_version(), "torch": torch.__version__, "transformers": transformers.__version__, "pillow": PIL.__version__},
        "machine": platform.machine(),
        "cpu_count": os.cpu_count(),
        "torch_threads": torch.get_num_threads(),
        "download_and_verify_seconds": download_s,
        "load_seconds": load_s,
        "preprocess_seconds": preprocess_s,
        "three_forward_seconds": elapsed,
        "peak_process_rss_kib_linux": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "feature_shape": list(features.shape),
        "cosine_similarity": similarity.tolist(),
        "labels": labels if logits is not None else None,
        "text_image_logits": logits.tolist() if logits is not None else None,
        "qualification": "No model comparison, real image quality, iPhone performance or rights/product release conclusion.",
    }
    print(json.dumps(evidence, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
