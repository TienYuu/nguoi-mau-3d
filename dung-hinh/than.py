"""Phần thân nằm dưới các khối cơ, liền với đầu trơn, bàn tay và bàn chân. Chỗ có cơ phủ thì lùi vào trong."""
import numpy as np
from scipy.spatial import cKDTree

import ban_tay
from giai_phau import buoc, chau, chia_nho, lap, phap, ranh_dau, U_


def canh_bam(G, dv):
    """Lưới da mịn của người giải phẫu, đưa về tư thế nghỉ."""
    X, F, W, _, _ = chia_nho(G.X, G.F, dv.W, G.uv, G.FT); Y = ban_tay.nan(G.n, dv.n, G.goc[0], dv.nguoc(X, W), G.goc[5], G.n.bones); T = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); return Y, phap(Y, T)


def tia(P, I):
    from embreex import rtcore_scene as rs, mesh_construction as mc
    s = rs.EmbreeScene(); mc.TriangleMesh(s, P[I].astype('f4')); return lambda o, d: s.run(o.astype('f4'), d.astype('f4'), query='DISTANCE')


def lui(P, N, co, L, giu):
    """Độ sâu (m) cần lùi vào tại từng đỉnh để mặt thân nằm giữa bề dày lớp cơ ngoài cùng."""
    ra = .015; sau = np.zeros(len(P)); vao = np.full(len(P), -1.); goc = P + N * ra
    for x in co:
        if len(x['I']) == 0: continue
        lo, hi = x['P'].min(0) - .03, x['P'].max(0) + .03; k = np.flatnonzero(((P > lo) & (P < hi)).all(1))
        if len(k) == 0: continue
        f = tia(x['P'], x['I']); a = f(goc[k], -N[k]); g = a < .035; k, a = k[g], a[g]
        if len(k) == 0: continue
        o = goc[k] - N[k] * (a + 2e-4)[:, None]; b = f(o, -N[k]); b = np.where(b < .2, b, .002); d = a - ra + np.where(b < .010, b + .003, np.clip(.6 * b, .013, .016)); moi = d > sau[k]; sau[k] = np.maximum(sau[k], d); vao[k] = np.maximum(vao[k], a - ra)
    phu = vao > -1
    s = sau.copy()
    for _ in range(1): s = np.maximum(s, np.where(phu, 0, np.asarray((L.sign().multiply(s[None, :])).tocsr().max(1).todense()).ravel() * .9))
    for _ in range(6): s = .5 * s + .5 * (L @ s)
    s = np.maximum(s, np.where(phu, np.minimum(.85 * sau, .03), 0))
    for _ in range(3): s = .5 * s + .5 * (L @ s)
    return s * (1 - giu)


SO = ('Frontal bone', 'Occipital bone', 'Mandible') + tuple(f'{b} {x}' for b in ('Left', 'Right') for x in ('parietal bone', 'temporal bone', 'zygomatic bone', 'maxilla'))
TAM_SO = np.array([0, 1.605, .002])   # tâm để bắn tia ra mặt sọ
DINH_NGHIENG = .30   # đường chân sọ: từ cằm ra sau cao dần theo độ dốc này


def day_co(P):
    """Cổ đầy thêm tới 10% quanh trục, vì các cơ nhỏ ở cổ (bụng cơ hàm, cơ nâng thanh quản) và lớp da không dựng."""
    g = .10 * buoc(1.42, 1.47, P[:, 1]) * (1 - buoc(1.52, 1.57, P[:, 1])) * (1 - buoc(.07, .11, np.abs(P[:, 0]))); P = P.copy(); P[:, 0] *= 1 + g; P[:, 2] += (P[:, 2] + .005) * g * .8; return P


def dau_theo_so(Q, B, k, L):
    """Đầu trơn theo đúng sọ thật: mặt bao lồi của sọ cộng lớp da mỏng, không ngũ quan. Q: đỉnh thân, k: phần theo xương cổ và đầu (0..1).

    Da đầu MakeHuman cao 24,4 cm (người cao bằng 7 lần đầu), to so với thân. Theo sọ thật thì đầu cao chừng 22 cm, tức 7,7 lần."""
    import trimesh
    S = np.concatenate([B.X[n]['P'] for n in SO]); S = S[~((np.abs(S[:, 0]) < .02) & (S[:, 2] > .096) & (S[:, 1] > 1.53))]; S = np.concatenate([S, S * [-1, 1, 1]]); h = trimesh.convex.convex_hull(S)
    cam = S[S[:, 2] > .06][:, 1].min() - .006; Q = Q.copy(); Q[:, 1] += (.020 * buoc(1.44, 1.478, Q[:, 1]) * (1 - buoc(1.50, 1.62, Q[:, 1])) * k)   # cằm lên đúng chỗ xương hàm, cổ dài ra bấy nhiêu
    d = Q - TAM_SO; r = np.linalg.norm(d, axis=1); d = d / r[:, None]; dich = tia(np.asarray(h.vertices), np.asarray(h.faces))(np.tile(TAM_SO, (len(Q), 1)), d); dich = np.where(dich < .3, dich, r)
    mat = buoc(-.1, .5, d[:, 2]) * buoc(-.9, .2, -d[:, 1]); dich = dich + .003 + .002 * mat   # da đầu 3 mm, má và cằm dày hơn
    cao = Q[:, 1] - (cam + .012 + (.085 - Q[:, 2]) * DINH_NGHIENG); w = buoc(-.004, .022, cao) * (k > .3)
    for _ in range(14): dich = np.where(w > 0, .5 * dich + .5 * (L @ dich), dich)
    r2 = r + (dich - r) * w
    for _ in range(6): r2 = np.where(w > 0, .5 * r2 + .5 * (L @ r2), r2)
    return TAM_SO + d * r2[:, None]


def dung(G, Y, NY, co, B, K):
    """Trả về (P, F, W, uv, FT, N) của thân."""
    P, F, W, uv, FT, _ = G.luoi; ten = G.n.bones; e, j = cKDTree(G.noi).query(P); cu = e < 1e-6; T = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); T = T[(T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]
    m = buoc(-.07, -.005, ranh_dau(P)) * (np.abs(P[:, 0]) < .13); m = np.where(cu, m, 1)[:, None]; k = np.maximum(W[:, [a for a, b in enumerate(ten) if b.startswith(('neck', 'head'))]].sum(1), 0)[:, None]
    m = m * (k > .3); d = ten.index('head'); Pd = K.e[d] + (P - K.g[d]) @ K.A[d].T   # đầu trơn đặt đúng chỗ sọ thật
    Q = np.where(cu[:, None], Y[j] * (1 - m) + Pd * m, Pd); W = B.doi_trong_so(W, ten, np.where(cu[:, None], G.goc[1][j], Pd)); L = lap(F, len(P)); Q = dau_theo_so(day_co(Q), B, k[:, 0], L); N = phap(Q, T)
    chi = W[:, [a for a, b in enumerate(B.bones) if b.startswith(('wrist', 'finger', 'metacarpal', 'foot', 'toes'))]].sum(1); giu = np.maximum(np.clip((chi - .30) / .35, 0, 1), buoc(-.03, 0, ranh_dau(P)) * k[:, 0])
    giu = np.maximum(giu, np.clip(chau(P) / .012, 0, 1)); Q = Q - N * lui(Q, N, co, L, giu)[:, None]; Q2 = Q
    for _ in range(6): Q2 = Q2 + (1 - giu)[:, None] * .4 * (L @ Q2 - Q2)
    x, y = np.abs(P[:, 0]), P[:, 1]; Q2 = Q2 - phap(Q2, T) * ((1 - giu) * .008 * buoc(.04, .08, x) * buoc(.95, 1.0, y) * (1 - buoc(1.14, 1.2, y)))[:, None]   # lõi ở mạn sườn lùi sâu thêm: tấm cơ ở đó mỏng, gập nghiêng người dễ chạm lõi
    dau = np.where(cu, np.clip((ranh_dau(P) + .02) / .04, 0, 1) * np.clip(k[:, 0] * 2, 0, 1), 1)
    return Q2, F, W, uv, FT, phap(Q2, T), T, giu, dau


def che_khuat(P, N, V, I, so=64, tam=.07):
    """Độ thoáng 0..1 tại từng điểm: phần tia không bị khối nào chắn trong khoảng `tam` mét."""
    f = tia(V, I); r = np.random.default_rng(2); e1 = U_(np.cross(N, np.where(np.abs(N[:, :1]) > .8, [[0, 1., 0]], [[1., 0, 0]]))); e2 = np.cross(N, e1); s = np.zeros(len(P)); o = P + N * .0012
    for k in range(so):
        a, b = (k + r.random()) / so, r.random() * 6.283 + k * 2.4; c, z = np.sqrt(a), np.sqrt(1 - a); d = e1 * (c * np.cos(b)) + e2 * (c * np.sin(b)) + N * z; h = f(o, d); s += np.where(h < tam, (h / tam) ** 1.0, 1)
    return s / so
