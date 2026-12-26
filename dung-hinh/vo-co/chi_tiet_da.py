"""Lớp da, bước cuối: vuốt phẳng chỗ lổn nhổn của da gốc (lop-da/da-goc.bin) rồi nổi khối mềm theo đúng ranh giới cơ của vỏ cơ, ghi model/lop-da.bin.

Số đỉnh, thứ tự đỉnh, xương và cơ gắn vào mỗi đỉnh giữ nguyên. Đầu, bàn tay, bàn chân giữ nguyên; trước chậu chỉ vuốt nhẵn, không nổi khối."""
import gzip,json,os,struct,sys,numpy as np
from scipy import sparse as sp
from scipy.spatial import cKDTree
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE]
from doc_da import NEN,tep
A=tep(); P0=A['position'][:,:3]/32767*2.; N0=A['normal'][:,:3]/127.; I=A['index'].reshape(-1,3).astype(int)[:A['dau'][0,0]//3]; ns=I.max()+1; nb=int(np.argmax(A['_co'][:,0]>127)); P0,N0=P0[:ns],N0[:ns]
z=np.load('vo.npz'); ten=[str(t) for t in z['ten']]
bs=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
e=np.r_[I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]; L=sp.coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(ns,ns)).tocsr(); L.data[:]=1; L=sp.diags(1/np.maximum(np.asarray(L.sum(1)).ravel(),1))@L
def muot(x,lan,a=.6):
    for _ in range(lan): x=x+a*(L@x-x)
    return x
# chỗ được sửa: 0 ở đầu, mép cổ, bàn tay, bàn chân, chuyển dần sang 1
x_,y_,z_=P0.T; co=np.arange(ns)<nb
sua=co*(1-bs(1.44,1.485,y_+.7*z_)*(np.abs(x_)<.11)); sua=sua*bs(.085,.13,y_)
q=open(HERE+'/../../model/nguoi-mau.glb','rb').read(); q=json.loads(q[20:20+struct.unpack('<I',q[12:16])[0]]); xuong=[q['nodes'][i]['name'] for i in q['skins'][0]['joints']]
tay=np.array([t.startswith(('wrist','meta','finger')) for t in xuong]); tay=np.flatnonzero(tay[A['skinIndex'][:ns,0]]&(A['skinWeight'][:ns,0]>115)); sua=sua*bs(.002,.030,cKDTree(P0[tay]).query(P0)[0])
mep=np.flatnonzero(np.arange(ns)>=nb); sua=sua*bs(.004,.022,cKDTree(P0[mep]).query(P0)[0]); sua=muot(sua,8)*sua
chau=(1-bs(.045,.085,np.abs(x_)))*bs(.76,.80,y_)*(1-bs(.93,.97,y_))*bs(-.01,.02,z_)   # trước chậu
nach=A['_co'][:ns,3]/255.
# vuốt phẳng, không teo (Taubin)
Q=P0.copy()
for _ in range(VUOT:=70):
    Q=Q+.60*(L@Q-Q); Q=Q-.615*(L@Q-Q)
bung=(1-bs(.075,.105,np.abs(x_)))*bs(.96,1.0,y_)*(1-bs(1.22,1.27,y_))*bs(0,.03,z_)   # cơ bụng của da gốc đã rõ múi, chỉ vuốt nhẹ
Q=P0+(Q-P0)*(sua*(1-.75*bung))[:,None]
# ranh giới cơ lấy từ vỏ cơ: các điểm gần nhất cùng hướng mặt
h,j=cKDTree(z['P']).query(P0,k=6,workers=4); w=np.where((z['N'][j]*N0[:,None]).sum(2)>.3,1,1e-4)/(h+3e-4)**2; w/=w.sum(1)[:,None]; lay=lambda k:(z[k][j]*w).sum(1)
d,sau,gan,vach=(lay(k) for k in('d','sau','gan','vach')); kieu=z['kieu'][j[:,0]]; la_co=muot((kieu<4)*(kieu!=3)*1.,4)
khoi=sua*(1-chau)*(1-.5*nach)
ranh=-(.0030*np.exp(-(d/.0055)**2)+.0034*np.exp(-(d/.013)**2))*np.minimum(sau,1.2)*la_co-.0068*np.exp(-(vach/.0085)**2)
phong=.0034*(1-np.exp(-(d/.017)**2))*la_co*(1-.7*gan)*np.minimum(sau+.3,1)
r=muot((ranh+phong)*khoi,14); n=N0+0; n=n+(muot(n,20)-n)*sua[:,None]; n/=np.linalg.norm(n,axis=1)[:,None]; P=Q+n*r[:,None]; P=np.where((sua>0)[:,None],P,P0)
f=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]); f*=np.sign((f*N0[I].sum(1)).sum(1))[:,None]; N=np.zeros_like(P); [np.add.at(N,I[:,k],f) for k in range(3)]; N/=np.linalg.norm(N,axis=1)[:,None]+1e-12; N=muot(N,2); t=np.clip(sua*4,0,1)[:,None]; N=N*t+N0*(1-t); N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
sang=A['_co'][:,2].astype(float).copy(); s=sang[:ns]; s=s+(muot(s,12)-s)*sua; toi=muot(np.exp(-(d/.008)**2)*np.minimum(sau,1)*la_co+.6*np.exp(-(vach/.007)**2),3)*khoi; sang[:ns]=s*(1-.10*toi)
i16=lambda a:np.round(np.clip(a/2,-1,1)*32767).astype('<i2')
b=gzip.open(NEN).read(); m=struct.unpack('<I',b[:4])[0]; dau=json.loads(b[4:4+m]); th=bytearray(b[4+m:])
def ghi(k,a): o=next(x for x in dau if x['ten']==k)['o']; a=np.ascontiguousarray(a).tobytes(); th[o:o+len(a)]=a
V=A['position'].copy(); V[:ns,:3]=i16(P); ghi('position',V); T=A['_tam'].copy(); T[:ns,:3]=i16(T[:ns,:3]/32767*2.+P-P0); ghi('_tam',T); H=A['normal'].copy(); H[:ns,:3]=np.round(N*127); ghi('normal',H); K=A['_co'].copy(); K[:,2]=np.round(sang).clip(0,255); ghi('_co',K)
open(HERE+'/../../model/lop-da.bin','wb').write(gzip.compress(b[:4+m]+bytes(th),9,mtime=0)); D=np.linalg.norm(P-P0,axis=1); print('dời',(D*1000).mean().round(2),'mm, nhiều nhất',(D*1000).max().round(1),'mm; cạnh',np.linalg.norm(P0[e[:,0]]-P0[e[:,1]],axis=1).mean().round(4))
