"""Đọc người mẫu ra mảng numpy."""
import os
import json,struct,numpy as np
GOC=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))
def glb(f=GOC+'/model/nguoi-mau.glb'):
    b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); d=b[28+n:]
    C={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}; K={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
    def acc(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; t=np.dtype(C[a['componentType']]); k=K[a['type']]; s=v.get('byteStride') or t.itemsize*k; o=v.get('byteOffset',0)+a.get('byteOffset',0)
        r=np.lib.stride_tricks.as_strided(np.frombuffer(d,'u1',s*(a['count']-1)+t.itemsize*k,o),(a['count'],t.itemsize*k),(s,1)); return np.ascontiguousarray(r).view(t).reshape(a['count'],k)
    M={}
    for m in j['meshes']:
        p=m['primitives'][0]; x={k:acc(i) for k,i in p['attributes'].items()}; P=x['POSITION']/32767*2.; N=x['NORMAL']/127.
        J=x['JOINTS_0'];W=x['WEIGHTS_0'].astype(float)
        if '_XUONG' in x: J=np.c_[J,x['_XUONG']];W=np.c_[W,x['_NANG']]
        M[m['name']]=dict(P=P,N=N,J=J,W=W/W.sum(1,keepdims=True),I=acc(p['indices']).reshape(-1,3).astype(int),C=(x['_TAM']/32767*2. if '_TAM' in x else None),CO=x.get('_CO'))
    n=j['meshes'][1]['extras'].get('lop_tren')   # cơ sâu ở cuối lưới: không chạm tới da
    if n:
        c=M['co']; c['I']=c['I'][:n]; k=c['I'].max()+1
        for a in ('P','N','J','W','C','CO'): c[a]=c[a][:k]
    return M,j
def _khop(j,ten):
    """Vị trí một khớp ở tư thế nghỉ."""
    n=j['nodes']; cha={c:i for i,x in enumerate(n) for c in x.get('children',[])}; i=next(k for k,x in enumerate(n) if x.get('name')==ten); p=np.zeros(3)
    while i is not None: p=p+np.array(n[i].get('translation',[0,0,0])); i=cha.get(i)
    return p
_J=glb()[1]; CX,CY,CZ=_khop(_J,'wrist.L'); LX,LY,_=_khop(_J,'upperarm01.L')-[.163,1.393,0]   # cổ tay trái; vai lệch so với lúc đặt các số ở vùng vai của lớp da
def doc_co_tay(a,y,z):
    """Toạ độ dọc cẳng tay tính từ cổ tay (m, dương về phía bàn tay). a: |x|."""
    return (a-CX)*.508-(y-CY)*.480+(z-CZ)*.716
