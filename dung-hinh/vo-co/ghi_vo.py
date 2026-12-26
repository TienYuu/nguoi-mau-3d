"""Vỏ cơ, bước 3: khoét rãnh, dựng dáng tách khối, gắn xương và cơ (lấy của lớp da), ghi model/vo-co.bin."""
import gzip,json,os,struct,sys,numpy as np,fast_simplification as fs
from scipy.spatial import cKDTree
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,HERE+'/..']
from doc_da import doc_da
z=np.load('vo.npz'); P,N,F,LB,d,sau,gan,S=(z[k] for k in('P','N','F','LB','d','sau','gan','S')); ten=z['ten']; V0,F0,N0,nd,nh0,_,(A0,Pg,Ng,ndg,nbg,ns)=doc_da()
xg=z['kieu']; vach=z['vach']; co_=(xg==0)*1.
# rãnh giữa các cơ và bụng cơ phồng nhẹ
r=(.0014*np.exp(-(d/.0028)**2)+.0022*np.exp(-(d/.0075)**2))*sau*(xg<4)*(xg!=3); _,mt=np.unique(np.round(P,7),axis=0,return_inverse=True); mt=mt.ravel(); nm=mt.max()+1; e=np.sort(mt[np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]],1); e=np.unique(e,axis=0); e=e[e[:,0]!=e[:,1]]
from scipy import sparse as sp
Lm=sp.coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(nm,nm)).tocsr(); Lm=sp.diags(1/np.maximum(np.asarray(Lm.sum(1)).ravel(),1))@Lm; gop=lambda x:(np.bincount(mt,x,nm)/np.bincount(mt,minlength=nm)) if x.ndim==1 else np.c_[tuple(gop(x[:,k]) for k in range(x.shape[1]))]
q=gop(r)
for _ in range(2): q=.5*q+.5*(Lm@q)
r=q[mt]*(1-.55*np.clip((P[:,1]-1.48)/.04,0,1))   # mặt có da mỏng, rãnh nông hơn
# cổ là chỗ mặt đầu chờm lên mặt thân: gần mép chờm thì không khoét, không phồng, để hai mặt vẫn che kín nhau
e=np.sort(mt[np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]],1); e,n_=np.unique(e,axis=0,return_counts=True); q=np.unique(e[n_==1]); q=gop(P)[q]; q=q[(q[:,1]>1.36)&(q[:,1]<1.56)&(np.abs(q[:,0])<.09)&(q[:,2]<.12)]; vien=q; mep=np.clip((cKDTree(q).query(P)[0]-.004)/.018,0,1) if len(q) else np.ones(len(P)); mep=mep*mep*(3-2*mep); print('mép cổ',len(q)); r=r*mep
r+=.0026*np.exp(-(vach/.0055)**2); P=P-N*r[:,None]+N*(.0016*(1-np.exp(-(d/.012)**2))*co_*(1-.6*gan)*mep)[:,None]
NN=N.copy(); f=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); s=(f*NN[F].sum(1)).sum(1)<0; F=F.copy(); F[s]=F[s][:,::-1]
def phap(P,F):
    n=np.zeros_like(P); f=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); f*=np.sign((f*NN[F].sum(1)).sum(1))[:,None]; [np.add.at(n,F[:,a],f) for a in range(3)]
    _,i=np.unique(np.round(z['P'],7),axis=0,return_inverse=True); i=i.ravel(); m=np.zeros((i.max()+1,3)); np.add.at(m,i,n); return (m/(np.linalg.norm(m,axis=1)[:,None]+1e-12))[i]
N=phap(P,F); q=gop(N); w=(np.exp(-(gop(d)/.007)**2)*(gop(xg*1.)<1))[:,None]   # hướng mặt cạnh rãnh lấy trung bình với xung quanh cho khỏi lổn nhổn
for _ in range(4): q=q+.6*w*(Lm@q-q)
q/=np.linalg.norm(q,axis=1)[:,None]+1e-12; N=q[mt]; N=N*mep[:,None]+NN*(1-mep[:,None]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
c=.8*(Pg[:,2]-.05)-.6*(Pg[:,1]-.045); f=A0['index'].reshape(-1,3).astype(int); f=f[(f<nbg).all(1)]; f=f[((np.abs(c)<.03)&(Pg[:,1]<.12)&(np.abs(Pg[:,0])<.3))[f].all(1)]; u,i=np.unique(f,return_inverse=True); k=len(P); n=len(u)   # lót dưới chỗ nối cổ chân
P=np.r_[P,Pg[u]-Ng[u]*.0004]; N=np.r_[N,Ng[u]]; F=np.r_[F,i.reshape(-1,3)+k]; d=np.r_[d,np.full(n,.05)]; sau=np.r_[sau,np.zeros(n)]; gan=np.r_[gan,np.ones(n)]; S=np.r_[S,np.zeros(n)]; xg=np.r_[xg,np.full(n,3)]; LB=np.r_[LB,np.full(n,list(ten).index('ban'))]
f=A0['index'].reshape(-1,3).astype(int); f=f[(f<ns).all(1)]; f=f[(cKDTree(vien).query(Pg)[0]<.016)[f].all(1)]; u,i=np.unique(f,return_inverse=True); k=len(P); n=len(u)   # lót tối dưới chỗ đầu nối vào cổ, nhìn như rãnh
P=np.r_[P,Pg[u]-Ng[u]*.0045]; N=np.r_[N,Ng[u]]; F=np.r_[F,i.reshape(-1,3)+k]; d=np.r_[d,np.full(n,.05)]; sau=np.r_[sau,np.zeros(n)]; gan=np.r_[gan,np.zeros(n)]; S=np.r_[S,np.zeros(n)]; xg=np.r_[xg,np.full(n,9)]; LB=np.r_[LB,np.full(n,-1)]
# lớp tách khối: mỗi cơ co mép vào trong, bo tròn xuống, chừa kẽ với cơ bên cạnh
from scipy import sparse as sp
n=len(P); e=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]; L=sp.coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr(); L.data[:]=1; L=sp.diags(1/np.maximum(np.asarray(L.sum(1)).ravel(),1))@L
dm=np.minimum(d,.03).copy(); m0=d<1e-9
for _ in range(6): dm=np.where(m0,0,.4*dm+.6*(L@dm))
a,b,c=(P[F[:,k]] for k in range(3)); fn=np.cross(b-a,c-a); A2=(fn**2).sum(1)[:,None]+1e-16; G=(np.cross(fn,c-b)*dm[F[:,0]][:,None]+np.cross(fn,a-c)*dm[F[:,1]][:,None]+np.cross(fn,b-a)*dm[F[:,2]][:,None])/A2; ar=np.sqrt(A2); G/=np.linalg.norm(G,axis=1)[:,None]+1e-9
gr=np.zeros((n,3)); [np.add.at(gr,F[:,k],G*ar) for k in range(3)]
for _ in range(25): gr=.4*gr+.6*(L@gr)
gr/=np.linalg.norm(gr,axis=1)[:,None]+1e-12; w=np.where((xg<4)&(sau>.2),1.,0)
for _ in range(3): w=np.minimum(w,L@w+.35)
C=gr*(.0021*np.exp(-(dm/.006)**2)*w)[:,None]-N*(.0058*np.exp(-(dm/.0042)**1.6)*w)[:,None]
for _ in range(6): C=.5*C+.5*(L@C)
C*=(1-.7*np.clip((P[:,1]-1.48)/.04,0,1))[:,None]; Q=P+C; N2=np.zeros_like(Q); f=np.cross(Q[F[:,1]]-Q[F[:,0]],Q[F[:,2]]-Q[F[:,0]]); f*=np.where((f*N[F].sum(1)).sum(1)<0,0,1)[:,None]; [np.add.at(N2,F[:,k],f) for k in range(3)]; N2+=1e-9*N; N2/=np.linalg.norm(N2,axis=1)[:,None]+1e-15
# lõi tối nằm sâu bên trong, nhìn thấy qua kẽ ở dáng tách khối: lớp da giảm lưới rồi thu vào
f=A0['index'].reshape(-1,3).astype(int); f=f[(f<ns).all(1)]; q,h=fs.simplify(Pg.astype('f4'),f.astype('i4'),target_count=36000); m=Ng[cKDTree(Pg).query(q)[1]]; bt=((np.abs(q[:,0])>.36)&(q[:,1]>.6)&(LB[cKDTree(P).query(q)[1]]==list(ten).index('ban')))|(q[:,1]<.10); vao=np.where(bt,.004,.0080-.0048*np.clip((q[:,1]-1.48)/.04,0,1)); kl=len(P); fl=len(F); n=len(q); O=np.zeros((n,3))
lay=np.r_[P,q]; phia=np.r_[N,m]; P=np.r_[P,q-m*vao[:,None]]; N=np.r_[N,m]; F=np.r_[F,h.astype(int)+kl]; C=np.r_[C,O]; N2=np.r_[N2,m]; z0=np.zeros(n); d=np.r_[d,z0+.05]; sau=np.r_[sau,z0]; gan=np.r_[gan,z0]; S=np.r_[S,z0]; xg=np.r_[xg,z0+9]; LB=np.r_[LB,np.full(n,-1)]
# xương, tâm xoay, cơ nằm dưới: trung bình của bốn đỉnh da gần nhất cùng hướng, cùng phần (thân và tay chân, hay đầu)
n=len(P); so=lambda k,c: A0[k][:ns].astype(float)[:,:c]; W0=np.zeros((ns,256),'f4'); r_=np.arange(ns)
for k in range(4): np.add.at(W0,(r_,A0['skinIndex'][:ns,k]),A0['skinWeight'][:ns,k]/255.); np.add.at(W0,(r_,A0['_xuong'][:ns,k]),A0['_nang'][:ns,k]/255.)
W0=W0[:,:91]; A1=np.zeros((ns,256),'f4'); [np.add.at(A1,(r_,A0['_chu'][:ns,k]),A0['_phan'][:ns,k]/255.) for k in range(4)]; X0=np.c_[so('_tam',3)/32767*2-Pg,A0['_co'][:ns,2:4],so('_day',3)/32767]
h,j=cKDTree(Pg).query(lay,k=8,workers=4); cung=(Ng[j]*phia[:,None]).sum(2); w=np.where(cung>.2,1,1e-4)/(h+2e-4)**2; w/=w.sum(1)[:,None]; tron=lambda M:sum(M[j[:,k]]*w[:,k][:,None] for k in range(8))
W,A,X=tron(W0),tron(A1),tron(X0); tam=X[:,:3]+P; sang=X[:,3]; nach=X[:,4]; V=X[:,5:]
j_=json.loads((lambda b:b[20:20+struct.unpack('<I',b[12:16])[0]])(open(HERE+'/../../model/nguoi-mau.glb','rb').read())); co=[c['ten'] for c in next(m for m in j_['meshes'] if m['name']=='co')['extras']['co']]; so_co=np.array([co.index(t) if t in co else 255 for t in ten]+[255]); assert (so_co<255).sum()>80
j=np.argsort(-W,1)[:,:8]; w=np.take_along_axis(W,j,1); w/=w.sum(1)[:,None]; w=np.round(w*255).astype(int); w[:,0]+=255-w.sum(1); c4=np.argsort(-A,1)[:,:4]; a4=np.take_along_axis(A,c4,1)
i16=lambda a:np.round(np.clip(a/2,-1,1)*32767).astype('<i2'); o4=lambda a:np.c_[a,np.zeros((len(a),4-a.shape[1]),a.dtype)]; u8=lambda a:np.round(a).clip(0,255).astype('u1'); i1=lambda a:np.round(a.clip(-127,127)).astype('i1')
kh=[('position',o4(i16(P)),4,1),('normal',o4(i1(N*127)),4,1),('_tam',o4(i16(tam)),4,1),('skinIndex',j[:,:4].astype('u1'),4,0),('_xuong',j[:,4:].astype('u1'),4,0),('skinWeight',w[:,:4].astype('u1'),4,1),('_nang',w[:,4:].astype('u1'),4,0),
    ('_co',u8(np.c_[so_co[LB],gan*255,sang,nach]),4,0),('_chu',c4.astype('u1'),4,0),('_phan',u8(a4*255),4,1),('_day',o4(np.round(V.clip(-1,1)*32767).astype('<i2')),4,1),
    ('_ranh',u8(np.c_[np.minimum(d,.025)*1e4,sau*200,xg*20,LB*37%251]),4,0),('_ngang',np.c_[np.round(np.clip(S*100,-65,65)*500),np.zeros(n)].astype('<i2'),2,0),('_tach',o4(i1(C*16000)),4,0),('_huong',o4(i1(N2*127)),4,1),('index',F.reshape(-1).astype('<u4'),1,0),('loi',np.array([fl*3],'<u4'),1,0)]
dd=[];th=b''
for a_,b_,k,nm in kh: dd.append(dict(ten=a_,kieu=b_.dtype.str[1:],so=int(b_.size),k=k,nm=nm,o=len(th))); th+=np.ascontiguousarray(b_).tobytes(); th+=b'\0'*(-len(th)%4)
q=json.dumps(dd,separators=(',',':')).encode(); q+=b' '*(-(len(q)+4)%4); b=gzip.compress(struct.pack('<I',len(q))+q+th,9,mtime=0); open(HERE+'/../../model/vo-co.bin','wb').write(b); print(n,'đỉnh',len(F),'tam giác',len(b)//1024,'KB nén')
