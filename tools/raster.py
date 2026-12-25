# elevation + water mask + SDF + landcover rasters
import sys; sys.path.insert(0,'tools')
from common import *
import os,urllib.request,io,concurrent.futures as cf, pyarrow.parquet as pq, shapely, collections
from PIL import Image,ImageDraw
from scipy import ndimage as nd
Image.MAX_IMAGE_PIXELS=None
def get(a):
    x,y=a; p=f'dem/{x}_{y}.png'
    if not os.path.exists(p): open(p,'wb').write(urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/12/{x}/{y}.png',timeout=40).read())
    return a,np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
T=[(x,y) for x in range(2874,2882) for y in range(1823,1831)]
M=np.zeros((8*256,8*256),np.float32)
with cf.ThreadPoolExecutor(16) as ex:
    for (x,y),a in ex.map(get,T): M[(y-1823)*256:(y-1822)*256,(x-2874)*256:(x-2873)*256]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
W,H=NX*C,NZ*C
def polys(f,flt):
    t=pq.read_table(f'data/{f}.parquet',columns=['subtype','class','geometry']).to_pylist(); out=[]
    for r in t:
        k=flt(r['subtype'],r['class'])
        if k is None: continue
        g=shapely.from_wkb(r['geometry'])
        g=shapely.transform(g,proj)
        out.append((k,g,r))
    return out
def draw(d,g,v,s,line=0):
    if g.geom_type.startswith('Multi') or g.geom_type=='GeometryCollection':
        for q in g.geoms: draw(d,q,v,s,line)
    elif g.geom_type=='Polygon':
        d.polygon([((x-X0)*s,(z-Z0)*s) for x,z in g.exterior.coords],fill=v)
        return [ [((x-X0)*s,(z-Z0)*s) for x,z in h.coords] for h in g.interiors]
    elif g.geom_type=='LineString' and line: d.line([((x-X0)*s,(z-Z0)*s) for x,z in g.coords],fill=v,width=line)
def drawh(g,s,shape):  # polygon with holes, composited
    im=Image.new('1',shape); d=ImageDraw.Draw(im)
    for q in (g.geoms if hasattr(g,'geoms') else [g]):
        if q.geom_type!='Polygon': continue
        x0,z0,x1,z1=q.bounds; ax,az=int((max(x0,X0)-X0)*s)-1,int((max(z0,Z0)-Z0)*s)-1; bw,bh=int((min(x1,X0+W)-X0)*s)+2-ax,int((min(z1,Z0+H)-Z0)*s)+2-az
        if bw<=0 or bh<=0: continue
        m=Image.new('1',(bw,bh)); dd=ImageDraw.Draw(m); f=lambda r:[((x-X0)*s-ax,(z-Z0)*s-az) for x,z in r.coords]
        dd.polygon(f(q.exterior),fill=1)
        for h in q.interiors: dd.polygon(f(h),fill=0)
        im.paste(1,(ax,az),m)
    return np.asarray(im)
S=.25; SH=(int(W*S),int(H*S))
w=polys('water',lambda s,c:1 if c in('ocean','river','water','lake','reservoir','salt_pond','pond','basin','tidal_channel','canal','dock','bay') else None)
print(collections.Counter((r['class'],g.geom_type) for k,g,r in w))
water=np.zeros(SH[::-1],bool)
for k,g,r in w:
    if 'Polygon' in g.geom_type and g.area>1500: water|=drawh(g,S,SH)
print('water frac',water.mean())
# elevation on 50m grid
gx=X0+np.arange(NX*10+1)*50.; gz=Z0+np.arange(NZ*10+1)*50.
lon=LON0+gx/MX; lat=LAT0-gz/MY; n=4096
px=((lon+180)/360*n-2874)*256-.5; py=((1-np.arcsinh(np.tan(np.radians(lat)))/math.pi)/2*n-1823)*256-.5
O=nd.gaussian_filter(nd.grey_opening(M,size=(5,5)),2.2)
PY,PX=np.meshgrid(py,px,indexing='ij'); E=nd.map_coordinates(O,[PY,PX],order=1)
E=np.maximum(E-3,2.6)
E=nd.gaussian_filter(E,1.0)
np.save('work/elev.npy',E.astype(np.float32)); np.save('work/water.npy',water)
print('elev',E.max(),E.shape)
Image.fromarray((water[::8,::8]*255).astype(np.uint8)).save('work/water.png')
Image.fromarray(np.clip(E,0,255).astype(np.uint8)).save('work/elev.png')
# landcover 8m: 0 plain,1 grass/park,2 wood,3 mangrove/wetland,4 sand,5 pitch,6 farmland/scrub,7 industrial/paved,8 rock
S2=.125; im=Image.new('L',(int(W*S2),int(H*S2))); d=ImageDraw.Draw(im)
def kl(s,c):
    return {'park':1,'garden':1,'golf_course':1,'grass':1,'cemetery':1,'recreation_ground':1,'playground':5,'pitch':5,'fairway':1,'wood':2,'forest':2,'nature_reserve':None,'wetland':3,'sand':4,'beach':4,'farmland':6,'scrub':6,'heath':6,'grassland':6,'greenfield':6,'meadow':6,'industrial':7,'railway':7,'works':7,'bare_rock':8,'quarry':8,'shingle':8,'stadium':1,'construction':8}.get(c)
L=polys('land_use',kl)+polys('land',kl); L.sort(key=lambda a:-a[1].area)
for k,g,r in L:
    if 'Polygon' in g.geom_type: draw(d,g,k,S2)
lc=np.asarray(im); np.save('work/lc.npy',lc); print(np.bincount(lc.ravel()))
