"""Ghép: thân, đầu, chân của Blender + bàn tay của mình, lấp chậu bằng mảng nhẵn -> ghep.npz, min.npz (mặt mịn để lấy hướng)"""
import numpy as np,trimesh,gpytoolbox,fast_simplification as fs
from scipy import sparse as sp
from scipy.sparse.linalg import spsolve
from scipy.sparse.csgraph import connected_components
from chung import da_khoi,the
D=the()
dv=lambda a:a/np.linalg.norm(a)
def gon(V,F,G=None): u,F=np.unique(F,return_inverse=True);return V[u],F.reshape(-1,3)
def vong(F):
    """các vòng mép, theo chiều của tam giác"""
    e=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]];s={(a,b) for a,b in e.tolist()};tiep={a:b for a,b in s if (b,a) not in s};R=[]
    while tiep:
        a=next(iter(tiep));r=[a];b=tiep.pop(a)
        while b!=r[0] and b in tiep: r.append(b);b=tiep.pop(b)
        R.append(r)
    return R
def cat(V,F,g):
    """giữ phần g<0, cắt đúng mặt phẳng"""
    V=list(map(tuple,V));g=list(g);moi={};R=[]
    def q(a,b):
        k=(min(a,b),max(a,b))
        if k not in moi: t=g[a]/(g[a]-g[b]);moi[k]=len(V);V.append(tuple(np.array(V[a])*(1-t)+np.array(V[b])*t));g.append(0)
        return moi[k]
    for f in F.tolist():
        i=[g[v]<=0 for v in f];s=sum(i)
        if s==3:R.append(tuple(f))
        elif s==1:k=i.index(True);a,b,c=f[k:]+f[:k];R.append((a,q(a,b),q(a,c)))
        elif s==2:k=i.index(False);a,b,c=f[k:]+f[:k];x,y=q(a,b),q(a,c);R+=[(x,b,c),(x,c,y)]
    return gon(np.array(V),np.array(R))
def lap(F,n):
    e=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]];L=sp.coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr();L.data[:]=1;return sp.eye(n)-sp.diags(1/np.maximum(np.asarray(L.sum(1)).ravel(),1))@L
def cang(V,F,tu_do,bac=2):
    """đỉnh tự do nằm trên mặt trơn nối tiếp xung quanh"""
    K=lap(F,len(V)).tocsr();M=K if bac==1 else K@K;i=np.flatnonzero(tu_do);c=np.flatnonzero(~tu_do);V=V.copy();A=M[i][:,i].tocsc()
    for k in range(3): V[i,k]=spsolve(A,-(M[i][:,c]@V[c,k]))
    return V
def nong(F,n,m,k):
    A=sp.eye(n)-lap(F,n)
    m=m.astype(float)
    for _ in range(k): m=np.maximum(m,(A@m>1e-9))
    return m>0
z=np.load('dang.npz');V,F=z['V'],z['F']
fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);
if (fn*V[F].mean(1)).sum()<0:F=F[:,::-1]
V,F=gon(V,F)
for r in vong(F): print('vòng',len(r),V[r].mean(0).round(3))

def khau(V,A,B):
    """khâu hai vòng mép: A của mảng này, B của mảng kia (chạy ngược chiều nhau). Trả tam giác."""
    B=B[::-1];i0,j0=np.unravel_index(np.linalg.norm(V[A][:,None]-V[B][None],axis=2).argmin(),(len(A),len(B)));A=A[i0:]+A[:i0];B=B[j0:]+B[:j0];na,nb=len(A),len(B);i=j=0;T=[]
    # quy hoạch động: tổng cạnh chéo ngắn nhất
    A2,B2=A+[A[0]],B+[B[0]];K=np.linalg.norm(V[A2][:,None]-V[B2][None],axis=2)**1.0;C=np.full((na+1,nb+1),np.inf);C[0,0]=0;H=np.zeros((na+1,nb+1),int)
    for i in range(na+1):
        for j in range(nb+1):
            if i and C[i-1,j]+K[i,j]<C[i,j]:C[i,j]=C[i-1,j]+K[i,j];H[i,j]=1
            if j and C[i,j-1]+K[i,j]<C[i,j]:C[i,j]=C[i,j-1]+K[i,j];H[i,j]=2
    i,j=na,nb
    while i or j:
        if H[i,j]==1:T.append((A2[i],A2[i-1],B2[j]));i-=1
        else:T.append((B2[j-1],B2[j],A2[i]));j-=1
    return np.array(T)
def noi(V1,F1,r1,V2,F2,r2,k=3,band=None):
    """nối mảng 2 vào mảng 1, vuốt phẳng quanh đường khâu"""
    n=len(V1);V=np.r_[V1,V2];F2=F2+n;T=khau(V,list(r1),[x+n for x in r2]);F=np.r_[F1,F2,T]
    # chia nhỏ dải khâu ở giữa cho vuốt trơn
    td=np.zeros(len(V),bool);td[list(r1)]=True;td[[x+n for x in r2]]=True;td=nong(F,len(V),td,k);return cang(V,F,td,2),F,td
from scipy.spatial import cKDTree
# chậu: lấy mảng nhẵn từ mặt da đã ép
q=max((r for r in vong(F) if .7<V[r].mean(0)[1]<.95),key=len)
zq=np.load('quan.npz');_,ix,iv=np.unique(np.round(zq['V'],5),axis=0,return_index=True,return_inverse=True);Pm=zq['V'][ix];G=iv.ravel()[zq['F']];G=G[(G[:,0]!=G[:,1])&(G[:,1]!=G[:,2])&(G[:,0]!=G[:,2])]
fq=np.cross(Pm[G[:,1]]-Pm[G[:,0]],Pm[G[:,2]]-Pm[G[:,0]]);G=G if (fq*(Pm[G].mean(1)-[0,.88,0])).sum()>0 else G[:,::-1]
m=trimesh.Trimesh(V,F,process=False);u=np.unique(G);d,tri=trimesh.proximity.closest_point(m,Pm[u])[::2] if False else (None,None)
cp,dist,tid=trimesh.proximity.closest_point(m,Pm[u])
# điểm gần nhất nằm trên mép lỗ
md=[];qv=V[q+[q[0]]];a,b_=qv[:-1],qv[1:]
t=np.clip(((cp[:,None]-a)*(b_-a)).sum(2)/((b_-a)**2).sum(1),0,1);dm=np.linalg.norm(cp[:,None]-a-t[...,None]*(b_-a),axis=2).min(1)
tr=np.zeros(len(Pm),bool);tr[u]=(dm<1e-4)&(np.linalg.norm(Pm[u]-cp,axis=1)>.0)
u2,G2=np.unique(G,return_inverse=True);G2=G2.reshape(-1,3);X=Pm[u];Dm=cp-X;chac=(~tr[u])&(np.linalg.norm(Dm,axis=1)<.05)
vien=np.zeros(len(u),bool);vien[[i for r_ in vong(G2) for i in r_]]=True
for lan in range(3):   # độ dời lan đều từ quanh lỗ vào trong
    Kc=lap(G2,len(u)).tocsr();td=~chac;i=np.flatnonzero(td);cc=np.flatnonzero(~td);Dn=Dm.copy();AA=Kc[i][:,i].tocsc()+1e-9*sp.eye(len(i))
    for k in range(3):Dn[i,k]=spsolve(AA.tocsc(),-(Kc[i][:,cc]@Dm[cc,k]))
    break
Pm=Pm.copy();Pm[u]=X+Dn
cp2,_,_=trimesh.proximity.closest_point(m,Pm[u]);t=np.clip(((cp2[:,None]-a)*(b_-a)).sum(2)/((b_-a)**2).sum(1),0,1);dm=np.linalg.norm(cp2[:,None]-a-t[...,None]*(b_-a),axis=2).min(1);tr[:]=False;tr[u]=(dm<1e-4)&(np.linalg.norm(Pm[u]-cp2,axis=1)>.004)
G=G[tr[G].all(1)];e=np.r_[G[:,:2],G[:,1:]];_,l=connected_components(sp.coo_matrix((np.ones(len(e)),e.T),(len(Pm),)*2));G=G[l[G[:,0]]==np.bincount(l[G[:,0]]).argmax()]
# bỏ tam giác lẻ ở mép cho vòng mép đơn
for _ in range(3):
    e=np.sort(np.r_[G[:,:2],G[:,1:],G[:,[0,2]]],1);_,iv,cn=np.unique(e,axis=0,return_inverse=True,return_counts=True);lẻ=(cn[iv.ravel()].reshape(3,-1)==1).sum(0)>=2;G=G[~lẻ]
Vp,G=gon(Pm,G);R=vong(G);print('mảng chậu',len(G),[len(x) for x in R]);rp=max(R,key=len)
n1=len(V);V,F,td=noi(V,F,q,Vp,G,rp,1)
tr_=nong(F,len(V),td,4)&(V[:,2]>.015)&(V[:,1]>.80);V=cang(V,F,tr_,2)
# vuốt nhẹ cả mảng, giữ thể tích (Taubin)
mg=np.zeros(len(V));mg[n1:]=1;Lm=sp.eye(len(V))-lap(F,len(V))
for _ in range(1):mg=np.maximum(mg,Lm@mg)
for _ in range(4):V=V+.6*mg[:,None]*(Lm@V-V);V=V-.61*mg[:,None]*(Lm@V-V)
V,F=gon(V,F);print('còn vòng',[(len(r),V[r].mean(0).round(2).tolist()) for r in vong(F)])
np.savez('than.npz',V=V,F=F)
# bàn tay của mình
A=da_khoi();P=A['position'][:,:3]/32767*2.;Ig=A['index'].reshape(-1,3).astype(int);nb=int(np.argmax(A['_co'][:,0]>127));f=Ig[(Ig<nb).all(1)]
_,l=connected_components(sp.coo_matrix((np.ones(3*len(f)),(np.r_[f[:,0],f[:,1],f[:,2]],np.r_[f[:,1],f[:,2],f[:,0]])),shape=(len(P),)*2),False)
v2,f2=trimesh.remesh.subdivide_loop(V,F,iterations=1);Vb,Fb=v2[:len(V)],F.copy();Vn,Fn=v2,f2
cao=Vn[:,1]+.7*Vn[:,2];hh=np.where((cao>1.50)&(np.abs(Vn[:,0])<.14),.0030,.0060);hh=np.where(Vn[:,1]<.10,.0045,hh)
ft=np.flatnonzero((cao>1.49)&(np.abs(Vn[:,0])<.15)).astype('i4');print('đầu',len(ft));Vb,Fb=gpytoolbox.remesh_botsch(Vn,Fn.astype('i4'),5,.0056,True,ft);print(len(Fb));Vb,Fb=fs.simplify(Vb.astype('f4'),Fb.astype('i4'),target_count=min(len(Fb)-2,190000));Vb=Vb.astype(float);Vb,Fb=gon(Vb,Fb.astype(int));print('chia lưới đều',len(Vb),len(Fb),[len(r) for r in vong(Fb)]);n2=np.zeros_like(v2);fx=np.cross(v2[f2[:,1]]-v2[f2[:,0]],v2[f2[:,2]]-v2[f2[:,0]]);[np.add.at(n2,f2[:,k],fx) for k in range(3)];n2/=np.linalg.norm(n2,axis=1)[:,None]+1e-15;np.savez('min.npz',V=v2,N=n2);nhan=[(len(Vb))]
for x,k in ((1,'.L'),(-1,'.R')):
    ct=D['wrist'+k];u=dv(ct-D['lowerarm01'+k]);w=np.argmin(np.linalg.norm(P[:nb]-D['finger3-1'+k],axis=1));fh=f[l[f[:,0]]==l[w]];Vh,Fh=gon(P,fh)
    near=lambda V_:np.linalg.norm(V_-ct,axis=1)<.35
    a1=-.0165;a2=-.0115   # cắt cẳng tay trước cổ tay, bàn tay sau cổ tay
    g1=np.where(near(Vb)&(Vb[:,0]*x>.25),(Vb-ct)@u-a1,-1.);Vb,Fb=cat(Vb,Fb,g1);e=np.r_[Fb[:,:2],Fb[:,1:]];_,lb=connected_components(sp.coo_matrix((np.ones(len(e)),e.T),(len(Vb),)*2));Fb=Fb[lb[Fb[:,0]]==np.bincount(lb).argmax()];Vb,Fb=gon(Vb,Fb)
    Vh,Fh=cat(Vh,Fh,a2-(Vh-ct)@u);e=np.r_[Fh[:,:2],Fh[:,1:]];_,lh=connected_components(sp.coo_matrix((np.ones(len(e)),e.T),(len(Vh),)*2));Fh=Fh[lh[Fh[:,0]]==np.bincount(lh).argmax()];Vh,Fh=gon(Vh,Fh);print('tay',len(Fh))
    q_,h=fs.simplify(Vh.astype('f4'),Fh.astype('i4'),target_count=22000);Vh,Fh=gon(q_.astype(float),h.astype(int))
    def vm(V_,F_,at): return max((r for r in vong(F_) if abs(((V_[r]-ct)@u).mean()-at)<.006 and np.linalg.norm(V_[r].mean(0)-ct)<.08),key=len)
    r1=vm(Vb,Fb,a1);r2=vm(Vh,Fh,a2);c1,c2=Vb[r1]-Vb[r1].mean(0),Vh[r2]-Vh[r2].mean(0);print('cổ tay: vòng',len(r1),len(r2),'bán kính',np.linalg.norm(c1,axis=1).mean().round(4),np.linalg.norm(c2,axis=1).mean().round(4))
    # nắn hai đầu về cùng tâm, cùng cỡ quanh cổ tay rồi mới khâu
    ex=np.cross(u,[0,0,1.]);ex/=np.linalg.norm(ex);ey=np.cross(u,ex);B_=np.c_[ex,ey]
    def lat(R):
        Y=(R-ct)@B_;g=np.linalg.norm(np.roll(Y,-1,0)-Y,axis=1)+np.linalg.norm(Y-np.roll(Y,1,0),axis=1);c=(Y*g[:,None]).sum(0)/g.sum();Z=Y-c;return c,(Z*g[:,None]).T@Z/g.sum()
    ca,Ca=lat(Vb[r1]);cb,Cb=lat(Vh[r2]);cm,Cm=(ca+cb)/2,.5*Ca+.5*Cb
    cb_=lambda C,D_:(lambda w,Q:Q@np.diag(w**.5)@Q.T)(*np.linalg.eigh(D_))@(lambda w,Q:Q@np.diag(w**-.5)@Q.T)(*np.linalg.eigh(C))
    def nan_(X,c,C,at,dai):
        s=(X-ct)@u;t=np.clip(1-np.abs(s-at)/dai,0,1);t=(t*t*(3-2*t)*(np.linalg.norm(X-ct,axis=1)<.16))[:,None];Y=(X-ct)@B_;Y2=(Y-c)@cb_(C,Cm).T+cm;return X+t*((Y2-Y)@B_.T)
    Vb=nan_(Vb,ca,Ca,a1,.10);Vh=nan_(Vh,cb,Cb,a2,.040)
    n1=len(Vb);V_=np.r_[Vb,Vh];T=khau(V_,r1,[y+n1 for y in r2]);F_=np.r_[Fb,Fh+n1,T]
    # dải khâu dài: chia đều rồi vuốt
    lo=np.isin(np.arange(len(F_)),np.arange(len(F_)-len(T),len(F_)))
    for _ in range(4):
        e=np.sort(np.r_[F_[:,:2],F_[:,1:],F_[:,[0,2]]],1);ue,iv,cn=np.unique(e,axis=0,return_inverse=True,return_counts=True);iv=iv.ravel().reshape(3,-1).T;ch=np.zeros(len(ue),bool);ch[iv[lo].ravel()]=True;ch&=np.linalg.norm(V_[ue[:,0]]-V_[ue[:,1]],axis=1)>.005
        if not ch.any():break
        mid=np.full(len(ue),-1);mid[ch]=len(V_)+np.arange(ch.sum());V_=np.r_[V_,V_[ue[ch]].mean(1)];O=[];lo2=[]
        for (a,b,c_),(X1,Y1,W1),q0 in zip(F_.tolist(),mid[iv].tolist(),lo.tolist()):
            m_=(X1>=0)+(Y1>=0)+(W1>=0)
            if m_==0:t_=[(a,b,c_)]
            elif m_==3:t_=[(a,X1,W1),(X1,b,Y1),(W1,Y1,c_),(X1,Y1,W1)]
            elif m_==1:t_=[(a,X1,c_),(X1,b,c_)] if X1>=0 else [(a,b,Y1),(a,Y1,c_)] if Y1>=0 else [(a,b,W1),(W1,b,c_)]
            else:t_=[(a,b,Y1),(a,Y1,W1),(W1,Y1,c_)] if X1<0 else [(a,X1,W1),(X1,b,c_),(X1,c_,W1)] if Y1<0 else [(X1,b,Y1),(a,X1,Y1),(a,Y1,c_)]
            O+=t_;lo2+=[q0]*len(t_)
        F_=np.array(O);lo=np.array(lo2)
    s_=(V_-ct)@u;td=(s_>a1-.007)&(s_<a2+.007)&(np.linalg.norm(V_-ct,axis=1)<.07);td[F_[lo].ravel()]=True;V_=cang(V_,F_,td,2);Vb,Fb=V_,F_
print('còn vòng',[(len(r),Vb[r].mean(0).round(2).tolist()) for r in vong(Fb)],len(Vb),len(Fb))
# mắt: hai cầu trơn của mình, đặt lại vào hốc mắt mới
mat=np.unique(Ig[(Ig>=nb).all(1)&(np.arange(len(Ig))>=A['dau'][0,0]//3)]);g=np.where((np.abs(Vb[:,0])<.14)&(Vb[:,1]>1.40),Vb[:,1]+.7*Vb[:,2]-1.515,-1.);g[np.abs(g)<4e-4]=0   # cắt thẳng một đường quanh cổ để lớp cơ ghép đầu cho gọn
a_=cat(Vb,Fb,g);b_=cat(Vb,Fb,-g);Vc=np.r_[a_[0],b_[0]];Fc=np.r_[a_[1],b_[1]+len(a_[0])];_,i_,j_=np.unique(np.round(Vc,8),axis=0,return_index=True,return_inverse=True);Vb=Vc[i_];Fb=j_.ravel()[Fc];Fb=Fb[(Fb[:,0]!=Fb[:,1])&(Fb[:,1]!=Fb[:,2])&(Fb[:,0]!=Fb[:,2])];print('sau cắt cổ, còn vòng',len(vong(Fb)),len(Fb));np.savez('ghep.npz',V=Vb,F=Fb);
