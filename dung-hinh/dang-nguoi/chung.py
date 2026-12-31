"""Dùng chung khi dựng dáng người: đường dẫn, đọc khớp, lớp da cũ mang khối cơ."""
import json,os,struct,subprocess,sys,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); GOC=HERE+'/../..'; sys.path.insert(0,HERE+'/../vo-co')
from doc_da import KHOI,tep
BOOCA=os.environ.get('BOOCA','')
def khop(fn):
    """Tên và vị trí khớp trong tệp glb."""
    b=open(fn,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); s=J['skins'][0]; a=J['accessors'][s['inverseBindMatrices']]; v=J['bufferViews'][a['bufferView']]; o=28+n+v.get('byteOffset',0)+a.get('byteOffset',0)
    M=np.frombuffer(b,'<f4',a['count']*16,o).reshape(-1,4,4).transpose(0,2,1); return [J['nodes'][i].get('name') for i in s['joints']],np.linalg.inv(M)[:,:3,3]
def the():
    """Vị trí khớp của mình ở tư thế nghỉ."""
    T=json.loads(subprocess.check_output(['node',HERE+'/../the_may_ao.mjs'])); return {a:np.array(q) for a,q in zip(T['names'],T['rest'])}
da_khoi=lambda: tep(KHOI)
