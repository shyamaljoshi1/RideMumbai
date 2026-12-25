from common import *
from scipy import ndimage as nd
import multiprocessing as mp
W=np.load('work/water.npy',mmap_mode='r')
def f(k):
    n=6; H=W.shape[0]; a,b=k*H//n,(k+1)*H//n; p=20; lo,hi=max(0,a-p),min(H,b+p); w=np.asarray(W[lo:hi])
    s=np.clip(nd.distance_transform_edt(~w)-nd.distance_transform_edt(w),-15,15)*4
    return s[a-lo:b-lo].astype(np.float16)
if __name__=='__main__':
    with mp.Pool(2) as P: s=np.concatenate(P.map(f,range(6),chunksize=1))
    s=nd.gaussian_filter(s.astype(np.float32),.8); np.save('work/sdf.npy',s.astype(np.float16)); print(s.shape,s.min(),s.max())
