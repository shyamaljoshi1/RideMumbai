import cv2,numpy as np,json,sys
from PIL import Image
O='game/tex/';P='dl/tx/i/'
def ground():
    old=np.asarray(Image.open('work/ga_old.webp').convert('RGB')).reshape(-1,512,512,3).astype(np.float32)
    L=[('asphalt_04',0,.55),('patterned_concrete_pavers_02',None,.8),('forest_ground_04',2,.55),('grass_ground',3,.8),('dirty_concrete',4,.5),('gravel_floor_02',5,.8),('coast_sand_01',6,.5),('worn_corrugated_iron',7,.7),('leaves_forest_ground',8,.7),('rock_face_03',9,.5),('asphalt_02',0,.55),('worn_mossy_plasterwall',None,1),('painted_plaster_wall',None,1),('worn_patterned_pavers',None,.62)]
    A=[];B=[];S=768
    for n,o,sat in L:
        d=np.asarray(Image.open(P+n+'_d.jpg').convert('RGB').resize((S,S),1)).astype(np.float32);nn=np.asarray(Image.open(P+n+'_n.jpg').convert('RGB').resize((S,S),1));r=np.asarray(Image.open(P+n+'_r.jpg').convert('L').resize((S,S),1))
        g=d.mean(-1,keepdims=True);d=g+(d-g)*sat
        if o is not None: m=old[o].mean((0,1));d=d*(.35+.65*m/d.mean((0,1)))
        if n.startswith('asphalt'): d=(d-d.mean((0,1)))*1.25+d.mean((0,1))
        print(n,d.mean((0,1)).round());A.append(d.clip(0,255).astype(np.uint8));q=nn.copy();q[...,2]=r;B.append(q)
    Image.fromarray(np.concatenate(A)).save(O+'ga.webp',quality=84,method=5);Image.fromarray(np.concatenate(B)).save(O+'gn.webp',quality=86,method=5)
def people():
    L=json.load(open('work/plist.json'));B=[];H=[];OP=[];M=[]
    for i,n in enumerate(L):
        b=np.asarray(Image.open(f'dl/rb/a/{n}_body.tga').convert('RGB')).copy();h=np.asarray(Image.open(f'dl/rb/a/{n}_head.tga').convert('RGB')).copy()
        def skin(a,head):
            f=a.astype(np.float32);y=cv2.cvtColor(a,cv2.COLOR_RGB2YCrCb).astype(np.float32);cr,cb=y[...,1]-128,y[...,2]-128
            k=(cr>(9 if head else 13))&(cr<62)&(cb<(-5 if head else -13))&(y[...,0]>55)
            if 'Male_Adult_14' in n and not head: k[:1000]=False
            if 'Female_Adult_06' in n and not head: k[620:]=False
            if head: k[int(a.shape[0]*.60):,:int(a.shape[1]*.24)]=False
            k=cv2.GaussianBlur(cv2.morphologyEx(k.astype(np.uint8)*255,cv2.MORPH_OPEN,np.ones((5,5))),(0,0),5)/255.;tone=np.array([[158,110,84],[140,94,70],[170,122,92],[128,84,62]][i%4],np.float32)
            w=k>.8;m=f[w].mean(0) if w.sum()>500 else np.array([200,150,125]);g=np.clip(tone/m,.3,1.15);return f*(1-k[...,None])+f*g*k[...,None],k
        b2,k=skin(b,False);h2,_=skin(h,True)
        cl=1-k
        yy,xx=np.mgrid[0:h2.shape[0],0:h2.shape[1]]/h2.shape[0];lum=h2.mean(-1);oval=np.clip((np.hypot((xx-.5)/.235,(yy-.30)/.20)-1)*6,0,1);hk=np.clip((118-lum)/34,0,1)*oval*(yy<.62)
        if 'Female_Adult_06' in n or 'Female_Adult_10' in n: hk=hk*0
        hk=cv2.GaussianBlur(hk,(0,0),3)[...,None];h2=h2*(1-hk)+(h2.mean(-1,keepdims=True)*.42+4)*hk
        if n in('Female_Adult_06','Male_Adult_14'): # neutral light cloth so it takes a dye
            g=b2.mean(-1,keepdims=True);b2=np.where(k[...,None]>.5,b2,np.clip((g+(b2-g)*.15)*(1.75 if n[0]=='F' else 1.35),0,240))
        B.append(cv2.resize(b2.clip(0,255).astype(np.uint8),(1024,1024),interpolation=3));H.append(cv2.resize(h2.clip(0,255).astype(np.uint8),(512,512),interpolation=3));M.append(cv2.resize((cl*255).astype(np.uint8),(256,256)))
        try:o=np.asarray(Image.open(f'dl/rb/a/{n}_op.tga').convert('RGBA'))[...,3].copy()
        except Exception:o=np.full((8,8),255,np.uint8)
        OP.append(np.repeat(cv2.resize(o,(512,512),interpolation=3)[...,None],3,2))
    Image.fromarray(np.concatenate(B)).save(O+'pb.webp',quality=80,method=5);Image.fromarray(np.concatenate(H+OP)).save(O+'ph.webp',quality=84,method=5);Image.fromarray(np.concatenate(M)).save(O+'pm.webp',quality=70)
    Image.fromarray(np.concatenate([np.concatenate([cv2.resize(x,(240,240)) for x in q],1) for q in(B[:8],B[8:]+[B[0]*0]*4,H[:8],H[8:]+[B[0]*0]*4)])).save('work/pt.png')
def sky():
    J={}
    for k,n in dict(morning='kloofendal_48d_partly_cloudy_puresky',noon='kloppenheim_05_puresky',golden='industrial_sunset_puresky',rain='kloofendal_overcast_puresky').items():
        a=cv2.imread(f'dl/hd/i/{n}.hdr',-1)[...,::-1].astype(np.float32);h,w,_=a.shape;l=a.mean(-1);s=cv2.GaussianBlur(np.minimum(l,2000),(0,0),6);y,x=np.unravel_index(s.argmax(),s.shape);az=(x/w)*360;el=90-y/h*180
        up=a[:int(h*.52)];ref=np.median(up[int(h*.36):int(h*.49)].mean(-1));g=.62/ref;up=up*g
        e=(np.sqrt(np.clip(up/9.,0,1))*255).astype(np.uint8);Image.fromarray(e).save(O+f'sky_{k}.webp',quality=90,method=5);J[k]=[round(az,1),round(float(el),1),[round(float(v),3) for v in (up[int(h*.40):int(h*.48)].mean((0,1)))]];print(k,n,a.shape,J[k],'ref',ref)
        Image.fromarray((np.clip(up/1.6,0,1)**(1/2.2)*255).astype(np.uint8)).resize((960,250)).save(f'work/sky_{k}.png')
    json.dump(J,open('work/sky.json','w'))
{'g':ground,'p':people,'s':sky}[sys.argv[1]]()
