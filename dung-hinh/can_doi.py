"""Chỉnh cỡ từng cơ về gần số đo của người thật (chuan/chuan.json, anatomy.volume), và dựng cơ nhiều chân thắt lưng.

Mô hình giải phẫu gốc có cơ quá to (nhị đầu đùi, thẳng đùi) và cơ quá mỏng (mông lớn, dưới vai). Cơ to thì thu tiết diện lại, giữ mặt ngoài
để dáng người không đổi. Cơ nhỏ thì nở dần vào chỗ trống, gặp xương hay cơ bên cạnh thì dừng.
"""
import re, json, os
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree

from giai_phau import hop, phap
from than import tia

CHUAN = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'chuan', 'chuan.json'), encoding='utf8'))['anatomy']['volume']['muscles']
TO_NHAT, NHO_NHAT = 1.25, .88        # đích khi thu cơ quá to và khi nở cơ quá nhỏ, so với người thật
RANH = .0006                         # m, cuối cùng mỗi khối còn thu vào chừng này để thấy khe giữa hai cơ
KHE = .0004                          # m, chừa thêm khi nở sát nhau
BUOC, SO_BUOC = .0010, 45            # m, mỗi lượt nở nhiều nhất chừng này
RA_NGOAI = {'gluteus maximus': .013, 'gluteus medius': .005, 'rectus abdominis': .005, 'soleus': .004, 'infraspinatus': .003, 'latissimus': .003, 'brachialis': .004, 'digitorum profundus': .004}   # m, phần được nhô ra ngoài; cơ khác .002
TAM = ['pectoralis', 'gluteus', 'trapezius', 'latissimus', 'rectus abdominis']   # cơ dạng tấm: đổi bề dày chứ không đổi bề rộng


def the_tich(P, I):
    p = P[I] - P.mean(0); return np.einsum('ij,ij->i', p[:, 0], np.cross(p[:, 1], p[:, 2])).sum() / 6


def the_tich_cuoi(P, I):
    """Thể tích sau khi đã thu vào một khoảng RANH."""
    return the_tich(P, I) - RANH * np.linalg.norm(np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]), axis=1).sum() / 2


def khop_ten(ten, mau): return bool(re.search(mau.replace('#', '(left|right)'), ten, re.I))


def mem(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def thu(x, ti):
    """Thu một cơ còn `ti` lần thể tích, tựa vào mặt ngoài. Hai đầu giữ nguyên để không rời chỗ bám."""
    P, t, ng = x['P'], x['t'], x['ngoai']; b = np.linspace(0, 1, 21); W = np.exp(-((t[None] - b[:, None]) / .045) ** 2) + 1e-9; W /= W.sum(1, keepdims=True); lay = lambda A: np.stack([np.interp(t, b, A[:, k]) for k in range(3)], 1)
    C = W @ P; T = np.gradient(C, axis=0); T = lay(T); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; truc = lay(C); H = lay(W @ ng); H -= T * (H * T).sum(1, keepdims=True); H /= np.linalg.norm(H, axis=1, keepdims=True) + 1e-9
    o = P - truc; o -= T * (o * T).sum(1, keepdims=True); cao = (o * H).sum(1); b2 = np.clip((t * 20).astype(int), 0, 19); dinh = np.array([np.quantile(cao[b2 == k], .97) if (b2 == k).any() else 0 for k in range(20)]); dinh = np.interp(t, (np.arange(20) + .5) / 20, nd.gaussian_filter1d(dinh, 1))
    neo = truc + H * dinh[:, None]; d = P - neo; d -= T * (d * T).sum(1, keepdims=True); sau = H * (d * H).sum(1, keepdims=True); dau = mem(t / .15) * mem((1 - t) / .15); V0 = the_tich_cuoi(P, x['I']); lo, hi = .3, 1.
    if x['mong']:
        d = -ng * (x['L'] @ (x['L'] @ x['day']) * mem(.5 - (x['N'] * ng).sum(1)))[:, None]   # mặt trong tiến ra mặt ngoài
    for _ in range(18):
        s = (lo + hi) / 2; Q = P - (d * ((1 - s) * dau)[:, None] if x['mong'] else (sau * (1 - s ** 1.6) + (d - sau) * (1 - s ** .4)) * dau[:, None])   # bớt bề dày nhiều, bề rộng ít
        if the_tich_cuoi(Q, x['I']) / V0 > ti: hi = s
        else: lo = s
    return Q


def no(ds, can, vat):
    """Nở các cơ trong `can` = {số thứ tự: đích m3} cùng lúc vào chỗ trống. vat: (P, I) của xương."""
    goc = {i: ds[i]['P'].copy() for i in can}; xong = set(); tat = ds + vat; nho = {}
    def ban(k):   # lưới của vật không đổi hình thì chỉ dựng một lần
        P = tat[k]['P']
        if k not in nho or nho[k][0] is not P: nho[k] = (P, tia(P, tat[k]['I']), P.min(0), P.max(0))
        return nho[k]
    for _ in range(SO_BUOC):
        for i, dich in can.items():
            if i in xong: continue
            x = ds[i]; P, I = x['P'], x['I']; N = phap(P, I)
            if the_tich_cuoi(P, I) >= dich: xong.add(i); continue
            d = np.full(len(P), 9.); O = P - N * .003
            for k in range(len(tat)):
                if k == i: continue
                _, f, a, b = ban(k); g = np.flatnonzero(((P > a - .006) & (P < b + .006)).all(1))
                if len(g): q = f(O[g], N[g]); d[g] = np.minimum(d[g], np.where(q < .05, q - .003, 9))
            ra = np.maximum(((P - goc[i]) * x['ngoai']).sum(1), 0); cho = next((v for k, v in RA_NGOAI.items() if k in x['ten']), .002); huong = (N * x['ngoai']).sum(1)
            b = np.clip(d - KHE, 0, BUOC); b *= np.where(huong > .2, np.clip((cho - ra) / BUOC, 0, 1), 1) * mem(x['t'] / .12) * mem((1 - x['t']) / .12) * (1 - .8 * x['gan'])
            b = np.minimum(b, np.clip((np.abs(P[:, 0]) - .003) / BUOC, 0, 1) * BUOC); m = b.copy()
            for _ in range(3): m = .5 * m + .5 * (x['L'] @ m)
            Q = P + N * np.minimum(m, b * 1.5)[:, None]; x['P'] = Q + .12 * (x['L'] @ Q - Q) * mem(b / BUOC)[:, None]
        if len(xong) == len(can): break
    for i in can:   # phần nhô ra ngoài thì làm mượt, để mặt cơ không lồi lõm
        x = ds[i]
        if not any(k in x['ten'] for k in RA_NGOAI): continue
        d = x['P'] - goc[i]; m = d.copy(); k = mem(((phap(x['P'], x['I']) * x['ngoai']).sum(1) - .1) / .4)[:, None]
        for _ in range(14): m = m + k * .6 * (x['L'] @ m - m)
        x['P'] = goc[i] + m


def can_doi(ds, xuong, day):
    """ds: các cơ ở tư thế nghỉ (P, I, L, N, ngoai, t, gan, ten). xuong: danh sách dict(P, I). day: hàm đo bề dày. Đổi P tại chỗ."""
    can = {}
    for m in CHUAN:
        for ben in ('left', 'right'):
            k = [i for i, x in enumerate(ds) if ben in x['ten'].lower() and khop_ten(x['ten'], m['match'])]
            if not k: raise ValueError(m['match'])
            V = np.array([the_tich_cuoi(ds[i]['P'], ds[i]['I']) for i in k]) * 1e6; ti = V.sum() / m['cm3']
            if ti > TO_NHAT:   # lấy bớt ở phần to nhất trước
                bot = V.sum() - TO_NHAT * m['cm3']
                for j in np.argsort(-V):
                    b = min(bot, V[j] * .6); x = ds[k[j]]
                    if b < V[j] * .01: break
                    x['mong'] = any(q in x['ten'] for q in TAM); x['day'] = day(x['P'], x['N'], x['I']) if x['mong'] else None; x['P'] = thu(x, 1 - b / V[j]); bot -= b
            elif ti < NHO_NHAT:
                for i, v in zip(k, V): can[i] = v / ti * NHO_NHAT * 1e-6
    no(ds, can, xuong)
    for x in ds: x['N'] = phap(x['P'], x['I'])


def nhuong_cho(ds):
    """Ở thắt lưng, cơ dài và cơ chậu sườn nằm phía ngoài cơ nhiều chân. Mô hình gốc để cơ dài sát mỏm gai, nên dời ra."""
    for x in ds:
        if not any(q in x['ten'] for q in ('longissimus thoracis', 'iliocostalis lumborum')): continue
        P = x['P'].copy(); a = np.abs(P[:, 0]); k = mem((P[:, 1] - .90) / .05) * mem((1.20 - P[:, 1]) / .09); b = np.where(a < .058, .026 + a * .032 / .058, a); P[:, 0] = np.sign(P[:, 0]) * (a + (b - a) * k); x['P'] = P; x['N'] = phap(P, x['I'])


def nhieu_chan(ds, xuong, o=.0018):
    """Cơ nhiều chân thắt lưng: lấp khe giữa mỏm gai, bản sống, xương cùng và cơ dài, dưới mạc ngực thắt lưng. Trả về (P, I) bên trái."""
    from skimage.measure import marching_cubes
    nhuong_cho(ds); lo, hi = np.array([.002, .925, -.13]), np.array([.045, 1.215, -.02]); n = np.ceil((hi - lo) / o).astype(int); G = np.stack(np.meshgrid(*[lo[k] + (np.arange(n[k]) + .5) * o for k in range(3)], indexing='ij'), -1).reshape(-1, 3); Z = np.array([0, 0, 1.])
    con = np.flatnonzero(G[:, 0] < np.interp(G[:, 1], [.93, .99, 1.03, 1.12, 1.21], [.014, .036, .034, .026, .012])); huong = lambda f, v: f(G[con], np.tile(np.array(v, float), (len(con), 1)))
    gan = lambda y: not ((y['P'].min(0) > hi + .03).any() or (y['P'].max(0) < lo - .03).any()); sat = lambda y, r: cKDTree(np.concatenate([y['P'], y['P'][y['I']].mean(1)])).query(G[con], distance_upper_bound=r)[0] < r
    che = np.zeros(len(G), bool)
    for y in filter(gan, xuong): che[con] |= huong(tia(y['P'], y['I']), Z) < .045   # trước mặt phải là bản sống hoặc xương cùng
    con = con[che[con]]
    for y in filter(gan, xuong): con = con[~sat(y, .0022)]
    che[:] = False
    for y in filter(gan, ds):   # sau lưng phải có mạc hoặc cơ che, và không nằm trong cơ khác
        if 'multifidus' in y['ten']: continue
        f = tia(y['P'], y['I']); b = huong(f, -Z); che[con] |= b < .035
        if not y['tam']: con = con[~(sat(y, .0018) | ((b < .05) & (huong(f, Z) < .05) & (huong(f, [1, 0, 0]) < .05) & (huong(f, [-1, 0, 0]) < .05) & (huong(f, [0, 1, 0]) < .2)))]
    A = np.zeros(len(G), bool); A[con] = che[con]; A = nd.binary_opening(A.reshape(n), iterations=2); l, k = nd.label(A)
    A = l == 1 + np.argmax(nd.sum(A, l, range(1, k + 1))); F = nd.gaussian_filter(np.pad(A, 3).astype(float), 1.6); P, I, _, _ = marching_cubes(F, .5); P = lo + (P - 3 + .5) * o; I = I[:, ::-1].astype(int) if the_tich(P, I) < 0 else I.astype(int); return P, I
