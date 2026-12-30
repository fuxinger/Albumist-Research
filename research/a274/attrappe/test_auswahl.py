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
