"""Đưa đai vai của mô hình giải phẫu về vị trí của người đứng.

Dữ liệu gốc chụp từ người nằm ngửa nên xương đòn ngả ra sau 29 độ (người đứng: 19) và hai mỏm vai chỉ cách nhau 33 cm (nam Nhật cùng chiều cao: 39,7 ± 1,5).
Ở đây xương đòn quay quanh khớp ức đòn, bả vai và cả cánh tay đi theo cứng, cơ bắc giữa thân và vai giãn theo.
Số đích và nguồn ở mục `skeleton` của chuan/chuan.json.
"""
import numpy as np
from scipy.spatial import cKDTree

LUI, CAO = 19.2, 7.     # độ: xương đòn ngả ra sau, ngóc lên ở tư thế đứng
DAI_DON = 1.03          # xương đòn gốc hơi ngắn: 153 mm, nam trung bình 156 ± 8
UC_DON = .004           # m, đầu trong xương đòn dịch ra ngoài: hai đầu trong gốc chỉ cách nhau 17 mm
XOAY_BA_VAI = 7.        # độ, phiến bả vai quay ra trước quanh khớp cùng đòn để vẫn ôm sát xương sườn
MEM = .012              # m, độ mềm của chỗ chuyển giữa hai phần

TAY = ('humerus', 'radius', 'ulna', 'carpal', 'phalanx', 'scaphoid', 'lunate', 'triquetrum', 'pisiform', 'trapezium', 'trapezoid', 'capitate', 'hamate')
CO_TAY = ('biceps brachii', 'triceps brachii', 'brachialis', 'coracobrachialis', 'anconeus', 'brachioradialis', 'carpi', 'palmaris', 'digitorum superficialis', 'digitorum profundus', 'extensor digitorum',
          'extensor digiti', 'pronator', 'supinator', 'pollicis', 'indicis', 'hand', 'retinaculum of', 'lumbrical', 'interosse', 'digiti minimi')
CO_VAI = {'deltoid': 'dbt', 'pectoralis major': 'tdc', 'latissimus dorsi': 'tbc', 'teres': 'bc', 'infraspinatus': 'bc', 'supraspinatus': 'bc', 'subscapularis': 'bc', 'trapezius': 'tdb', 'rhomboid': 'tb',
          'serratus anterior': 'tb', 'pectoralis minor': 'tb', 'levator scapulae': 'tb', 'omohyoid': 'tb', 'subclavius': 'td', 'sternocleidomastoid': 'td'}   # t thân, d xương đòn, b bả vai, c cánh tay


def _phan(d):
    """Các phần mà một xương hay cơ bám vào. Rỗng: đứng yên."""
    t = d['name'].lower()
    if any(q in t for q in ('toe', 'foot', 'metatarsal', 'hallucis')): return ''
    if d['layer'] == 'skeleton': return 'd' if t.endswith('clavicle') else 'b' if t.endswith('scapula') else 'c' if any(q in t for q in TAY) else ''
    for q, x in CO_VAI.items():
        if q in t: return 'dbc' if q == 'deltoid' else x
    if 'longus' in t and 'digitorum' in t or 'biceps femoris' in t: return ''
    return 'bc' if any(q in t for q in CO_TAY) else ''


def _muot(P, w, k=24, lan=6):
    """Làm mượt trọng số theo các đỉnh gần nhau, để tấm cơ mỏng không bị xé khi thân và vai dời khác nhau."""
    w = w / w.sum(1, keepdims=True); d, j = cKDTree(P).query(P, k=min(k, len(P))); h = np.exp(-(d / .008) ** 2) + 1e-3; h /= h.sum(1, keepdims=True)
    for _ in range(lan): w = np.einsum('vk,vkp->vp', h, w[j])
    return w


def _giu_the_tich(P, N, I, V0):
    """Tấm cơ bị kéo rộng ra thì mỏng đi: lùi đều hai mặt vào trong cho tới khi thể tích bằng lúc đầu."""
    a, b, c = P[I[:, 0]], P[I[:, 1]], P[I[:, 2]]; n = np.cross(b - a, c - a); V = (a * n).sum() / 6; S = np.linalg.norm(n, axis=1).sum() / 2; return P - N * np.sign(V) * np.clip((abs(V) - V0) / S, -.0012, .0012)


def _ben(X, sd, sg):
    """Phép dời của xương đòn, bả vai, cánh tay một bên: mỗi phép là (A, t), x -> A x + t."""
    c, h = X[f'{sd} clavicle']['P'], X[f'{sd} humerus']['P']; x = c[:, 0] * sg; uc, cung = c[x < x.min() + .014].mean(0), c[x > x.max() - .014].mean(0); v = cung - uc; r, e = np.radians([LUI, CAO])
    dai = np.linalg.norm(v); u0 = v / dai; u1 = np.array([sg * np.cos(e) * np.cos(r), np.sin(e), -np.cos(e) * np.sin(r)]); k = np.cross(u0, u1); K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); R = np.eye(3) + K + K @ K / (1 + u0 @ u1)
    A = R @ (np.eye(3) + (DAI_DON - 1) * np.outer(u0, u0)); goc = uc + [sg * UC_DON, 0, 0]; cung2 = goc + A @ v
    g = np.radians(-XOAY_BA_VAI * sg); B = np.array([[np.cos(g), 0, np.sin(g)], [0, 1, 0], [-np.sin(g), 0, np.cos(g)]]); tb = cung2 - B @ cung
    y = h[:, 1]; q = h[(y > y.max() - .05) & (h[:, 0] * sg < (h[y > y.max() - .05, 0] * sg).min() + .028)]; vai = np.linalg.lstsq(np.c_[2 * q, np.ones(len(q))], (q ** 2).sum(1), rcond=None)[0][:3]
    return {'t': (np.eye(3), np.zeros(3)), 'd': (A, goc - A @ uc), 'b': (B, tb), 'c': (np.eye(3), B @ vai + tb - vai)}


def dua_ra(D):
    """Sửa P và N của mọi xương, mọi cơ trong danh sách bộ phận."""
    X = {d['name']: d for d in D}; phan = {id(d): _phan(d) for d in D}; xuong = [d for d in D if d['layer'] == 'skeleton']; than = cKDTree(np.concatenate([d['P'] for d in xuong if not phan[id(d)]]))
    for sd, sg in (('Left', 1), ('Right', -1)):
        T = _ben(X, sd, sg); cay = {'t': than, **{k: cKDTree(np.concatenate([d['P'] for d in xuong if phan[id(d)] == k and sd.lower() in d['name'].lower()])) for k in 'dbc'}}; moi = []
        for d in D:
            p = phan[id(d)]
            if not p or sd.lower() not in d['name'].lower(): continue
            P, N = d['P'], d['N']; w = _muot(P, np.stack([1 / (cay[k].query(P)[0] + MEM) ** 2 for k in p], 1)) if len(p) > 1 else np.ones((len(P), 1)); A = np.einsum('vk,kij->vij', w, np.stack([T[k][0] for k in p])); t = w @ np.stack([T[k][1] for k in p])
            n = np.einsum('vij,vj->vi', A, N); n /= np.linalg.norm(n, axis=1, keepdims=True); Q = np.einsum('vij,vj->vi', A, P) + t
            if d['layer'] != 'skeleton': I = d['I']; Q = _giu_the_tich(Q, n, I, abs((P[I[:, 0]] * np.cross(P[I[:, 1]], P[I[:, 2]])).sum() / 6))
            moi.append((d, Q, n))
        for d, P, N in moi: d['P'], d['N'] = P, N
    return D
