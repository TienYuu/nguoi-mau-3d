"""Gắn xương, cơ, độ thoáng cho lớp da và đầu; ghi da.bin."""
import sys; from ham import *; sys.path.insert(0,GOC+'/dung-hinh'); from than import che_khuat
z=np.load('muot_luoi.npz'); P,I,N,nd,nt=z['P'],z['I'],z['N'].copy(),int(z['nd']),int(z['nt']); T,Cc=M['than'],M['co']; nk=nd+nt; Pd,Kd,Ndd=P[nk:],I[(I>=nk).all(1)]-nk,N[nk:]; I=I[(I<nk).all(1)]; P=P[:nk]; N=N[:nk]
Id=I[(I<nd).all(1)]; W,C,na=gan(P[:nd],P[:nd],Id,'da',4)
# dốc cầu vai: cổ đứng yên còn vai nhô lên khi giơ tay, nên trải trọng số thật thoải, kẻo da gãy thành bậc
def trai(P,I,W,C,lan=160):
    a=np.abs(P[:,0]); m=bs(.035,.065,a)*bs(.215,.165,a)*bs(1.33,1.37,P[:,1])*bs(1.53,1.49,P[:,1]); q=np.flatnonzero(m>0); s=np.full(len(P),-1); s[q]=np.arange(len(q)); i=s[I]; i=i[(i>=0).all(1)]; L=lap(i,len(q)); m=m[q][:,None]; X=np.c_[W[q],C[q]-P[q]]
    for _ in range(lan): X=X+.5*m*(L@X-X)
    W,C=W.copy(),C.copy(); W[q]=X[:,:NB]/X[:,:NB].sum(1)[:,None]; C[q]=X[:,NB:]+P[q]; return W,C
W,C=trai(P[:nd],Id,W,C)
# bàn tay
u=z['tay']; T=np.load('tay_da.npz'); Wt=T['W'][u]; w=z['wt'][:,None]; h,j=cKDTree(P[:nd]).query(P[nd:]); N[nd:]=T['N'][u]*(1-w)+N[j]*w; W=np.r_[W,Wt*(1-w)+W[j]*w]; C=np.r_[C,T['C'][u]*(1-w)+(C[j]-P[j])*w+P[nd:]]; na=np.r_[na,0*(1-w[:,0])+na[j]*w[:,0]]
# khối cơ dưới da: phần của từng cơ, độ dời khi cơ phồng
import json as J_; b=open(GOC+'/model/nguoi-mau.glb','rb').read(); n_=struct.unpack('<I',b[12:16])[0]; j_=J_.loads(b[20:20+n_]); d_=b[28+n_:]; a=j_['accessors'][[m for m in j_['meshes'] if m['name']=='co'][0]['primitives'][0]['attributes']['_PHONG']]; v=j_['bufferViews'][a['bufferView']]; dt={5120:'i1',5122:'<i2'}[a['componentType']]; st=v.get('byteStride') or np.dtype(dt).itemsize*3
F=np.lib.stride_tricks.as_strided(np.frombuffer(d_,dt,offset=v.get('byteOffset',0)+a.get('byteOffset',0)),(a['count'],3),(st,np.dtype(dt).itemsize))/(127. if dt=='i1' else 32767.)
h,q=cKDTree(Cc['P']).query(P,k=10); w=bs(.024,.007,h)/(h+.003)**2; tr=bs(.024,.007,h[:,0]); w/=w.sum(1)[:,None]+1e-9; gn=Cc['CO'][q,1]/255; A=np.zeros((len(P),256),'f4'); ii=np.arange(len(P))
for k in range(10): np.add.at(A,(ii,Cc['CO'][q[:,k],0].astype(int)),w[:,k]*tr*(1-.35*gn[:,k]))
V=(F[q]*w[...,None]).sum(1)*tr[:,None]; L=lap(I,len(P))
for k in range(10):
    V=.5*V+.5*(L@V)
    if k<7: A=.5*A+.5*(L@A)

c4=np.argsort(-A,1)[:,:4]; a4=np.take_along_axis(A,c4,1); print('phồng tối đa (mm/đơn vị)',np.linalg.norm(V,axis=1).max()*60)
# đầu: chia nhỏ từng mảng, vát nhẹ cạnh
def chia(p,t,n=10):
    g=np.array([(a,b,n-a-b) for a in range(n+1) for b in range(n+1-a)])/n; x={tuple(np.round(k*n).astype(int)):i for i,k in enumerate(g)}; f=[]
    for a in range(n):
        for b in range(n-a):
            c=n-a-b; f.append((x[a+1,b,c-1],x[a,b+1,c-1],x[a,b,c])); 
            if c>=2: f.append((x[a+1,b,c-1],x[a+1,b+1,c-2],x[a,b+1,c-1]))
    q=np.einsum('gk,tkd->tgd',g,p[t]).reshape(-1,3); f=(np.array(f)[None]+np.arange(len(t))[:,None,None]*len(g)).reshape(-1,3); _,ix,iv=np.unique(np.round(q,6),axis=0,return_index=True,return_inverse=True); return q[ix],iv.ravel()[f]
# đầu liền cổ (lớp da) rồi đầu rời (lớp cơ): cứng theo xương đầu, cổ uốn dần theo thân
nb=len(P); R,Q,Nr=z['R'],z['Q'],z['Nr']; n1,n2=len(Pd),len(R); n=n1+n2
Wn,Cn,nn_=gan(Pd,Pd,Kd,'da',4); tp=Pd[:,1]+.7*Pd[:,2]; t=bs(1.502,1.548,tp); hd,jd=cKDTree(P[:nd]).query(Pd); g=bs(1.520,1.504,tp)[:,None]; Wn=Wn*(1-g)+W[jd]*g; Cn=Cn*(1-g)+(C[jd]-P[jd]+Pd)*g; nn_=nn_*(1-g[:,0])+na[jd]*g[:,0]
E1=np.zeros((1,NB)); E1[0,25]=1; Wn=Wn*(1-t[:,None])+E1*t[:,None]; Vn=V[jd]*g; An=A[jd]*g; cn=np.argsort(-An,1)[:,:4]; an=np.take_along_axis(An,cn,1)
P=np.r_[P,Pd,R]; N=np.r_[N,Ndd,Nr]; I=np.r_[I,Kd+nb,Q+nb+n1]; W=np.r_[W,Wn,np.repeat(E1,n2,0)]; C=np.r_[C,Cn,R]; na=np.r_[na,nn_,np.zeros(n2)]; c4=np.r_[c4,cn,np.zeros((n2,4),int)]; a4=np.r_[a4,an,np.zeros((n2,4))]; V=np.r_[V,Vn,np.zeros((n2,3))]
N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
ns=nb+n1; Is=I[(I<ns).all(1)]; sang=np.r_[che_khuat(P[:ns],N[:ns],P[:ns],Is,so=64,tam=.10),che_khuat(R,Nr,R,Q,so=48,tam=.10)]; ta=P[:ns,1]+.7*P[:ns,2]; ii=np.arange(ns); co_=(P[:ns,1]>1.40)&(np.abs(P[:ns,0])<.10); ho=co_&(((ii<nb)&(ta>1.484))|((ii>=nb)&(ta<1.528))); tot=np.flatnonzero(co_&~ho); hh_,jj=cKDTree(P[tot]).query(P[:ns][ho],k=6); ww=1/(hh_+.002); sang[:ns][ho]=(sang[tot[jj]]*ww).sum(1)/ww.sum(1)   # chỗ hai lưới gối nhau không tự che nhau
l=lap(I,len(P)); sang=.5*sang+.5*(l@sang); np.savez('da_x.npz',P=P,I=I,nb=nb,sang=sang)
j=np.argsort(-W,1)[:,:8]; w=np.take_along_axis(W,j,1); w/=w.sum(1)[:,None]; w=np.round(w*255).astype(int); w[:,0]+=255-w.sum(1); i16=lambda a:np.round(np.clip(a/2,-1,1)*32767).astype('<i2'); o4=lambda a:np.c_[a,np.zeros((len(a),4-a.shape[1]),a.dtype)]; vm=np.abs(V).max(); print('V',vm)
la=np.r_[np.zeros(nb),np.ones(n)]; u8=lambda a:np.round(a).clip(0,255).astype('u1')
kh=[('position',o4(i16(P)),4,1),('normal',o4(np.round(N*127).astype('i1')),4,1),('_tam',o4(i16(C)),4,1),('skinIndex',j[:,:4].astype('u1'),4,0),('_xuong',j[:,4:].astype('u1'),4,0),('skinWeight',w[:,:4].astype('u1'),4,1),('_nang',w[:,4:].astype('u1'),4,0),('_co',u8(np.c_[la*255,np.zeros(len(P)),sang*255,na]),4,0),('_chu',c4.astype('u1'),4,0),('_phan',u8(a4*255),4,1),('_day',o4(np.round(V.clip(-1,1)*32767).astype('<i2')),4,1),('index',I.reshape(-1).astype('<u4'),1,0),('dau',np.array([(I<ns).all(1).sum()*3],'<u4'),1,0)]
dd=[];th=b''
for a_,b_,k,nm in kh: dd.append(dict(ten=a_,kieu=b_.dtype.str[1:],so=int(b_.size),k=k,nm=nm,o=len(th))); th+=np.ascontiguousarray(b_).tobytes(); th+=b'\0'*(-len(th)%4)
q=json.dumps(dd,separators=(',',':')).encode(); q+=b' '*(-(len(q)+4)%4); import gzip; open(GOC+'/dung-hinh/lop-da/da-khoi.bin','wb').write(gzip.compress(struct.pack('<I',len(q))+q+th,9,mtime=0)); print(len(P),len(I),len(th)//1024,'KB')
