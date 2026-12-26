"""Bàn tay: nắn bàn tay MakeHuman theo đúng khớp ngón của bộ xương thật, giữ bề ngang của từng ngón, rồi nặn thêm khối.

Cách cũ kéo riêng từng điểm theo xương gần nhất nên ngón bị bẹt và dính nhau. Ở đây dùng một phép nắn trơn cho cả không gian, đi qua các mốc quanh từng khớp."""
import numpy as np
from scipy.interpolate import RBFInterpolator

U = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
buoc = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
RONG = {1: 1.12, 2: 1.12, 3: 1.12, 4: 1.12, 5: 1.10}   # bề ngang ngón so với bàn tay MakeHuman (ngón của nam: ngón trỏ rộng khoảng 18 mm)
LAT = np.array([-1., 1, 1])


def _khung(d, s): d = U(d); s = U(s - d * (s @ d)); return np.stack([d, s, np.cross(d, s)], 1)


def _truc(h):
    """Dọc bàn tay, ngang về phía ngón trỏ, vuông góc mặt tay (chỉ ra phía lòng tay) của tay trái."""
    f = U(h('finger3-1') - h('wrist')); k = h('finger2-1') - h('finger5-1'); k = U(k - f * (k @ f)); return f, k, np.cross(f, k)


def _chuoi(h, tail, i): return [h(f'finger{i}-{q}') for q in (1, 2, 3)] + [tail(f'finger{i}-3')]


def moc(n, B, dau_ngon):
    """Các cặp mốc (MakeHuman, bộ xương thật) của tay trái."""
    a, b = (lambda q: n.head[q + '.L']), (lambda q: B.head[q + '.L']); at, bt = (lambda q: dau_ngon[q]), (lambda q: B.tail[q + '.L']); Fa, Fb = _truc(a), _truc(b); A, C = [], []
    def them(p, q, Ka, Kb, r, s):
        A.append(p); C.append(q)
        for x in (1, 2):
            for g in (-1, 1): A.append(p + Ka[:, x] * g * r); C.append(q + Kb[:, x] * g * r * s)
    for i in range(1, 6):
        ca, cb = _chuoi(a, at, i), _chuoi(b, bt, i); cb[3] = cb[3] + U(cb[3] - cb[2]) * .0035   # da đầu ngón dày hơn đầu xương
        sa, sb = (Fa[1], Fb[1]) if i > 1 else (Fa[2], Fb[2]); K = [(_khung(q - p, sa), _khung(v - u, sb)) for p, q, u, v in zip(ca, ca[1:], cb, cb[1:])]
        for q in range(4):
            ka, kb = K[min(q, 2)]
            if q in (1, 2): ka, kb = _khung(ka[:, 0] + K[q - 1][0][:, 0], sa), _khung(kb[:, 0] + K[q - 1][1][:, 0], sb)
            if q == 3: A.append(ca[3]); C.append(cb[3]); continue
            them(ca[q], cb[q], ka, kb, .007, RONG[i] if q or i == 1 else 1.05)
            them((ca[q] + ca[q + 1]) / 2, (cb[q] + cb[q + 1]) / 2, *K[q], .007, RONG[i])
        if i > 1:   # xương bàn tay
            for t in (.35, .7): them(a('wrist') + (ca[0] - a('wrist')) * t, b('wrist') + (cb[0] - b('wrist')) * t, np.stack(Fa, 1), np.stack(Fb, 1), .010, 1.05)
    la, lb = U(a('wrist') - a('lowerarm01')), U(b('wrist') - b('lowerarm01'))
    for t in (0, .03, .06, .10): them(a('wrist') - la * t, b('wrist') - lb * t, _khung(la, Fa[1]), _khung(lb, Fb[1]), .020, 1.05)
    return np.array(A), np.array(C)


def nan(n, B, P, Q, W, ten):
    """P: đỉnh ở lưới MakeHuman; Q: vị trí cũ ở tư thế nghỉ. Trả về Q với hai bàn tay mới."""
    Q = Q.copy()
    for sd, m in (('L', np.ones(3)), ('R', LAT)):
        t = W[:, [a for a, b in enumerate(ten) if b.endswith('.' + sd) and b.startswith(('wrist', 'finger', 'metacarpal', 'lowerarm'))]].sum(1); h = lambda q: n.head[q + '.L']; la = U(h('wrist') - h('lowerarm01')); p = P * m; doc = (p - h('wrist')) @ la
        if sd == 'L':
            ngon = {f'finger{i}-3': None for i in range(1, 6)}
            for i in range(1, 6):   # đầu ngón thật của lưới, không phải đầu xương MakeHuman
                j = ten.index(f'finger{i}-3.L'); k = np.flatnonzero(W[:, j] > .6); d = U(n.tail[f'finger{i}-3.L'] - n.head[f'finger{i}-3.L']); o = n.head[f'finger{i}-3.L']; s = (P[k] - o) @ d; ngon[f'finger{i}-3'] = o + d * s.max()
            r = RBFInterpolator(*moc(n, B, ngon), kernel='linear', smoothing=0)
        k = np.flatnonzero((t > .5) & (doc > -.075)); w = buoc(-.070, -.020, doc[k])[:, None]; Q[k] = Q[k] * (1 - w) + r(p[k]) * m * w
    return Q
