# Detached read-only generated fixture verification; no credentials or real data.
import hashlib, json, os, pathlib, shutil, subprocess, sys, tempfile, urllib.request
REF = "88ca7349639517f995b0b61af782d5e612d82ff1"
PINS = {
  "optimization_shadow.py": "26537873b31d0763c263402b11c17d583c404e9e",
  "privacy_review_authenticated.py": "7b1b622337cb265df9454e17791d743170dcac84",
  "privacy_review_corpus_reader.py": "b95bdc581c5c534b7a2de693f86c76cd4e6f6bb3",
  "privacy_review_draft.py": "e2e16844f7cdcbff33096d4a2846c4503e7d6998",
  "privacy_review_gui.py": "95fdfceeab1c678548f212b51bb1822c4175ee92",
  "privacy_review_importer.py": "c9a40ab801d68e77f69bbdcc784f45da41a8af33",
  "privacy_review_media_resolver.py": "8c752d2c5b618e5e38acc25322ff65c5b09786d7",
  "privacy_review_receipt_handoff.py": "c1aa5e27cc8f929538f252869c493331b2519a48",
  "privacy_review_session.py": "43959e6e5374ec7e0507d309278f06df5c94e87a",
  "privacy_review_summary.py": "26d40c03fa1ef0ccd10f8d442dc316f36a5af7bb",
  "test_privacy_review_authenticated.py": "46a7a4844a72ac26560daca56efc607517f593ba",
  "test_privacy_review_corpus_reader.py": "9ad1331ecab8ed2c0d5962269df6d37bff7f36bf",
  "test_privacy_review_draft.py": "ac598aa4b669abb5b2d0930020bb0c9e0eae619d",
  "test_privacy_review_end_to_end.py": "eb3aa8f5e86faf4849ce87cb980114d384c354c8",
  "test_privacy_review_gui.py": "3f724d80b358326c1ff9d2c36d4427ca54f1a204",
  "test_privacy_review_importer.py": "33fd112fc602a3a8fa72cd91af2ae13f89af2e2a",
  "test_privacy_review_media_resolver.py": "38302b1f7268e64295d539ffb5d6acde96b2b8cf",
  "test_privacy_review_receipt_handoff.py": "5cf066634054d6c575ea5888dfe529f4d3c8cce2",
  "test_privacy_review_session.py": "c45f1e7fc4b08d856a8e2ff312c94a2738ce58ca",
  "test_privacy_review_summary.py": "28e10c38ef4ad3f2bfc89288cbc4bf7f8f29c2c8"
}
BASE = 'https://raw.githubusercontent.com/fuxinger/Albumist-Research/' + REF + '/research/testsuite/master10k/'
with tempfile.TemporaryDirectory(prefix='albumist-pr2-') as tmp:
    root = pathlib.Path(tmp)
    for name, pin in sorted(PINS.items()):
        with urllib.request.urlopen(BASE + name, timeout=15) as response:
            raw = response.read(256 * 1024 + 1)
        if len(raw) > 256 * 1024 or hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\x00' + raw).hexdigest() != pin:
            raise ValueError('source integrity: ' + name)
        (root / name).write_bytes(raw)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
    nongui = [n[:-3] for n in sorted(PINS) if n.startswith('test_') and n != 'test_privacy_review_gui.py'] + ['optimization_shadow']
    results = []
    def run(label, command):
        p = subprocess.run(command, cwd=root, env=env, capture_output=True, text=True, timeout=120)
        output = p.stdout + p.stderr
        print(label + '\n' + output[-14000:])
        results.append(dict(label=label, exit_code=p.returncode, unclosed_database_warnings=output.count('ResourceWarning: unclosed database')))
    run('headless exact integration', [sys.executable, '-m', 'unittest', '-v', *nongui])
    if shutil.which('xvfb-run'):
        run('Tk GUI exact integration', ['xvfb-run', '-a', sys.executable, '-m', 'unittest', '-v', 'test_privacy_review_gui'])
    else:
        run('decode-only exact integration', [sys.executable, '-m', 'unittest', '-v', 'test_privacy_review_gui.DecodeTests'])
        print('GUI widgets NOT executed: no virtual display runner')
    print('ALBUMIST_PR2_RESULT ' + json.dumps(dict(ref=REF, source_pins_verified=len(PINS), python=sys.version.split()[0], results=results, display_runner=bool(shutil.which('xvfb-run')), scientific_admission=False)))
    if any(r['exit_code'] or r['unclosed_database_warnings'] for r in results):
        raise RuntimeError('integration regression')
