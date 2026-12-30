"""Testet auswahl_laden.py ohne Netz: kleiner Server mit Weiterleitung und Byte-Bereichen, vier von vierzig Bildern, eines mit Vorbehalt."""
import http.server, io, json, os, pathlib, random, subprocess, sys, tempfile, threading, zipfile
S = pathlib.Path(__file__).resolve().parent.parent
r, buf, data = random.Random(1), io.BytesIO(), []
z = zipfile.ZipFile(buf, 'w', zipfile.ZIP_STORED)
for i in range(40):
    b = b'\xff\xd8' + (b'tdm:reservation="1"' if i == 7 else b'x') + b'\xff\xda' + r.randbytes(r.randint(1000, 90000))
    data.append(b)
    z.writestr(f'images/u/{i}.jpg', b)
off = [i.header_offset for i in z.infolist()]
z.close()
A = buf.getvalue()


class H(http.server.BaseHTTPRequestHandler):
    def log_message(s, *a): pass

    def do_GET(s):
        if s.path == '/a':
            s.send_response(302); s.send_header('Location', '/b'); s.end_headers(); return
        a, b = map(int, s.headers['Range'][6:].split('-'))
        d = A[a:b + 1]
        s.send_response(206); s.send_header('Content-Length', str(len(d))); s.end_headers(); s.wfile.write(d)


srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
end = off[1:] + [len(A)]
B = [[off[3], end[3] - off[3], [[3, 0]]], [off[6], end[9] - off[6], [[6, 0], [7, off[7] - off[6]], [9, off[9] - off[6]]]], [off[39], end[39] - off[39], [[39, 0]]]]
with tempfile.TemporaryDirectory() as t:
    json.dump({'quelle': f'http://127.0.0.1:{srv.server_port}/a', 'bereiche': B}, open(t + '/a.json', 'w'))
    p = subprocess.run([sys.executable, str(S / 'auswahl_laden.py'), t + '/a.json', t + '/b'], capture_output=True, text=True,
                       env=dict(os.environ, no_proxy='127.0.0.1', NO_PROXY='127.0.0.1'))
    print(p.stdout, p.stderr[-500:])
    g = {int(f.stem): f.read_bytes() for f in pathlib.Path(t + '/b').glob('*.jpg')}
assert set(g) == {3, 6, 9, 39} and all(g[k] == data[k] for k in g)
print('ok')


class E(http.server.BaseHTTPRequestHandler):
    seen = {}

    def log_message(s, *a): pass

    def do_GET(s):
        E.seen[s.path] = E.seen.get(s.path, 0) + 1
        code, d = {'/gut.jpg': (200, data[3]), '/nein.jpg': (200, data[7]), '/text.jpg': (200, b'<html>')}.get(s.path, (404, b''))
        if s.path == '/spaeter.jpg':
            code, d = (503, b'') if E.seen[s.path] == 1 else (200, data[9])
        s.send_response(code); s.send_header('Content-Length', str(len(d))); s.end_headers(); s.wfile.write(d)


srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), E)
threading.Thread(target=srv.serve_forever, daemon=True).start()
for n, weg in ((20, 0), (4, 1)):
    with tempfile.TemporaryDirectory() as t:
        w = ['gut'] * n + ['nein', 'text', 'spaeter', 'weg']
        json.dump({'adressen': [[i, f'http://127.0.0.1:{srv.server_port}/{x}.jpg'] for i, x in enumerate(w)]}, open(t + '/a.json', 'w'))
        E.seen = {}
        p = subprocess.run([sys.executable, str(S / 'auswahl_laden.py'), t + '/a.json', t + '/b'], capture_output=True, text=True,
                           env=dict(os.environ, no_proxy='127.0.0.1', NO_PROXY='127.0.0.1'))
        assert p.stdout.strip() == f'A274 fehlt=1 geladen={n + 1} kein_bild=1 vorbehalten=1', p.stdout + p.stderr
        assert (p.returncode != 0) == bool(weg), p.returncode
        assert '127.0.0.1' not in p.stdout + p.stderr
        assert {int(f.stem) for f in pathlib.Path(t + '/b').glob('*.jpg')} == {*range(n), n + 2}
print('einzeln ok')
