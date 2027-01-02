"""Lokale Probe mit ISPC, C++-Linker und einer unveränderten Kopie der Logs-Quellen."""
import ctypes as c
from pathlib import Path
import shutil
import statistics
import subprocess as sp
import sys
import tempfile
import time
import numpy as np

hier = Path(__file__).resolve().parent


def bauen(root, neu):
    ort = root / ('neu' if neu else 'alt')
    welt = ort / 'a231r/programm/welt'
    welt.mkdir(parents=True)
    for f in Path(sys.argv[1]).glob('*.isp*'):
        shutil.copyfile(f, welt / f.name)
    if neu:
        from einsetzen import baue
        sp.run(["patch","--batch","--fuzz=0","-p1"],input=baue(ort),text=True,cwd=ort,check=True)
        sp.run(['patch', '--batch', '--fuzz=0', '-p1', '-i', hier / 'umriss.patch'], cwd=ort, check=True)
    src = '\n'.join((welt / p).read_text() for p in ['welt.ispc','palme.isph','welt2.isph'])
    (welt / 'probe.ispc').write_text(src + (hier / 'probe.ispc').read_text())
    sp.run(['ispc','probe.ispc','--pic','-O3','--opt=fast-math','--woff','--target=sse4-i32x4','-o','probe.o'], cwd=welt, check=True)
    sp.run(['c++','-shared','-o','probe.so','probe.o'], cwd=welt, check=True)
    fun = c.CDLL(str(welt / 'probe.so')).pruefe
    fun.argtypes = [c.c_void_p]*3 + [c.c_int,c.c_float]
    fun.restype = None
    return fun


def pruefen(alt, neu, n=96):
    noise = np.random.default_rng(6002).random(32**3,dtype=np.float32)
    baum = np.array([32,32,0,3.8,14,0,.46,.25],dtype=np.float32)
    out = np.empty((n,n,6),dtype=np.float32)
    def bild(fun, form, nr, laub):
        baum[5], baum[7] = form, nr+.25
        fun(out.ctypes.data, baum.ctypes.data, noise.ctypes.data, n, laub)
    formen = [(0,5),(1,2),(2,12),(3,22),(4,13),(5,24),(6,23)]
    for form,nr in formen:
        for laub in [0,.12]:
            bild(alt,form,0,laub)
            referenz = out.copy()
            assert np.count_nonzero(referenz[:,:,0])
            assert np.isfinite(referenz[:,:,:4]).all()
            for s in [0,6,7,8,11,90]:
                bild(neu,form,s,laub)
                assert referenz.tobytes()==out.tobytes(), (form,s,laub)
            bild(neu,form,nr,laub)
            assert np.isfinite(out[:,:,:4]).all()
            diff = (referenz[:,:,0]!=out[:,:,0]).sum()
            print(form,nr,laub,'geänderte Tiefen',diff)
            assert (diff>0)==(form<5)
    for nr_an in [False,True]:
        def zeit(fun):
            t = time.perf_counter_ns()
            for _ in range(2):
                for form,nr in formen[:5]:
                    for laub in [0,.12]:
                        bild(fun, form, nr if nr_an else 0, laub)
            return (time.perf_counter_ns()-t)*1e-6
        zeiten = [[],[]]
        for j in range(12):
            for i in [j%2,1-j%2]:
                ms = zeit([alt,neu][i])
                if j: zeiten[i].append(ms)
        a,b = map(statistics.median,zeiten)
        print('Mit Nummer' if nr_an else 'Ohne Nummer', f'{a:.2f} → {b:.2f} ms, {(b/a-1)*100:+.2f} %')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        pruefen(bauen(Path(tmp),False), bauen(Path(tmp),True))
