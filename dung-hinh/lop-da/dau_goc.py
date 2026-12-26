"""Đầu mượt: dáng trung bình của MakeHuman (CC0), mắt để trơn, không theo mặt của ai. Ra đỉnh, tam giác và chỗ đặt mắt."""
import sys,os,time; from doc import *; sys.path.insert(0,GOC+'/dung-hinh');
import nguoi; from nguoi import target; from scipy import ndimage as nd; import trimesh; from skimage import measure
h=.00125; lo=np.array([-.115,1.40,-.135]); so=np.array([185,264,232]); bs=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
V0,_,F=nguoi.read_obj(); n=0; V=V0.copy()
for r in('asian','caucasian','african'): V+=target(f'macrodetails/{r}-male-young')/3
for m,w in(('averagemuscle',.4),('maxmuscle',.6)): V+=w*(target(f'macrodetails/universal-male-young-{m}-averageweight')+.6*target(f'macrodetails/proportions/male-young-{m}-averageweight-idealproportions'))
Q=np.array([[q[0] for q in f] for f in F]); T=np.r_[Q[:,:3],Q[:,[0,2,3]]]
g=None; mat={'l':set(),'r':set()}
for l in open(nguoi.MH+'3dobjs/base.obj'):
    p=l.split()
    if p and p[0]=='g': g=p[1]
    elif p and p[0]=='f' and g in('helper-l-eye','helper-r-eye'): mat[g[7]]|={int(x.split('/')[0])-1 for x in p[1:]}
u=np.unique(T); V=V*.1; top=V[u,1].max()
np.savez('mh2.npz',V=V,T=T,top=top,l=np.array(sorted(mat['l'])),r=np.array(sorted(mat['r'])))
