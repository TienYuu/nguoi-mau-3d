"""Lớp da: bọc liền ngoài khối cơ, giữ khối nổi, lấp khe hẹp."""
import sys,time; from doc import *; from scipy import ndimage as nd; import trimesh; from skimage import measure; import fast_simplification as fs
H=.0025; LO=np.array([-.565,-.02,-.13]); SO=np.array([452,640,190]); bs=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); T0=time.time()
M,_=glb(); O=np.zeros(SO,bool)
for k in('than','co'):
    P,I=M[k]['P'],M[k]['I']; t=P[I]; L=np.linalg.norm(t-np.roll(t,1,1),axis=2).max(1)
    for n,a,b in((2,0,.004),(5,.004,.010),(10,.010,.02),(24,.02,9)):
        q=t[(L>=a)&(L<b)]
        for i in range(n+1):
            for j in range(n+1-i):
                x=(q[:,0]*i+q[:,1]*j+q[:,2]*(n-i-j))/n; y=np.round((x-LO)/H).astype(int); g=((y>=0)&(y<SO)).all(1); O[tuple(y[g].T)]=1
x,y,z=[LO[a]+H*np.arange(SO[a]) for a in range(3)]; print('raster',time.time()-T0)
O=nd.binary_closing(O,iterations=2); 
O[:,0]=0; O=np.stack([nd.binary_fill_holes(O[:,j]) for j in range(SO[1])],1); O=nd.binary_fill_holes(O); print('đặc',O.sum()*H**3,time.time()-T0)
X,Y=x[:,None,None],y[None,:,None]; Z=z[None,None,:]; A=np.abs(X); G=lambda v,c,r:np.exp(-((v-c)/r)**2)
R=.060-.030*bs(1.560,1.590,Y); co=(np.hypot(X,(Z+.008+.0*Y)/1.05)<R)&(Z<.045); O&=(Y<1.495)|co; O&=~(Y>1.588)   # bỏ đầu cũ, chừa cổ, thon dần để giấu trong đầu mới
ed=lambda b:nd.distance_transform_edt(b).astype('f4')*H
w=ed(~O); vao=ed(O); r1,r2=.010,.022
def no(r): return ed(w<r)-r
import multiprocessing as mp
with mp.get_context('fork').Pool(2) as p: D1,D2=p.map(no,(r1,r2))
D0=np.where(O,vao,-w); print('nở',time.time()-T0)
khop=np.maximum.reduce([.9*G(Y,1.475,.045)*(A<.17)*np.ones_like(Z),G(Y,.10,.06)*(A<.2)*np.ones_like(Z),.6*G(Y,.47,.05)*(A<.2)*np.ones_like(Z),   # xương đòn, cổ chân, gối
  .85*G(Y,1.19,.10)*bs(.095,.125,A)*(A<.20)*(Z<.10)*(Z>-.07),   # sườn, cơ răng cưa
  1.*bs(.055,.025,A)*bs(.81,.86,Y)*bs(1.04,.98,Y)*np.ones_like(Z),   # chậu: mảng nhẵn trung tính
  .5*G(Y,1.33,.10)*(Z<-.02)*(A<.2)])
CT=(A-.473)*.508-(Y-1.068)*.480+(Z-.173)*.716; ban=np.maximum(bs(-.028,-.002,CT)*(A>.40),bs(-.028,-.002,.8*(Z-.050)-.6*(Y-.045))*(Y<.12)*(A<.3)); khop=khop*(1-ban)
f=-(D1*(1-khop)+D2*khop)*(1-ban)-D0*ban; f1=nd.gaussian_filter(f.astype('f4'),1.7); f2=nd.gaussian_filter(f.astype('f4'),.8); f=f1*(1-ban)+f2*ban-.0014*(1-ban); np.save('da_f.npy',f.astype('f4'))
