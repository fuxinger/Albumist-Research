"""Isolierte Probe mit FFmpeg und Playwright, ausschließlich synthetische Daten."""
from pathlib import Path
import subprocess
import tempfile
from auswerten import lesen

SEITE = Path(__file__).with_name('testseite.html')
FILME = [('x','blue',2.8),('y','green',3.2)]


def material():
    daten = {'testseite.html': SEITE.read_bytes()}
    with tempfile.TemporaryDirectory() as tmp:
        for name,farbe,sek in FILME:
            f = Path(tmp)/f'film-{name}.mp4'
            subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i',
                            f'color=c={farbe}:s=180x320:r=25:d={sek}',
                            '-vcodec','libx264','-movflags','+faststart',
                            '-pix_fmt','yuv420p',str(f)],check=True)
            daten[f.name] = f.read_bytes()
    return daten


def probe(engine,daten):
    # Die reservierte Testadresse existiert nur im Speicher des Tests.
    prefix = 'https://filmprobe.invalid/'
    def lokal(route):
        url = route.request.url
        name = url.removeprefix(prefix)
        if not url.startswith(prefix) or name not in daten:
            return route.abort()
        mime = 'text/html; charset=utf-8' if name.endswith('.html') else 'video/mp4'
        route.fulfill(status=200,content_type=mime,body=daten[name])
    with engine.launch(headless=True) as browser:
        hoch = {'width':390,'height':844}
        ctx = browser.new_context(viewport=hoch,has_touch=True,is_mobile=True,service_workers='block')
        ctx.route('**/*',lokal)
        p = ctx.new_page()
        p.set_default_timeout(10000)
        # Nur den ersten play-Aufruf blockieren. Echte Dekodierung danach.
        p.add_init_script("""{
         const original=HTMLMediaElement.prototype.play;
         HTMLMediaElement.prototype.play=function(){
          HTMLMediaElement.prototype.play=original;
          return Promise.reject(new DOMException('Test','NotAllowedError'));
         };
        }""")
        p.goto(prefix+'testseite.html')
        def tipp(text):
            p.get_by_role('button',name=text,exact=True).click()
        def laeuft():
            p.wait_for_function("() => {let f=document.querySelector('video');return f && !f.paused && f.currentTime>.05}")
        def pausiert():
            p.wait_for_function("() => document.querySelector('video').paused")
        tipp('Beide Filme laden')
        tipp('Film 1 starten')
        assert p.locator('progress').evaluate_all('(ps)=>ps.every(e=>e.value===1)')
        tipp('Fortsetzen')
        laeuft()
        p.set_viewport_size(dict(width=844,height=390))
        pausiert()
        p.set_viewport_size(hoch)
        p.wait_for_function("() => matchMedia('(orientation: portrait)').matches")
        for js in ("window.dispatchEvent(new Event('blur'))",
                   """Object.defineProperty(document,'hidden',{value:true,configurable:true});
                      document.dispatchEvent(new Event('visibilitychange'));delete document.hidden"""):
            tipp('Fortsetzen')
            laeuft()
            p.evaluate('() => {'+js+'}')
            pausiert()
        tipp('Fortsetzen')
        assert not p.locator('#frage').is_visible()
        tipp('Film 2 starten')
        laeuft()
        assert not p.locator('#frage').is_visible()
        p.locator('[value="2"]').check()
        p.fill('#warum','Schön!')
        tipp('Antwort fertigstellen')
        text = p.input_value('#text')
        typ,_,_,wahl,warum,_ = lesen(text,{'X':2.8,'Y':3.2})
        assert (typ,wahl,warum)==('T',2,'Schön!')
        p.reload()
        assert p.input_value('#text')==text and p.locator('#fertig').is_visible()
        ctx.close()


if __name__=='__main__':
    from playwright.sync_api import sync_playwright
    daten = material()
    probleme = []
    with sync_playwright() as pw:
        for engine in [pw.chromium,pw.webkit]:
            try:
                probe(engine,daten)
                print(engine.name,'bestanden')
            except Exception as e:
                probleme.append(engine.name)
                print(engine.name,'offen oder fehlgeschlagen',str(e).splitlines()[:2])
    if probleme:
        raise SystemExit(1)
