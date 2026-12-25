# usage: grid.sh out "qs|setup" ...   (2 at a time, tiled 2x2)
out=$1; shift; i=0; for a in "$@"; do qs="${a%%|*}"; st="${a#*|}"; [ "$st" = "$a" ] && st=""; timeout 110 node tools/game.js "$qs" work/t$i.png "$st" 1280 720 2>&1 | cut -c1-500 & i=$((i+1)); [ $((i%2)) = 0 ] && wait; done; wait
venv/bin/python - $out $i <<'P'
import sys;from PIL import Image
n=int(sys.argv[2]);o=Image.new('RGB',(1920,540*((n+1)//2)))
for k in range(n): o.paste(Image.open(f'work/t{k}.png').convert('RGB').resize((960,540),3),((k%2)*960,(k//2)*540))
o.save(sys.argv[1])
P
