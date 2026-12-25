import json,numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components as cc
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32};NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def load(n):
    d=f'dl/ph/{n}/';J=json.load(open(d+n+'.gltf'));B=[np.fromfile(d+b['uri'],np.uint8) for b in J['buffers']]
    def acc(i):
        a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];t=CT[a['componentType']];c=NC[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);s=v.get('byteStride',0);b=B[v['buffer']]
        if s and s!=c*np.dtype(t).itemsize: return np.lib.stride_tricks.as_strided(b[o:].view(np.uint8),(a['count'],c*np.dtype(t).itemsize),(s,1)).copy().view(t).reshape(-1,c)
        return b[o:o+a['count']*c*np.dtype(t).itemsize].view(t).reshape(-1,c)
    out=[]
    for nd in J['nodes']:
        if 'mesh' not in nd: continue
        s=np.array(nd.get('scale',[1,1,1]));t=np.array(nd.get('translation',[0,0,0]));q=nd.get('rotation',[0,0,0,1]);x,y,z,w=q;R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
        for p in J['meshes'][nd['mesh']]['primitives']:
            A=p['attributes'];m=J['materials'][p['material']];P=acc(A['POSITION']).astype(np.float32)*s@R.T+t;N=acc(A['NORMAL']).astype(np.float32)@R.T
            out.append(dict(node=nd.get('name'),mat=m['name'],alpha=m.get('alphaMode'),P=P.astype(np.float32),N=N.astype(np.float32),UV=acc(A['TEXCOORD_0']).astype(np.float32),F=acc(p['indices']).reshape(-1,3).astype(np.int64)))
    return out
def comps(p):
    F=p['F'];n=len(p['P']);k,l=cc(coo_matrix((np.ones(len(F)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),(n,n)),False);return k,l
