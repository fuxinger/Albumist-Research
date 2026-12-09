import hashlib,io,tarfile,tempfile
from pathlib import Path
from PIL import Image
from stage_gld import stage
with tempfile.TemporaryDirectory() as t:
    p=Path(t); tar=p/'test.tar'; out=p/'out'; image=io.BytesIO(); Image.new('RGB',(12,8),(30,80,100)).save(image,format='JPEG');b=image.getvalue()
    ids=['0000000000000001','0000000000000002','0000000000000003'];data=[(ids[0]+'.jpg',b),(ids[1]+'.jpg',b),(ids[2]+'.jpg',b'not jpeg'),('../../escape.jpg',b)]
    with tarfile.open(tar,'w') as f:
        for name,payload in data:
            m=tarfile.TarInfo(name);m.size=len(payload);f.addfile(m,io.BytesIO(payload))
    md=hashlib.md5(tar.read_bytes()).hexdigest();r,e=stage(tar,md,out,set(ids),{},'local_fixture');assert len(r)==1 and len(e)==3 and r[0]['admitted'] is False and len(list(out.iterdir()))==1
    assert not (p.parent/'escape.jpg').exists();assert stage(tar,md,out,set(ids),{},'local_fixture')[0]==r
    try:stage(tar,'0'*32,out,set(ids),{},'local_fixture')
    except ValueError:pass
    else:raise AssertionError('incorrect checksum accepted')
    print('PASS valid JPEG, duplicate bytes, invalid JPEG, unexpected path, repeat import, wrong archive checksum; synthetic fixtures, not natural media')
