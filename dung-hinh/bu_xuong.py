"""Bù những phần của bộ xương mà mô hình giải phẫu gốc không có: đĩa đệm dưới đốt T12, sụn sườn 8, 9, 10."""
import numpy as np

SUN = [('eighth', 'seventh', .42), ('ninth', 'eighth', .6), ('tenth', 'ninth', .6)]   # xương sườn, sụn ở trên mà nó dính vào, chỗ dính tính từ đầu ngoài của sụn trên (0..1)


def _don_vi(v): return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


def _bo_phan(ten, ben, P, I):
    n = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); N = np.zeros_like(P)
    for k in range(3): np.add.at(N, I[:, k], n)
    return dict(name=ten, layer='skeleton', side=ben, tissue='cartilage', P=P, N=_don_vi(N), C=np.full_like(P, .8), I=I)


def _dia_t12(X):
    """Chép đĩa đệm dưới L1, đặt vào khe giữa T12 và L1 và nghiêng theo hai mặt đốt."""
    d = X['Intervertebral disk of first lumbar vertebra']; c = d['P'].mean(0); g = np.radians(-2.5); R = np.array([[1, 0, 0], [0, np.cos(g), -np.sin(g)], [0, np.sin(g), np.cos(g)]])
    return _bo_phan('Intervertebral disk of twelfth thoracic vertebra', d['side'], (d['P'] - c) * [.97, 1, .97] @ R.T + [c[0], 1.1482, .0035], d['I'].copy())


def _duong_sun_bay(P, sg):
    """Đường giữa của sụn sườn 7 từ đầu ngoài vào trong."""
    x = P[:, 0] * sg; return np.stack([P[np.abs(x - a) < .005].mean(0) for a in np.linspace(x.max() - .005, x.min() + .03, 9)])


def _ong(D, cao, day, vong=12):
    """Ống bầu dục dọc theo đường D: cao là nửa bề đứng, day là nửa bề dày, bịt kín hai đầu."""
    T = _don_vi(np.gradient(D, axis=0)); ra = _don_vi((D - [0, 0, .02]) * [1, 0, 1]); ra = _don_vi(ra - T * (ra * T).sum(1, keepdims=True)); len_ = np.cross(T, ra); a = np.linspace(0, 2 * np.pi, vong, endpoint=False); n = len(D)
    P = (D[:, None] + ra[:, None] * (np.cos(a)[None, :, None] * day[:, None, None]) + len_[:, None] * (np.sin(a)[None, :, None] * cao[:, None, None])).reshape(-1, 3); i = np.arange(n - 1)[:, None] * vong; k = np.arange(vong); m = (k + 1) % vong
    I = np.concatenate([np.stack([i + k, i + m, i + vong + k], -1).reshape(-1, 3), np.stack([i + m, i + vong + m, i + vong + k], -1).reshape(-1, 3), np.stack([np.full(vong, n * vong), m, k], -1), np.stack([np.full(vong, n * vong + 1), (n - 1) * vong + k, (n - 1) * vong + m], -1)])
    P = np.concatenate([P, D[:1], D[-1:]]); v = np.einsum('ij,ij->', P[I[:, 0]], np.cross(P[I[:, 1]], P[I[:, 2]])); return P, I if v > 0 else I[:, ::-1]


def _sun(X, sd, sg):
    ra = []; tren = _duong_sun_bay(X[f'{sd} seventh costal cartilage']['P'], sg); u = np.linspace(0, 1, 18)[:, None]
    for ten, _, cho in SUN:
        S = X[f'{sd} {ten} rib']['P']; dau = S[S[:, 1] < S[:, 1].min() + .008].mean(0); g = np.linalg.norm(S - dau, axis=1); huong = _don_vi(dau - S[(g > .015) & (g < .025)].mean(0))
        f = cho * (len(tren) - 1); i = int(f); moc = tren[i] + (tren[i + 1] - tren[i]) * (f - i); di = _don_vi(tren[i + 1] - tren[i]); moc = moc - [0, .005, 0]; dai = np.linalg.norm(moc - dau)   # dính vào bờ dưới của sụn trên
        D = (2 * u**3 - 3 * u**2 + 1) * dau + (u**3 - 2 * u**2 + u) * huong * dai * .8 + (3 * u**2 - 2 * u**3) * moc + (u**3 - u**2) * di * dai * .8
        ra.append(_bo_phan(f'{sd} {ten} costal cartilage', X[f'{sd} {ten} rib']['side'], *_ong(D, np.interp(u[:, 0], [0, .15, 1], [.0068, .0072, .0052]), np.interp(u[:, 0], [0, 1], [.0042, .0034])))); tren = D
    return ra


def bu(D):
    X = {d['name']: d for d in D}; return D + [_dia_t12(X)] + _sun(X, 'Left', 1) + _sun(X, 'Right', -1)
