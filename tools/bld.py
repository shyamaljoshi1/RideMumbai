from common import *
import pyarrow.parquet as pq, shapely, time
from scipy.spatial import cKDTree
t0=time.time()
t=pq.read_table('data/building.parquet',columns=['names','height','num_floors','class','is_underground','geometry']).to_pydict()
g=shapely.from_wkb(np.array(t['geometry'],dtype=object)); g=shapely.transform(g,proj)
name=np.array([(n or {}).get('primary') or '' for n in t['names']],dtype=object); cls=np.array([c or '' for c in t['class']])
# explode multi -> largest
mp=shapely.get_type_id(g)==6
for i in np.nonzero(mp)[0]: g[i]=max(g[i].geoms,key=lambda q:q.area)
g=shapely.polygons(shapely.get_exterior_ring(g)); g=shapely.simplify(g,0.35)
A=shapely.area(g); c=shapely.centroid(g); cx,cz=shapely.get_x(c),shapely.get_y(c)
ug=np.array([bool(x) for x in t['is_underground']])
ok=(A>9)&~ug&(cx>X0)&(cx<X0+NX*C)&(cz>Z0)&(cz<Z0+NZ*C)&shapely.is_valid(g)
h=np.array([x or 0 for x in t['height']],float); f=np.array([x or 0 for x in t['num_floors']],float)
bad=(h>330)|((h>90)&(A<120))|(np.char.find(np.array([n[:40] for n in name]),'Palais Royale')>=0); 
fl=np.where(f>0,f,np.where(h>0,h/3.1,0)); fl[bad&(f<=3)]=0
known=ok&(fl>=1)&(fl<90)
# neighbourhood prior from known apartments
rs=np.random.RandomState(7)
P=np.stack([cx,cz],1)
kb=known&(A>90); T=cKDTree(P[kb]); d,i=T.query(P,k=10); w=1/(d+60)**1.5*(d<1500); Lf=np.log(np.clip(fl[kb],1,40)); nw=w.sum(1); loc=np.where(nw>0,(w*Lf[i]).sum(1)/np.maximum(nw,1e-9),np.log(3.2)); conf=np.clip(nw*300**1.5/4,0,1)
# density of tiny buildings -> informal settlement
small=(A<75)&ok; Ts=cKDTree(P[small]); ds,_=Ts.query(P,k=12); slum=(ds[:,-1]<38)&(A<130)
per=shapely.length(g); comp=4*np.pi*A/np.maximum(per,1)**2
def ll(lo,la): return proj(np.array([[lo,la]]))[0]
HOT=[((72.826,19.000),1600,.30,38),((72.817,19.015),1300,.22,34),((72.806,18.957),1100,.25,24),((72.822,18.915),700,.4,24),((72.822,18.926),500,.5,22),((72.909,19.118),1300,.35,20),((72.826,19.135),1500,.3,14),((72.866,19.066),900,.4,11),((72.872,19.21),1200,.3,22),((72.855,19.17),900,.25,24),((72.966,19.23),2500,.3,22),((73.012,19.03),1500,.25,16),((73.067,19.035),2200,.25,16),((73.0,19.065),1200,.15,14),((72.93,19.13),2000,.2,20),((72.85,19.02),900,.2,28),((72.838,19.01),1000,.2,28),((72.838,18.975),900,.15,30),((72.985,19.0),1500,.2,16)]
tp=np.full(len(A),.02); tm=np.full(len(A),14.)
for (lo,la),r,p,m in HOT:
    q=ll(lo,la); k=np.exp(-((cx-q[0])**2+(cz-q[1])**2)/(2*(r*.7)**2)); tm=np.where(p*k>tp,m,tm); tp=np.maximum(tp,p*k)
u=rs.rand(len(A)); n=rs.randn(len(A))
base=np.where(A<40,1,np.where(A<75,1.3,np.where(A<130,2.0,np.where(A<220,3.0,np.where(A<1100,4.6,np.where(A<2500,4,2.2))))))
est=np.exp((1-.55*conf)*np.log(base)+.55*conf*loc*np.where(A>130,1,.35)+.22*n)
tower=(u<tp)&(A>190)&(A<2600)&(comp>.42)&~slum
est=np.where(tower,np.maximum(6,tm*(.65+.7*rs.rand(len(A)))),est)
est[slum]=np.where(rs.rand(slum.sum())<.55,1,2)
F=np.where(known,fl,est); F=np.maximum(1,np.round(F))
F=np.where(known&(A<30),np.minimum(F,3),F)
hh=np.where(known&(h>0)&~bad,h,F*np.where(F>8,3.15,3.05)+.4)
ind=np.isin(cls,['industrial','warehouse','storage_tank','hangar','train_station','roof'])
import scipy.ndimage as nd
lc=np.load('work/lc.npy'); L=lc[np.clip(((cz-Z0)*.125).astype(int),0,lc.shape[0]-1),np.clip(((cx-X0)*.125).astype(int),0,lc.shape[1]-1)]
ind|=(L==7)&(A>350)&(F<=4)&~known|(A>3000)&~known
hh=np.where(ind&~known,np.clip(4.5+A**.5*.07+rs.rand(len(A))*3,5,14),hh)
q=ll(72.8335,18.934); fort=((cx-q[0])**2+(cz-q[1])**2<1150**2)&(cx>ll(72.8285,18.93)[0])
q=ll(72.866,19.066); bkc=((cx-q[0])**2+(cz-q[1])**2<850**2)
glass=(np.isin(cls,['office','commercial'])&(F>5))|(bkc&(A>700)&(rs.rand(len(A))<.75))|(tower&(A>900)&(rs.rand(len(A))<.35))
st=np.full(len(A),2); st[F>=11]=3; st[(F<=3)&(A<400)]=1; st[(F>3)&(F<=5)&(rs.rand(len(A))<.16)&~((cx<ll(72.829,18.93)[0])&(cz>ll(72.829,18.962)[1]))]=1
st[fort&(F<=6)&(A>150)]=6; st[ind]=5; st[glass]=4; st[slum&(F<=2)]=0
drop=ok&False
for nm in ['Gateway of India','Taj Mahal Palace','Chhatrapati Shivaji Maharaj Terminus','Rajabai']:
    k=np.array([nm in x for x in name])&ok; print(nm,[(round(a),round(b),round(ar)) for a,b,ar in zip(cx[k],cz[k],A[k])]); drop|=k&(A<30000)
ok&=~drop
print('kept',ok.sum(),'styles',np.bincount(st[ok]),'floors pct',np.percentile(F[ok],[50,80,95,99]),'>60m',(hh[ok]>60).sum(),time.time()-t0)
import pickle
pickle.dump(dict(g=g[ok],h=hh[ok].astype(np.float32),st=st[ok].astype(np.uint8),cx=cx[ok],cz=cz[ok],A=A[ok]),open('work/bld.pkl','wb'),4)
