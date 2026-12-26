"""Đo góc khớp theo quy ước lâm sàng, từ hướng và vị trí xương sau khi giải tư thế (không lấy từ lệnh điều khiển). Đơn vị: độ."""
import numpy as np

from bo_xuong import CO, LUNG
from tu_the import U, logm

def _ba_truc(A, B):
    """Góc của B so với A quanh ba trục của A: gập ra trước, xoay sang trái, nghiêng sang trái."""
    x, y, z = np.degrees(logm(A.T @ B)); return x, y, -z


def _goc(a, b): return float(np.degrees(np.arccos(np.clip(U(a) @ U(b), -1, 1))))


def do(rig, G, P):
    """Trả về mọi góc khớp của một tư thế. Bên trái và phải có đuôi .L, .R."""
    r = {}
    for ds in (LUNG, CO + ['head']):
        for b in ds: r[b] = _ba_truc(G[rig.par[b]], G[b])
    vung = lambda ds: np.sum([r[b] for b in ds], 0); r['that_lung'], r['nguc'], r['co'] = vung(LUNG[:5]), vung(LUNG[5:]), vung(CO + ['head']); r['than'] = r['that_lung'] + r['nguc']
    for sd, sg in (('L', 1), ('R', -1)):
        q = rig.R[sd]; at = lambda b: P[b + '.' + sd]; N = G['nguc']; B = G['shoulder01.' + sd]
        u, l = U(at('lowerarm01') - at('upperarm01')), U(at('wrist') - at('lowerarm01')); un = N.T @ u * [sg, 1, 1]
        r['vai.' + sd] = _goc(un, [0, -1, 0]); r['vai_truoc.' + sd] = float(np.degrees(np.arctan2(un[2], un[0])))
        n = np.array([-sg * .57, 0, .82]); W = N.T @ B; v = np.array([sg * .82, 0, .57]); w = W @ v; r['ba_vai.' + sd] = float(np.degrees(np.arctan2(w[1], w @ v))); r['chom.' + sd] = r['vai.' + sd] - r['ba_vai.' + sd]
        r['khuyu.' + sd] = _goc(u, l); ln = N.T @ l; r['vai_xoay_ngoai.' + sd] = float(np.degrees(np.arctan2(ln[1], ln[2])))   # chỉ có nghĩa khi tay dang ngang, khuỷu gập vuông
        GL = G['lowerarm01.' + sd]; b0 = -q['u'] + (q['u'] @ q['l']) * q['l']; b = GL @ U(b0); p = G['lowerarm02.' + sd] @ q['p']; p = p - l * (p @ l); b = b - l * (b @ l)
        r['ngua.' + sd] = 90 - _goc(p, b)
        H = G['wrist.' + sd]; f, pp, a = H @ q['f'], H @ q['p'], H @ q['a']; r['co_tay_gap.' + sd] = float(np.degrees(np.arcsin(np.clip(-(l @ pp), -1, 1)))); r['co_tay_quay.' + sd] = float(np.degrees(np.arcsin(np.clip(-(l @ a), -1, 1))))
        C = G['root']; t, s = U(at('lowerleg01') - at('upperleg01')), U(at('foot') - at('lowerleg01')); tn = C.T @ t * [sg, 1, 1]; t0 = U(rig.h['lowerleg01.' + sd] - rig.h['upperleg01.' + sd]) * [sg, 1, 1]
        r['hong_gap.' + sd] = float(np.degrees(np.arctan2(tn[2], -tn[1]) - np.arctan2(t0[2], -t0[1]))); r['hong_dang.' + sd] = float(np.degrees(np.arcsin(tn[0]) - np.arcsin(t0[0])))
        K = C.T @ G['upperleg02.' + sd]; x = K @ np.array([1., 0, 0]); r['hong_xoay_ngoai.' + sd] = float(sg * np.degrees(np.arctan2(-x[2], x[0]))) if abs(r['hong_gap.' + sd]) < 60 else None
        r['goi.' + sd] = _goc(t, s) - _goc(rig.h['lowerleg01.' + sd] - rig.h['upperleg01.' + sd], rig.h['foot.' + sd] - rig.h['lowerleg01.' + sd])
        s0 = U(rig.h['foot.' + sd] - rig.h['lowerleg01.' + sd]); mui = U((rig.n.mui_nghi[sd] - rig.h['toes.' + sd]) * [1, 0, 1]); r['co_chan_len.' + sd] = _goc(-s0, mui) - _goc(-s, G['foot.' + sd] @ mui); r['ngon_chan.' + sd] = _goc(G['foot.' + sd] @ mui, G['toes.' + sd] @ mui)
    return r
