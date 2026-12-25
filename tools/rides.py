import sys,json,gzip,subprocess,numpy as np;sys.path.insert(0,'tools')
from glb import load
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import distance_transform_edt as edt
O='game/';T=1024;S=2048
FT=lambda n:ImageFont.truetype(FONT,n)
import glob
FONT=([f for f in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if 'Bold' in f and 'Sans' in f and 'Oblique' not in f and 'Italic' not in f]+['x'])[0]
# name: source, length, (sx,sy), near tris, far tris
J={'rick':('auto-rickshaw',2.65,(1.0,.90),9000,1500),'truck':('indian-decorated-truck',4.3,(.99,1.0),12000,1800),'tempo':('mini-cargo-truck',3.8,(.96,.97),8000,1300),'lorry':('red-cargo-truck',6.2,(.93,.95),10000,1500),'scooter':('modern-commuter-scooter',1.76,(1,.97),9500,1200),'moto':('red-commuter-motorcycle',1.90,(.92,.92),11000,1400),'moto2':('naked-street-motorcycle',1.95,(.92,.93),10500,1400)}
def posmap(P,N,U,F):
    M=np.zeros((S,S,6),np.float32);C=np.zeros((S,S),bool);X=U*S-.5;A=np.concatenate([P,N],1)
    for f in F:
        a,b,c=X[f];x0,y0=np.floor(np.minimum(np.minimum(a,b),c)).astype(int);x1,y1=np.ceil(np.maximum(np.maximum(a,b),c)).astype(int);x0=max(x0,0);y0=max(y0,0);x1=min(x1,S-1);y1=min(y1,S-1)
        d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(d)<1e-9 or x1<x0 or y1<y0: continue
        gy,gx=np.mgrid[y0:y1+1,x0:x1+1];u=((b[1]-c[1])*(gx-c[0])+(c[0]-b[0])*(gy-c[1]))/d;v=((c[1]-a[1])*(gx-c[0])+(a[0]-c[0])*(gy-c[1]))/d;w=1-u-v;ok=(u>-.02)&(v>-.02)&(w>-.02)
        if ok.any(): M[gy[ok],gx[ok]]=u[ok][:,None]*A[f[0]]+v[ok][:,None]*A[f[1]]+w[ok][:,None]*A[f[2]];C[gy[ok],gx[ok]]=1
    i=edt(~C,return_distances=False,return_indices=True);return M[i[0],i[1]]
def decal(a,M,txt,cx,cy,w,h,side,fg,bg,z,rough=None):
    H=160;im=Image.new('RGB',(int(H*w/h),H),bg);d=ImageDraw.Draw(im);n=140
    while d.textlength(txt,font=FT(n))>im.width*.93: n-=2
    d.text((im.width/2,H/2),txt,font=FT(n),fill=fg,anchor='mm');I=np.asarray(im).astype(np.float32)/255
    x=(M[...,0]-cx)*side;x=x/w+.5;y=.5-(M[...,1]-cy)/h;ok=(x>0)&(x<1)&(y>0)&(y<1)&(M[...,5]*side>.5)&((M[...,2]-z)*side>0)
    a[ok]=I[(y[ok]*H).astype(int).clip(0,H-1),(x[ok]*im.width).astype(int).clip(0,im.width-1)];return ok
def ss(a,b,x): t=((x-a)/(b-a)).clip(0,1);return t*t*(3-2*t)
Hd={};B=b'';At=np.zeros((2*T,4*T,4),np.uint8);Mk=np.zeros((T,2*T,3),np.uint8);meta={}
for i,(k,(src,L,(sx,sy),n1,n2)) in enumerate(J.items()):
    m=load(f'dl/mint/{src}.glb');P=m['P'].astype(np.float64);s=L/np.ptp(P[:,2]);P=(P-[(P[:,0].min()+P[:,0].max())/2,P[:,1].min(),(P[:,2].min()+P[:,2].max())/2])*[s*sx,s*sy,s];N=m['N']/[sx,sy,1];N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-6);U=m['U']
    if k in('truck','lorry'):   # real wheelbase: stretch only what lies between the axles
        a,b,ex=(-.72,.66,2.35) if k=='truck' else (-1.05,.95,.5);z=P[:,2];P[:,2]=np.where(z<a,z-ex/2,np.where(z>b,z+ex/2,(z-a)/(b-a)*(b-a+ex)+a-ex/2))
    P=P.astype(np.float32);N=N.astype(np.float32);M=posmap(P,N,U,m['F']);a=np.asarray(m['alb'].convert('RGB').resize((S,S),1)).astype(np.float32)/255;orm=np.asarray(m['orm'].convert('RGB').resize((S,S),1)).astype(np.float32)/255
    ro,me=orm[...,1].copy(),orm[...,2].copy();x,y,zz=M[...,0],M[...,1],M[...,2];mx,mn=a.max(-1),a.min(-1);sat=mx-mn;lu=a@np.float32([.3,.59,.11]);al=np.ones((S,S),np.float32);ti=np.zeros((S,S),np.float32);r,g,b=a[...,0],a[...,1],a[...,2]
    if k=='rick':
        gr=ss(.03,.12,g-np.maximum(r,b));ye=ss(.15,.35,np.minimum(r,g)-b)*(1-gr)
        low=np.maximum(gr,ye*(y<.86));blk=np.float32([.040,.040,.042])*(.55+1.0*lu[...,None]);a=a*(1-low[...,None])+blk*low[...,None];ro=ro*(1-low)+.30*low;me*=1-low
        can=ss(.30,.2,lu)*ss(.16,.08,sat)*(y>.90)*(zz<.86)*(1-low)*((np.abs(x)>.30)|(y>1.56)|(zz<-.95));post=(np.abs(zz-(-.08))<.05)&(y<1.5);can*=~post
        a=a*(1-can[...,None])+np.float32([.95,.70,.03])*(.55+2.6*lu[...,None]).clip(0,1.05)*can[...,None];ro=ro*(1-can)+.75*can;me*=1-can
        w=(y>1.12)&(y<1.68)&(zz>.55)&(sat<.12)&(lu>.35)&(np.abs(x)<.56);al[w]=0
        decal(a,M,'MH 02 AR 4471',0,.52,.42,.10,-1,(20,20,20),(238,184,20),-.95);decal(a,M,'MH 02 AR 4471',0,.80,.34,.085,1,(20,20,20),(238,184,20),.80)
    if k=='truck':
        H=P[:,1].max();print('truck h',H,P.min(0),P.max(0))
        decal(a,M,'HORN OK PLEASE',0,2.05,1.9,.34,-1,(250,220,60),(150,20,16),-3.2);decal(a,M,'MH 04 FG 7216',0,1.42,.62,.16,-1,(20,20,20),(240,190,30),-3.2)
        decal(a,M,'INDIA',0,1.665,1.0,.20,1,(255,236,190),(168,26,16),2.6);d=(np.hypot(x,y-1.34)<.17)&(zz>2.6);a[d]=np.float32([.42,.06,.04])
    if k=='tempo':
        decal(a,M,'MH 43 BP 1903',0,1.05,.52,.13,-1,(20,20,20),(240,190,30),-1.7);decal(a,M,'MH 43 BP 1903',0,.50,.42,.10,1,(20,20,20),(240,190,30),1.6);bl=ss(.05,.16,b-r)*(zz<.6);ti=bl
    if k=='lorry': decal(a,M,'MH 12 KJ 5508',0,1.05,.60,.15,-1,(20,20,20),(240,190,30),-3.2);decal(a,M,'MH 12 KJ 5508',0,.98,.5,.12,1,(20,20,20),(240,190,30),3.1)
    if k=='scooter': ti=ss(.24,.38,lu)*ss(.16,.08,sat)*((y>.52)|(np.abs(zz)<.36))*(~((zz>.30)&(y>1.0)&(np.abs(x)<.09)))*(np.abs(x)<.26);dd=(b-r>.15);a[dd]=.5;ti[dd]=1
    if k=='moto': ti=ss(.18,.34,r-np.maximum(g,b))*((y>.45)&(zz>-.72))*(np.abs(x)<.2)*(zz<.45)
    if k=='moto2': ti=((y>.72)&(zz<.42)&(zz>-.45)&(np.abs(x)>.06)).astype(np.float32)*ss(.10,.2,lu)*.9
    if k in('scooter','moto','moto2'): decal(a,M,'MH 01 DK 8152',0,{'scooter':.50,'moto':.70,'moto2':.72}[k],.20,.10,-1,(20,20,20),(236,236,230),{'scooter':-.78,'moto':-.6,'moto2':-.6}[k])
    if (ti>.3).any(): meta[k]=float(lu[ti>.5].mean()) if k!='moto' else float(r[ti>.5].mean())
    bx=lambda q,n:q.reshape(n,S//n,n,S//n,-1).mean((1,3))
    im=(bx(np.concatenate([a*al[...,None]+(1-al[...,None])*.1,al[...,None]],-1),T)*255+.5).clip(0,255).astype(np.uint8);X,Y=i%4*T,i//4*T;At[Y:Y+T,X:X+T]=im;h=T//2;Mk[Y//2:Y//2+h,X//2:X//2+h]=(bx(np.stack([ti,ro,me],-1),h)*255+.5).clip(0,255).astype(np.uint8)
    V=np.concatenate([P,N,U.astype(np.float32)],1).astype(np.float32)
    for q,n in(('',n1),('~',n2)):
        open(f'work/car/r_{k}.bin','wb').write(V.tobytes()+m['F'].astype(np.uint32).tobytes());json.dump(dict(nv=len(V),nf=len(m['F'])),open(f'work/car/r_{k}.json','w'));print(subprocess.run(['node','simp2.mjs',f'r_{k}:{n}'+('' if q else ':s')],cwd='npm',capture_output=True,text=True).stdout.strip())
        F=np.fromfile(f'work/car/r_{k}_i.bin',np.uint32).reshape(-1,3);ix,v=np.unique(F,return_inverse=True);u=U[ix].clip(.0005,.9995);u=np.stack([(X+u[:,0]*T)/(4*T),(Y+u[:,1]*T)/(2*T)],1);nn=np.zeros((len(ix),4),np.int8);nn[:,:3]=np.round(N[ix]*127);nn[:,3]=i
        Hd[k+q]=[len(ix),F.size,len(B)];B+=P[ix].tobytes()+u.astype(np.float32).tobytes()+nn.tobytes()+v.reshape(-1).astype(np.uint16).tobytes();B+=b'\0'*(-len(B)%4)
print('tint base',meta);h=json.dumps(Hd).encode();h+=b' '*(-len(h)%4);open(O+'models/rides.bin','wb').write(gzip.compress(len(h).to_bytes(4,'little')+h+B,9))
Image.fromarray(At).save(O+'tex/rides.webp',quality=86,method=5,exact=True);Image.fromarray(Mk).save(O+'tex/ridem.webp',quality=88,method=5);Image.fromarray(At).convert('RGB').resize((2048,1024)).save('work/mm.png')
