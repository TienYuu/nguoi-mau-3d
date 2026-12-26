from lap_khe import *
def dau(day=1):
    """Đầu và cổ: lưới trung bình chia mịn, nắn cho gọn nét."""
    z=np.load('mh2.npz'); V,T,top=z['V'],z['T'],float(z['top']); T=T[(V[T][...,1]>top-.36).all(1)]; u=np.unique(T); k=np.zeros(len(V),int); k[u]=np.arange(len(u)); s=.905; q=lambda v:(v-[0,top,0])*s+[0,1.7165,-.047]
    m=trimesh.Trimesh(q(V[u]),k[T],process=False); m=m.subdivide_loop(1); P=np.array(m.vertices); a_=np.abs(P[:,0]); g=lambda x,y,zz,r:np.exp(-((a_-x)**2+(P[:,1]-y)**2+(P[:,2]-zz)**2)/r**2); N=np.array(m.vertex_normals); 
    P=P+N*.6*(.0035*g(.026,1.637,.093,.014)+.0040*g(.056,1.590,.055,.016)-.0035*g(.045,1.560,.065,.017)+.0055*g(.056,1.540,.015,.022)+.0035*g(.014,1.516,.090,.014))[:,None]   # cung mày, gò má, hõm má, góc hàm, cằm: gọn nét hơn
    c=.13*day*bs(1.555,1.50,P[:,1]+.5*P[:,2])[:,None]; P=P+(P-np.c_[P[:,0]*0,P[:,1],P[:,0]*0-.012])*c   # cổ dày hơn cho hợp vai
    return P,np.asarray(m.faces),z,q
def lam():
    d=np.load('muot_d.npy'); ban=np.load('muot_ban.npz')['ban']; f0=np.load('da_f.npy'); from concurrent.futures import ThreadPoolExecutor as TP
    with TP(3) as p: a,b,c=p.map(lambda s:nd.gaussian_filter(d,s),(2.2,4.2,9.))
    ben=bs(.235,.17,A); suon=G(Y,1.19,.11)*bs(.080,.115,A)*ben*bs(.12,.07,np.abs(Z)); lung=bs(.0,-.05,Z)*bs(.98,1.05,Y)*ben; dui=bs(.95,.85,Y)*bs(.36,.50,Y)*bs(.3,.2,A); goi=G(Y,.44,.08)*bs(.3,.2,A)
    bung=bs(.10,.075,A)*bs(.97,1.03,Y)*bs(1.25,1.19,Y)*bs(-.01,.02,Z); nguc=G(Y,1.30,.07)*bs(.17,.12,A)*bs(.0,.03,Z)
    vai=np.exp(-((A-.175-LX)**2+(Y-1.36-LY)**2)/.075**2); tay=bs(.20,.24,A)*bs(.47,.44,A); don=np.exp(-((A-.10-LX/2)**2+(Y-1.43-LY/2)**2+(Z-.0)**2)/.05**2); lam=np.clip(.50+1.*don+.75*suon+.5*lung+.45*dui+.35*goi-.35*bung-.25*nguc,0,1); e=a*(1-lam)+(b+.0002)*lam; l2=np.clip(.75*don+.8*suon+.4*lung+.25*goi+.35*dui,0,.8); e=e*(1-l2)+(c+.0008)*l2
    e=e+(.45+1.35*bung+1.1*nguc+.75*vai+.45*tay)*(1-.85*suon)*(1-.8*don)*bs(.10,.16,Y)*(lambda v:.0065*np.tanh(v/.0065))(b-c)-.0010; e=e+.0042*G(X,0,.0075)*bs(.97,1.02,Y)*bs(1.27,1.20,Y)*bs(.0,.03,Z)*bs(.02,.005,np.abs(e)); return e*(1-ban)+f0*ban
def noi_co(e):
    """Trộn dần khoảng cách tới thân sang khoảng cách tới đầu trên đoạn cổ, nên không có vết nối."""
    from scipy.spatial import cKDTree
    HP,HI,_,_=dau(); m=trimesh.Trimesh(HP,HI,process=False).subdivide(); N=np.array(m.vertex_normals); V=np.array(m.vertices); k=V[:,1]<1.62; V,N=V[k],N[k]
    j0,j1=[int(round((v-LO[1])/H)) for v in(1.395,1.5775)]; gi=np.flatnonzero(np.abs(X.ravel())<.14); q=np.stack(np.meshgrid(X.ravel()[gi],Y.ravel()[j0:j1],Z.ravel(),indexing='ij'),-1); s=q.reshape(-1,3); h,j=cKDTree(V).query(s,k=4,workers=4); L=((s[:,None]-V[j])*N[j]).sum(2).mean(1); L=np.where(np.abs(L)>.02,np.sign(L)*h[:,0],L).reshape(q.shape[:3])
    y=q[...,1]+.7*q[...,2]; c=np.hypot(q[...,0],(q[...,2]+.008)/1.15)-.084-1.4*np.maximum(y-1.484,0); hh=np.clip(.5+.5*(c-L)/.022,0,1); L=L*(1-hh)+c*hh+.022*hh*(1-hh); w=bs(1.428,1.492,y)*bs(1.400,1.458,q[...,1])*np.clip((.066+.040*bs(1.455,1.486,y)-np.abs(q[...,0]))/.022+1,0,1); e=e.copy(); sl=np.ix_(gi,np.arange(j0,j1),np.arange(SO[2])); E=e[sl]*(1-w)+L*w; e[sl]=E; return e
if __name__=='__main__': np.save('muot_e.npy',noi_co(lam()).astype('f4')); print(time.time()-T0)
