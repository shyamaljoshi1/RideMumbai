import struct,json,io,numpy as np
from PIL import Image
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32};NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def load(fn):
    b=open(fn,'rb').read();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=b[28+n:]
    def acc(i):
        a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];o=v.get('byteOffset',0)+a.get('byteOffset',0);t=CT[a['componentType']];c=NC[a['type']];st=v.get('byteStride',0);sz=np.dtype(t).itemsize*c
        if st and st!=sz: r=np.stack([np.frombuffer(B,t,c,o+k*st) for k in range(a['count'])])
        else: r=np.frombuffer(B,t,a['count']*c,o).reshape(-1,c)
        if a.get('normalized'): r=r/float(np.iinfo(t).max)
        return r
    def img(i):
        im=J['images'][J['textures'][i].get('source',J['textures'][i].get('extensions',{}).get('EXT_texture_webp',{}).get('source'))];v=J['bufferViews'][im['bufferView']];o=v.get('byteOffset',0);return Image.open(io.BytesIO(B[o:o+v['byteLength']]))
    p=J['meshes'][0]['primitives'][0];m=J['materials'][0];q=m['pbrMetallicRoughness'];A=p['attributes']
    info=dict(ext=J.get('extensionsUsed'),nodes=J['nodes'],nm=len(J['meshes']),np=len(J['meshes'][0]['primitives']),mat=m)
    return dict(P=acc(A['POSITION']).astype(np.float32),N=acc(A['NORMAL']).astype(np.float32) if 'NORMAL' in A else None,U=acc(A['TEXCOORD_0']).astype(np.float32),F=acc(p['indices']).reshape(-1,3).astype(np.int64),alb=img(q['baseColorTexture']['index']),orm=img(q['metallicRoughnessTexture']['index']) if 'metallicRoughnessTexture' in q else None,info=info)
