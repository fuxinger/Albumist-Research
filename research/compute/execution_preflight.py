#!/usr/bin/env python3
"""Read-only runtime preflight; no installs, model downloads, repo writes or billing actions."""
import argparse, importlib.util, json, os, platform, shutil, socket, subprocess, sys
from pathlib import Path

MODULES = 'numpy PIL torch torchvision cv2 scipy sklearn jax onnx onnxruntime transformers tflite_runtime tensorflow coremltools openvino safetensors huggingface_hub'.split()
TOOLS = 'git node swift ffmpeg ffprobe tesseract xcrun nvidia-smi'.split()
HOSTS = 'github.com api.github.com raw.githubusercontent.com huggingface.co pypi.org'.split()

def check(fn):
    try:
        return {'ok': True, 'result': fn()}
    except Exception as exc:
        return {'ok': False, 'error_type': type(exc).__name__}

def command(*args):
    return subprocess.check_output(args, stderr=subprocess.STDOUT, text=True, timeout=20).strip()[:300]

def torch_smoke():
    import torch, torchvision
    torch.set_num_threads(2)
    torch.manual_seed(27)
    with torch.inference_mode():
        x = torch.zeros(1, 3, 224, 224)
        z = torchvision.models.mobilenet_v3_small(weights=None).eval()(x)
    assert tuple(z.shape) == (1, 1000) and bool(z.isfinite().all())
    return {'torch': torch.__version__, 'torchvision': torchvision.__version__, 'cuda': torch.cuda.is_available(), 'mps': torch.backends.mps.is_available(), 'untrained_forward_shape': list(z.shape)}

def cv_smoke():
    import cv2, numpy as np
    from PIL import Image
    from io import BytesIO
    a = np.random.default_rng(27).integers(0, 256, (256, 256, 3), dtype=np.uint8)
    f = BytesIO(); Image.fromarray(a).save(f, format='JPEG', quality=92); f.seek(0)
    b = np.array(Image.open(f).convert('RGB')); g = cv2.cvtColor(b, cv2.COLOR_RGB2GRAY)
    result = {}
    for name in ('SIFT', 'ORB', 'AKAZE'):
        k, d = getattr(cv2, name+'_create')().detectAndCompute(g, None)
        assert d is not None and len(k) == len(d) > 0
        result[name] = list(d.shape)
    return result

def main():
    p = argparse.ArgumentParser(); p.add_argument('--out', required=True); a = p.parse_args()
    r = {'scope': 'Infrastructure only, no pretrained model or native performance proof', 'platform': platform.system(), 'machine': platform.machine(), 'python': platform.python_version(), 'modules': {m: importlib.util.find_spec(m) is not None for m in MODULES}, 'tools': {t: shutil.which(t) is not None for t in TOOLS}, 'dns': {h: check(lambda h=h: bool(socket.getaddrinfo(h, 443))) for h in HOSTS}, 'smoke': {'torch': check(torch_smoke), 'cv': check(cv_smoke)}, 'model_cache_present': {k: Path(v).expanduser().is_dir() for k,v in {'torch':'~/.cache/torch/hub/checkpoints','hf':'~/.cache/huggingface/hub'}.items()}}
    r['git_head'] = check(lambda: command('git', 'rev-parse', 'HEAD'))
    if r['tools']['xcrun']:
        r['apple_sdk'] = check(lambda: command('xcrun','--sdk','iphoneos','--show-sdk-version'))
    out = Path(a.out); out.write_text(json.dumps(r, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({'platform':r['platform'], 'torch':r['smoke']['torch']['ok'], 'cv':r['smoke']['cv']['ok'], 'dns_ok':sum(x['ok'] for x in r['dns'].values()), 'git_head_readable':r['git_head']['ok'], 'native_sdk_detected':r.get('apple_sdk',{}).get('ok',False)}))

if __name__ == '__main__':
    main()
