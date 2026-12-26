"""Vỏ cơ, bước 1: dựng từng cơ và khung xương như xuat.py, ghi ra co.pkl và xt.pkl trong thư mục tạm."""
import sys,os,pickle;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import numpy as np, khoi_co, than
from bo_xuong import BoXuong
from giai_phau import GiaiPhau
import xuong_that
G=GiaiPhau(); G.nuong(); B=BoXuong(G.n,G.D); dv=khoi_co.DatVao(G,B); Y,NY=than.canh_bam(G,dv)
co=khoi_co.dung(G,dv,(Y,NY,B.doi_trong_so(G.goc[5],G.n.bones,G.goc[1])))
pickle.dump([{k:x[k] for k in('ten','nhom','P','N','I','u','t','gan','sau','tam','lop','ngoai')} for x in co],open('co.pkl','wb'))
pickle.dump(xuong_that.dung(B),open('xt.pkl','wb'))
