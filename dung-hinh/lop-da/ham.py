"""Hàm chung về lưới và gắn xương."""
from doc import *
from scipy import ndimage as nd, sparse as sp
from scipy.spatial import cKDTree
import trimesh
bs=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
M,_=glb(); B={k:np.concatenate([M['than'][k],M['co'][k]]) for k in('P','N','J','W','C','CO')}; NB=91
def lap(I,n):
    a=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]); A=sp.coo_matrix((np.ones(len(a)*2),(np.r_[a[:,0],a[:,1]],np.r_[a[:,1],a[:,0]])),shape=(n,n)).tocsr(); A.data[:]=1; return sp.diags(1/np.maximum(A.sum(1).A1 if hasattr(A.sum(1),'A1') else np.asarray(A.sum(1)).ravel(),1))@A
def vien(I):
    """Cạnh mép, theo chiều của tam giác."""
    a=np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]); k=set(map(tuple,a[:,::-1])); return np.array([e for e in map(tuple,a) if e not in k])
def phap(P,I):
    N=np.zeros_like(P); f=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]); [np.add.at(N,I[:,a],f) for a in range(3)]; return N/(np.linalg.norm(N,axis=1)[:,None]+1e-12)
def gan(P,G,I,mon,lan):
    """Trọng số xương, tâm xoay lấy từ thân gần nhất rồi làm mịn trên mặt vải."""
    W=np.zeros((len(P),NB)); C=np.zeros((len(P),3)); nach=np.zeros(len(P))
    for sg in(1,-1,0):
        doi=(np.abs(G[:,0])>.012) if sg else None; q=np.flatnonzero((G[:,0]*sg>0) if sg else np.zeros(len(P),bool)); 
        if not len(q): continue
        c=np.flatnonzero(B['P'][:,0]*sg>-.02); r=B['P'][c]
        if 'quan' in mon or 'giay' in mon or 'tat' in mon: g=r[:,1]<1.12; c=c[g]; r=r[g]; g=np.abs(r[:,0])<.26; c=c[g]; r=r[g]
        elif 'ao' in mon: g=~((r[:,1]<1.10)&(np.abs(r[:,0])>.30)&(r[:,2]>.15)); c=c[g]; r=r[g]
        h,j=cKDTree(r).query(G[q],k=12); w=1/(h+.01)**2; w/=w.sum(1)[:,None]; c=c[j]
        for a in range(12):
            for b in range(8): np.add.at(W,(q,B['J'][c[:,a],b]),w[:,a]*B['W'][c[:,a],b])
        C[q]=((B['C'][c]-B['P'][c])*w[...,None]).sum(1); nach[q]=(B['CO'][c][...,3]*w).sum(1)
    W/=W.sum(1)[:,None]+1e-9; L=lap(I,len(P))
    for _ in range(lan): W=.5*W+.5*(L@W); C=.5*C+.5*(L@C); nach=.5*nach+.5*(L@nach)
    return W,C+P,nach
