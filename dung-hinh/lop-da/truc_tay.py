"""Trục và khớp của bàn tay, đọc từ tệp người mẫu."""
from doc import *
U=lambda v:v/np.linalg.norm(v)
def khung(j):
    n=[j['nodes'][i] for i in j['skins'][0]['joints']]; nm=[x['name'] for x in n]; cha={c:i for i,x in enumerate(j['nodes']) for c in x.get('children',[])}; H={}
    def at(i): t=np.array(j['nodes'][i].get('translation',[0,0,0])); return t+(at(cha[i]) if i in cha else 0)
    for i in j['skins'][0]['joints']: H[j['nodes'][i]['name']]=at(i)
    return H,nm
def truc(H):
    f=U(H['finger3-1.L']-H['wrist.L']); k=H['finger2-1.L']-H['finger5-1.L']; k=U(k-(k@f)*f); return f,k,np.cross(f,k)   # dọc tay, ngang về ngón trỏ, vuông góc mặt tay
