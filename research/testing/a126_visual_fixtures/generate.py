"""Generate synthetic OCR/map/screenshot fixtures; no input media or network.
Usage: python generate.py NEW_OUTPUT_DIRECTORY (Pillow required).
Ground truth describes source content, not Albumist's observed classification.
"""
import hashlib
import json
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, __version__

CASES = (
    ('receipt', 'document', ['TEST RECEIPT', 'REFERENCE TEST-001', 'ITEM ALPHA', 'TOTAL 42.00 TEST UNITS']),
    ('ticket', 'document', ['TEST TICKET', 'STATION ALPHA TO BETA', 'DEPARTURE 08:15', 'REFERENCE TEST-002']),
    ('medical', 'sensitive_document', ['TEST MEDICAL REPORT', 'SYNTHETIC CONTENT ONLY', 'REFERENCE TEST-003', 'CLASSIFICATION ONLY']),
    ('map', 'map', ['TEST MAP', 'ALPHA', 'BETA', 'ROUTE 1']),
    ('screen', 'screenshot', ['TEST SCREEN', 'OFFLINE MODE', 'NOTIFICATIONS 0', 'SYNTHETIC CONTENT']),
    ('pattern', 'negative_no_text', []),
)
VARIANTS = ('clear', 'tilted', 'low_contrast', 'blurred')


def draw_case(kind, lines):
    im = Image.new('RGB', (960, 720), '#ece8df')
    d = ImageDraw.Draw(im)
    title = ImageFont.load_default(size=48)
    text = ImageFont.load_default(size=32)
    if kind == 'negative_no_text':
        for i in range(12):
            d.rectangle((i*80, 0, i*80+79, 719), fill=(40+i*12, 100+i*9, 190-i*10))
        return im
    if kind == 'map':
        d.rectangle((30, 30, 930, 690), fill='#e7efdc')
        for x in range(100, 900, 130):
            d.line((x, 150, x-70, 650), fill='white', width=18)
        for y in range(180, 680, 110):
            d.line((60, y, 900, y+30), fill='white', width=18)
        d.line([(160, 510), (400, 420), (540, 230), (790, 320)], fill='#1954a6', width=18)
        for x,y,label in ((160,510,lines[1]),(790,320,lines[2])):
            d.ellipse((x-15,y-15,x+15,y+15),fill='#af2424');d.text((x-60,y+25),label,font=text,fill='black')
        d.text((70,60),lines[0],font=title,fill='black');d.text((650,600),lines[3],font=text,fill='black')
    else:
        d.rounded_rectangle((70,40,890,680),radius=15,fill='white',outline='#aaa49a',width=3)
        if kind == 'screenshot':
            d.rectangle((75,45,885,185),fill='#1d426b')
        d.text((110,90),lines[0],font=title,fill='white' if kind=='screenshot' else '#141414')
        for i,line in enumerate(lines[1:]):
            y=250+i*105
            d.text((110,y),line,font=text,fill='#232323');d.line((110,y+65,850,y+65),fill='#c1c1c1',width=2)
    return im


def render(out):
    out.mkdir(mode=0o700,parents=False,exist_ok=False)
    rows=[]
    for case,kind,lines in CASES:
        for variant in VARIANTS:
            im=draw_case(kind,lines)
            if variant=='tilted': im=im.rotate(7,Image.Resampling.BICUBIC,fillcolor='#ccc7be')
            if variant=='low_contrast': im=ImageEnhance.Contrast(im).enhance(.35)
            if variant=='blurred': im=im.filter(ImageFilter.GaussianBlur(2.2))
            name=f'{case}-{variant}.png';p=out/name
            im.save(p,format='PNG',compress_level=9)
            with Image.open(p) as check:
                check.load();assert check.size==(960,720) and check.mode=='RGB'
                assert not any(k in check.info for k in ('exif','xmp','comment','icc_profile'))
            raw=p.read_bytes()
            rows.append(dict(id=f'{case}-{variant}',file=name,kind=kind,variant=variant,
                             source_text=lines,expected_source_has_text=bool(lines),
                             family=case,split='dev',synthetic=True,sha256=hashlib.sha256(raw).hexdigest(),
                             bytes=len(raw),width=960,height=720,native_result='NOT_RUN'))
    assert len(rows)==24 and len({r['sha256'] for r in rows})==24
    manifest=dict(schema='albumist-synthetic-visual-fixtures-v1',pillow=__version__,
                  rights='self-generated geometry and fictional text',manual_media_review=False,
                  scope='development stimuli only; not a native or scientific quality result',items=rows)
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
    return manifest


if __name__=='__main__':
    if len(sys.argv)!=2:sys.exit('Usage: python generate.py NEW_OUTPUT_DIRECTORY')
    result=render(Path(sys.argv[1]))
    print(f"{len(result['items'])} synthetic PNGs decoded and hashed")
