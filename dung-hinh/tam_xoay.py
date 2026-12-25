"""Tâm xoay của từng đỉnh (Le và Hodgins 2016, "Real-time skeletal skinning with optimized centers of rotation"): khớp gập hay xoắn mà thịt không xẹp."""
import numpy as np
def _tam(a):
    """Một phần việc của tam_xoay. wi: trọng số các đỉnh; w, ar, c: trọng số, diện tích, tâm các tam giác mẫu."""
    wi,w,ar,c,sg=a; s=np.zeros((len(wi),len(w)),'f4'); b=np.flatnonzero((wi>.02).any(0)); wi,w=wi[:,b],w[:,b]
    for j in range(len(b)):
        for k in range(j+1,len(b)):
            x=wi[:,j]*wi[:,k]; y=w[:,j]*w[:,k]; u,v=np.flatnonzero(x>1e-3),np.flatnonzero(y>1e-3)
            if len(u) and len(v): g=np.outer(wi[u,j],w[v,k])-np.outer(wi[u,k],w[v,j]); s[np.ix_(u,v)]+=np.outer(x[u],y[v])*np.exp(-(g/sg)**2)
    s*=ar; q=s.sum(1); return np.where(q[:,None]>1e-9,s@c/np.maximum(q,1e-9)[:,None],np.nan)
def tam_xoay(P,T,W,sg=.12,goi=300,mau=9000):
    """Tâm xoay của từng đỉnh: trung bình các tam giác có bộ trọng số xương giống nó."""
    from multiprocessing import Pool
    t=P[T]; ar=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1); c=t.mean(1); w=W[T].mean(1); C=P.copy(); mem=lambda w:w.max(1)<.995
    # tam giác mẫu: chọn theo diện tích, không tính ngón tay (đốt ngón nhỏ, tính riêng bằng tam giác của chính nó)
    r=np.random.default_rng(0); k=np.flatnonzero(mem(w)); k=r.choice(k,min(mau,len(k)),replace=False,p=np.sqrt(ar[k])/np.sqrt(ar[k]).sum()); w,ar,c=[x[k].astype('f4') for x in (w,np.sqrt(ar),c)]
    lam=np.flatnonzero(mem(W)); lam=lam[np.argsort(W[lam].argmax(1),kind='stable')]; nhom=[lam[a:a+goi] for a in range(0,len(lam),goi)]
    with Pool() as p: ra=p.map(_tam,[(W[i].astype('f4'),w,ar,c,sg) for i in nhom],chunksize=2)
    x=np.concatenate(ra); ok=~np.isnan(x[:,0]); C[np.concatenate(nhom)[ok]]=x[ok]; return C
def nach(n,P):
    """0..1: da vùng nách. Khi giơ tay nó bị kéo thẳng từ sườn sang tay, nên lấy trung bình vị trí theo các xương chứ không xoay quanh khớp."""
    from giai_phau import buoc
    o=np.zeros(len(P))
    for sd in 'LR':
        h=n.head['upperarm01.'+sd]; u=n.head['lowerarm01.'+sd]-h; u/=np.linalg.norm(u); f=np.array([0,0,1.]); f-=u*(f@u); f/=np.linalg.norm(f); up=np.cross(f,u); up*=np.sign(up[1]); d=P-h; s=d@u; duoi=-(d@up)/np.hypot(d@f,d@up).clip(1e-4)
        o=np.maximum(o,buoc(-.1,.75,duoi)*buoc(-.12,-.04,s)*(1-buoc(.10,.17,s))*(np.linalg.norm(d,axis=1)<.25))
    return o
