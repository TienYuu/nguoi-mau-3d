"""Ép mặt da của mình (giữ nguyên số đỉnh, xương) lên dáng người Blender đã đặt khớp -> ep.npz"""
import numpy as np,json,struct
from scipy import sparse as sp
from scipy.spatial import cKDTree
from chung import GOC,da_khoi
A=da_khoi();P0=A['position'][:,:3]/32767*2.;N0=A['normal'][:,:3]/127.;I=A['index'].reshape(-1,3).astype(int)[:A['dau'][0,0]//3];ns=I.max()+1;nb=int(np.argmax(A['_co'][:,0]>127));P0,N0=P0[:ns],N0[:ns]
bs=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
e=np.r_[I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]];L=sp.coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(ns,ns)).tocsr();L.data[:]=1;L=sp.diags(1/np.maximum(np.asarray(L.sum(1)).ravel(),1))@L
z=np.load('dang-min.npz');V,F=z['V'],z['F']
def phap(P,F,N=None):
    f=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])
    if N is not None: f*=np.sign((f*N[F].sum(1)).sum(1))[:,None]
    n=np.zeros_like(P);[np.add.at(n,F[:,k],f) for k in range(3)];return n/(np.linalg.norm(n,axis=1)[:,None]+1e-15)
E_=np.sort(np.r_[F[:,:2],F[:,1:],F[:,[0,2]]],1);u,c=np.unique(E_,axis=0,return_counts=True);bien=np.unique(u[c==1])
NT=phap(V,F)
if (NT*(V-V.mean(0))).sum()<0: NT=-NT
# mẫu dày: đỉnh và tâm cạnh
f=V[F];S=np.r_[V,f.mean(1)];SN=np.r_[NT,(lambda n:n/(np.linalg.norm(n,axis=1)[:,None]+1e-15))(NT[F].sum(1))]
lo=V[bien];lo=lo[(lo[:,1]>.7)&(lo[:,1]<1.1)&(np.abs(lo[:,0])<.25)];cay_lo=cKDTree(lo);print('mép lỗ',len(lo),lo.min(0).round(2),lo.max(0).round(2))
cay=cKDTree(np.c_[S,SN*.05])
q=open(GOC+'/model/nguoi-mau.glb','rb').read();q=json.loads(q[20:20+struct.unpack('<I',q[12:16])[0]]);x=[q['nodes'][i]['name'] for i in q['skins'][0]['joints']]
la=np.array([t.startswith(('wrist','meta','finger')) for t in x]);tay=np.flatnonzero(la[A['skinIndex'][:ns,0]]&(A['skinWeight'][:ns,0]>115))
tp=P0[:,1]+.7*P0[:,2];dau=np.arange(ns)>=nb
mk=bs(.004,.055,cKDTree(P0[tay]).query(P0)[0])*bs(.075,.135,P0[:,1]);mk*=np.where((P0[:,1]>1.38)&(np.abs(P0[:,0])<.14),1-bs(1.485,1.555,tp),1)
P=P0.copy()
for it in range(24):
    N=phap(P,I,N0);h,j=cay.query(np.c_[P,N*.05],k=4,workers=4);w=1/(h+1e-3)**2;w/=w.sum(1)[:,None];C=(S[j]*w[:,:,None]).sum(1);Nc=(SN[j]*w[:,:,None]).sum(1)
    d=C-P;d=Nc*(d*Nc).sum(1)[:,None] if it>8 else d   # về sau chỉ đẩy theo hướng mặt
    tin=((N*Nc).sum(1)>.4)*(np.linalg.norm(d,axis=1)<.06)*bs(.004,.014,cay_lo.query(C)[0])
    D=d*tin[:,None];wt=tin.astype(float);n=[60,60,40,40,30,30,20,20,16,16,12,12,8,8,6,6,4,4,3,3,2,2,2,2][it]
    for _ in range(n): D=.3*D+.7*(L@D);wt=.3*wt+.7*(L@wt)
    D=D/(wt[:,None]+.02)
    P=P+D*mk[:,None]*.9
    if it<20: Q=P+.35*(L@P-P)*mk[:,None];P=Q
    if it%6==5: print(it,(np.linalg.norm(d,axis=1)*mk)[tin>0].mean().round(5))
np.savez('ep.npz',P=P)
