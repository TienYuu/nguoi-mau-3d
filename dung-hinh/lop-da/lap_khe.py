"""Da mượt như tượng: giữ khối cơ lớn, bỏ rãnh vụn; đầu trung bình liền với cổ. Ra lưới da + bàn tay + đầu rời cho lớp cơ."""
import sys,time; from doc import *; from scipy import ndimage as nd; import trimesh, multiprocessing as mp; from skimage import measure; import fast_simplification as fs
H=.0025; LO=np.array([-.565,-.02,-.13]); SO=np.array([452,640,190]); bs=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); T0=time.time(); G=lambda v,c,r:np.exp(-((v-c)/r)**2)
M,_=glb(); X,Y,Z=[(LO[a]+H*np.arange(SO[a])).reshape([-1 if b==a else 1 for b in range(3)]).astype('f4') for a in range(3)]; A=np.abs(X)
def _e(a): b,i,j,l,r,h=a; return nd.distance_transform_edt(b).astype('f4')[l:l+r]*h
def edt(b,h,pool,d=28):
    """Khoảng cách, tính theo lát song song; chỉ đúng tới d ô, xa hơn thì lớn hơn d là đủ."""
    n=b.shape[1]; c=np.linspace(0,n,5).astype(int); v=[(b[:,max(0,i-d):j+d].transpose(1,0,2),i,j,min(i,d),j-i,h) for i,j in zip(c,c[1:])]; return np.minimum(np.concatenate(pool.map(_e,v)).transpose(1,0,2),d*h)
if __name__=='__main__':
    po=mp.get_context('fork').Pool(4); S=lambda b,h=H:edt(~b,h,po)-edt(b,h,po)
    f0=np.load('da_f.npy'); O=f0<0; w=edt(~O,H,po); r=.017; c=edt(w<r,H,po)-r   # c>0: trong khối đã lấp khe
    ho=np.ones_like(f0)*.8; ho*=1-np.exp(-((A-.175)**2+(Y-1.33)**2)/.055**2)*.9   # nách để thoáng
    ho*=1-(bs(.055,.02,A)*bs(.70,.78,Y)*bs(.90,.86,Y))                              # đáy chậu, khe đùi giữ hình cũ
    ho*=1-bs(.05,.03,A)*bs(.84,.78,Y)
    ct=(A-.473)*.508-(Y-1.068)*.480+(Z-.173)*.716; ban=np.maximum(bs(-.028,-.002,ct)*(A>.40),bs(-.028,-.002,.8*(Z-.050)-.6*(Y-.045))*(Y<.12)*(A<.3))
    d0=S(O); d=np.minimum(d0,-c*1.)*ho+d0*(1-ho); print('khe',time.time()-T0)
    d=S(nd.gaussian_filter(d,1.2)<0); np.save('muot_d.npy',d);
    np.savez('muot_ban.npz',ban=ban.astype('f4'))
