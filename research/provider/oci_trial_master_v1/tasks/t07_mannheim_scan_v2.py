"""One fixed public-domain development scan; bounded acquisition, no OCR or admission."""
import datetime as dt
import hashlib, io, json, os, shutil, subprocess, sys, tempfile, time, unittest
import urllib.request, urllib.error
from pathlib import Path

TASK = 't07-mannheim-scan-v2'
URL = 'https://digi.bib.uni-mannheim.de/reichsanzeiger.fcgi?FIF=/reichsanzeiger/film/002-9883/0220.jp2&CVT=jpeg'
SIZE = (8344, 7440)
LIMIT = 64 * 1024**2


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise ValueError('REDIRECT_DENIED')


def download():
    opener = urllib.request.build_opener(NoRedirect())
    deadline = time.monotonic() + 85
    with opener.open(urllib.request.Request(URL, headers={'User-Agent':'AlbumistResearch/1.0', 'Accept':'image/jpeg'}), timeout=15) as response:
        need(response.geturl() == URL, 'URL_MISMATCH')
        need(response.headers.get_content_type() == 'image/jpeg', 'CONTENT_TYPE')
        declared = response.headers.get('Content-Length')
        if declared is not None:
            need(declared.isdecimal() and 0 < int(declared) <= LIMIT, 'LENGTH_BOUND')
        data = bytearray()
        while True:
            need(time.monotonic() < deadline, 'TIME_BOUND')
            part = response.read(256 * 1024)
            if not part:
                break
            data.extend(part)
            need(len(data) <= LIMIT, 'BYTE_BOUND')
        if declared is not None:
            need(len(data) == int(declared), 'LENGTH_MISMATCH')
    return bytes(data)


def inspect(raw, expected=SIZE):
    from PIL import Image
    need(0 < len(raw) <= LIMIT, 'BYTE_BOUND')
    with Image.open(io.BytesIO(raw)) as im:
        need(im.format == 'JPEG', 'FORMAT')
        need(im.size == expected, 'DIMENSION_MISMATCH')
        im.verify()
    with Image.open(io.BytesIO(raw)) as im:
        im.load()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(), width=expected[0], height=expected[1], decoded=True)


def publish(root, report):
    import telemetry as t
    from dulwich import porcelain
    from dulwich.client import get_transport_and_path
    ref = b'refs/heads/oracle-t07-mannheim-scan-v2-terminal'
    client, path = get_transport_and_path(t.REMOTE, ssh_command=t.SSH)
    need(ref not in client.get_refs(path), 'TERMINAL_EXISTS')
    with tempfile.TemporaryDirectory(prefix='mannheim-receipt-', dir=str(root)) as tmp:
        repo = Path(tmp)/'repo'
        r = porcelain.clone(t.REMOTE, str(repo), branch='main', ssh_command=t.SSH); r.close()
        dest = repo/'oracle-t07-mannheim-scan-v2.json'
        with dest.open('x') as out:
            json.dump(report, out, sort_keys=True, indent=2, allow_nan=False); out.write('\n')
        porcelain.add(str(repo), paths=[str(dest)])
        ident = b'Albumist Oracle Master <oracle-master@users.noreply.github.com>'
        commit = porcelain.commit(str(repo), message=b'Private Mannheim scan acquisition aggregate', author=ident, committer=ident)
        porcelain.push(str(repo), t.REMOTE, refspecs=[t.BRANCH+b':'+ref], ssh_command=t.SSH)
        need(client.get_refs(path).get(ref) == commit, 'REPORT_READBACK')


def main():
    root = Path.home()/'.albumist-oci'
    sys.path.insert(0, str(root)); import telemetry as t
    need(os.getuid() != 0 and dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=180) < t.DEADLINE, 'SCOPE')
    os.umask(0o077)
    source = Path(__file__).read_bytes()
    report = dict(schema='albumist-t07-mannheim-scan-v2', started_utc=dt.datetime.now(dt.timezone.utc).isoformat(), source_blob=hashlib.sha1(('blob %d'%len(source)).encode()+b'\0'+source).hexdigest(), publisher_commit='4481981456350ae9ae93bc3eb3740ce9024a4178', reference_blob='36ce93b8e387b76755cef320ddbaa4cbff6ed716', images_downloaded=0, admitted_images=0, holdout_used=False, scientific_admission=False)
    stage = 'preflight'
    try:
        need(shutil.disk_usage(root).free >= 16*1024**3, 'DISK_RESERVE')
        with open('/proc/meminfo') as f:
            available = next(int(s.split()[1]) for s in f if s.startswith('MemAvailable:'))
        need(available >= 12*1024**2, 'RAM_RESERVE')
        stage = 'runtime'
        py = root/'generated-multisuite-stress-v1'/'venv'/'bin'/'python'
        need(py.is_file(), 'EXISTING_RUNTIME')
        env = {k:os.environ[k] for k in ('HOME','PATH','LANG','LC_ALL') if k in os.environ}
        env.update(PYTHONNOUSERSITE='1')
        check = subprocess.run([str(py), str(Path(__file__).resolve()), '--check-runtime'], env=env, capture_output=True, timeout=10)
        need(check.returncode == 0 and len(check.stdout) < 100, 'PILLOW_RUNTIME')
        report['pillow'] = check.stdout.decode('ascii').strip()
        folder = root/TASK; folder.mkdir(mode=0o700)
        stage = 'download'; raw = download()
        stage = 'quarantine'; target = folder/'1820_84_0220.jpg'
        with target.open('xb') as f:
            f.write(raw); f.flush(); os.fsync(f.fileno())
        target.chmod(0o400)
        stage = 'inspect'
        p = subprocess.run([str(py), str(Path(__file__).resolve()), '--inspect-local'], env=env, capture_output=True, timeout=25)
        need(p.returncode == 0 and len(p.stdout) < 4096, 'DECODE_PROCESS')
        result = json.loads(p.stdout)
        need(result.get('decoded') is True and result.get('bytes') == len(raw) and (result.get('width'), result.get('height')) == SIZE, 'RESULT_SCOPE')
        need(hashlib.sha256(raw).hexdigest() == result.get('sha256') == hashlib.sha256(target.read_bytes()).hexdigest(), 'LOCAL_READBACK')
        report.update(result)
        report.update(status='SCAN_QUARANTINE_VERIFIED', images_downloaded=1, local_scan_retained=True)
    except (ValueError, OSError, StopIteration, subprocess.TimeoutExpired) as e:
        report.update(status='SCAN_ACQUISITION_BLOCKED', stage=stage, error_type=type(e).__name__)
        if isinstance(e, urllib.error.HTTPError): report['http_status'] = e.code
        elif isinstance(e, urllib.error.URLError): report['source_error_type'] = type(e.reason).__name__
        elif isinstance(e, ValueError) and str(e).replace('_','').isalpha() and str(e).isupper(): report['reason'] = str(e)
    report['utc'] = dt.datetime.now(dt.timezone.utc).isoformat(); publish(root, report)
    return 0 if report['status'] == 'SCAN_QUARANTINE_VERIFIED' else 75


class Controls(unittest.TestCase):
    def image(self, fmt='JPEG'):
        from PIL import Image
        b = io.BytesIO(); Image.new('RGB',(16,12)).save(b,format=fmt); return b.getvalue()
    def test_jpeg(self):
        raw = self.image(); self.assertEqual(inspect(raw,(16,12))['sha256'],hashlib.sha256(raw).hexdigest())
    def test_dimensions(self):
        with self.assertRaisesRegex(ValueError,'DIMENSION_MISMATCH'): inspect(self.image(),(12,16))
    def test_format(self):
        with self.assertRaisesRegex(ValueError,'FORMAT'): inspect(self.image('PNG'),(16,12))
    def test_truncated(self):
        with self.assertRaises(OSError): inspect(self.image()[:40],(16,12))
    def test_redirect(self):
        with self.assertRaisesRegex(ValueError,'REDIRECT_DENIED'): NoRedirect().redirect_request()
    def test_empty(self):
        with self.assertRaisesRegex(ValueError,'BYTE_BOUND'): inspect(b'',(16,12))


if __name__ == '__main__':
    if sys.argv[1:] == ['--selftest']: unittest.main(argv=[sys.argv[0]])
    elif sys.argv[1:] == ['--check-runtime']:
        from PIL import Image
        print(Image.__version__)
    elif sys.argv[1:] == ['--inspect-local']:
        target = Path.home()/'.albumist-oci'/TASK/'1820_84_0220.jpg'
        need(not target.is_symlink() and 0 < target.stat().st_size <= LIMIT, 'LOCAL_SCOPE')
        print(json.dumps(inspect(target.read_bytes()), sort_keys=True))
    else: need(not sys.argv[1:], 'ARGUMENTS'); sys.exit(main())
