"""Cắt may bộ quần áo luyện công cho người mẫu, ghi model/ao-luyen-cong.bin.

Người mẫu đứng dang chéo tay (the_may_ao.mjs). Áo và quần là mặt bao rộng quanh người: hộp thân, ống tay, ống quần hợp lại cho trơn,
cắt ở cổ, gấu, cổ tay, cổ chân, rồi chia lưới tam giác đều để vải uốn được mọi phía. Hình này là hình cắt may, lúc chạy src/cloth.js mới cho vải rũ xuống.
Chạy: python -I dung-hinh/xuat_ao.py   (cần numpy scipy scikit-image gpytoolbox, và node)"""
import gzip,json,struct,subprocess,os
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
from skimage.morphology import convex_hull_image
import gpytoolbox as gp
GOC=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
O=.008; MAT=.027          # ô lưới dựng mặt, cạnh tam giác vải (m)
GAU_AO,LUNG,CO_AO=.765,1.005,1.505   # gấu áo, cạp quần, mép cổ áo (cao, m); cổ áo đứng, trước thấp hơn sau: y + .30 z = CO_AO

# ---- người mẫu ở tư thế cắt may ----
def doc_glb():
    b=open(GOC+'/model/nguoi-mau.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); a=j['accessors'][j['skins'][0]['inverseBindMatrices']]; v=j['bufferViews'][a['bufferView']]
    return struct.unpack('<f',b[28+n+v.get('byteOffset',0)+a.get('byteOffset',0):][:4])[0],[j['nodes'][i]['name'] for i in j['skins'][0]['joints']]
def doc_da():
    b=gzip.decompress(open(GOC+'/model/lop-da.bin','rb').read()); n=struct.unpack('<I',b[:4])[0]; K=dict(i1=np.int8,u1=np.uint8,i2=np.int16,u4=np.uint32); D={}
    for h in json.loads(b[4:4+n]): D[h['ten']]=np.frombuffer(b,K[h['kieu']],h['so'],4+n+h['o']).reshape(-1,h['k'])
    return D
THE=json.loads(subprocess.check_output(['node',GOC+'/dung-hinh/the_may_ao.mjs'])); SIZE,TEN=doc_glb(); SO={t:i for i,t in enumerate(TEN)}; thu=[THE['names'].index(t) for t in TEN]   # thứ tự xương theo tệp người mẫu
REST,AT,TURN=(np.array(THE[k])[thu] for k in ('rest','at','turn')); TURN*=np.where(TURN[:,3:]<0,-1,1)   # cùng dấu để trộn góc đi đường ngắn
def quay(q,v): return v+2*np.cross(q[...,:3],np.cross(q[...,:3],v)+q[...,3:]*v)
DOI=AT-quay(TURN,REST)
D=doc_da(); da=D['position'][:,:3]/32767*SIZE; tam=D['_tam'][:,:3]/32767*SIZE; nda=D['normal'][:,:3]/127.
W=np.concatenate([D['skinWeight']/255.,0*D['_nang']],1); trong=D['_nang'].sum(1,keepdims=True)/255.; W[:,4:]=D['_nang']/255./np.maximum(1-trong,.01); W/=W.sum(1,keepdims=True); X=np.concatenate([D['skinIndex'],D['_xuong']],1).astype(int)
def theo_xuong(p,c,w,x,lan):
    """Như shader: xoay trộn quanh tâm c, chỗ nách trộn thẳng."""
    q=(TURN[x]*w[...,None]).sum(1); q/=np.linalg.norm(q,axis=1,keepdims=True); m=((quay(TURN[x],c[:,None])+DOI[x])*w[...,None]).sum(1); s=((quay(TURN[x],p[:,None])+DOI[x])*w[...,None]).sum(1); return (quay(q,p-c)+m)*(1-lan)+s*lan,q
lan=D['_co'][:,3:]/255.; P,Q=theo_xuong(da,tam,W,X,lan); N=quay(Q,nda)
chinh=X[np.arange(len(X)),W.argmax(1)]; phan=np.array([0]*len(TEN))   # 0 thân, 1 tay, 2 chân, 3 đầu, 4 bàn tay, 5 bàn chân
for i,t in enumerate(TEN):
    g=t.split('.')[0]; phan[i]=1 if g in('upperarm01','upperarm02','lowerarm01','lowerarm02') else 2 if g.startswith(('upperleg','lowerleg')) else 3 if g in('head','C1','C2','C3') else 4 if g.startswith(('wrist','meta','finger')) else 5 if g in('foot','toes') else 0
loai=phan[chinh]
# ---- trường khoảng cách ----
lo=np.array([-.72,.0,-.24]); hi=np.array([.72,1.60,.28]); n=np.ceil((hi-lo)/O).astype(int)+1; gx,gy,gz=np.meshgrid(*[lo[k]+np.arange(n[k])*O for k in range(3)],indexing='ij'); L=np.stack([gx,gy,gz],-1)
def dac():
    """Khối người đặc và mỗi ô thuộc phần nào (theo chỗ da gần nhất)."""
    o=np.zeros(n,bool); l=np.zeros(n,int); i=np.round((P-lo)/O).astype(int); g=((i>=0)&(i<n)).all(1); i,m=i[g],loai[g]; o[tuple(i.T)]=1; l[tuple(i.T)]=m
    gan=nd.distance_transform_edt(~o,return_distances=False,return_indices=True); l=l[tuple(gan)]; day=nd.binary_closing(np.pad(o,3),iterations=2)
    for k in range(3):   # bịt từng lát cho chắc, kể cả khi mặt da còn khe
        for t in range(day.shape[k]): c=[slice(None)]*3; c[k]=t; day[tuple(c)]=nd.binary_fill_holes(day[tuple(c)])
    return day[3:-3,3:-3,3:-3],l
DAC,NHAN=dac()
def khoang(nhom,cang=False,nhoe=1.8):
    """Khoảng cách có dấu tới các phần này của người, làm mờ để mất vết lõm của cơ. cang: vải căng qua chỗ lõm, như bao lồi từng lát ngang."""
    o=DAC&np.isin(NHAN,nhom)
    if cang:
        for t in range(n[1]):
            if o[:,t].any(): o[:,t]=convex_hull_image(o[:,t])
    d=(nd.distance_transform_edt(~o)-nd.distance_transform_edt(o))*O; return nd.gaussian_filter(d,nhoe)
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def ong(diem,ban,dep=1.):
    """Ống tròn qua các điểm, bán kính đổi dần. dep: ép theo chiều trước sau."""
    f=None
    for a,b,ra,rb in zip(diem[:-1],diem[1:],ban[:-1],ban[1:]):
        a,b=np.array(a),np.array(b); v=b-a; t=np.clip(((L-a)@v)/(v@v),0,1); d=np.linalg.norm(L-a-t[...,None]*v,axis=-1)-(ra+(rb-ra)*t); f=d if f is None else np.minimum(f,d)
    return f
def hop(cao,rong,sau,giua):
    """Ống thân hình bầu dục hơi vuông, kích thước nội suy theo chiều cao."""
    a,b,c=(np.interp(gy,cao,k) for k in (rong,sau,giua)); m=2.5; r=(np.abs(gx/a)**m+np.abs((gz-c)/b)**m)**(1/m); return (r-1)*np.minimum(a,b)
k_=lambda t:AT[SO[t]]
than=khoang([0],True,2.6); canh_tay=khoang([1]); chan=khoang([0,2])
vai,khuyu,cotay=k_('upperarm01.L'),k_('lowerarm01.L'),k_('wrist.L'); hang,goi,cochan=k_('upperleg01.L'),k_('lowerleg01.L'),k_('foot.L')
soi=lambda p:np.array(p)*[-1,1,1]
def hai_ben(diem,ban): return np.minimum(ong(diem,ban),ong([soi(p) for p in diem],ban))
u=(cotay-khuyu)/np.linalg.norm(cotay-khuyu); het_tay=cotay-u*.005; bo_tay=het_tay-u*.045
tay=hai_ben([vai+[.0,-.012,0],khuyu,bo_tay-u*.05,bo_tay,het_tay+u*.03],[.084,.084,.082,.042,.039])
z0=-.005; hopao=hop([.70,.90,1.15,1.32,1.44],[.268,.242,.204,.186,.11],[.188,.172,.160,.150,.08],[.0,.006,.018,.022,-.004]); hopao=np.maximum(hopao,gy-1.40)
ao=smin(smin(smin(hopao,than-.012,.06),tay,.05),canh_tay-.011,.02)
zc=np.interp(gy,[1.44,1.54],[-.022,-.008]); co_dung=np.maximum((np.hypot(gx/.077,(gz-zc)/.072)-1)*.074,1.43-gy); ao=smin(ao,co_dung,.012)   # cổ đứng ôm quanh cổ
w=(cochan-goi)/np.linalg.norm(cochan-goi); het_chan=cochan-w*.02; bo_chan=het_chan-w*.045
ongq=hai_ben([hang+[.012,.02,-.006],goi+[0,0,.0],bo_chan-w*.06,bo_chan,het_chan+w*.03],[.114,.113,.102,.053,.048])
hopq=hop([.80,.90,.98,1.05],[.178,.180,.150,.142],[.125,.128,.108,.104],[-.012,-.012,-.002,.004])
quan=smin(smin(ongq,np.maximum(hopq,.86-gy),.05),chan-.009,.02)
doi_xung=lambda f:(f+f[::-1])/2
ao,quan=doi_xung(ao),doi_xung(quan)
# ---- lưới vải ----
def cat(V,F,g):
    """Bỏ phần g>0, chia tam giác đúng đường g=0."""
    V=list(map(tuple,V)); g=list(g); moi={}; R=[]
    def giua(a,b):
        k=(min(a,b),max(a,b))
        if k not in moi: t=g[a]/(g[a]-g[b]); moi[k]=len(V); V.append(tuple(np.array(V[a])*(1-t)+np.array(V[b])*t)); g.append(0.)
        return moi[k]
    for f in F:
        i=[g[v]<=0 for v in f]; s=sum(i)
        if s==3: R.append(tuple(f))
        elif s==1: k=i.index(True); a,b,c=np.roll(f,-k); R.append((a,giua(a,b),giua(a,c)))
        elif s==2: k=i.index(False); a,b,c=np.roll(f,-k); x,y=giua(a,b),giua(a,c); R+=[(x,b,c),(x,c,y)]
    F=np.array(R); d,F=np.unique(F,return_inverse=True); return np.array(V)[d],F.reshape(-1,3)
def mep(F): e=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1); return (np.unique(e,axis=0,return_counts=True)[1]==1).sum()
def gon_mep(V,F):
    """Mép vừa cắt có nhiều cạnh vụn: gộp dần cho mỗi cạnh mép dài gần bằng cạnh vải."""
    V=V.copy(); mat={i:tuple(f) for i,f in enumerate(F)}; o=[set() for _ in V]
    for i,f in mat.items():
        for v in f: o[v].add(i)
    e=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1); eu,c=np.unique(e,axis=0,return_counts=True); ke={}
    for a,b in eu[c==1]: ke.setdefault(a,[]).append(b); ke.setdefault(b,[]).append(a)
    canh=lambda v:{x for i in o[v] for x in mat[i]}-{v}; doi=True
    while doi:
        doi=False; vua=set()   # mỗi lượt, mỗi chỗ chỉ gộp một lần, không thì cả mép dồn về một điểm
        for a in list(ke):
            if a not in ke or a in vua or len(ke[a])!=2: continue
            b=min(ke[a],key=lambda x:np.linalg.norm(V[a]-V[x]))
            if np.linalg.norm(V[a]-V[b])>=MAT*.75 or len(canh(a)&canh(b))!=1: continue
            t=[x for x in ke[a] if x!=b][0]   # bỏ a, nhập vào b
            if t in ke[b] or b in vua: continue
            V[b]=(V[a]+V[b])/2; vua|={b,t}
            for i in list(o[a]):
                f=tuple(b if x==a else x for x in mat[i])
                if len(set(f))<3:
                    for x in mat[i]: o[x].discard(i)
                    del mat[i]
                else: mat[i]=f; o[b].add(i)
            o[a]=set(); ke[b]=[t if x==a else x for x in ke[b]]; ke[t]=[b if x==a else x for x in ke[t]]; del ke[a]; doi=True
    F=np.array(list(mat.values())); d,F=np.unique(F,return_inverse=True); return V[d],F.reshape(-1,3)
def may(f,cac_cat):
    V,F,_,_=marching_cubes(f,0,spacing=(O,)*3); V=V+lo
    for g in cac_cat: V,F=cat(V,F,g(V))
    # giữ mảnh lớn nhất
    import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
    e=np.concatenate([F[:,[0,1]],F[:,[1,2]]]); _,l=cc(sp.coo_matrix((np.ones(len(e)),e.T),(len(V),)*2)); g=l==np.bincount(l).argmax(); F=F[g[F].all(1)]; d,F=np.unique(F,return_inverse=True); V,F=V[d],F.reshape(-1,3)
    V,F=gon_mep(V,F); V,F=gp.remesh_botsch(V.astype(float),F.astype(np.int32),12,MAT*1.0,True); d,F=np.unique(F,return_inverse=True); V,F=V[d],F.reshape(-1,3)
    a,b,c=V[F].transpose(1,0,2)
    if ((np.cross(b-a,c-a)*(a+b+c)/3)*[1,0,1]).sum()<0: F=F[:,::-1]
    return V,F
theo=lambda p,d:lambda V:np.where(V[:,0]*np.sign(p[0])>0,((V*[np.sign(p[0]),1,1]-np.abs(p)*[1,1,0]-[0,0,p[2]])@d),-1)
def theo_tay(V): S=V*np.stack([np.sign(V[:,0]),0*V[:,0]+1,0*V[:,0]+1],1); return np.where(S[:,0]>.3,(S-het_tay)@u,-1)
def theo_chan(V): S=V*np.stack([np.sign(V[:,0]),0*V[:,0]+1,0*V[:,0]+1],1); return np.where(S[:,1]<.3,(S-het_chan)@w,-1)
VA,FA=may(ao,[lambda V:np.where(np.abs(V[:,0])<.3,GAU_AO-V[:,1],-1),lambda V:np.where(np.abs(V[:,0])<.13,V[:,1]+.30*V[:,2]-CO_AO,-1),theo_tay])
VQ,FQ=may(quan,[lambda V:V[:,1]-LUNG,theo_chan])
# ---- gắn vào xương, chỗ giữ, chỗ chạm ----
BEN=np.array([0 if not t.endswith(('.L','.R')) else 1 if t.endswith('.L') else 2 for t in TEN])
PHAN5=np.array([{0:0,1:BEN[i],2:2+BEN[i],3:0,4:BEN[i],5:2+BEN[i]}[phan[i]] for i in range(len(TEN))])   # 0 thân, 1 2 tay trái phải, 3 4 chân trái phải
CTAM,_=theo_xuong(tam,tam,W,X,lan)
def gan(V,F,nhom):
    """Trọng số xương của vải: trung bình các chỗ da gần nhất, làm trơn dọc mặt vải cho vải không gãy ở ranh giới."""
    g=np.where(np.isin(loai,nhom))[0]; g=g[::5]; d,i=cKDTree(P[g]).query(V,24); i=g[i]; w=1/(d+.01)**2; w/=w.sum(1,keepdims=True); A=np.zeros((len(V),len(TEN)))
    for k in range(8): np.add.at(A,(np.arange(len(V))[:,None].repeat(24,1),X[i][:,:,k]),W[i][:,:,k]*w)
    c=(CTAM[i]*w[...,None]).sum(1); nb=[set() for _ in V]
    for f in F:
        for a in f: nb[a]|=set(f)
    nb=[list(x) for x in nb]
    for _ in range(10): A=np.array([A[x].mean(0) for x in nb]); c=np.array([c[x].mean(0) for x in nb])
    t=np.argsort(-A,1)[:,:4]; w=np.take_along_axis(A,t,1); return t,w/w.sum(1,keepdims=True),c,A
def huong(V,F):
    a,b,c=V[F].transpose(1,0,2); t=np.cross(b-a,c-a); h=np.zeros_like(V)
    for k in range(3): np.add.at(h,F[:,k],t)
    return h/np.linalg.norm(h,axis=1,keepdims=True)
def xuat():
    VT=np.concatenate([VA,VQ]); FT=np.concatenate([FA,FQ+len(VA)]); ia,wa,ca,Aa=gan(VA,FA,[0,1]); iq,wq,cq,Aq=gan(VQ,FQ,[0,2]); A=np.concatenate([Aa,Aq]); ao_=np.arange(len(VT))<len(VA)
    ph=np.stack([A[:,PHAN5==k].sum(1) for k in range(5)],1); cham=np.zeros(len(VT),np.uint8)
    for k in range(5): cham|=((ph[:,k]>.04).astype(np.uint8)<<k)
    cham[ao_&(ph.argmax(1)==0)&(ph[:,1:3].sum(1)<.35)]&=0b11001   # vải ở ngực, sườn luồn dưới tay áo, không vắt lên cánh tay
    cham[ao_]|=0b11001; cham[~ao_]|=0b11000   # áo luôn chạm thân và đùi, quần luôn chạm cả hai chân
    giu=np.zeros(len(VT)); g=VA[:,1]+.30*VA[:,2]-CO_AO; giu[:len(VA)]=np.where(np.abs(VA[:,0])<.13,np.clip((g+.050)/.014,0,1),0); giu[:len(VA)]=np.maximum(giu[:len(VA)],np.clip((theo_tay(VA)+.05)/.02,0,1)*.25*(np.abs(VA[:,0])>.3))
    giu[len(VA):]=np.maximum(np.clip((VQ[:,1]-LUNG+.035)/.015,0,1),np.clip((theo_chan(VQ)+.05)/.02,0,1)*.25*(VQ[:,1]<.3))
    # điểm trên da để vải chạm vào: cách nhau khoảng 2 cm, ở phần thân, tay, chân
    r=np.random.default_rng(3); g=np.where(np.isin(loai,[0,1,2,3])&(P[:,1]<1.53))[0]; g=r.permutation(g); o=np.floor(P[g]/.0055).astype(int); _,d=np.unique(o,axis=0,return_index=True); g=g[d]; g=r.permutation(g); cay=cKDTree(P[g]); con=np.ones(len(g),bool); lay=[]
    for a in range(len(g)):
        if con[a]: lay.append(a); con[cay.query_ball_point(P[g[a]],.019)]=False
    g=g[lay]; sm=cKDTree(P); _,k=sm.query(P[g],60); nb=N[k].mean(1); nb/=np.linalg.norm(nb,axis=1,keepdims=True); pb=P[k[:,:25]].mean(1)
    tb=np.argsort(-W[g],1)[:,:4]; wb=np.take_along_axis(W[g],tb,1); wb/=wb.sum(1,keepdims=True); xb=np.take_along_axis(X[g],tb,1)
    # da nằm dưới vải: co vào một chút để không lòi qua. 0 là chỗ hở, 1 là nằm sâu trong áo
    che=np.zeros(len(P)); S=P*np.stack([np.sign(P[:,0]),0*P[:,0]+1,0*P[:,0]+1],1)
    c1=np.where(np.isin(loai,[0,1,3]),1.,0); c1=np.minimum(c1,np.where(np.abs(P[:,0])<.14,np.clip((CO_AO-.012-P[:,1]-.30*P[:,2])/.02,0,1),1)); c1=np.where(S[:,0]>.3,np.clip((-(S-het_tay)@u-.012)/.02,0,1),c1); c2=np.where(np.isin(loai,[2]),1.,0); c2=np.where((S[:,1]<.3),np.clip((-(S-het_chan)@w-.012)/.02,0,1),c2); che=np.where(np.isin(loai,[4,5]),0,np.maximum(c1,c2))
    M=dict(xuong=TEN,mang=[]); B=[]; vt=0
    def them(ten,a,kieu):
        nonlocal vt
        a=np.ascontiguousarray(a,dict(f4=np.float32,u1=np.uint8,u2=np.uint16)[kieu]); b=a.tobytes(); b+=b'\0'*(-len(b)%4); M['mang'].append(dict(ten=ten,kieu=kieu,so=a.size,o=vt)); B.append(b); vt+=len(b)
    them('xoay',TURN,'f4'); them('dat',AT,'f4'); them('vai',VT,'f4'); them('vaiTam',np.concatenate([ca,cq]),'f4'); them('vaiXuong',np.concatenate([ia,iq]),'u1'); them('vaiNang',np.concatenate([wa,wq]),'f4'); them('mat',FT,'u2'); them('giu',giu,'f4'); them('huong',huong(VT,FT),'f4'); them('cham',cham,'u1'); them('phan',ph.argmax(1),'u1')
    them('da',pb,'f4'); them('daHuong',nb,'f4'); them('daTam',CTAM[g],'f4'); them('daXuong',xb,'u1'); them('daNang',wb,'f4'); them('daPhan',PHAN5[chinh[g]],'u1'); them('che',np.round(che*255),'u1')
    M['ao']=len(VA); M['cat']=dict(co=CO_AO,gau=GAU_AO,lung=LUNG,cotay=[het_tay.tolist(),u.tolist()],cochan=[het_chan.tolist(),w.tolist()]); h=json.dumps(M,separators=(',',':')).encode(); h+=b' '*(-len(h)%4); b=struct.pack('<I',len(h))+h+b''.join(B)
    with open(GOC+'/model/ao-luyen-cong.bin','wb') as f: f.write(gzip.compress(b,9,mtime=0))
    print('điểm chạm trên da',len(g),'tệp',os.path.getsize(GOC+'/model/ao-luyen-cong.bin')//1024,'KB')
if __name__=='__main__':
    for t,V,F in (('áo',VA,FA),('quần',VQ,FQ)):
        e=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1); eu,c=np.unique(e,axis=0,return_counts=True); l=np.linalg.norm(V[eu[:,0]]-V[eu[:,1]],axis=1); print(t,len(V),'đỉnh',len(F),'tam giác, cạnh',l.min().round(3),l.mean().round(3),l.max().round(3),'mép',(c==1).sum(),'lỗi',(c>2).sum())
    xuat()
