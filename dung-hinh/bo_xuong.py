"""Bộ xương của người mẫu, lấy tâm khớp từ xương thật trong mô hình giải phẫu.

Thân, đầu và chân giữ nguyên hình gốc. Riêng hai tay được đưa ra tư thế nghỉ dang vừa phải (hướng tay của MakeHuman) mà không kéo giãn:
mỗi xương chỉ xoay, giữ đúng chiều dài thật.
"""
import numpy as np
from scipy.spatial import cKDTree

from giai_phau import U_
from giai_phau_khop import NGON, khop_giai_phau
from tu_the import U, frame, minrot, rot

THU_TU_SO = {'First': 1, 'Second': 2, 'Third': 3, 'Fourth': 4, 'Fifth': 5, 'Sixth': 6, 'Seventh': 7, 'Eighth': 8, 'Ninth': 9, 'Tenth': 10, 'Eleventh': 11, 'Twelfth': 12}
LUNG = ['L5', 'L4', 'L3', 'L2', 'L1'] + [f'T{k}' for k in range(12, 0, -1)]
CO = ['C7', 'C6', 'C5', 'C4', 'C3', 'C2', 'C1']
DOT = LUNG + CO


def ten_dot(ten):
    """'Fifth lumbar vertebra' -> 'L5'. Không phải đốt sống thì trả về None."""
    if ten == 'Atlas': return 'C1'
    if ten == 'Axis': return 'C2'
    t = ten.split()
    if len(t) == 3 and t[2] == 'vertebra': return {'lumbar': 'L', 'thoracic': 'T', 'cervical': 'C'}[t[1]] + str(THU_TU_SO[t[0]])


def cau(P):
    """Tâm mặt cầu khớp nhất với các điểm, dùng cho chỏm xương."""
    return np.linalg.lstsq(np.c_[2 * P, np.ones(len(P))], (P ** 2).sum(1), rcond=None)[0][:3]


def khop_that(X):
    """Tâm các khớp ở tư thế gốc của mô hình giải phẫu (bên trái và giữa người)."""
    P = lambda n: X[n]['P']; J = khop_giai_phau(X); J = {k: v for k, v in J.items() if not k.startswith(('spine', 'neck'))}
    # cột sống: đốt trên xoay quanh điểm nằm ở mặt trên của đốt dưới, hơi lùi ra sau tâm đĩa đệm
    dia = {}
    for n in X:
        if 'Intervertebral disk of' in n:
            q = n.replace('Intervertebral disk of ', ''); q = 'C2' if q == 'axis' else ten_dot(q[0].upper() + q[1:]); D = P(n); c = D.mean(0); v = np.linalg.eigh(np.cov((D - c).T))[1][:, 0]; v = v * np.sign(v[1]); dia[q] = np.r_[0, (c - v * np.ptp((D - c) @ v) * .4)[1:]] - [0, 0, .004]
    dia['T12'] = (dia['T11'] + dia['L1']) / 2
    for d in DOT[:-1]: J[d] = dia[d]
    rang = P('Axis'); J['C1'] = np.r_[0, rang[:, 1].max() - .008, rang[rang[:, 1] > rang[:, 1].max() - .01][:, 2].mean()]   # đốt đội xoay quanh mỏm răng của đốt trục
    J['head'] = np.r_[0, P('Atlas')[:, 1].max(), P('Atlas')[:, 2].mean() + .004]; J['nguc'] = J['T4'].copy()
    f = P('Left femur'); t = f[f[:, 1] > f[:, 1].max() - .06]; J['upperleg01'] = cau(t[t[:, 0] < t[:, 0].min() + .028]); J['root'] = np.r_[0, J['upperleg01'][1:]]
    h = P('Left humerus'); t = h[h[:, 1] > h[:, 1].max() - .05]; J['upperarm01'] = cau(t[t[:, 0] < t[:, 0].min() + .028])
    lc = f[f[:, 1] < f[:, 1].min() + .045]; J['lowerleg01'] = np.r_[(lc[:, 0].min() + lc[:, 0].max()) / 2, f[:, 1].min() + .023, (lc[:, 2].min() + lc[:, 2].max()) / 2 - .004]   # trục gập gối qua hai lồi cầu đùi
    c = P('Left clavicle'); J['clavicle'] = c[c[:, 0] < c[:, 0].min() + .014].mean(0); J['shoulder01'] = c[c[:, 0] > c[:, 0].max() - .014].mean(0)
    r = P('Left radius'); u = P('Left ulna'); J['quay'] = r[r[:, 1] > r[:, 1].max() - .012].mean(0); J['tru'] = u[u[:, 1] < u[:, 1].min() + .012].mean(0)
    a = P('Left calcaneus'); m1, m5 = P('Left first metatarsal bone'), P('Left fifth metatarsal bone'); dau = lambda m: m[m[:, 2] > m[:, 2].max() - .012].mean(0); J['toes'] = (dau(m1) * .6 + dau(m5) * .4); J['mui'] = P('Distal phalanx of left big toe').mean(0)
    return J


class BoXuong:
    """Cùng cách dùng với Nguoi: bones, par, ix, head, tail. Thêm A, goc, dich: phép xoay từ tư thế nghỉ về tư thế gốc của từng xương."""
    def __init__(s, n, D):
        X = {d['name']: d for d in D}; s.X = X; J = khop_that(X); s.J = J; mh = n.head; mt = n.tail; lat = np.array([-1., 1, 1]); S = np.diag(lat)
        s.par = {'root': None}; cha = 'root'
        for d in LUNG: s.par[d] = cha; cha = d
        for d in CO: s.par[d] = cha; cha = d
        s.par['head'] = 'C1'; s.par['nguc'] = 'T4'
        for sd in 'LR':
            c = {'clavicle': 'nguc', 'shoulder01': 'clavicle', 'upperarm01': 'shoulder01', 'upperarm02': 'upperarm01', 'lowerarm01': 'upperarm02', 'lowerarm02': 'lowerarm01', 'wrist': 'lowerarm02', 'upperleg01': 'root', 'upperleg02': 'upperleg01', 'lowerleg01': 'upperleg02', 'lowerleg02': 'lowerleg01', 'foot': 'lowerleg02', 'toes': 'foot'}
            for i in range(1, 5): c[f'metacarpal{i}'] = 'wrist'
            for i in range(1, 6):
                for k in range(1, 4): c[f'finger{i}-{k}'] = (f'finger{i}-{k-1}' if k > 1 else 'wrist' if i == 1 else f'metacarpal{i-1}')
            for k, v in c.items(): s.par[f'{k}.{sd}'] = v if v in ('nguc', 'root') else f'{v}.{sd}'
        s.bones = list(s.par); s.ix = {b: i for i, b in enumerate(s.bones)}; I = np.eye(3); A = {b: I for b in s.bones}; goc = {}; head = {}; tail = {}
        for b in ['root', 'head', 'nguc'] + DOT: goc[b] = head[b] = J[b]
        tail['head'] = J['head'] + [0, .15, 0]
        # bên trái, rồi lật sang phải
        L = {}; H = lambda b: mh[b + '.L']; e = J; bA = {}; giua = lambda a, b, t: a + (b - a) * t
        for b in ('clavicle', 'shoulder01', 'upperleg01', 'lowerleg01', 'foot', 'toes'): L[b] = (e[b], e[b], I)
        L['upperleg02'] = (giua(e['upperleg01'], e['lowerleg01'], .25),) * 2 + (I,); L['lowerleg02'] = (giua(e['lowerleg01'], e['foot'], .5),) * 2 + (I,)
        cu = np.cross(H('lowerarm01') - H('upperarm01'), H('wrist') - H('lowerarm01')); hM = U(cu) * (-1 if cu[0] < 0 else 1); hE = J['banle']
        lM, lE = U(H('wrist') - H('lowerarm01')), U(e['wrist'] - e['lowerarm01']); uM, uE = U(H('lowerarm01') - H('upperarm01')), U(e['lowerarm01'] - e['upperarm01'])
        kM, kE = H('finger2-1') - H('finger5-1'), e['finger2-1'] - e['finger5-1']; fM, fE = H('finger3-1') - H('wrist'), e['finger3-1'] - e['wrist']; pM, pE = U(np.cross(fM, kM)), U(np.cross(fE, kE))
        xoay = lambda dm, sm, de, se: frame(de, se) @ frame(dm, sm).T   # nghỉ -> gốc
        Au = xoay(uM, hM, uE, hE); Af = xoay(lM, hM, lE, hE); sh = e['upperarm01']; el = sh + Au.T @ (e['lowerarm01'] - sh); wr = el + Af.T @ (e['wrist'] - e['lowerarm01'])
        L['upperarm01'] = (sh, sh, Au); L['upperarm02'] = (sh + Au.T @ ((e['lowerarm01'] - sh) * .28), giua(sh, e['lowerarm01'], .28), Au); L['lowerarm01'] = (el, e['lowerarm01'], Af)
        # bàn tay ở tư thế nghỉ của MakeHuman; xương quay đi theo bàn tay, xương trụ đi theo khuỷu
        Ah = xoay(fM, kM, fE, kE); wA = lambda v, a: U(v - a * (v @ a)); aM, aE = wA(hM, lM), wA(hE, lE); bM, bE = wA(kM, lM), wA(kE, lE); goc_ = lambda a, b, ax: np.arctan2(np.cross(a, b) @ ax, a @ b); tw = np.degrees(goc_(aM, bM, lM) - goc_(aE, bE, lE)); tw = (tw + 180) % 360 - 180; s.xoan_nghi = tw
        rh = el + Af.T @ (e['quay'] - e['lowerarm01']); ax = U(wr - rh); Rr = rot(ax, tw) @ Af.T   # gốc -> nghỉ của xương quay
        L['lowerarm02'] = (rh, e['quay'], Rr.T); tru = wr + Rr @ (e['tru'] - e['wrist']); v0 = Af.T @ (e['tru'] - e['lowerarm01'])
        L['lowerarm01'] = (el, e['lowerarm01'], (minrot(v0, tru - el) @ Af.T).T); s.tru = {'L': tru, 'R': tru * lat}
        L['wrist'] = (wr, e['wrist'], Ah)
        # bàn chân gốc xoè ra 25 độ; tư thế nghỉ xoè 7 độ, để góc bàn chân ghi trong các bài vẫn đúng nghĩa
        Fc = rot([0, 1, 0], 18); L['foot'] = (e['foot'], e['foot'], Fc); L['toes'] = (e['foot'] + Fc.T @ (e['toes'] - e['foot']), e['toes'], Fc)
        for i in range(1, 5): L[f'metacarpal{i}'] = (wr + Ah.T @ (e[f'metacarpal{i}'] - e['wrist']), e[f'metacarpal{i}'], Ah)
        for i in range(1, 6):
            cho = wr + Ah.T @ (e[f'finger{i}-1'] - e['wrist'])
            for q in range(1, 4):
                b = f'finger{i}-{q}'; dm = (H(f'finger{i}-{q+1}') if q < 3 else mt[b + '.L']) - H(b); de = (e[f'finger{i}-{q+1}'] if q < 3 else e[f'tip{i}']) - e[b]; Aq = xoay(dm, kM if i > 1 else pM, de, kE if i > 1 else pE); L[b] = (cho, e[b], Aq); cho = cho + Aq.T @ de
            tail[f'finger{i}-3.L'] = cho; tail[f'finger{i}-3.R'] = cho * lat
        for b, (h, g, a) in L.items(): head[b + '.L'], goc[b + '.L'], A[b + '.L'] = h, g, a; head[b + '.R'], goc[b + '.R'], A[b + '.R'] = h * lat, g * lat, S @ a @ S
        s.head = head; s.tail = tail; s.A = np.stack([A[b] for b in s.bones]); s.g = np.stack([head[b] for b in s.bones]); s.e = np.stack([goc[b] for b in s.bones])
        s.mui = {'L': J['mui'], 'R': J['mui'] * lat}; m = e['foot'] + Fc.T @ (J['mui'] - e['foot']); s.mui_nghi = {'L': m, 'R': m * lat}   # đầu ngón cái ở tư thế gốc, và ở tư thế nghỉ

    # ---- trọng số ----
    def doan(s):
        """Xương thật chia theo tầng: khung chậu, từng đốt kèm đôi xương sườn, xương ức, sọ. Dùng để biết thịt ở đâu đi theo đốt nào."""
        T = {b: [] for b in ['root', 'head', 'nguc'] + DOT}
        for t, d in s.X.items():
            if d['layer'] != 'skeleton': continue
            k = ten_dot(t)
            if k: T[k].append(d['P'])
            elif t in ('Sacrum', 'Left hip bone', 'Right hip bone'): T['root'].append(d['P'])
            elif t in ('Body of sternum', 'Manubrium', 'Xiphoid process') or 'costal cartilage' in t: T['nguc'].append(d['P'])
            elif t.endswith(' rib'): T['T' + str(THU_TU_SO[t.split()[1].capitalize()])].append(d['P'])
            elif t in ('Occipital bone', 'Frontal bone', 'Mandible', 'Left temporal bone', 'Right temporal bone', 'Left parietal bone', 'Right parietal bone'): T['head'].append(d['P'])
        return {k: cKDTree(np.concatenate(v)) for k, v in T.items()}

    def doi_trong_so(s, W, ten, P, mem=.016):
        """Từ trọng số theo xương MakeHuman (cột `ten`) sang bộ xương này. P: vị trí ở tư thế gốc của mô hình giải phẫu."""
        R = np.zeros((len(P), len(s.bones))); than = np.zeros(len(P))
        for i, b in enumerate(ten):
            if b in s.ix and b != 'root' and b != 'head': R[:, s.ix[b]] += W[:, i]
            else: than += W[:, i]
        if not hasattr(s, 'cay'): s.cay = s.doan()
        for sd in 'LR':   # mũi chân tách khỏi bàn chân ở hàng khớp ngón
            t, c = s.e[s.ix['toes.' + sd]], s.e[s.ix['foot.' + sd]]; h = U((s.mui[sd] - t) * [1, 0, 1]); x = np.clip(((P - t) @ h + .012) / .024, 0, 1); x = x * x * (3 - 2 * x); i, j = s.ix['foot.' + sd], s.ix['toes.' + sd]; R[:, j] = R[:, i] * x; R[:, i] *= 1 - x
        k = list(s.cay); d = np.stack([s.cay[b].query(P)[0] for b in k], 1); w = np.exp(-((d - d.min(1, keepdims=True)) / mem) ** 2); w /= w.sum(1, keepdims=True)
        a, h = truoc(P); a = a * np.where(w[:, k.index('head')] > .02, 0, 1); w *= (1 - a)[:, None]; w[:, k.index('nguc')] += a * h; w[:, k.index('root')] += a * (1 - h)
        for a, b in enumerate(k): R[:, s.ix[b]] += w[:, a] * than
        return R

    def ve_nghi(s, P, W):
        """Đưa điểm từ tư thế gốc về tư thế nghỉ. Trộn góc xoay quanh điểm gần nhất trên xương nên cẳng tay vặn 97 độ cũng không bị thắt lại."""
        if not hasattr(s, 'qn'):
            s.qn = np.stack([_quat(a.T) for a in s.A]); con = {b: [c for c in s.bones if s.par[c] == b] for b in s.bones}
            s.cuoi = np.stack([s.e[s.ix[con[b][0]]] if con[b] else s.e[s.ix[b]] for b in s.bones])
        q = W @ s.qn; q /= np.linalg.norm(q, axis=1, keepdims=True); c = np.zeros_like(P); ra = np.zeros_like(P)
        for i in np.flatnonzero(W.max(0) > 1e-4):
            a, b = s.e[i], s.cuoi[i]; d = b - a; t = np.clip((P - a) @ d / (d @ d + 1e-9), 0, 1); c += W[:, i:i + 1] * (a + t[:, None] * d)
        for i in np.flatnonzero(W.max(0) > 1e-4): ra += W[:, i:i + 1] * ((c - s.e[i]) @ s.A[i] + s.g[i])
        u, w = q[:, :3], q[:, 3:]; v = P - c; return ra + v + 2 * np.cross(u, np.cross(u, v) + w * v)


def truoc(P):
    """Thành bụng và mặt trước lồng ngực không bám từng đốt sống mà căng giữa xương ức và khung chậu.
    Trả về mức thuộc mặt trước (0..1) và phần đi theo lồng ngực: 0 ở mào chậu, 1 từ mỏm mũi kiếm trở lên."""
    mem = lambda x: (lambda y: y * y * (3 - 2 * y))(np.clip(x, 0, 1)); x, y, z = P.T; h = np.clip((y - .965) / .25, 0, 1); h = .7 * h + .3 * mem(h)
    r = mem((np.hypot(x, z + .01) - .05) / .06); a = np.maximum(mem((z + .03) / .1), r * np.maximum(1 - h, .75 * mem((y - 1.15) / .1))); return a * mem((1.44 - y) / .05), h


def _quat(R):
    from tu_the import logm
    w = logm(R); n = np.linalg.norm(w); return np.array([0, 0, 0, 1.]) if n < 1e-9 else np.r_[w / n * np.sin(n / 2), np.cos(n / 2)]
