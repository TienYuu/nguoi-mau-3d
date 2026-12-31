"""Đặt dáng người của Blender Studio (tư thế chữ T) vào khung xương của mình -> dang.npz, dang-min.npz, quan.npz"""
import numpy as np,struct,json,subprocess,trimesh
from scipy.spatial.transform import Rotation as R
from chung import BOOCA,khop,the
b=open(BOOCA+'/app/a/haut/haut.bin','rb').read();n=struct.unpack('<I',b[:4])[0];k=json.loads(b[4:4+n])['felder'];g=lambda x:np.frombuffer(b,k[x][0],k[x][2],4+n+k[x][1])
V=g('hp').reshape(-1,3)/16000.;F=g('hi').reshape(-1,3).astype(int);J=g('hj').reshape(-1,4).astype(int);W=g('hw').reshape(-1,4)/255.
_,ix,iv=np.unique(np.round(V,5),axis=0,return_index=True,return_inverse=True);iv=iv.ravel();F=iv[F];F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])];V,J,W=V[ix],J[ix],W[ix];W/=W.sum(1)[:,None]
u_,F=np.unique(F,return_inverse=True);F=F.reshape(-1,3);V,J,W=V[u_],J[u_],W[u_]
e_=np.sort(np.r_[F[:,:2],F[:,1:],F[:,[0,2]]],1);_,q_,c_=np.unique(e_,axis=0,return_inverse=True,return_counts=True);print('cạnh lỗi',(c_>2).sum());F=F[(c_[q_.ravel()].reshape(3,-1)<3).all(0)];u_,F=np.unique(F,return_inverse=True);F=F.reshape(-1,3);V,J,W=V[u_],J[u_],W[u_]
ten,P0=khop(BOOCA+'/app/a/muskel/muskel.glb');ten=[t[2:] for t in ten];S={t:P0[i] for i,t in enumerate(ten)}
D=the()
s0=.935
dv=lambda a:a/np.linalg.norm(a)
def khung(u,n): u=dv(u);n=dv(n-u*(n@u));return np.c_[u,n,np.cross(u,n)]
# thân: hàm theo chiều cao
KY=np.array([[0,-.02],[.968,.888],[1.445,1.372],[1.546,1.460],[1.662,1.560],[1.9,1.784]]);KZ=np.array([[.9,.016],[.968,.018],[1.1,.030],[1.25,.040],[1.36,.050],[1.45,.052],[1.55,.044],[1.662,.034],[1.8,.034]])
def than(p): y=p[:,1]; return np.c_[p[:,0]*s0,np.interp(y,*KY.T),p[:,2]*s0+np.interp(y,*KZ.T)]
def quat(M): return R.from_matrix(M).as_quat()
G={}   # khớp -> (tâm nguồn, tâm đích, khung xoay, tỉ lệ dọc trục, trục nguồn)
thu=(0,0,1)
for b_,x in (('Left',1),('Right',-1)):
    l='.L' if x>0 else '.R'; d=lambda t:D[t+l]; s=lambda t:S[b_+t]
    va,kh,ct=d('upperarm01'),d('lowerarm01'),d('wrist'); u0=kh-va; f0=ct-kh
    nt=f0-dv(u0)*(f0@dv(u0)); M1=khung(u0,nt); ang=dv(np.cross(u0,f0)); M2=np.c_[dv(f0),np.cross(ang,dv(f0)),ang]
    m1=khung(s('ForeArm')-s('Arm'),np.array(thu)); m2=khung(s('Hand')-s('ForeArm'),np.array(thu))
    if np.sign(m2[:,2][1])!=0: pass
    A1=M1@m1.T; A2=M2@m2.T
    qu=d('metacarpal1')-d('metacarpal4'); qu=dv(qu-dv(f0)*(qu@dv(f0))); r0=A2@np.array([0,1.,0]); r0=dv(r0-dv(f0)*(r0@dv(f0))); tw=np.arctan2(np.cross(r0,qu)@dv(f0),r0@qu); print(b_,'xoay cẳng tay',np.degrees(tw).round(),'gập khuỷu',np.degrees(np.arccos(dv(u0)@dv(f0))).round())
    tl=lambda a,c,a2,c2:np.linalg.norm(c2-a2)/np.linalg.norm(c-a)
    k1=tl(s('Arm'),s('ForeArm'),va,kh);k2=tl(s('ForeArm'),s('Hand'),kh,ct); print('dài',k1.round(3),k2.round(3))
    G[b_+'Arm']=G[b_+'ArmTw']=(s('Arm'),va,A1,k1,dv(s('ForeArm')-s('Arm')))
    q=R.from_matrix(A1); G[b_+'ShouH']=(s('Arm'),va,R.from_rotvec(q.as_rotvec()*.5).as_matrix(),s0,None); G[b_+'Shoulder']=(s('Shoulder'),than(s('Shoulder')[None])[0],R.from_rotvec(q.as_rotvec()*.12).as_matrix(),s0,None)
    r=lambda c:R.from_rotvec(dv(f0)*tw*c).as_matrix()@A2
    G[b_+'ForeArm']=(s('ForeArm'),kh,r(0.05),k2,dv(s('Hand')-s('ForeArm')))
    G[b_+'ElbH']=(s('ForeArm'),kh,R.from_quat(quat(A1)+quat(A2)*np.sign(quat(A1)@quat(A2))).as_matrix(),s0,None)
    G[b_+'ForeTw1']=(s('ForeArm'),kh,r(.4),k2,dv(s('Hand')-s('ForeArm')));G[b_+'ForeTw2']=(s('ForeArm'),kh,r(.8),k2,dv(s('Hand')-s('ForeArm')))
    H=(s('Hand'),ct,r(1),s0,None)
    for t in ten:
        if t.startswith(b_+'Hand'): G[t]=H
    ha,go,co=d('upperleg01'),d('lowerleg01'),d('foot'); a1=khung(go-ha,np.array(thu))@khung(s('Leg')-s('UpLeg'),np.array(thu)).T; a2=khung(co-go,np.array(thu))@khung(s('Foot')-s('Leg'),np.array(thu)).T
    j1=tl(s('UpLeg'),s('Leg'),ha,go);j2=tl(s('Leg'),s('Foot'),go,co); print('chân',j1.round(3),j2.round(3))
    G[b_+'UpLeg']=(s('UpLeg'),ha,a1,j1,dv(s('Leg')-s('UpLeg'))); G[b_+'HipH']=(s('UpLeg'),ha,R.from_rotvec(R.from_matrix(a1).as_rotvec()*.5).as_matrix(),s0,None)
    G[b_+'Leg']=(s('Leg'),go,a2,j2,dv(s('Foot')-s('Leg'))); G[b_+'KneeH']=(s('Leg'),go,R.from_quat(quat(a1)+quat(a2)).as_matrix(),s0,None)
    G[b_+'Foot']=G[b_+'ToeBase']=(s('Foot'),co,np.eye(3),s0,None)
def dat(V,J,W):
    A=np.zeros((len(V),len(ten)));[np.add.at(A,(np.arange(len(V)),J[:,i]),W[:,i]) for i in range(4)];X=np.zeros_like(V);Vt=than(V)
    for i,t in enumerate(ten):
        w=A[:,i:i+1]
        if t in G: a,b2,M,kd,u=G[t];p=V-a;p=p*s0 if u is None else p*s0+np.outer(p@u,u)*(kd-s0);X+=w*(p@M.T+b2)
        else:X+=w*Vt
    return X,A
if __name__=='__main__':
    X,A=dat(V,J,W)
    Vs=g('sp').reshape(-1,3)/16000.;Fs=g('si').reshape(-1,3).astype(int);Js=g('sj').reshape(-1,4).astype(int);Ws=g('sw').reshape(-1,4)/255.;Ws/=Ws.sum(1)[:,None];Xs,_=dat(Vs,Js,Ws);np.savez('quan.npz',V=Xs,F=Fs)
    np.savez('dang.npz',V=X,F=F)
    v,f=trimesh.remesh.subdivide_loop(X,F,iterations=1);np.savez('dang-min.npz',V=v,F=f)
