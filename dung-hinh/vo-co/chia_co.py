"""Vỏ cơ, bước 2: chia mặt ngoài của người mẫu (lớp da) thành từng cơ nằm khít nhau, có rãnh, gân và chiều thớ. Ghi vo.npz.

Mỗi điểm trên mặt thuộc về cơ gần nó nhất, nên không còn lỗ hở. Lưới được cắt đúng theo đường ranh giữa hai cơ."""
import os,sys,pickle,re,time,numpy as np,trimesh
from scipy import sparse as sp
from scipy.sparse.linalg import spsolve
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
T0=time.time(); bs=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,HERE+'/..',HERE+'/../lop-da']
from doc_da import HERE,KHOI,doc_da,tep
V,F,N,nb,nh,ne,_=doc_da()   # thân, rồi bàn tay bàn chân, rồi đầu, cuối cùng là mắt
co=[x for x in pickle.load(open('co.pkl','rb')) if not x['sau']]; xt=pickle.load(open('xt.pkl','rb'))
def ke(I,n):
    a=np.r_[I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]; A=sp.coo_matrix((np.ones(2*len(a)),(np.r_[a[:,0],a[:,1]],np.r_[a[:,1],a[:,0]])),shape=(n,n)).tocsr(); A.data[:]=1; return sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
def rai(P,I,n,s=0):
    q=np.random.default_rng(s); a=np.linalg.norm(np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]),axis=1); f=q.choice(len(I),n,p=a/a.sum()); r=np.sort(q.random((n,2)),1); b=np.c_[r[:,0],r[:,1]-r[:,0],1-r[:,1]]; return f,b
X=[]
for x in co:
    f,b=rai(x['P'],x['I'],9000); i=x['I'][f]; g=lambda k:(x[k][i]*b).sum(1); m=(x['P'][i]*b[...,None]).sum(1); X.append(dict(ten=x['ten'],p=m,t=g('t'),gan=g('gan'),lop=x['lop'],tam=x['tam'],cay=cKDTree(m)))
f,b=rai(xt['P'],xt['I'],250000); m=(xt['P'][xt['I'][f]]*b[...,None]).sum(1); m=m[(m[:,1]<1.47)]; X.append(dict(ten='xuong',p=m,t=0*m[:,0],gan=0*m[:,0]+1,lop=1,tam=True,cay=cKDTree(m)))
# cơ mặt: lấy từ mô hình giải phẫu, dời về đúng mắt, mũi, miệng, cằm của đầu này
import giai_phau_nguon as gn
CM=('frontalis','temporalis','superficial part of masseter','deep part of masseter','orbicularis','zygomaticus','levator labii','depressor','mentalis','nasalis','procerus','risorius')
for d in gn.doc():
    if not any(k in d['name'] for k in CM): continue
    p=d['P'].copy(); p[:,1]=np.interp(p[:,1],[1.45,1.50,1.536,1.556,1.596,1.65,1.71],[1.462,1.510,1.5527,1.572,1.6184,1.662,1.715]); p[:,0]*=.89; p[:,2]=p[:,2]*1.02-.014
    f,b=rai(p,d['I'],9000); i=d['I'][f]; m=(p[i]*b[...,None]).sum(1); c_=(d['C'][i]*b[...,None]).sum(1); n_=d['name'].lower(); sg=-1 if 'right' in n_ else 1; q=m*[sg,1,1]
    if 'temporalis' in n_: tt=np.linalg.norm(q-[.066,1.575,.030],axis=1)
    elif 'frontalis' in n_: tt=q[:,1]
    elif 'orbicularis oculi' in n_: tt=None; S_=np.hypot((q[:,0]-.0266)*.85,q[:,1]-1.6184)
    elif 'oris' in n_ and 'orbic' in n_: tt=None; S_=np.hypot(q[:,0]*.62,q[:,1]-1.5527)
    else: u_=np.linalg.svd(m-m.mean(0),full_matrices=False)[2][0]; tt=(m-m.mean(0))@u_
    X.append(dict(ten='mat '+d['name'],p=m,t=tt if tt is not None else S_,vong=tt is None,gan=np.clip((c_[:,1]/(c_[:,0]+1e-4)-.16)/.6,0,1)*.6,lop=1,tam=False,cay=cKDTree(m),mat=1))
X.append(dict(ten='so',p=np.zeros((1,3)),t=np.zeros(1),gan=np.ones(1),lop=1,tam=True,cay=cKDTree(np.zeros((1,3)))))
X.append(dict(ten='ban',p=np.zeros((1,3)),t=np.zeros(1),gan=np.ones(1),lop=1,tam=True,cay=cKDTree(np.zeros((1,3)))))
X.append(dict(ten='tai',p=np.zeros((1,3)),t=np.zeros(1),gan=np.ones(1),lop=1,tam=True,cay=cKDTree(np.zeros((1,3)))))
X.append(dict(ten='mắt',p=np.zeros((1,3)),t=np.zeros(1),gan=np.ones(1),lop=1,tam=True,cay=cKDTree(np.zeros((1,3)))))
# thân chia nhỏ lưới ở gần đường ranh cho đường ranh mượt, chỗ khác giữ lưới thưa cho nhẹ
def chia2(V,F,gan):
    F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]; e=np.sort(np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1); u,i=np.unique(e,axis=0,return_inverse=True); i=i.ravel(); m=len(F)
    ch=gan[u].any(1); ma=np.where(ch,len(V)+np.cumsum(ch)-1,-1); W=np.r_[V,V[u[ch]].mean(1)]; E=ma[i].reshape(3,m).T; G=[]; k=(E>=0).sum(1)
    f=F[k==0]; G.append(f); f,q=F[k==3],E[k==3]; G+=[np.c_[f[:,0],q[:,0],q[:,2]],np.c_[q[:,0],f[:,1],q[:,1]],np.c_[q[:,2],q[:,1],f[:,2]],q]
    for r in range(3):
        a,b,c=r,(r+1)%3,(r+2)%3
        o=(k==1)&(E[:,a]>=0); f,q=F[o],E[o]; G+=[np.c_[f[:,a],q[:,a],f[:,c]],np.c_[q[:,a],f[:,b],f[:,c]]]   # một cạnh ab bị chia
        o=(k==2)&(E[:,c]<0); f,q=F[o],E[o]; G+=[np.c_[q[:,a],f[:,b],q[:,b]],np.c_[f[:,a],q[:,a],q[:,b]],np.c_[f[:,a],q[:,b],f[:,c]]]   # cạnh ab và bc bị chia
    G=np.concatenate(G); L=ke(G,len(W)); e=np.sort(np.r_[G[:,[0,1]],G[:,[1,2]],G[:,[2,0]]],1); u,k=np.unique(e,axis=0,return_counts=True); g=np.ones((len(W),1)); g[u[k==1].ravel()]=0
    for _ in range(3): W=W+.5*g*(L@W-W); W=W-.52*g*(L@W-W)
    return W,G
K=len(X); CAP=.045
PHAT={'xuong':.0035,'Linea alba':0,'omohyoid':.02,'scalenus':.006,'levator':.006,'thoracolumbar':.03,'serratus':.05}
PHAT['Linea alba']=.0035
from doc import doc_co_tay
i_=lambda q:[x['ten'] for x in X].index(q)
def lui(V,F):
    """đưa mỗi điểm của dáng mới về chỗ tương ứng trên dáng cũ, nơi có các khối cơ"""
    A0=tep(KHOI); Pm=np.load(HERE+'/../dang-nguoi/cho-cu.npz')['P']/32767*2.; P0,N0=A0['position'][:len(Pm),:3]/32767*2.,A0['normal'][:len(Pm),:3]/127.; f=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V); [np.add.at(N,F[:,k],f) for k in range(3)]; N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
    h,j=cKDTree(Pm).query(V,k=12,workers=4); w=np.where((N0[j]*N[:,None]).sum(2)>.3,1,1e-4)/(h+.002)**2; w/=w.sum(1)[:,None]; d=((P0-Pm)[j]*w[...,None]).sum(1)
    t=bs(.0006,.003,cKDTree(P0).query(V,workers=4)[0])*(1-bs(1.42,1.47,V[:,1]+.7*V[:,2])*(np.abs(V[:,0])<.16)); d*=t[:,None]; L=ke(F,len(V))
    for _ in range(25): d=.4*d+.6*(L@d)
    return V+d
def chia_nhan(V,F,nh,ne,lan,it):
    """Mỗi đỉnh thuộc cơ nào. D: khoảng cách tới từng cơ, đã cộng phần ưu tiên và làm mượt."""
    V=lui(V,F); D=np.full((len(V),K),CAP,'f4')
    for k,x in enumerate(X):
        lo,hi=x['p'].min(0)-CAP,x['p'].max(0)+CAP; q=np.flatnonzero(((V>lo)&(V<hi)).all(1)); d,_=x['cay'].query(V[q],distance_upper_bound=CAP,workers=4); D[q,k]=np.minimum(d,CAP)+(.0012 if x['lop']>1 else 0)+next((v for n,v in PHAT.items() if n in x['ten']),0)
    L=ke(F,len(V))
    ax=np.abs(V[:,0]); kb=i_('xuong'); D[:,kb]-=(.0022*bs(1.36,1.39,V[:,1])*bs(.030,.045,ax)*bs(.20,.17,ax)*bs(-.02,.0,V[:,2])).astype('f4')
    dau=np.arange(len(V))>=nh; cao=V[:,1]+.7*V[:,2]
    mt=np.array([bool(x.get('mat')) for x in X]); D[:,i_('so')]=np.where(dau,np.where((ax<.03)&(np.abs(V[:,1]-1.5527)<.014)&(V[:,2]>0),1,.0165),CAP)+.05*bs(1.545,1.50,cao); D[:,mt]=np.where(dau[:,None],D[:,mt],CAP)
    than_=~mt; than_[[i_(q) for q in('so','ban','tai','mắt')]]=False; D[np.ix_(dau&(V[:,1]>1.40),than_)]+=(.03*bs(1.535,1.575,V[dau&(V[:,1]>1.40),1]+.35*np.maximum(V[dau&(V[:,1]>1.40),2],0)-.10*np.minimum(V[dau&(V[:,1]>1.40),2],0)))[:,None]
    D[:,i_('tai')]=np.where((ax>.0685)&(V[:,1]>1.583)&(V[:,1]<1.627)&(V[:,2]<.004)&(V[:,2]>-.03),-.1,1)
    D[:,i_('ban')]=1; D[:,i_('mắt')]=1
    gay=np.where(dau&(V[:,1]<1.60),.06*bs(-.015,-.045,V[:,2]),0)[:,None]; D[:,[x['ten']!='so' for x in X]]+=gay; D[:,i_('so')]-=gay[:,0]*.9   # sau gáy là hộp sọ: cơ cổ dừng gọn ở đường nối đầu, bỏ các mẩu cơ sâu
    ta=doc_co_tay(ax,V[:,1],V[:,2]); hand=(ax>.36)&(V[:,1]>.6); D[:,i_('ban')]=np.where(hand,.006-np.clip(ta+.058,-.05,.05)*1.5,1); D[:,i_('ban')]=np.minimum(D[:,i_('ban')],np.where(V[:,1]<.2,.006-(.8*(V[:,2]-.050)-.6*(V[:,1]-.045)+.034)*1.5,1))
    rang=np.abs(((V[:,1]+.55*V[:,2])/.043)%1-.5)*2; vg=bs(1.10,1.14,V[:,1])*bs(1.30,1.27,V[:,1])
    for k,x in enumerate(X):
        if 'xuong'==x['ten']: D[:,k]+=.02*((V[:,2]<-.02)&(V[:,1]>.93)&(V[:,1]<1.33))
    for k,x in enumerate(X):
        if 'Right' in x['ten'] or 'right' in x['ten']: D[:,k]+=np.maximum(V[:,0],0)*2
        elif 'Left' in x['ten'] or 'left' in x['ten']: D[:,k]+=np.maximum(-V[:,0],0)*2
    for _ in range(lan): D=.5*D+.5*(L@D)
    D[ne:]=1; D[ne:,i_('mắt')]=0
    a_=[i_(q+' serratus anterior') for q in('Left','Right')]; D[:,a_]=1; lab=D.argmin(1)
    for sd,a_ in zip(('Left','Right'),a_):   # cơ răng cưa: các ngón ló ra giữa cơ chéo bụng và cơ lưng rộng
        b_,c_=(i_(sd+q) for q in(' external oblique',' latissimus dorsi')); q_=cKDTree(V[lab==c_]).query(V,distance_upper_bound=.12)[0]; q_=np.minimum(q_,.12); D[:,a_]=D[:,b_]+(q_-(-.004+.060*(1-rang)*vg))*.6+.03*(lab==c_)
    lab=D.argmin(1)
    # mảnh vụn nhập vào cơ bên cạnh
    for vong in range(6):
        e=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]; e=e[lab[e[:,0]]==lab[e[:,1]]]; n,c=connected_components(sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(V),)*2),False); sz=np.bincount(c); mx=np.zeros(K); np.maximum.at(mx,lab,sz[c]); nho=((sz[c]<it)|(sz[c]<.12*mx[lab]))&(lab!=i_('mắt'))&(np.array(['serratus' not in x['ten'] for x in X])[lab]|(sz[c]<it*.4))&(lab!=i_('tai')); 
        if not nho.any(): break
        q=np.flatnonzero(nho); D[q,lab[q]]+=.02; lab[q]=D[q].argmin(1)
    return lab,D
def ghep(Vs,Fs):
    ms=trimesh.Trimesh(Vs,Fs,process=False); d=len(Vs)-nb; return np.r_[Vs,V[nb:]],np.r_[Fs,F[(F>=nb).all(1)]+d],np.r_[np.array(ms.vertex_normals),N[nb:]],nh+d,ne+d
# lượt đầu trên lưới thưa để biết đường ranh ở đâu, rồi chia nhỏ quanh đó và làm lại
lab,_=chia_nhan(V,F,nh,ne,8,40); B_=F[(F<nb).all(1)]; e=np.r_[B_[:,[0,1]],B_[:,[1,2]],B_[:,[2,0]]]; e=e[lab[e[:,0]]!=lab[e[:,1]]]; gan_=np.zeros(nb,bool); gan_[e.ravel()]=1
for _ in range(1): gan_[B_[gan_[B_].any(1)].ravel()]=1
Vs,Fs=chia2(V[:nb],B_,gan_); V,F,N,nh,ne=ghep(Vs,Fs); nb=len(Vs); lab,D=chia_nhan(V,F,nh,ne,22,80); print('nhãn',time.time()-T0,len(np.unique(lab)))
# cắt lưới theo ranh giới
goc=lambda t:re.sub(r'(?i)\b(left|right)\b|.*head of|.*part of|\(2\)|medial|lateral|long |short ','',t).strip()
ten=[x['ten'] for x in X]; gc=[goc(t) for t in ten]
e=np.sort(np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]],1); e=np.unique(e,axis=0); e=e[lab[e[:,0]]!=lab[e[:,1]]]; a,b=e.T; gi=D[a,lab[b]]-D[a,lab[a]]; gj=D[b,lab[a]]-D[b,lab[b]]; w=np.clip(gi/(gi+gj+1e-9),.1,.9)[:,None]; C=V[a]*(1-w)+V[b]*w; CN=N[a]*(1-w)+N[b]*w
ix={(int(p),int(q)):k for k,(p,q) in enumerate(e)}; eid=lambda p,q:ix[(p,q) if p<q else (q,p)]
P=[];NN=[];LB=[];khoa={};cat=[]
def dinh(key,l,p,n):
    k=khoa.get((key,l))
    if k is None: k=khoa[(key,l)]=len(P); P.append(p);NN.append(n);LB.append(l);cat.append(key[0]!='v')
    return k
l3=lab[F]; dong=(l3[:,0]==l3[:,1])&(l3[:,1]==l3[:,2]); T=[]
for v in range(len(V)): dinh(('v',v),int(lab[v]),V[v],N[v])
T0_=F[dong]
c=lambda k,l:dinh(('e',k),l,C[k],CN[k])
for f in F[~dong]:
    f=[int(q) for q in f]; l=[int(q) for q in lab[f]]
    if len(set(l))==3:
        m=V[f].mean(0); mn=N[f].mean(0); key=('f',tuple(f))
        for r in range(3):
            p,q,s=f[r],f[(r+1)%3],f[(r+2)%3]; g=dinh(key,l[r],m,mn); A,B=c(eid(p,q),l[r]),c(eid(p,s),l[r]); T+=[(p,A,g),(p,g,B)]
    else:
        r=next(r for r in range(3) if l[(r+1)%3]==l[(r+2)%3]); p,q,s=f[r],f[(r+1)%3],f[(r+2)%3]; x_,y_=eid(p,q),eid(p,s); T+=[(p,c(x_,l[r]),c(y_,l[r]))]; o=l[(r+1)%3]; A,B=c(x_,o),c(y_,o); T+=[(A,q,s),(A,s,B)]
P=np.array(P);NN=np.array(NN);NN/=np.linalg.norm(NN,axis=1)[:,None]+1e-9;LB=np.array(LB);cat=np.array(cat);F2=np.r_[T0_,np.array(T)]
# vuốt đường ranh cho mượt: điểm cắt trung bình với điểm cắt kề
def ranh_manh():
    h=np.array([.35 if gc[lab[i]]==gc[lab[j]] else (.6 if 'xuong' in (ten[lab[i]],ten[lab[j]]) else 1.) for i,j in e]); return h
h_=ranh_manh(); cr=cKDTree(C)
for _ in range(5):
    d,j=cr.query(C,k=14,distance_upper_bound=.0075); ok=np.isfinite(d); ok&=np.sort(np.array([lab[e[:,0]],lab[e[:,1]]]).T,1)[:,None,:][:,0,:1]>=0; jj=np.where(ok,j,np.arange(len(C))[:,None]); sam=(np.sort(lab[e],1)[jj]==np.sort(lab[e],1)[:,None]).all(2); wt=sam*1.; C2=(C[jj]*wt[...,None]).sum(1)/wt.sum(1)[:,None]; C=C2; cr=cKDTree(C)
for (key,l),k in khoa.items():
    if key[0]=='e': P[k]=C[key[1]]
_,mt_=np.unique(np.round(P,7),axis=0,return_inverse=True); mt_=mt_.ravel(); Pm=np.zeros((mt_.max()+1,3)); Pm[mt_]=P; cm=np.zeros(len(Pm),bool); cm[mt_[cat]]=1; Lm=ke(mt_[F2],len(Pm)); dm=cr.query(Pm)[0]; wm=(bs(.007,.003,dm)*~cm)[:,None]
for _ in range(6): Pm=Pm+.6*wm*(Lm@Pm-Pm)
P=Pm[mt_]
# đo tới chính đường ranh (rải điểm dày dọc từng đoạn), không chỉ tới các điểm cắt, để rãnh sâu đều không bị gợn như đường khâu
v_=np.r_[F2[:,[0,1]],F2[:,[1,2]],F2[:,[2,0]]]; _,i_1,k_=np.unique(np.sort(v_,1),axis=0,return_index=True,return_counts=True); v_=v_[i_1[k_==1]]; v_=v_[cat[v_].all(1)]; hs=h_[cr.query(P)[1]]
u_=np.linspace(0,1,7)[:,None]; mau=np.concatenate([P[v_[:,0]]*(1-u)+P[v_[:,1]]*u for u in u_]); hm=np.concatenate([hs[v_[:,0]]*(1-u)+hs[v_[:,1]]*u for u in u_]); d,j=cKDTree(mau).query(P,k=6,workers=4); sau=hm[j].mean(1); d=d[:,0]; d[cat]=0
print('cắt',time.time()-T0,len(P),len(F2))
# thuộc tính theo từng cơ
t=np.zeros(len(P));gan=np.zeros(len(P));xa=np.zeros(len(P));S=np.zeros(len(P)); lf=LB[F2[:,0]]; assert (LB[F2]==lf[:,None]).all()
for k in np.unique(LB):
    q=np.flatnonzero(LB==k); h,j=X[k]['cay'].query(P[q],k=6 if len(X[k]['p'])>6 else [1]); w=1/(h+.002); w/=w.sum(1)[:,None]; xa[q]=h[:,0]; tt=(X[k]['t'][j]*w).sum(1); gg=(X[k]['gan'][j]*w).sum(1); I=F2[lf==k]; s=np.full(len(P),-1); s[q]=np.arange(len(q)); I=s[I]
    if not len(I): continue
    L=ke(I,len(q)); 
    for _ in range(25): tt=.4*tt+.6*(L@tt)
    for _ in range(5): gg=.5*gg+.5*(L@gg)
    t[q]=tt; gan[q]=gg
    if ten[k] in('xuong','so','ban','tai','mắt'): continue
    if X[k].get('vong'): S[q]=tt; continue
    p=P[q]; e1,e2=p[I[:,1]]-p[I[:,0]],p[I[:,2]]-p[I[:,0]]; n=np.cross(e1,e2); A2=np.linalg.norm(n,axis=1)+1e-12; n/=A2[:,None]
    gr=[np.cross(n,p[I[:,(r+2)%3]]-p[I[:,(r+1)%3]])/A2[:,None] for r in range(3)]
    G=sum(gr[r]*tt[I[:,r]][:,None] for r in range(3)); G/=np.linalg.norm(G,axis=1)[:,None]+1e-9; g=np.zeros((len(q),3)); [np.add.at(g,I[:,r],G*A2[:,None]) for r in range(3)]
    for _ in range(30): g=.4*g+.6*(L@g)
    G=g[I].mean(1); G-=n*(G*n).sum(1)[:,None]; G/=np.linalg.norm(G,axis=1)[:,None]+1e-9; H=np.cross(n,G)
    m=len(I); r=np.arange(m); Gx=sp.vstack([sp.coo_matrix((np.concatenate([gr[a][:,ax] for a in range(3)]),(np.tile(r,3),np.concatenate([I[:,a] for a in range(3)]))),shape=(m,len(q))) for ax in range(3)]).tocsr(); W=sp.diags(np.tile(A2,3)*1e6)
    S[q]=spsolve((Gx.T@W@Gx+1e-7*sp.eye(len(q))).tocsc(),Gx.T@W@np.concatenate([H[:,ax] for ax in range(3)]))
print('thớ',time.time()-T0)
rb=np.array([('rectus abdominis' in ten[l]) for l in LB]); vach=np.full(len(P),1.)
a=np.abs(P[:,0]); lech=.010*bs(.0,.07,a)
for y0 in(1.028,1.090,1.155,1.218): vach=np.where(rb,np.minimum(vach,np.abs(P[:,1]-y0-lech-.0025*np.sin(a*160+y0*50))),vach)
gan=np.maximum(gan,.85*bs(.0070,.0015,vach)); vach=np.where(rb,vach,1); gan=np.where(np.array(['serratus' in ten[l] for l in LB]),0,gan)
_,mt_=np.unique(np.round(P,7),axis=0,return_inverse=True); mt_=mt_.ravel(); Lm=ke(mt_[F2],mt_.max()+1); Pm=np.zeros((mt_.max()+1,3)); Pm[mt_]=P; Q=Pm.copy()
for _ in range(14): Q=.5*Q+.5*(Lm@Q)
cong=((Pm-Q)[mt_]*NN).sum(1); bk=LB==i_('ban'); gan=np.where(bk,np.where(P[:,1]<.5,.8,.22)+np.where(P[:,1]<.5,.2,.78)*np.maximum(bs(-.00015,.0005,cong),bs(.0,-.025,np.where(P[:,1]>.6,doc_co_tay(np.abs(P[:,0]),P[:,1],P[:,2]),1))),gan)
kieu=np.zeros(len(P)); [kieu.__setitem__(LB==i_(q),v) for q,v in(('xuong',1),('so',2),('ban',3),('tai',4),('mắt',5))]
np.savez('vo.npz',P=P,N=NN,F=F2,LB=LB,d=d,sau=sau,t=t,gan=gan,xa=xa,S=S,cat=cat,ten=np.array(ten),vach=vach,kieu=kieu)
