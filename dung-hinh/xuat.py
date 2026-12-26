"""Dựng và ghi người mẫu: python -I dung-hinh/xuat.py [thư mục ra]. Mất khoảng 2 phút, cần dữ liệu MakeHuman và Écorché (xem README)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

import khoi_co, than, xuong_that
from bo_xuong import BoXuong
from giai_phau import GiaiPhau, luoi_uv
from giai_phau_khop import Khop
from glb import Glb
from tam_xoay import nach, tam_xoay
from ten_co import NHOM, viet
from tu_the import Khung

GHI_NGUON = ('Nguoi: MakeHuman (CC0). Co: Ecorche (github.com/Charleeh/ecorche), CC BY-SA 4.0, da chinh sua. Based on BodyParts3D, (c) The Database Center for Life Science, '
             'CC BY 4.0, and Z-Anatomy by Gauthier Kervyn, CC BY-SA 4.0. Tep nay: CC BY-SA 4.0')

LO_RA = ('rhomboid', 'iliocostalis thoracis')


def tam_xuong(W, k=8):
    """Giữ 8 xương mạnh nhất của mỗi đỉnh."""
    j = np.argsort(-W, 1)[:, :k]; w = np.take_along_axis(W, j, 1); return j.astype('u1'), w / w.sum(1, keepdims=True)


def diem_do(ds):
    """Đường đo gọn cho app: [x, y, z, xương, trọng số, ...] mỗi điểm."""
    ra = []
    for p, w in ds:
        j = np.argsort(-w)[:4]; v = w[j] / w[j].sum(); ra.append([*np.round(p, 4).tolist(), *[z for a, b in zip(j, v) if b > .02 for z in (int(a), round(float(b), 3))]])
    return ra


def diem_neo(x, C, nach, m0):
    """Chỗ bám cho app: đầu nào, vị trí, tâm xoay, độ nách, rồi trọng số của xương thật và trọng số của khối cơ ở đó."""
    tho = lambda w: [z for b in np.argsort(-w)[:6] if w[b] > .01 for z in (int(b), round(float(w[b] / np.sort(w)[-6:].sum()), 3))]
    return [dict(dau=int(d), vuon=v, vt=np.round(p, 4).tolist(), tam=np.round(C[m0 + k].mean(0), 4).tolist(), nach=round(float(nach[m0 + k].mean()), 3), xuong=tho(wx), co=tho(x['W'][k].mean(0))) for d, p, wx, k, v in x['bam']]


def dung(G):
    B = BoXuong(G.n, G.D); dv = khoi_co.DatVao(G, B); Y, NY = than.canh_bam(G, dv); co = khoi_co.dung(G, dv, (Y, NY, B.doi_trong_so(G.goc[5], G.n.bones, G.goc[1])))
    return B, co, than.dung(G, Y, NY, [x for x in co if not x['sau']], B, Khop(G.n, G.D)), xuong_that.dung(B)


def ghi(f, n, mau, pt, co, th, xt):
    P, F, W, uv, FT, N, T, giu, dau = th; g = Glb(); g.j['asset'].update(copyright=GHI_NGUON, generator='nguoi-mau-3d'); g.skeleton(n, 2.)
    C = tam_xoay(P, T, W); m = luoi_uv(P, F, W, uv, FT, N); v = m['src']
    dem = np.cumsum([0] + [len(x['P']) for x in co]); gom = lambda k: np.concatenate([x[k] for x in co]); Pc, Nc, Wc = gom('P'), gom('N'), gom('W'); Ic = np.concatenate([x['I'] + a for x, a in zip(co, dem)])
    tren = sum(not x['sau'] for x in co); m0, i0 = dem[tren], sum(len(x['I']) for x in co[:tren])   # cơ sâu để cuối lưới, và không tính vào độ tối của lớp ngoài
    V, I = np.concatenate([P, Pc[:m0]]), np.concatenate([T, Ic[:i0] + len(P)]); sang = np.concatenate([than.che_khuat(V, np.concatenate([N, Nc[:m0]]), V, I), than.che_khuat(Pc[m0:], Nc[m0:], Pc, Ic[i0:])]); chi = W[:, [a for a, b in enumerate(n.bones) if b.startswith(('wrist', 'finger', 'metacarpal', 'foot', 'toes'))]].sum(1); sang[:len(P)] = np.maximum(sang[:len(P)], .75 * np.clip((chi - .5) / .3, 0, 1))
    i2 = lambda a: g.acc_buoc(np.round(np.clip(a, -1, 1) * 32767).astype('<i2'), 'VEC3', 8); i1 = lambda a: g.acc_buoc(np.round(np.clip(a, -1, 1) * 127).astype('i1'), 'VEC3', 4); b = lambda *a: g.acc_byte(np.round(np.clip(np.stack(a, 1), 0, 255)))
    anh, noi = Image.fromarray((mau * 255).round().astype('u1')).convert('RGB'), Image.fromarray(((pt * .5 + .5) * 255).round().astype('u1'))
    g.mesh('than', m, g.mat('than', g.tex(anh, 'WEBP', 82), g.tex(noi, 'WEBP', 86), rough=.62), dict(_TAM=i2(C[v] / g.ti_le), _CO=b(255 * (1 - dau[v]), giu[v] * 255, sang[:len(P)][v] * 255, nach(n, P)[v] * 255)))
    d, j = cKDTree(P).query(Pc, k=6); h = 1 / (d + .002); h /= h.sum(1, keepdims=True); Cc = Pc + ((C[j] - P[j]) * h[..., None]).sum(1); goi = np.where(Pc[:, :1] > 0, n.head['lowerleg01.L'], n.head['lowerleg01.R']); Cc = Cc + gom('che')[:, None] * (goi - Cc); # cơ trám và cơ chậu sườn ngực lộ ra ở khe dưới xương bả vai khi giơ tay, nên luôn vẽ cùng lớp ngoài
    lo = np.concatenate([np.full(len(x['I']), not x['sau'] or any(q in x['ten'] for q in LO_RA)) for x in co]); ve = np.concatenate([Ic[lo], Ic[~lo]])
    J, w = tam_xuong(Wc); na = nach(n, Pc)
    so = np.repeat(np.arange(len(co)), np.diff(dem)); tho = np.c_[gom('u') / .15, gom('t') * 2 - 1]
    g.mesh('co', dict(P=Pc, N=Nc, J=J, W=w, I=ve.reshape(-1).astype('<u4')), g.mat('co', rough=.55), dict(
        _TAM=i2(Cc / g.ti_le), _CO=b(so, gom('gan') * 255, sang[len(P):] * 255, na * 255), _THO=g.acc_buoc(np.round(np.clip(tho, -1, 1) * 32767).astype('<i2'), 'VEC2', 4),
        _PHONG=i1(gom('v') / khoi_co.PHONG_TOI_DA), _DOI=i1(gom('dN') / 2)),
        dict(phong=khoi_co.PHONG_TOI_DA, lop_tren=int(lo.sum()), nhom=[dict(ma=a, ten=t) for a, t, _ in NHOM], co=[dict(ten=x['ten'], viet=viet(x['ten']), nhom=x['nhom'], tam=x['tam'], lop=x['lop'], diem=diem_do(x['ds']), bam=diem_neo(x, Cc, na, a)) for x, a in zip(co, dem)]))
    J, w = tam_xuong(xt['W'], 4); g.mesh('xuong', dict(P=xt['P'], N=xt['N'], J=J, W=w, I=xt['I'].reshape(-1).astype('<u4')), g.mat('xuong', rough=.6, color=[.80, .74, .62, 1]), dict(_TAM=i2(xt['C'] / g.ti_le)), dict(than=xt['than'], so=xt['so']))   # số tam giác: phần luôn hiện (đầu lưới), sọ (cuối lưới)
    g.save(f); print(f, os.path.getsize(f) // 1024, 'KB;', len(m['P']), 'đỉnh thân,', len(Pc), 'đỉnh cơ,', len(Ic) + len(m['I']) // 3, 'tam giác,', len(co), 'cơ')


if __name__ == '__main__':
    ra = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'model')
    G = GiaiPhau(); mau, pt, _, _ = G.nuong(); n, co, th, xt = dung(G); os.makedirs(ra, exist_ok=True); ghi(ra + '/nguoi-mau.glb', n, mau, pt, co, th, xt); Khung.ghi(n)
