"""Đo từng xương của bộ xương đã chỉnh và so với người thật: python -I dung-hinh/do_xuong.py. Cần ECORCHE.

Số người thật ở mục `skeleton` của chuan/chuan.json. Lệch quá 2 độ lệch chuẩn thì báo và trả về mã lỗi."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

from giai_phau_nguon import doc


def dai(P):
    """Chiều dài lớn nhất của một xương (mm)."""
    from scipy.spatial import ConvexHull
    from scipy.spatial.distance import pdist
    return pdist(P[ConvexHull(P).vertices]).max() * 1e3


def do(D):
    X = {d['name']: d['P'] for d in D}; T = lambda n: X['Left ' + n]; dia = lambda n: X[f'Intervertebral disk of {n} vertebra'].mean(0); x = lambda P: np.abs(P[:, 0]).max() * 2e3
    c = T('clavicle'); a, b = c[c[:, 0] < c[:, 0].min() + .014].mean(0), c[c[:, 0] > c[:, 0].max() - .014].mean(0); v = b - a; f = T('femur'); vai = T('scapula'); t = T('tibia'); t = t[t[:, 1] < .12]
    return {
        'femur': dai(f), 'trochanter': f[f[:, 0] > f[:, 0].max() - .012][:, 1].max() * 1e3, 'forearm': dai(T('radius')), 'upperarm': (vai[vai[:, 0].argmax(), 1] - T('radius')[:, 1].max()) * 1e3,
        'clavicle': dai(c), 'clavicle.back': np.degrees(np.arctan2(-v[2], v[0])), 'clavicle.up': np.degrees(np.arcsin(v[1] / np.linalg.norm(v))), 'biacromial': x(T('scapula')) + 8,
        'bicristal': x(T('hip bone')), 'crest': T('hip bone')[:, 1].max() * 1e3, 'lumbar': np.mean([dia(p)[1] - dia(q)[1] for p, q in (('first lumbar', 'second lumbar'), ('second lumbar', 'third lumbar'), ('third lumbar', 'fourth lumbar'))]) * 1e3,
        'ankle': t[t[:, 0].argmin(), 1] * 1e3}


if __name__ == '__main__':
    goc = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'chuan', 'chuan.json'); so = do(doc()); truoc = do(doc(goc=True)); hong = 0
    for m in json.load(open(goc, encoding='utf8'))['skeleton']['measures']:
        z = (so[m['id']] - m['mean']) / m['sd']; hong += abs(z) > 2; print(f"{m['name']:58s} gốc {truoc[m['id']]:6.1f}  nay {so[m['id']]:6.1f}  người thật {m['mean']} ± {m['sd']}  lệch {z:+.1f} SD{'  SAI' if abs(z) > 2 else ''}")
    sys.exit(int(hong > 0))
