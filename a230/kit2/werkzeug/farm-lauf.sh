#!/bin/bash
# Läuft auf GitHub-Linux: einen Teil des Auftrags rendern (Teil $1 von $2), als fast verlustfreies Stück ablegen.
set -e; cd "$(dirname "$0")/../.."; T=$1; J=$2; q(){ python3 -c "import json;print(json.load(open('auftrag.json'))['$1'])"; }
S=$(q seite); W=$(q b); H=$(q h); D=$(q dpr); N=$(q proben); FPS=$(q fps); A=$(q von); E=$(q bis)
python3 -m http.server 8199 >/dev/null 2>&1 & sleep 1
python3 - "$T" "$J" "$FPS" "$A" "$E" > /tmp/zeiten <<'P'
import sys; T,J=int(sys.argv[1]),int(sys.argv[2]); f,a,e=map(float,sys.argv[3:]); n=round((e-a)*f); lo,hi=n*T//J,n*(T+1)//J
print(' '.join(f'{a+i/f:.5f}:{i:05d}' for i in range(lo,hi)))
P
wc -w /tmp/zeiten; mkdir -p /tmp/aus; NODE_PATH=/tmp/nm/node_modules CHROME=$(which google-chrome || which chromium) node kit2/werkzeug/render.js "http://127.0.0.1:8199/$S" $W $H $D $N /tmp/bilder $(nproc) @/tmp/zeiten
FF=$(python3 -c 'import imageio_ffmpeg as i;print(i.get_ffmpeg_exe())'); F0=$(ls /tmp/bilder | head -1 | sed 's/.jpg//'); $FF -v error -y -framerate $FPS -start_number $((10#$F0)) -i /tmp/bilder/%05d.jpg -vf "crop=trunc(iw/2)*2:trunc(ih/2)*2:0:0" -c:v libx264 -crf 9 -preset veryfast -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 /tmp/aus/$(printf %02d $T).mp4; ls -la /tmp/aus
