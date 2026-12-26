"""Bàn tay của lớp da: chia mịn, nặn khớp, gân mu tay, chỉ tay, nếp gấp ngón; rồi giảm lưới. Bàn chân lấy nguyên."""
import sys; from truc_tay import *; import trimesh, fast_simplification as fs; from scipy.spatial import cKDTree
sys.path.insert(0,GOC+'/dung-hinh'); from tam_xoay import tam_xoay
bs=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); g=lambda d,r:np.exp(-(d/r)**2); LAT=np.array([-1.,1,1])
ct=lambda P:(np.abs(P[:,0])-.473)*.508-(P[:,1]-1.068)*.480+(P[:,2]-.173)*.716
def phap(P,I):
    N=np.zeros_like(P); f=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]); [np.add.at(N,I[:,a],f) for a in range(3)]; return N/(np.linalg.norm(N,axis=1)[:,None]+1e-15)
def chia(P,I,A):
    q=np.c_[P,A]; q=np.c_[q,np.zeros((len(q),-q.shape[1]%3))]; o=[]
    for a in range(0,q.shape[1],3): v,f=trimesh.remesh.subdivide_loop(q[:,a:a+3],I,1); o.append(v)
    o=np.concatenate(o,1); return o[:,:3],f,o[:,3:3+A.shape[1]]
def doan(P,D):
    """Khoảng cách tới đường gấp khúc và vị trí dọc đường."""
    b=np.full(len(P),9.); s=np.zeros(len(P)); n=len(D)-1
    for i,(a,c) in enumerate(zip(D,D[1:])): t=np.clip((P-a)@(c-a)/((c-a)@(c-a)),0,1); d=np.linalg.norm(P-a-t[:,None]*(c-a),axis=1); m=d<b; b[m]=d[m]; s[m]=(i+t[m])/n
    return b,s
def nan(P,N,H,tip):
    f,k,n=truc(H); w=H['wrist.L']; J=lambda i,q:H[f'finger{i}-{q}.L']; O=np.zeros(len(P)); long=N@n; mu=bs(.1,.6,-long); lg=bs(.0,.5,long); W3=np.linalg.norm(J(3,1)-w)
    X=np.stack([(P-w)@f/W3,(P-w)@k/.028,(P-w)@n],1); ban=bs(1.35,1.05,X[:,0])
    for i in range(1,6):
        c=[J(i,1),J(i,2),J(i,3),tip[i]]; ax=k if i>1 else n   # trục gập
        for q in(1,2):
            d=U(U(c[q]-c[q-1])+U(c[q+1]-c[q])); s=(P-c[q])@d; r=np.linalg.norm(P-c[q]-s[:,None]*d,axis=1); gan=bs(.0165,.0135,r)*bs(.02,.012,np.abs(s)); l=U(np.cross(d,U(np.cross(d,ax)*-1))) ; ph=np.cross(ax-d*(ax@d),d); ph=U(ph); ph=ph*np.sign(ph@(U(c[q+1]-c[q])-U(c[q]-c[q-1]))+1e-9); z=N@ph   # ph: phía gập vào
            tr=bs(.0,.55,z); sau=bs(.1,.6,-z); O+=gan*tr*(-.00065*g(s,.0011)+(.0006*g(np.abs(s)-.008,.005)))
            if i>1 or q==2: O+=gan*sau*(.0006*g(s,.006)-(.00034 if q==1 else .00022)*(g(s+.0034,.0009)+g(s,.0009)+g(s-.0034,.0009)))
        d=U(c[1]-c[0])
        if i>1: s=(P-c[0])@d-.43*np.linalg.norm(c[1]-c[0]); r=np.linalg.norm(P-c[0]-((P-c[0])@d)[:,None]*d,axis=1); O+=-.0006*g(s,.0012)*lg*bs(.017,.013,r)
        e=U(c[3]-c[2]); s=(P-c[3])@e; r=np.linalg.norm(P-c[3]+e*.009,axis=1); O+=.0007*g(r,.009)*bs(.1,.7,N@(n if i>1 else -k*0+U(np.cross(n,e)*0+n)))   # đệm đầu ngón
        if i>1:
            r=np.linalg.norm(P-(c[0]-n*.012),axis=1); O+=.0016*g(r,.0075)*mu
            a=w+f*.012+(c[0]-w)@k*k*.35; dd,s=doan(P-((P-w)@n)[:,None]*n,[a-((a-w)@n)*n,c[0]-((c[0]-w)@n)*n]); O+=.0008*g(dd,.0021)*mu*bs(.05,.35,s)*bs(1.02,.85,s)
            if i<5: m=(c[0]+J(i+1,1))/2-n*.010+f*.002; O-=.0011*g(np.linalg.norm(P-m,axis=1),.0055)*mu
    # khối ô mô cái, ô mô út, lòng tay lõm
    c1,c2,c5=J(1,1),J(1,2),J(5,1); d,s=doan(P,[c1+n*.008,c2+n*.006]); O+=.0026*g(d,.017)*lg; d,s=doan(P,[w+f*.022-k*.022+n*.01,c5-f*.012+n*.008]); O+=.0020*g(d,.013)*lg
    m=w+f*W3*.62+k*.002+n*.012; O-=.0016*g(np.linalg.norm(P-m,axis=1),.016)*lg
    # chỉ tay: sinh đạo, trí đạo, tâm đạo (toạ độ dọc, ngang)
    v5=(J(5,1)-w)@k/.028; v2=(J(2,1)-w)@k/.028
    for D,dep in(([(.90,v2+.42),(.74,v2-.10),(.52,v2-.42),(.30,v2-.52),(.13,v2-.45)],.0009),([(.90,v2+.42),(.80,v2-.2),(.70,v2-.9),(.58,v5+.25)],.0007),([(.82,v5-.42),(.84,v5+.4),(.90,v2-.8),(1.03,v2-.45)],.0008)):
        t=np.linspace(0,1,24); from scipy.interpolate import CubicSpline; D=np.array(D); D=CubicSpline(np.linspace(0,1,len(D)),D)(t); D3=np.c_[D[:,0]*W3,D[:,1]*.028,np.zeros(24)]; q=np.c_[X[:,0]*W3,X[:,1]*.028,np.zeros(len(P))]; d,s=doan(q,D3); O-=dep*g(d,.0014)*lg*bs(-.02,.15,s)*bs(1.02,.8,s)
    for a in(-.002,.004): s=(P-w)@f-a; O-=.0005*g(s+.006*((P-w)@k/.03)**2,.0011)*lg*(np.linalg.norm(P-w,axis=1)<.045)   # nếp cổ tay
    return P+N*O[:,None]
def lam(tam=26000):
    M,j=glb(); H,nm=khung(j); z=np.load('tay_goc.npz'); P,T,W=z['P'],z['T'],z['W']; L=np.array([b.endswith('.L') for b in nm]); doi=[nm.index(b[:-1]+'R') if b.endswith('.L') else nm.index(b[:-1]+'L') if b.endswith('.R') else i for i,b in enumerate(nm)]
    t=ct(P); kt=(P[:,1]>.6)&(P[:,0]>.3); K=T[(kt&(t>-.066))[T].all(1)]; u=np.unique(K); s=np.zeros(len(P),int); s[u]=np.arange(len(u)); p,i=P[u],s[K]; w=W[u]; C=tam_xoay(p,i,w)
    cot=np.flatnonzero(w.max(0)>0); A=np.c_[w[:,cot],C-p]
    p,i,A=chia(p,i,A); i1=i; p,i,A=chia(p,i,A)
    tip={}
    for a in range(1,6): b=f'finger{a}-3.L'; x=A[:,list(cot).index(nm.index(b))]>.6; q=p[x]; e=U(q.mean(0)-H[b]); tip[a]=H[b]+e*((q-H[b])@e).max()
    p0=p; p=nan(p,phap(p,i),H,tip); n1_=i1.max()+1; q=p[:n1_]; f=i1; N=phap(p,i); h,k=cKDTree(p).query(q,k=3); r=1/(h+1e-5); r/=r.sum(1)[:,None]; B=(A[k]*r[...,None]).sum(1); Nq=(N[k]*r[...,None]).sum(1); Nq/=np.linalg.norm(Nq,axis=1)[:,None]
    Wq=np.zeros((len(q),W.shape[1])); Wq[:,cot]=B[:,:len(cot)].clip(0); Cq=B[:,len(cot):]
    # bàn chân
    kc=(P[:,1]<.30); K=T[kc[T].all(1)]; u=np.unique(K); s[u]=np.arange(len(u)); pc,ic,wc=P[u],s[K],W[u]; cc=tam_xoay(pc,ic,wc)-pc
    n1=len(q); R=dict(P=np.r_[q,q*LAT,pc],N=np.r_[Nq,Nq*LAT,phap(P,T)[u]],I=np.r_[f,f[:,::-1]+n1,ic+2*n1],W=np.r_[Wq,Wq[:,doi],wc],C=np.r_[Cq,Cq*LAT,cc]); R['W']/=R['W'].sum(1)[:,None]; np.savez('tay_da.npz',**R); print(n1,len(f),len(pc)); return R,H
if __name__=='__main__':
    lam()
