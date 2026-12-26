"""Đọc lớp da gốc (lop-da/da-goc.bin) làm mặt nền cho vỏ cơ và cho lớp da."""
import gzip,json,os,struct,numpy as np,fast_simplification as fs
from scipy.spatial import cKDTree
HERE=os.path.dirname(os.path.abspath(__file__)); NEN=HERE+'/../lop-da/da-goc.bin'; MAT=2310   # số đỉnh của hai mắt
def tep():
    b=gzip.open(NEN).read(); n=struct.unpack('<I',b[:4])[0]; return {d['ten']:np.frombuffer(b,'<'+d['kieu'],d['so'],4+n+d['o']).reshape(-1,d['k']) for d in json.loads(b[4:4+n])}
def doc_da(tay=60000):
    """V, F, N, số đỉnh thân, số đỉnh thân và tay chân, đỉnh đầu tiên của mắt, và dữ liệu gốc. tay: số tam giác của bàn tay bàn chân sau khi giảm lưới."""
    A=tep(); P=A['position'][:,:3]/32767*2.; N=A['normal'][:,:3]/127.; I=A['index'].reshape(-1,3).astype(int); I=I[:A['dau'][0,0]//3]; ns=I.max()+1; P,N=P[:ns],N[:ns]
    dau=A['_co'][:ns,0]>127; nb=int(np.argmax(dau)); c=.8*(P[:,2]-.05)-.6*(P[:,1]-.045); f=I[(I<nb).all(1)]
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    e=np.r_[f[:,[0,1]],f[:,[1,2]]]; k,l=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(nb,nb)),False); than=l==np.bincount(l).argmax(); nd=int(than.sum()); assert than[:nd].all()
    t=f[(f>=nd).all(1)]-nd; q,g=fs.simplify(P[nd:nb].astype('f4'),t.astype('i4'),target_count=tay); m=N[nd:nb][cKDTree(P[nd:nb]).query(q)[1]]; d=nd+len(q)-nb
    return np.r_[P[:nd],q,P[nb:]],np.r_[f[(f<nd).all(1)],g.astype(int)+nd,I[(I>=nb).all(1)]+d],np.r_[N[:nd],m,N[nb:]],nd,nd+len(q),ns+d-MAT,(A,P,N,nd,nb,ns)
