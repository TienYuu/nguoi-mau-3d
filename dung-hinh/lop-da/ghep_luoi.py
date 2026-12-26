from mat_muot import *
def tau(P): return P[:,1]+.7*P[:,2]   # mặt cắt chéo: cao ở gáy, thấp ở họng
def luoi(f,o,h,so_tam,mau=1.):
    P,I=measure.marching_cubes(f,0)[:2]; m=trimesh.Trimesh(P*h+o,I[:,::-1],process=False); c=m.split(only_watertight=False); m=max(c,key=lambda v:len(v.faces)); P,I=fs.simplify(np.asarray(m.vertices,'f4'),np.asarray(m.faces,'i4'),target_count=so_tam); m=trimesh.Trimesh(P,I); m.invert() if m.volume<0 else None; P=np.array(m.vertices)
    q=((P-o)/h).T; N=np.stack([(nd.map_coordinates(f,q+np.eye(3)[a][:,None],order=1)-nd.map_coordinates(f,q-np.eye(3)[a][:,None],order=1))/(2*h) for a in range(3)],1); l=np.linalg.norm(N,axis=1)[:,None]; d=nd.map_coordinates(f,q,order=1); P=P-N/np.maximum(l,.3)**2*np.clip(d,-.001,.001)[:,None]; return P,np.asarray(m.faces),N/(l+1e-9)
def bo(P,I,N,k): I=I[k]; u=np.unique(I); s=np.zeros(len(P),int); s[u]=np.arange(len(u)); return P[u],s[I],N[u],u
def ct(P):
    a=np.abs(P[:,0]); t=(a-.473)*.508-(P[:,1]-1.068)*.480+(P[:,2]-.173)*.716+.045; c=.8*(P[:,2]-.050)-.6*(P[:,1]-.045); return np.where((a>.36)&(P[:,1]>.6),t,np.where((P[:,1]<.12)&(a<.3),c,-9))
P,I,N=luoi(np.load('muot_e.npy'),LO,H,120000); from ham import lap; from scipy.spatial import cKDTree
HP,HI,zm,q=dau()
P,I,N,_=bo(P,I,N,(ct(P)[I]<.014).any(1)&(tau(P)[I]<1.503).any(1))
def ap(S,Ns,w):
    q=np.flatnonzero(w>0); J_=I[(cKDTree(S[q]).query(P[I].mean(1))[0]<.02)]; tm=trimesh.Trimesh(P,J_,process=False); c,hh,f=trimesh.proximity.closest_point(tm,S[q]); g=hh<.012; q,c,f=q[g],c[g],f[g]; b=trimesh.triangles.points_to_barycentric(tm.triangles[f],c); n=(N[J_[f]]*b[...,None]).sum(1); S=S.copy();Ns=Ns.copy(); S[q]+=(c-S[q])*w[q][:,None]; Ns[q]=Ns[q]*(1-w[q][:,None])+n*w[q][:,None]; return S,Ns
T=np.load('tay_da.npz'); S0,J,Ns,u=bo(T['P'],T['I'],T['N'],(ct(T['P'])[T['I']]>.004).all(1)); w=bs(.034,.016,ct(S0)); S1,N1=ap(S0,Ns,w)

from ham import lap; from scipy.spatial import cKDTree
def phap(P,I): m=trimesh.Trimesh(P,I,process=False); return np.array(m.vertex_normals)
Nh=phap(HP,HI); D,K,Nd,_=bo(HP,HI,Nh,(tau(HP)[HI]>1.494).all(1)); D,Nd=ap(D,Nd,bs(1.516,1.503,tau(D)))
# mắt trơn: chỏm cầu phía trước
eP=[];eI=[];eN=[];n=0; ico=trimesh.creation.icosphere(subdivisions=4)
for k in'lr':
    v=q(zm['V'][zm[k]]); ax=(v.max(0)-v.min(0))/2; f=ico.faces[(ico.vertices[ico.faces][...,2]>.1).all(1)]; u_=np.unique(f); s_=np.zeros(len(ico.vertices),int); s_[u_]=np.arange(len(u_)); eP.append(ico.vertices[u_]*ax+(v.max(0)+v.min(0))/2); eN.append(ico.vertices[u_]); eI.append(s_[f]+n); n+=len(u_)
eP,eI,eN=map(np.concatenate,(eP,eI,eN))
# đầu rời cho lớp cơ: cắt chéo dưới hàm, bịt đáy
H0,I0,_,_2=dau(0); po_=np.array([0,1.503,.095]); no_=np.array([0,1,.24]); no_=no_/np.linalg.norm(no_); mm=trimesh.intersections.slice_mesh_plane(trimesh.Trimesh(H0,I0,process=False),no_,po_); mm.merge_vertices(); R,Q=np.array(mm.vertices),np.array(mm.faces); dc=(R-po_)@no_; tl=1-.17*bs(.030,.0,dc)*bs(.050,.015,R[:,2]); R[:,0]*=tl; R[:,2]=(R[:,2]+.012)*tl-.012; Nr=phap(R,Q)
from ham import vien
e_=vien(Q); e_=e_[np.abs((R[e_].mean(1)-po_)@no_)<1e-5]; B0=R[e_.ravel()]; rr=[R[e_[:,1]],R[e_[:,0]]]; c0=B0.mean(0); nn=len(R); kk=len(e_); R=np.r_[R,rr[0],rr[1],c0[None]]; Nr=np.r_[Nr,np.tile(-no_,(2*kk+1,1))]; Q=np.r_[Q,np.c_[nn+np.arange(kk),nn+kk+np.arange(kk),np.full(kk,nn+2*kk)]]
R=np.r_[R,eP]; Q=np.r_[Q,eI+len(R)-len(eP)]; Nr=np.r_[Nr,eN]; K=np.r_[K,eI+len(D)]; D=np.r_[D,eP]; Nd=np.r_[Nd,eN]
print(len(P),len(S1),len(D),len(R),time.time()-T0)
np.savez('muot_luoi.npz',P=np.r_[P,S1,D],I=np.r_[I,J+len(P),K+len(P)+len(S1)],N=np.r_[N,N1,Nd],nd=len(P),nt=len(S1),tay=u,wt=w,R=R,Q=Q,Nr=Nr)
