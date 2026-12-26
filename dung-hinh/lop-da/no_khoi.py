"""Nở khối cơ cho đầy và tròn: mỗi cơ phình nhiều nhất ở giữa bụng cơ, gần mép thì ít, nên giữa hai khối vẫn còn rãnh. Nối cổ tay với bàn tay mới."""
from mat_muot import *; from scipy.spatial import cKDTree
import json as J_; from ban_tay_da import ct as ctt
# mm nở ở giữa bụng cơ, theo tên
NO=[('deltoid',10,.045),('pectoralis major',15,.036),('Descending part',17,.034),('trapezius',11,.026),('latissimus',15,.040),('teres',10,.024),('infraspinatus',14,.032),('biceps brachii',16,.022),('triceps',15,.022),('brachialis',8,.014),('brachioradialis',9,.016),('carpi',7,.013),('digitorum superf',6,.013),('palmaris',6,.012),('digiti minimi',5,.012),('extensor digitorum longus',4,.012),('extensor digitorum',6,.012),
    ('rectus abdominis',5,.026),('external oblique',3,.03),('serratus',4,.014),('thoracolumbar',5,.03),('gluteus maximus',9,.04),('gluteus medius',7,.03),('tensor',8,.018),('sartorius',5,.014),('rectus femoris',14,.022),('vastus lateralis',15,.028),('vastus medialis',15,.022),('iliotibial',12,.03),
    ('biceps femoris',12,.02),('semitendinosus',11,.018),('semimembranosus',10,.018),('adductor',6,.02),('gracilis',5,.016),('pectineus',2,.016),('gastrocnemius',14,.024),('soleus',9,.018),('calcaneal',2,.01),('tibialis anterior',8,.015),('fibularis',7,.013),('sternocleido',8,.014),('splenius',9,.014)]
GOP=('deltoid','trapezius','pectoralis major','gastrocnemius','triceps','biceps brachii')   # các phần của cùng một cơ: rãnh giữa chúng nông hơn
LIEN_TAY=('deltoid','triceps','biceps brachii','brachialis')   # cơ delta chảy liền xuống bắp tay, không có bậc ở đuôi cơ
def lien_vai(r):
    """Vai liền khối với ngực, cầu vai và bắp tay: lấp phần lớn khe quanh cơ delta, gọt bớt chỗ nhô. Chừa đáy nách, vì lấp ở đó thì buông tay da bị gấp."""
    a=nd.gaussian_filter(r,7.); s=(A-.181)*.75-(Y-1.382)*.66; m=np.exp(-(np.maximum(np.maximum(s-.12,-s-.045),0)/.035)**2)*bs(.075,.120,A)*bs(.34,.29,A)*bs(.050,.012,-(A-.181)*.66-(Y-1.382)*.75); d=a-r; return r+m*np.where(d<0,.72*d,.30*d-.0008)
def nong(e):
    """Độ nở (m) tại các điểm trên mặt da."""
    from luoi import luoi_tho, lap; P,I,N=luoi_tho(e); Cc=M['co']; b=open(GOC+'/model/nguoi-mau.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; ten=[c['ten'] for c in J_.loads(b[20:20+n])['meshes'][1]['extras']['co']]
    so=np.zeros(len(ten)); R=np.full(len(ten),.02); g=np.arange(len(ten)); 
    for i,t in enumerate(ten):
        for k,v,r in NO:
            if k in t: so[i]=v/1e3; R[i]=r; break
        for a,k in enumerate(GOP):
            if k in t: g[i]=1000+a*2+('right' in t.lower())
        if any(k in t for k in LIEN_TAY): g[i]=900+('right' in t.lower())
    q=P-N*.006; h,j=cKDTree(Cc['P']).query(q,k=5); id_=Cc['CO'][j,0].astype(int); w=1/(h+.002)**2; L=lap(I,len(P))
    # cơ của từng đỉnh: bỏ phiếu rồi làm mịn trên mặt
    F=np.zeros((len(P),len(ten)),'f4'); [np.add.at(F,(np.arange(len(P)),id_[:,k]),w[:,k]) for k in range(5)]; F/=F.sum(1)[:,None]
    for _ in range(4): F=.5*F+.5*(L@F)
    m=F.argmax(1); gan=(Cc['CO'][j,1]/255*w).sum(1)/w.sum(1)
    def bien(m):   # khoảng cách tới mép khối
        a=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]); x=m[a[:,0]]!=m[a[:,1]]; return cKDTree((P[a[x,0]]+P[a[x,1]])/2).query(P)[0]
    d1,d2=bien(m),bien(g[m]); prof=lambda d,r:np.sqrt(np.clip(1-(1-np.clip(d/r,0,1))**2,0,1)); r=R[m]; ng=np.array([('pectoralis' in t) for t in ten])[m]; c1=np.where(ng,.10,.35); p=.22+.78*(c1*prof(d1,r*.7)+(1-c1)*prof(d2,r)); v=so[m]*p*(1-.85*bs(.35,.85,gan))
    for _ in range(14): v=.5*v+.5*(L@v)
    A_,Y_,Z_=np.abs(P[:,0]),P[:,1],P[:,2]; H_=lambda y,x,z,r:np.exp(-((Y_-y)**2+(A_-x)**2+(Z_-z)**2)/r**2)
    v*=1-bs(.075,.045,A_)*bs(.98,.93,Y_)*bs(.70,.78,Y_)           # chậu và đáy chậu: mảng nhẵn, không đổi
    v*=1-.75*bs(-.015,.02,Z_)*bs(.80,.86,Y_)*bs(1.0,.95,Y_)*(A_<.2)       # vùng bẹn
    v*=1-.95*bs(.25,.75,-np.sign(P[:,0])*N[:,0])*bs(.40,.52,Y_)*bs(.86,.80,Y_)*(A_<.2)   # hai mặt trong đùi không chạm nhau
    v*=1-.6*np.exp(-((A_-.175-LX)**2+(Y_-1.31-LY)**2)/.035**2)*(N[:,1]<-.2)       # đáy nách
    t=ctt(P); v*=np.where((A_>.38),bs(-.055,-.120,t),1); v*=bs(.09,.15,Y_)*np.where(A_<.10,bs(1.515,1.46,Y_+.7*Z_*(Z_>0)),1)
    return P,N,v
def dich(e,P,v):
    """Nở trường khoảng cách ra v, v lan từ mặt da ra khoảng trống quanh nó."""
    k=np.flatnonzero((np.abs(e)<.034).ravel()); ix=np.stack(np.unravel_index(k,e.shape),1); X_=(LO+ix*H).astype('f4'); h,j=cKDTree(P).query(X_,k=6,workers=4,eps=.3); w=1/(h+.003)**2; o=np.zeros(e.size,'f4'); o[k]=(v[j]*w).sum(1)/w.sum(1); return o.reshape(e.shape)
def co_tay(e):
    """Cẳng tay gần cổ tay lấy theo mặt da liền với bàn tay."""
    z=np.load('tay_da.npz'); V,N=z['P'],z['N']; k=(np.abs(V[:,0])>.3)&(ctt(V)<.03); V,N=V[k],N[k]; e=e.copy()
    k=np.flatnonzero((doc_co_tay(A,Y,Z)>-.10).ravel()&((np.abs(X)>.36)&(Y>.8)&np.ones_like(Z,bool)).ravel()); ix=np.stack(np.unravel_index(k,e.shape),1); s=LO+ix*H; h,j=cKDTree(V).query(s,k=4,distance_upper_bound=.05,workers=4); ok=np.isfinite(h).all(1); k,s,h,j=k[ok],s[ok],h[ok],j[ok]
    d=((s[:,None]-V[j])*N[j]).sum(2).mean(1); d=np.where(np.abs(d)>.012,np.sign(d)*h[:,0],d); w=bs(-.095,-.060,ctt(s)); E=e.ravel(); E[k]=E[k]*(1-w)+d*w; return E.reshape(e.shape)
if __name__=='__main__':
    po=mp.get_context('fork').Pool(4); e=lam(); print('mịn',time.time()-T0); P,N,v=nong(e); print('nở tối đa mm',v.max()*1e3,time.time()-T0); o=dich(e,P,v); d=edt(e>0,H,po)*-1; dd=np.where(e>0,edt(e>0,H,po),-edt(e<=0,H,po)); gn=np.abs(e)<.004; dd=np.where(gn,e,dd); r=nd.gaussian_filter(dd-o,1.7); a3,a6=[nd.gaussian_filter(r,q) for q in(3.,6.)]; bk=bs(.175,.135,A)*bs(.97,1.03,Y)*bs(1.44,1.37,Y)*bs(-.005,-.035,Z)*.8; bg=bs(.10,.08,A)*bs(.97,1.03,Y)*bs(1.25,1.19,Y)*bs(-.01,.02,Z); mm=.6*(1-bg)*(1-bk); r=r*(1-mm-bk)+a3*mm+a6*bk; r=r-.0006*(1-bg); kh=.006*bs(.80,.76,Y)+.004*bs(.80,.62,Y)-A; kh=np.where(Y<.80,kh,-1); r=np.where((Y<.80)&(Y>.40),np.maximum(r,kh),r); r=lien_vai(r); r=co_tay(r); np.savez('nong.npz',P=P,v=v); np.save('muot_e.npy',noi_co(r).astype('f4')); print(time.time()-T0)
