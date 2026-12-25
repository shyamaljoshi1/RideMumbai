import sys,glob,os
from PIL import Image,ImageDraw
K=sys.argv[2:];o=Image.new('RGB',(1890,len(K)//2*178+178*(len(K)%2)))
for j,k in enumerate(K):
    for i in range(3):
        f=f'film/p/{k}_{i}.jpg'
        if os.path.exists(f): o.paste(Image.open(f).resize((315,177)),((j%2)*945+i*315,j//2*178))
    ImageDraw.Draw(o).text(((j%2)*945+4,j//2*178+3),k,fill='red')
o.save(sys.argv[1])
