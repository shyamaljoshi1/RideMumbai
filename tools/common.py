import numpy as np, math
LON0,LAT0=72.955,19.09; MX=111320*math.cos(math.radians(LAT0)); MY=110650
X0,Z0=-21000,-25000; NX,NZ=84,102; C=500; PK=6
def proj(a): return np.stack([(a[:,0]-LON0)*MX, -(a[:,1]-LAT0)*MY],1)
