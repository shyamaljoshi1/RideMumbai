# six standard views -> work/$1.png
cd .; S="document.body.classList.add('bare')"; r(){ timeout 110 node tools/game.js "q=high&at=$1" work/v$2.png "$S;$3" 1280 720 | grep -v '^boot' | cut -c1-700; }
(r 72.8315,18.9215,200 1; r 72.8430,19.0185,10 4 "__g.G.rain=1;__g.G.rainT=1;__g.applyTime()")& (r 72.8236,18.9355,350 2 "__g.bike.view=1"; r 72.8660,19.0660,90 5 "__g.setTod('golden')")& (r 72.8330,19.0560,20 3; r 72.8145,18.9990,0 6 "__g.setTod('night')")& wait
cd work; ../venv/bin/python -c "
from PIL import Image
o=Image.new('RGB',(1920,1620))
for i in range(6): o.paste(Image.open(f'v{i+1}.png').resize((960,540)),(i%2*960,i//2*540))
o.save('$1.png')"
