# street close-ups -> work/$1.png
cd .; S="document.body.classList.add('bare')"; r(){ timeout 110 node tools/game.js "q=high&at=$1" work/p$2.png "$S;$3" 1280 720 | grep -v '^boot' | cut -c1-330; }
(r 72.8315,18.9215,250 1 "__g.setTod('morning')")& (r 72.8330,19.0560,60 2)& (r 72.8478,19.0186,90 3 "__g.setTod('noon')")& wait
(r 72.8300,18.9640,0 4 "__g.setTod('golden')")& (r 73.0180,19.0330,40 5)& (r 72.8362,19.0190,100 6 "__g.setTod('night')")& wait
cd work; ../venv/bin/python -c "
from PIL import Image
o=Image.new('RGB',(1920,1620))
for i in range(6): o.paste(Image.open(f'p{i+1}.png').resize((960,540)),(i%2*960,i//2*540))
o.save('$1.png')"
