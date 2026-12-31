"""Đọc lớp da gốc (lop-da/da-goc.bin) làm mặt nền cho vỏ cơ và cho lớp da."""
import gzip,json,os,struct,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); NEN=HERE+'/../lop-da/da-goc.bin'; KHOI=HERE+'/../lop-da/da-khoi.bin'; MAT=2310   # số đỉnh của hai mắt
def tep(f=NEN):
    b=gzip.open(f).read(); n=struct.unpack('<I',b[:4])[0]; return {d['ten']:np.frombuffer(b,'<'+d['kieu'],d['so'],4+n+d['o']).reshape(-1,d['k']) for d in json.loads(b[4:4+n])}
def doc_da():
    """V, F, N, số đỉnh thân (cả tay chân), số đỉnh trước phần đầu, đỉnh đầu tiên của mắt, và dữ liệu gốc. Tam giác của thân đứng trước."""
    A=tep(); P=A['position'][:,:3]/32767*2.; N=A['normal'][:,:3]/127.; I=A['index'].reshape(-1,3).astype(int); ns=len(P); nb=int(np.argmax(A['_co'][:,0]>127)); k=(I<nb).all(1)
    return P.copy(),np.r_[I[k],I[~k]],N.copy(),nb,nb,ns-MAT,(A,P,N,nb,nb,ns)
