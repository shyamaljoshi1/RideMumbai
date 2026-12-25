import cv2,numpy as np,os
from PIL import Image,ImageDraw,ImageFont
W='game/tex/';B='work/pb0.webp'
if not os.path.exists(B): Image.open(W+'pb.webp').convert('RGB').save(B,quality=95); Image.open(W+'pm.webp').convert('RGB').save('work/pm0.webp',lossless=True)
pb=np.asarray(Image.open(B).convert('RGB'));pm=np.asarray(Image.open('work/pm0.webp').convert('RGB'))
s=pb[1024:2048].astype(np.float32).copy();Y,X=np.mgrid[0:1024,0:1024]
# drop the button placket so the shirt reads as a polo
bt=((X>500)&(X<532)&(Y>585)&(Y<880)).astype(np.uint8)*255;s2=cv2.inpaint(s.astype(np.uint8),bt,9,cv2.INPAINT_TELEA).astype(np.float32);n=np.random.default_rng(2).normal(0,2.2,(1024,1024,1));s2=np.where(bt[...,None]>0,s2+n,s2)
blue=(s2[...,2]>s2[...,0]+14)&(s2[...,2]>70);reg=~((Y>890)&(X>430)&(X<600)&(s2[...,2]<s2[...,0]+34))&((X>300)&(X<725)&(Y<960))|((Y>440)&(Y<760));m=cv2.GaussianBlur((blue&reg).astype(np.float32),(0,0),1.2)[...,None]
L=s2.mean(-1);k=L[(blue&reg)].mean();f=np.clip(L/k,.25,1.45)**1.35
F=lambda n,z:ImageFont.truetype('dl/f2/'+n+'.ttf',z)
def logo(app,h):
    t='blinkit' if app else 'zomato';f_=F('Poppinswght800',h) if app else F('Poppinsitalwght1800',h);w=int(f_.getlength(t))+16;im=Image.new('RGBA',(w,int(h*1.5)),(0,0,0,0));d=ImageDraw.Draw(im)
    if app: d.text((6,4),'blink',font=f_,fill=(24,24,22,255));d.text((6+f_.getlength('blink'),4),'it',font=f_,fill=(12,120,34,255))
    else: d.text((6,4),t,font=f_,fill=(255,250,248,255))
    return im.crop(im.getbbox())
def kit(app):
    C=np.array((247,196,40) if app else (206,30,46),np.float32);T=np.array((14,120,38) if app else (246,240,238),np.float32)
    c=np.zeros((1024,1024,3),np.float32)+C
    trim=((Y>712)&(Y<752)&((X<330)|(X>690)));c[trim]=T
    if app: c[(Y>560)&(Y<900)&(X>332)&(X<372)|(Y>560)&(Y<900)&(X>652)&(X<692)]=T
    im=Image.fromarray(c.astype(np.uint8));a=logo(app,54);a=a.resize((168,int(a.height*168/a.width)),1);im.paste(a,(512-84,640),a)
    b=logo(app,80);b=b.resize((226,int(b.height*226/b.width)),1).rotate(180);im.paste(b,(512-113,215),b)
    c=np.asarray(im).astype(np.float32);weave=1+.05*(((X//2+Y//2)%2)*2-1)*0+np.random.default_rng(1).normal(0,.018,(1024,1024))
    o=s2*(1-m)+(c*(f*weave)[...,None])*m;return o.clip(0,255).astype(np.uint8)
z,b=kit(0),kit(1);Image.fromarray(np.concatenate([pb,b,z])).save(W+'pb.webp',quality=86,method=4);sk=((s2[...,0]>s2[...,2]+20)&(m[...,0]<.5)&(Y>690)).astype(np.float32);sk=cv2.GaussianBlur(cv2.dilate(sk,np.ones((5,5))),(0,0),1.5)*(1-m[...,0]);sk[(Y>690)&(Y<746)&((X<300)|(X>720))]=0;o=cv2.resize(((1-sk)*255).astype(np.uint8),(256,256),interpolation=cv2.INTER_AREA);o=np.repeat(o[...,None],3,2);Image.fromarray(o).save('work/km.png');Image.fromarray(np.concatenate([pm,o,o])).save(W+'pm.webp',lossless=True)
# decals for bags, helmets, bike and shop fronts
A=Image.new('RGBA',(1024,512),(0,0,0,0))
for i,ap in enumerate((1,0)):
    g=logo(ap,130);g=g.resize((460,int(g.height*460/g.width)),1);A.paste(g,(26,20+i*150))
d=ImageDraw.Draw(A);y=F('Poppinsitalwght1800',150);d.text((30,310),'yulu',font=y,fill=(255,255,255,255));A.save(W+'decal.webp',quality=92)
h=lambda x:Image.fromarray(x).resize((768,768));q=Image.new('RGB',(1536,768));q.paste(h(b),(0,0));q.paste(h(z),(768,0));q.save('work/kit.png')
