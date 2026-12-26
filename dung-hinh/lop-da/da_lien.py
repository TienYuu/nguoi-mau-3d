"""Chạy bộ dựng, lưu thêm mặt da liền ở cẳng tay và bàn tay (trước khi thân lùi dưới cơ)."""
import sys,os; from doc import GOC; sys.path.insert(0,GOC+'/dung-hinh')
if __name__=='__main__':
    import than,numpy as np; g=than.lui
    def lui(P,N,co,L,giu): np.save('da_lien.npy',P); return g(P,N,co,L,giu)
    than.lui=lui; import xuat; from giai_phau import GiaiPhau
    G=GiaiPhau(); G.nuong(); B=xuat.BoXuong(G.n,G.D); dv=xuat.khoi_co.DatVao(G,B); Y,NY=than.canh_bam(G,dv); 
    try: r=than.dung(G,Y,NY,[],B,xuat.Khop(G.n,G.D))
    except Exception as e: print('lỗi',e); raise
    P,F,W,uv,FT,N,T,giu,dau=r; np.savez('tay_goc.npz',P=np.load('da_lien.npy'),T=T,W=W); print(len(P),len(T),B.bones[:3])
