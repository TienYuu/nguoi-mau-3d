"""Gắn xương, cơ nằm dưới, độ thoáng cho mặt da mới -> lop-da/da-goc.bin"""
import numpy as np,json,struct,gzip,embreex,trimesh
from scipy import sparse as sp
from scipy.spatial import cKDTree
from chung import HERE,da_khoi,the
from dat_dang import than
A=da_khoi();ns=len(A['position'])-2310;nb=int(np.argmax(A['_co'][:,0]>127))
P0=A['position'][:,:3]/32767*2.;N0=A['normal'][:,:3]/127.;Pm=np.load('ep.npz')['P']
z=np.load('ghep.npz');V,F=z['V'],z['F'];n=len(V)
# hai đùi trên của dáng mới chạm và lấn qua nhau: tách theo từng chân, giữ mỗi bên cách giữa người ít nhất 3 mm
from scipy.sparse.csgraph import connected_components
def hai_chan(cao):
    f=F[(V[:,1]<cao)[F].all(1)];l=connected_components(sp.coo_matrix((np.ones(2*len(f)),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),shape=(n,n)),False)[1];k=np.zeros(n,bool);k[f]=1;return l,k,np.bincount(l[k])
BEN=np.zeros(n,int)
for cao in np.arange(.84,.70,-.002):
    l,k,c=hai_chan(cao);t=np.argsort(-c)[:2]
    if c[t[1]]>2000: break
for i in t: g=k&(l==i);BEN[g]=1 if V[g,0].mean()>0 else -1
print('đáy chậu',cao.round(3),'lấn qua giữa',(V[:,0]*BEN<0).sum(),'đỉnh, sâu nhất mm',(-(V[:,0]*BEN)[BEN!=0].min()*1000).round(1))
x_=V[:,0]*BEN;k=BEN!=0;x2=.003+.007*np.logaddexp(0,(x_-.003)/.007);V[k,0]=((x2-x_)*np.clip((cao-V[:,1])/.02,0,1)+x_)[k]*BEN[k]
# vai: hạ chóp cơ delta về gần dốc vai cũ, không thì tay buông xuống vai nhô thành hai cục
DX=[.07,.09,.11,.13,.15,.17,.19,.21,.23,.25,.27,.29,.33,.40];DY=[0,.008,.012,.011,.004,-.008,-.014,-.017,-.021,-.026,-.030,-.030,-.018,0];TREN=[1.50,1.475,1.461,1.450,1.443,1.443,1.444,1.444,1.441,1.432,1.414,1.38,1.32,1.24]
from scipy.interpolate import PchipInterpolator as pc
_dy,_tr=pc(DX,DY),pc(DX,TREN)
def ha_vai(P):
    x=np.clip(np.abs(P[:,0]),.07,.40);return np.c_[P[:,0],P[:,1]+_dy(x)*(1-bs(.0,.15,_tr(x)-P[:,1])),P[:,2]]
bs=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
V0c=V.copy();V=ha_vai(V);Pm=ha_vai(Pm);np.savez_compressed(HERE+'/cho-cu.npz',P=np.round(Pm/2*32767).astype('<i2'))   # lui() trong vo-co/chia_co.py cần
f=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);N=np.zeros_like(V);[np.add.at(N,F[:,k],f) for k in range(3)];N/=np.linalg.norm(N,axis=1)[:,None]+1e-15
m=dict(np.load('min.npz'));_v0=m['V'].copy();m['V']=ha_vai(_v0);_h=1e-4;_N=m['N'];_J=np.stack([(ha_vai(_v0+_h*np.eye(3)[k])-m['V'])/_h for k in range(3)],2);_N=np.einsum('nji,nj->ni',np.linalg.inv(_J),_N);m['N']=_N/np.linalg.norm(_N,axis=1)[:,None]
_D=the();_c=_D['wrist.L'];_u=_c-_D['lowerarm01.L'];_u/=np.linalg.norm(_u)
def doc_tay(P): q=np.c_[np.abs(P[:,0]),P[:,1:]]-_c;return np.where(np.linalg.norm(q,axis=1)<.28,q@_u,-1)
_g=doc_tay(m['V'])<-.012;_k=np.flatnonzero(doc_tay(P0)>.028);m['V']=np.r_[m['V'][_g],P0[_k]];m['N']=np.r_[m['N'][_g],N0[_k]]   # bàn tay lấy hướng mặt chi tiết của bàn tay cũ
h,j=cKDTree(m['V']).query(V,k=6);wt=np.where((m['N'][j]*N[:,None]).sum(2)>.6,1,1e-6)/(h+4e-4)**2;Nq=(m['N'][j]*wt[...,None]).sum(1);Nq/=np.linalg.norm(Nq,axis=1)[:,None];g=(h[:,0]<.003)&((Nq*N).sum(1)>.6)&~((BEN!=0)&(np.abs(V[:,0])<.03));N[g]=Nq[g];N1=np.zeros(0);g=(h[:,0]<3e-6)&((m['N'][j[:,0]]*N).sum(1)>.3);N[g]=m['N'][j[g,0]];print('pháp tuyến mịn',g.mean().round(3))
e=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]];L=sp.coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr();L.data[:]=1;L=sp.diags(1/np.maximum(np.asarray(L.sum(1)).ravel(),1))@L
W0=np.zeros((ns,91),'f4');r=np.arange(ns)
for k in range(4):np.add.at(W0,(r,A['skinIndex'][:ns,k]),A['skinWeight'][:ns,k]/255.);np.add.at(W0,(r,A['_xuong'][:ns,k]),A['_nang'][:ns,k]/255.)
W0/=W0.sum(1)[:,None];M0=np.zeros((ns,256),'f4');[np.add.at(M0,(r,A['_chu'][:ns,k]),A['_phan'][:ns,k]/255.) for k in range(4)]
X0=np.c_[A['_tam'][:ns,:3]/32767*2.,A['_co'][:ns,3],A['_day'][:ns,:3]/32767.]
def lay(P,ok):
    ix=np.flatnonzero(ok);h,j=cKDTree(P[ix]).query(V,k=16,workers=4);j=ix[j];c=(N0[j]*N[:,None]).sum(2);w=np.where((c>.35)&(BEN[:,None]*np.where(P0[j,1]<.80,np.sign(P0[j,0]),0)>=0),1,1e-5)/(h+2e-3)**2;w/=w.sum(1)[:,None];t=lambda M:sum(M[j[:,k]]*w[:,k][:,None] for k in range(16));return t(W0),t(M0),t(X0)
bs=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
a=lay(Pm[:ns],np.ones(min(ns,len(Pm)),bool));b=lay(P0[:ns],np.ones(ns,bool));q=(bs(1.43,1.47,V[:,1]+.7*V[:,2])*(np.abs(V[:,0])<.14)*1.)[:,None]
W,M,X=(x*(1-q)+y*q for x,y in zip(a,b))
for _ in range(6): W=.4*W+.6*(L@W);X=.4*X+.6*(L@X);M=.4*M+.6*(L@M)
# cổ tay: trộn xương dài hơn cho khỏi gờ khi gập
_q=np.c_[np.abs(V[:,0]),V[:,1:]]-_c;_s=_q@_u;ct_=bs(-.075,-.045,_s)*(1-bs(.012,.035,_s))*(np.linalg.norm(_q,axis=1)<.12)
for _ in range(12): W=W+.6*ct_[:,None]*(L@W-W)
# đáy chậu: trộn xương rộng ra để khi dang và gập háng sâu mặt trước vẫn là một mảng phẳng, không dồn thành sống ở giữa
_k=bs(.72,.78,V[:,1])*(1-bs(.88,.94,V[:,1]))*(1-bs(.05,.10,np.abs(V[:,0])))
for _ in range(90): W=W+.6*_k[:,None]*(L@W-W);X[:,:3]=X[:,:3]+.6*_k[:,None]*(L@X[:,:3]-X[:,:3])
W[W<.004]=0;W/=W.sum(1)[:,None]
# múi bụng: lấy phần nổi chìm nhỏ của da đang dùng, chỉ ở mặt trước bụng; đồng thời thu bụng dưới lại
z=np.load(HERE+'/mui-bung.npz');d0=z['d'];T0=cKDTree(z['P'])
kv=np.flatnonzero((V[:,1]>.92)&(V[:,1]<1.27)&(np.abs(V[:,0])<.14)&(V[:,2]>.0)&(N[:,2]>.15));h,jj=T0.query(V[kv]*[1,1,1],k=12);wg=1/(h+.002)**2;dm=(d0[jj]*wg).sum(1)/wg.sum(1)
yv,xv=V[kv,1],np.abs(V[kv,0]);mv=bs(.95,1.0,yv)*(1-bs(1.17,1.23,yv))*(1-bs(.085,.125,xv))*bs(.15,.45,N[kv,2]);dz=np.zeros(n);dz[kv]=1.5*dm*mv;print('múi bụng mm',np.percentile(dz[kv]*1e3,[1,50,99]).round(1))
for _ in range(2):dz=.5*dz+.5*(L@dz)
V=V+N*dz[:,None];V[:,2]-=.011*np.exp(-((V[:,1]-1.0)/.055)**2)*np.clip(N[:,2],0,1)*(np.abs(V[:,0])<.18)*(V[:,2]>0)
N1=N.copy();f=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);N1[:]=0;[np.add.at(N1,F[:,k],f) for k in range(3)];N1/=np.linalg.norm(N1,axis=1)[:,None]+1e-15;to=((V[:,1]>.88)&(V[:,1]<1.3)&(np.abs(V[:,0])<.19)&(V[:,2]>-.02))*1.
for _ in range(3):to=.5*to+.5*(L@to)
N=N*(1-to[:,None])+(.5*N1+.5*(L@N1))*to[:,None];N/=np.linalg.norm(N,axis=1)[:,None]
# độ thoáng: chiếu tia ra mọi phía
from trimesh.ray.ray_pyembree import RayMeshIntersector
R=RayMeshIntersector(trimesh.Trimesh(V,F,process=False));so=64;i=np.arange(so)+.5;ph=np.arccos(1-2*i/so);th=np.pi*(1+5**.5)*i;S=np.c_[np.cos(th)*np.sin(ph),np.cos(ph),np.sin(th)*np.sin(ph)]
an=np.zeros(n);tot=np.zeros(n)
for s in S:
    c=N@s;k=np.flatnonzero(c>.05);tri,ray,loc=R.intersects_id(V[k]+N[k]*.0015,np.repeat(s[None],len(k),0),return_locations=True,multiple_hits=False);hit=np.zeros(len(k));hit[ray]=1/(1+(np.linalg.norm(loc-V[k[ray]],axis=1)/.10)**2);an[k]+=c[k]*(1-hit);tot[k]+=c[k]
sang=an/tot;sang=.5*sang+.5*(L@sang);sang=np.clip(sang/np.percentile(sang,97),0,1)
# mắt
ma=np.arange(ns,len(P0));Pe=P0[ma];Ie=A['index'].reshape(-1,3).astype(int);Ie=Ie[(Ie>=ns).all(1)]-ns;ph_=Pe[:,0]>0;src=np.array([.0329,1.662+.0476,-.043+.0868])
Q=Pe.copy()
for x,g_ in ((1,ph_),(-1,~ph_)):
    c=(Pe[g_].min(0)+Pe[g_].max(0))/2;rr=(Pe[g_].max(0)-Pe[g_].min(0)).max()/2;Q[g_]=(Pe[g_]-c)/rr*.01215*.935+than((src*[x,1,1])[None])[0]
ne=len(Q);P=np.r_[V,Q];NN=np.r_[N,N0[ma]];Fa=np.r_[F,Ie+n];tam=np.r_[X[:,:3],Q];E=np.zeros((ne,91));E[:,25]=1;W=np.r_[W,E];M=np.r_[M,np.zeros((ne,256))];dy=np.r_[X[:,4:],np.zeros((ne,3))];nach=np.r_[X[:,3],np.zeros(ne)];sg=np.r_[sang,np.full(ne,.9)]
la=np.r_[(V0c[:,1]+.7*V0c[:,2]>1.515-5e-4)&(np.abs(V0c[:,0])<.14)&(V0c[:,1]>1.40),np.ones(ne)>0]
# đầu nằm cuối bảng tam giác để xem riêng được
mx=la[Fa].any(1)&~la[Fa].all(1);vq=np.unique(Fa[mx]);vq=vq[la[vq]];mp=np.arange(len(P));mp[vq]=n+np.arange(len(vq));Fa=np.where(Fa>=n,Fa+len(vq),Fa);Fa[mx]=mp[Fa[mx]]   # đỉnh trên đường cắt cổ có hai bản: của thân và của đầu
P,NN,tam,W,M,dy,nach,sg,la=(np.concatenate([q_[:n],q_[vq] if q_ is not la else np.zeros(len(vq),bool),q_[n:]]) for q_ in(P,NN,tam,W,M,dy,nach,sg,la));n+=len(vq)
tt=np.r_[np.argsort(la[:n],kind='stable'),np.arange(n,len(P))];ng=np.empty(len(tt),int);ng[tt]=np.arange(len(tt));Fa=ng[Fa];P,NN,tam,W,M,dy,nach,sg,la=(q_[tt] for q_ in(P,NN,tam,W,M,dy,nach,sg,la))
o=la[Fa].all(1);g=~o&((P[:,1]+.7*P[:,2]>1.478)&(P[:,2]<-.02)&(np.abs(P[:,0])<.1))[Fa].all(1);o|=g;Fa=np.r_[Fa[~o],Fa[g],Fa[o&~g]]   # thêm một dải gáy, để ở lớp cơ cũ không hở giữa đầu và cơ thang
j=np.argsort(-W,1)[:,:8];w=np.take_along_axis(W,j,1);w/=w.sum(1)[:,None];w=np.round(w*255).astype(int);w[:,0]+=255-w.sum(1);c4=np.argsort(-M,1)[:,:4];a4=np.take_along_axis(M,c4,1)
i16=lambda a:np.round(np.clip(a/2,-1,1)*32767).astype('<i2');o4=lambda a:np.c_[a,np.zeros((len(a),4-a.shape[1]),a.dtype)];u8=lambda a:np.round(a).clip(0,255).astype('u1')
kh=[('position',o4(i16(P)),4,1),('normal',o4(np.round(NN*127).astype('i1')),4,1),('_tam',o4(i16(tam)),4,1),('skinIndex',j[:,:4].astype('u1'),4,0),('_xuong',j[:,4:].astype('u1'),4,0),('skinWeight',w[:,:4].astype('u1'),4,1),('_nang',w[:,4:].astype('u1'),4,0),('_co',u8(np.c_[la*255,np.zeros(len(P)),sg*255,nach]),4,0),('_chu',c4.astype('u1'),4,0),('_phan',u8(a4*255),4,1),('_day',o4(np.round(dy.clip(-1,1)*32767).astype('<i2')),4,1),('index',Fa.reshape(-1).astype('<u4'),1,0),('dau',np.array([(~o).sum()*3],'<u4'),1,0)]
dd=[];t=b''
for a_,b_,k,nm in kh:dd.append(dict(ten=a_,kieu=b_.dtype.str[1:],so=int(b_.size),k=k,nm=nm,o=len(t)));t+=np.ascontiguousarray(b_).tobytes();t+=b'\0'*(-len(t)%4)
q=json.dumps(dd,separators=(',',':')).encode();q+=b' '*(-(len(q)+4)%4);d=gzip.compress(struct.pack('<I',len(q))+q+t,9,mtime=0);open(HERE+'/../lop-da/da-goc.bin','wb').write(d);print(len(P),len(Fa),len(d)//1024,'KB')
