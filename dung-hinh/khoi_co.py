"""Từng cơ là một khối kín có bề dày thật, đặt vào đúng chỗ trên khung xương của người mẫu.

Các bước cho mỗi cơ: lấy lưới kín từ mô hình giải phẫu, đưa từ tư thế gốc sang tư thế nghỉ của khung xương,
chia hoặc giảm lưới cho vừa phải, tính thớ cơ, đường giữa, và hướng phồng khi cơ co.
"""
import numpy as np
import fast_simplification
from scipy import sparse as sp
from scipy.spatial import cKDTree

from giai_phau import buoc, hop, phap, rai, tho_co, U_
import cho_bam
from can_doi import RANH, can_doi, nhieu_chan, the_tich
from ten_co import nhom_cua
from than import day_co, tia

SO_DIEM = 11          # số điểm trên đường giữa của một cơ
PHONG_TOI_DA = .06    # m, độ dời lớn nhất ghi được cho một đơn vị co
EP_MEP_SAU = .003      # m, đưa mép sau cơ delta ra trước cho nằm sát lưng
DAI_DELTA = .022       # m, đuôi cơ delta kéo dài thêm: chỗ bám thật ở khoảng giữa xương cánh tay
DAY_DUOI_GAI = .008    # m, bồi dày cơ dưới gai
CAU_VAI = .024        # m, bồi dày phần trên cơ thang

# Các cơ lớp ngoài và lớp giữa. Cơ mặt, cơ nhỏ trong bàn tay và bàn chân không dựng.
CHON = [
    'deltoid', 'pectoralis major', 'latissimus dorsi', 'trapezius', 'teres major', 'teres minor', 'infraspinatus', 'supraspinatus',
    'serratus anterior', 'external oblique', 'rectus abdominis', 'Linea alba', 'thoracolumbar',
    'biceps brachii', 'brachialis', 'coracobrachialis', 'triceps brachii', 'anconeus',
    'brachioradialis', 'extensor carpi', 'flexor carpi', 'palmaris longus', 'extensor digitorum', 'extensor digiti minimi',
    'flexor digitorum superficialis', 'flexor digitorum profundus', 'pronator teres', 'pollicis longus', 'extensor pollicis brevis',
    'gluteus maximus', 'gluteus medius', 'tensor fasciae', 'iliotibial', 'rectus femoris', 'vastus', 'sartorius',
    'adductor longus', 'adductor magnus', 'gracilis', 'pectineus', 'biceps femoris', 'semimembranosus', 'semitendinosus',
    'gastrocnemius', 'soleus', 'calcaneal tendon', 'tibialis', 'extensor hallucis longus', 'fibularis', 'flexor digitorum longus', 'flexor hallucis longus',
    'sternocleidomastoid', 'splenius capitis', 'levator scapulae', 'sternohyoid', 'omohyoid', 'scalenus',
]
_THAN, _CHAU = ('than',), ('root', 'upperleg02')
# Cơ nằm sâu, dựng sau cùng để số thứ tự của các cơ trên không đổi: tên, các xương mà cơ bám hoặc nằm sát ('than': khung chậu, cột sống, xương sườn, sọ).
SAU = [
    ('rhomboid', ('than', 'shoulder01')), ('subscapularis', ('shoulder01', 'upperarm02')), ('pectoralis minor', ('than', 'shoulder01')), ('subclavius', ('than', 'clavicle')),
    ('iliocostalis', _THAN), ('longissimus', _THAN), ('spinalis', _THAN), ('multifidus lumborum', _THAN), ('multifidus thoracis', _THAN), ('quadratus lumborum', _THAN),
    ('splenius cervicis', _THAN), ('serratus posterior', _THAN), ('internal oblique', None), ('transversus abdominis', None),
    ('psoas major', ('than', 'upperleg02')), ('iliacus', _CHAU), ('gluteus minimus', _CHAU), ('piriformis', _CHAU), ('gemellus', _CHAU), ('obturator', _CHAU), ('quadratus femoris', _CHAU),
    ('adductor brevis', _CHAU), ('adductor minimus', _CHAU), ('vastus intermedius', ('upperleg02', 'lowerleg01')), ('popliteus', ('upperleg02', 'lowerleg01')), ('plantaris', ('upperleg02', 'lowerleg01', 'foot')),
    ('supinator', ('upperarm02', 'lowerarm01', 'lowerarm02')), ('pronator quadratus', ('lowerarm01', 'lowerarm02')), ('extensor indicis', ('lowerarm01', 'lowerarm02', 'wrist')),
]
# Cơ quanh bả vai nằm áp vào xương, da ở ngoài thì trượt trên chúng: trọng số lấy theo xương mà cơ bám, không mượn của da.
AP_XUONG = [('infraspinatus', ('shoulder01', 'upperarm02')), ('supraspinatus', ('shoulder01', 'upperarm02')), ('Left teres', ('shoulder01', 'upperarm02')), ('Right teres', ('shoulder01', 'upperarm02')), ('coracobrachialis', ('shoulder01', 'upperarm02')),
            ('serratus anterior', ('than', 'shoulder01')), ('levator scapulae', ('than', 'shoulder01')), ('omohyoid', ('than', 'shoulder01'))]
# Lớp ngoài cùng: bóc đi khi xem cơ sâu.
NGOAI_CUNG = [
    'deltoid', 'pectoralis major', 'latissimus dorsi', 'trapezius', 'external oblique', 'rectus abdominis', 'Linea alba', 'thoracolumbar', 'biceps brachii', 'triceps brachii', 'brachioradialis', 'carpi', 'palmaris',
    'extensor digitorum', 'extensor digiti', 'digitorum superficialis', 'gluteus maximus', 'gluteus medius', 'tensor fasciae', 'iliotibial', 'rectus femoris', 'vastus', 'sartorius', 'adductor longus', 'gracilis', 'pectineus',
    'biceps femoris', 'semimembranosus', 'semitendinosus', 'gastrocnemius', 'soleus', 'calcaneal', 'sternocleidomastoid', 'splenius capitis', 'tibialis anterior', 'fibularis longus',
]
# Cơ thêm sau nhưng nằm lớp giữa: còn che cơ sâu nhất.
GIUA = ['rhomboid', 'pectoralis minor', 'splenius cervicis', 'serratus posterior', 'internal oblique', 'transversus abdominis', 'subclavius']
# cơ thon dài: chỗ thắt nhỏ ở hai đầu là gân
THUON = ['biceps', 'triceps', 'brachialis', 'brachioradialis', 'carpi', 'palmaris', 'extensor', 'flexor', 'pronator', 'pollicis', 'rectus femoris', 'vastus', 'semi', 'gracilis', 'sartorius',
         'gastrocnemius', 'soleus', 'tibialis', 'fibularis', 'sternocleido']
BO = ['vastus intermedius']   # dựng ở lớp sâu
TAM_GAN = ['Linea alba', 'thoracolumbar', 'iliotibial', 'calcaneal']   # tấm gân: không co
TAY = ['deltoid', 'biceps brachii', 'triceps brachii', 'brachialis', 'anconeus', 'brachioradialis', 'carpi', 'palmaris', 'extensor digitorum', 'extensor digiti',
       'digitorum superficialis', 'digitorum profundus', 'pronator', 'pollicis']
THAN = ['serratus', 'latissimus', 'oblique', 'pectoralis', 'teres major', 'teres minor', 'trapezius', 'infraspinatus', 'supraspinatus', 'rectus abdominis', 'Linea alba', 'thoracolumbar']

# Chỗ bám thật của các cơ bắc qua khớp: tên, đầu gần (1) hay đầu xa (0), xương giữ, khớp làm mốc, lệch so với mốc (m, x hướng ra ngoài).
BAM = [
    ('biceps brachii', 0, 'lowerarm01', 'lowerarm01', (.02, -.038, .012)), ('brachialis', 0, 'lowerarm01', 'lowerarm01', (.012, -.028, .010)),
    ('triceps', 0, 'lowerarm01', 'lowerarm01', (-.002, -.002, -.028)), ('biceps brachii', 1, 'shoulder01', 'upperarm01', (-.01, .03, .015)),
    ('Long head of # triceps', 1, 'shoulder01', 'upperarm01', (-.02, -.025, -.01)),
    ('gastrocnemius', 0, 'foot', 'foot', (0, -.045, -.045)), ('soleus', 0, 'foot', 'foot', (0, -.045, -.045)),
    ('gastrocnemius', 1, 'upperleg02', 'lowerleg01', (0, .03, -.03)),
    ('vastus', 0, 'lowerleg01', 'lowerleg01', (0, -.075, .045)), ('rectus femoris', 0, 'lowerleg01', 'lowerleg01', (0, -.075, .045)),
    ('rectus femoris', 1, 'root', 'upperleg01', (0, .05, .045)), ('biceps femoris', 0, 'lowerleg01', 'lowerleg01', (.03, -.06, -.02)),
    ('semi', 0, 'lowerleg01', 'lowerleg01', (-.02, -.07, -.02)), ('Long head of # biceps femoris', 1, 'root', 'upperleg01', (-.03, -.05, -.05)),
    ('semi', 1, 'root', 'upperleg01', (-.03, -.05, -.05)),
]

# Cơ gập nằm ở mặt lõm của khớp: khi gập, gân đi thẳng từ bụng cơ tới chỗ bám, nên bỏ các điểm đo ở quá phần này tính từ đầu gần.
GAN_THANG = {'biceps brachii': .62, 'brachialis': .62, 'biceps femoris': .7, 'semi': .7, 'gastrocnemius': .8}
# Cơ đo thẳng từ đầu này tới đầu kia: tên, xương giữ đầu gần, xương giữ đầu xa, chỗ bám đầu gần so với khớp vai (m, x hướng ra ngoài).
DO_THANG = [('Clavicular part of # deltoid', 'clavicle', 'upperarm02', (-.05, .03, .04)), ('Acromial part of # deltoid', 'shoulder01', 'upperarm02', (.0, .038, 0)),
            ('Spinal part of # deltoid', 'shoulder01', 'upperarm02', (-.045, .03, -.045)), ('teres major', 'shoulder01', 'upperarm01'), ('teres minor', 'shoulder01', 'upperarm01'), ('infraspinatus', 'shoulder01', 'upperarm01'), ('supraspinatus', 'shoulder01', 'upperarm01')]

# Cơ chéo bụng trong là tấm hình thoi, hai góc xa nhất không nằm trên cùng một thớ: đo theo một bó thớ ở giữa, từ mào chậu vòng ra trước lên cung sườn (x hướng ra ngoài, m).
BO_GIUA = {'internal oblique': [((.115, 1.02, -.02), 'root', 1), ((.115, 1.10, .055), 'root', .5), ((.060, 1.17, .105), 'root', 0)]}


def ke(I, n):
    """Ma trận lấy trung bình các đỉnh kề của lưới tam giác."""
    e = np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]])
    A = sp.csr_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)); A.data[:] = 1
    return sp.diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A


def muot(L, x, lan, k=.5):
    for _ in range(lan): x = (1 - k) * x + k * (L @ x)
    return x


def dien_tich(P, I):
    return np.linalg.norm(np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]), axis=1).sum() / 2


def han(P, C, I):
    """Hàn các đỉnh trùng chỗ, bỏ tam giác hỏng."""
    _, k, v = np.unique(P.round(5), axis=0, return_index=True, return_inverse=True); I = v.ravel()[I]
    I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]
    return P[k], C[k], I


def chia(P, C, I):
    """Chia mỗi tam giác làm bốn, rồi làm tròn (Loop)."""
    n = len(P); e = np.sort(np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]), 1); q, i = np.unique(e, axis=0, return_inverse=True); a, b, c = i.reshape(3, -1) + n
    L = ke(I, n); T = np.concatenate([np.stack(x, 1) for x in ((I[:, 0], a, c), (I[:, 1], b, a), (I[:, 2], c, b), (a, b, c))])
    giua = P[q].mean(1); doi = np.zeros_like(giua); dem = np.zeros(len(q)); m = i.reshape(3, -1)
    for k, dinh in ((0, 2), (1, 0), (2, 1)): np.add.at(doi, m[k], P[I[:, dinh]]); np.add.at(dem, m[k], 1)
    giua = np.where((dem == 2)[:, None], giua * .75 + doi * .125, giua)
    return np.concatenate([.625 * P + .375 * (L @ P), giua]), np.concatenate([C, C[q].mean(1)]), T


def vua_luoi(P, C, I, k_dt=3.7, it=200, nhieu=1400):
    """Đưa số tam giác về mức hợp với diện tích (cm2) của cơ."""
    dich = int(np.clip(dien_tich(P, I) * 1e4 * k_dt, it, nhieu))
    while len(I) < dich: P, C, I = chia(P, C, I)
    if len(I) > dich * 1.1:
        P2, I2 = fast_simplification.simplify(P.astype('f4'), I.astype('i4'), target_count=dich, agg=3); C = C[cKDTree(P).query(P2)[1]]; P, I = P2.astype(float), I2.astype(int)
        P, C, I = han(P, C, I)
    return P, C, I


XUONG_CHI = {'humerus': 'upperarm02', 'radius': 'lowerarm02', 'ulna': 'lowerarm01', 'scapula': 'shoulder01', 'clavicle': 'clavicle', 'femur': 'upperleg02', 'tibia': 'lowerleg01', 'fibula': 'lowerleg01',
             'calcaneus': 'foot', 'capitate': 'wrist'}


class DatVao:
    """Chuyển điểm từ mô hình giải phẫu (tay xuôi sát thân) sang tư thế nghỉ của khung xương."""
    def __init__(s, G, B):
        s.G, s.n = G, B
        s.X, s.W = G.X, B.doi_trong_so(G.W, G.n.bones, G.X)
        ten = s.n.bones; tong = lambda f: s.W[:, [i for i, b in enumerate(ten) if f(b)]].sum(1)
        s.xa = {sd: tong(lambda b: b.endswith('.' + sd) and b.startswith(('upperarm02', 'lowerarm', 'wrist', 'finger', 'metacarpal'))) for sd in 'LR'}
        s.tay = {sd: tong(lambda b: b.endswith('.' + sd) and b.startswith(('upperarm', 'lowerarm', 'wrist', 'finger', 'metacarpal'))) for sd in 'LR'}
        s.chan = {sd: tong(lambda b: b.endswith('.' + sd) and b.startswith(('upperleg', 'lowerleg', 'foot'))) for sd in 'LR'}

    def ung_vien(s, ten, la_tay):
        """Những đỉnh da được phép cho cơ này mượn trọng số xương."""
        g = np.ones(len(s.X), bool)
        if any(hop(ten, q) for q in THAN): g &= np.maximum(s.xa['L'], s.xa['R']) < .3
        elif la_tay: g &= np.maximum(s.tay['L'], s.tay['R']) > .35
        else: g &= np.maximum(s.tay['L'], s.tay['R']) < .3
        ben = 'L' if 'left' in ten.lower() else 'R' if 'right' in ten.lower() else None
        if ben: doi = 'R' if ben == 'L' else 'L'; g &= (s.chan[doi] < .5) & (s.tay[doi] < .1)
        return np.flatnonzero(g)

    def trong_so(s, P, k, r=.022, X=None, W=None):
        """Trọng số xương mượn từ da gần đó, trộn mềm."""
        X = s.X if X is None else X; W = s.W if W is None else W
        d, j = cKDTree(X[k]).query(P, k=24); h = np.exp(-((d - d[:, :1]) / r) ** 2); h /= h.sum(1, keepdims=True)
        return np.einsum('vk,vkb->vb', h, W[k][j])

    def theo_xuong(s, ten, P, xuong, mem=.016):
        """Trọng số của cơ nằm sâu: gần xương nào thì đi theo xương đó, vì da ở ngoài quá xa để mượn."""
        B = s.n; ben = 'left' if 'left' in ten.lower() else 'right'; W = np.zeros((len(P), len(B.bones))); d = []
        if 'than' in xuong:
            if not hasattr(B, 'cay'): B.cay = B.doan()
            k = list(B.cay); x = np.stack([B.cay[b].query(P)[0] for b in k], 1); w = np.exp(-((x - x.min(1, keepdims=True)) / mem) ** 2); w /= w.sum(1, keepdims=True); A = np.zeros_like(W); A[:, [B.ix[b] for b in k]] = w; d.append((x.min(1), A))
        for b in xuong:
            if b == 'than': continue
            if b == 'root': x = cKDTree(np.concatenate([B.X[n]['P'] for n in ('Sacrum', 'Left hip bone', 'Right hip bone')])).query(P)[0]
            else: x = np.min([cKDTree(B.X[f'{ben.capitalize()} {n}']['P']).query(P)[0] for n, c in XUONG_CHI.items() if c == b], 0)
            A = np.zeros_like(W); A[:, B.ix[b if b == 'root' else f'{b}.{ben[0].upper()}']] = 1; d.append((x, A))
        for x, A in d: W += A / (x + .003)[:, None] ** 2
        return W / W.sum(1, keepdims=True)

    def nguoc(s, P, W):
        """Từ tư thế gốc về tư thế nghỉ."""
        return s.n.ve_nghi(P, W)


def be_day(P, N, I):
    """Bề dày của khối tại từng đỉnh: đi ngược pháp tuyến tới mặt đối diện."""
    import trimesh
    m = trimesh.Trimesh(P, I, process=False); o = P - N * 4e-4; h = np.full(len(P), .004)
    vt, tia, _ = m.ray.intersects_location(o, -N, multiple_hits=False); h[tia] = np.linalg.norm(vt - o[tia], axis=1)
    return h


def gan_thuon(P, N, t):
    """0..1: đoạn thắt nhỏ ở hai đầu cơ thon dài, tức là gân."""
    b = np.linspace(0, 1, 25); r = []
    for x in b: w = np.exp(-((t - x) / .03) ** 2) + 1e-9; w /= w.sum(); c = w @ P; r.append(np.sqrt(w @ ((P - c) * N).sum(1).clip(0) ** 2))
    q = np.interp(t, b, np.array(r) / max(r)); x = np.clip((.52 - q) / .22, 0, 1); return x * x * (3 - 2 * x)


def mep(I):
    """Đỉnh nằm trên mép hở của lưới."""
    e, d = np.unique(np.sort(np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]), 1), axis=0, return_counts=True); return np.unique(e[d == 1]) if (d == 1).any() else np.arange(1)


def duong_giua(P, W, t):
    """Đường giữa của cơ: vị trí, trọng số xương ở từng đoạn từ đầu này tới đầu kia."""
    ds = []
    for b in range(SO_DIEM):
        w = np.exp(-((t - b / (SO_DIEM - 1)) / .06) ** 2) + 1e-9; w /= w.sum(); ds.append((w @ P, w @ W))
    for b, mu in ((0, 3), (-1, 3), (1, 1.6), (-2, 1.6)): w = ds[b][1] ** mu; ds[b] = (ds[b][0], w / w.sum())
    return ds


def gan_dai(n, ten, ds):
    """Kéo đường đo tới chỗ bám trên xương, qua cả đoạn gân, để đo đúng độ dài khi khớp gập."""
    sd, g = ('.L', 1) if 'left' in ten.lower() else ('.R', -1); mot = lambda x: np.eye(len(n.bones))[n.ix[x]]
    for k, bo in BO_GIUA.items():
        if hop(ten, k): return [(np.array(p) * [g, 1, 1], a * mot(x) + (1 - a) * mot('nguc')) for p, x, a in bo]
    if ds[0][0][1] < ds[-1][0][1]: ds = ds[::-1]
    for k, a, b, *moc in DO_THANG:
        if hop(ten, k):   # đầu gần là đầu ở gần giữa người hơn
            if abs(ds[0][0][0]) > abs(ds[-1][0][0]): ds = ds[::-1]
            dau = n.head['upperarm01' + sd] + np.array(moc[0]) * [g, 1, 1] if moc else ds[0][0]; return [(dau, mot(a + sd)), (ds[-1][0], mot(b + sd))]
    for k, toi in GAN_THANG.items():
        if hop(ten, k): ds = ds[3 if k == 'biceps brachii' else 0:max(2, round(toi * len(ds)))]
    for k, gan, xuong, moc, lech in BAM:
        if hop(ten, k):
            w = np.zeros(len(n.bones)); w[n.ix[xuong if xuong == 'root' else xuong + sd]] = 1
            moi = (n.head[moc + sd] + np.array(lech) * [g, 1, 1], w); ds = [moi] + ds if gan else ds + [moi]
    return ds


def huong_phong(P, N, I, L, t, gan, ngoai, tam_gan):
    """Độ dời của từng đỉnh khi cơ co một đơn vị: tiết diện nở quanh trục, bụng cơ dồn về giữa, phần nở hướng ra ngoài."""
    if tam_gan: return np.zeros_like(P)
    b = np.linspace(0, 1, 15); C = np.stack([(lambda w: (w @ P) / w.sum())(np.exp(-((t - x) / .07) ** 2) + 1e-9) for x in b])
    truc = np.stack([np.interp(t, b, C[:, k]) for k in range(3)], 1); T = np.gradient(C, axis=0); T = U_(np.stack([np.interp(t, b, T[:, k]) for k in range(3)], 1))
    o = P - truc; doc = (o * T).sum(1, keepdims=True); o = o - T * doc; r = np.linalg.norm(o, axis=1, keepdims=True) + 1e-6
    h = muot(L, be_day(P, N, I), 6)[:, None]; ngang = o * np.minimum(1, .75 * h / r)
    bung = np.sin(np.pi * np.clip(t, 0, 1))[:, None] ** .8 * (1 - .85 * gan[:, None])
    dai = np.linalg.norm(np.diff(C, axis=0), axis=1).sum(); don = -T * ((t - .5) * dai * np.sin(np.pi * np.clip(t, 0, 1)) ** 1.5)[:, None] * .16
    v = bung * (.55 * ngang + .22 * h * N + .30 * h * ngoai) + don * (1 - .6 * gan[:, None])
    return muot(L, v, 5)


def tho(d, P, N, I):
    """Toạ độ thớ cơ tại từng đỉnh. Rải thêm điểm trên bề mặt để đo bề ngang cho đúng."""
    p, m, _ = rai(P, I, N, np.zeros_like(P), 3000, np.random.default_rng(0)); u, t, _, w = tho_co(d, np.concatenate([P, p]), np.concatenate([N, m]))
    return u[:len(P)], t[:len(P)], w


def cat_bao_gan(d, D):
    """Cơ chéo bụng ngoài: bỏ bao gân phủ trước cơ thẳng bụng để thấy các múi bụng."""
    kb = cKDTree(np.concatenate([x['P'] for x in D if 'rectus abdominis' in x['name']])); P = d['P']; h, _ = kb.query(P)
    phu = (h < .014) & (P[:, 2] > 0) & (np.abs(P[:, 0]) < .085)
    return d['I'][~phu[d['I']].any(1)]


def ep_duoi(ra, tam=.018):
    """Chỗ có cơ hay tấm gân khác phủ lên thì phồng ít lại, để cơ dưới không đâm thủng cơ trên. Tính luôn độ đổi pháp tuyến."""
    for x in ra:
        phu = np.zeros(len(x['P'])); lo, hi = x['P'].min(0) - tam, x['P'].max(0) + tam
        for y in ra:
            if y is x or (y['P'].max(0) < lo).any() or (y['P'].min(0) > hi).any(): continue
            h = tia(y['P'], y['I'])(x['P'], x['ngoai']); phu = np.maximum(phu, h < tam)
        x['v'] = x['v'] * (1 - .75 * muot(x['L'], phu, 4))[:, None]; x['dN'] = (phap(x['P'] + x['v'] * .5, x['I']) - x['N']) * 2


def neo_xuong(n):
    """Điểm trên xương đòn, trên gai vai cùng mỏm cùng, ở tư thế nghỉ."""
    from xuong_that import gan
    ra = {}
    for ten, d in n.X.items():
        t = ten.lower()
        if d['layer'] != 'skeleton' or not t.endswith((' clavicle', ' scapula')): continue
        P = n.ve_nghi(d['P'], gan(n, ten, d['P'])); sd, sg = ('.L', 1) if 'left' in t else ('.R', -1)
        if 'clavicle' in t: ra['don' + sd] = cKDTree(P); continue
        sau = (P - np.median(P, 0)) @ U_(np.array([[sg * .57, .18, -.80]]))[0] > .012   # gai vai và mỏm cùng nhô ra sau phiến xương
        ra['gai' + sd] = cKDTree(P[sau])
    return ra


def xuong_nghi(n):
    """Mọi xương ở tư thế nghỉ, để cơ nở ra thì không ăn vào xương."""
    from xuong_that import gan
    ra = []
    for ten, d in n.X.items():
        if d['layer'] != 'skeleton': continue
        W = gan(n, ten, d['P'], True)
        if W is not None: ra.append(dict(ten=ten, P=n.ve_nghi(d['P'], W), I=d['I'], W=W))
    return ra


def bam_vai(ten, P, W, L, n, neo):
    """Cơ delta và cơ thang bám vào xương đòn, gai vai, mỏm cùng rồi chuyển dần theo thớ sang xương kia, nên giơ tay thì chỗ bám không bật khỏi xương."""
    mem = lambda x: (lambda y: y * y * (3 - 2 * y))(np.clip(x, 0, 1))
    if not any(hop(ten, q) for q in ('deltoid', 'trapezius')): return W
    sd = '.L' if 'left' in ten.lower() else '.R'; vai = n.head['upperarm01' + sd]; M = np.zeros(W.shape); cot = lambda b: M[:, n.ix[b + sd]]
    dd, dg = (neo[k + sd].query(P)[0] for k in ('don', 'gai')); d = np.maximum(np.minimum(dd, dg) - .01, 0); b = mem((dg - dd) / .05 + .5)   # b: phần theo xương đòn, còn lại theo gai vai
    if hop(ten, 'trapezius'): x = 1 - mem((.03 - d) / .03) * mem((np.abs(P[:, 0]) - .03) / .04); con = W
    else:   # ba phần cơ delta dùng chung một trường, nên không hở ở chỗ giáp nhau
        toi = vai + U_((n.head['lowerarm01' + sd] - vai)[None])[0] * .145; f = d / (d + np.linalg.norm(P - toi, axis=1) * .55); x = mem(f / .45); y = mem((f - .3) / .5)[:, None]; con = np.zeros(W.shape); con[:, n.ix['upperarm01' + sd]] = 1 - y[:, 0]; con[:, n.ix['upperarm02' + sd]] = y[:, 0]
    cot('clavicle')[:] = b * (1 - x); cot('shoulder01')[:] = (1 - b) * (1 - x); M = muot(L, M + con * x[:, None], 4); return M / M.sum(1, keepdims=True)


def day_cau_vai(ten, P, N, L, vai):
    """Cầu vai: phần trên cơ thang trong mô hình giải phẫu lấy từ người nằm nên xẹp. Bồi dày ở khoảng giữa cổ và mỏm vai, nhô lên trên và ra sau."""
    if not hop(ten, 'Descending part of # trapezius'): return P
    sg = np.sign(np.median(P[:, 0])); x = np.abs(P[:, 0]); N = U_(muot(L, N, 6)); h = CAU_VAI * buoc(.012, .062, x) * (1 - buoc(.095, abs(vai[0]) + .004, x)) * buoc(1.35, 1.41, P[:, 1]) * (1 - buoc(1.465, 1.545, P[:, 1]))
    return P + (muot(L, h * buoc(-.45, .45, N @ [sg * .2, .9, 0] + .35 * np.abs(N[:, 2])), 10)[:, None] * U_(N * [.4, .2, .4] + [sg * .2, 1, 0]))


def thuon_delta(ten, P, N, L, vai, khuyu):
    """Cơ delta: mô hình gốc ngắn và tròn như quả bóng úp lên vai. Kéo dài đuôi cơ tới gần giữa cánh tay, hạ bớt chỗ phồng, vuốt mỏng đuôi và mép sau
    để nó thon lại như giọt nước và chìm vào giữa cơ nhị đầu và tam đầu. Cơ dưới gai thì đầy lên cho ngang với mép sau cơ delta."""
    if hop(ten, 'infraspinatus'): return P + muot(L, DAY_DUOI_GAI * np.clip(-N[:, 2], 0, 1), 6)[:, None] * U_(muot(L, N, 6))
    if not hop(ten, 'deltoid'): return P
    vai, khuyu = (np.array(q) * [np.sign(np.median(P[:, 0])), 1, 1] for q in (vai, khuyu)); a = (khuyu - vai) / np.linalg.norm(khuyu - vai); s = (P - vai) @ a; o = P - vai - s[:, None] * a; r = np.linalg.norm(o, axis=1)
    ngoai = np.clip((U_(muot(L, N, 6)) * o).sum(1) / (r + 1e-6), 0, 1); ngoai = muot(L, ngoai, 4)
    ha = .0055 * buoc(-.01, .035, s) * (1 - .4 * buoc(.07, .12, s)) + .004 * buoc(.085, .13, s)
    P = P - (o / (r + 1e-6)[:, None]) * (ha * ngoai)[:, None]
    if hop(ten, 'spinal'):   # mép sau dày như môi, úp hờ lên cơ dưới gai: ép mỏng rồi đặt sát xuống
        lung = np.where(N[:, 2] < -.2)[0]; bung = np.where(N[:, 2] > .2)[0]; day = np.zeros(len(P)); day[lung] = cKDTree(P[bung]).query(P[lung])[0]
        w = buoc(-.245, -.195, -abs(P[:, 0])); P = P + [0, 0, 1] * (w * (muot(L, .7 * np.clip(day - .003, 0, .014), 5) + EP_MEP_SAU))[:, None]
    return P + a * (DAI_DELTA * buoc(.035, .130, s))[:, None]


def om_banh_che(ten, P, W, L, n, cay):
    """Gân cơ tứ đầu ôm lấy xương bánh chè và lăn cùng nó. Trả về trọng số mới và mức đi theo bánh chè (0..1) của từng đỉnh."""
    if not (hop(ten, 'rectus femoris') or hop(ten, 'vastus')): return W, np.zeros(len(P))
    sd = 'Left' if 'left' in ten.lower() else 'Right'; a = muot(L, 1 - buoc(.008, .026, cay[f'{sd} patella'].query(P)[0]), 4); M = np.zeros(W.shape)
    M[:, n.ix[f'upperleg02.{sd[0]}']], M[:, n.ix[f'lowerleg01.{sd[0]}']] = .35, .65; return W * (1 - a)[:, None] + M * a[:, None], a


def chon(D):
    """Các cơ cần dựng: lớp ngoài và giữa trước, cơ sâu sau. Trả về (cơ, xương để bám, có nằm sâu không), xương là None với cơ mượn trọng số của da."""
    co = [d for d in D if 'muscle' in d['layer'] and not any(q in d['name'] for q in ('foot', 'hand', 'brevis of'))]
    tren = [d for d in co if any(hop(d['name'], q) for q in CHON) and not any(hop(d['name'], q) for q in BO)]
    return [(d, next((x for q, x in AP_XUONG if q in d['name']), None), False) for d in tren] + [(d, x, True) for q, x in SAU for d in co if hop(d['name'], q)]


def dung(G, dv, da):
    """Dựng mọi khối cơ. da = (P, N, W) của thân ở tư thế nghỉ. Trả về danh sách dict cho từng cơ."""
    D, n = G.D, dv.n; Pd, Nd, Wd = da; cay = cKDTree(Pd); neo = neo_xuong(n); xt = xuong_nghi(n); cay_xuong = {d['ten']: cKDTree(d['P']) for d in xt if d['ten'].endswith('patella')}; tho_ = []; ra = []
    for d, xuong, sau in chon(D):
        ten = d['name']
        I = cat_bao_gan(d, D) if 'external oblique' in ten else d['I']
        P, C, I = han(d['P'], d['C'], I); P, C, I = vua_luoi(P, C, I, 2.2, 160, 700) if sau else vua_luoi(P, C, I, nhieu=3400 if 'serratus' in ten else 2300 if 'oblique' in ten or 'latissimus' in ten else 1400); dung_ = np.unique(I); tra = np.zeros(len(P), int); tra[dung_] = np.arange(len(dung_)); P, C, I = P[dung_], C[dung_], tra[I]
        L = ke(I, len(P)); N = phap(P, I); u, t, w = tho(d, P, N, I)
        la_tay = any(hop(ten, q) for q in TAY) and not hop(ten, 'extensor digitorum longus')
        W = muot(L, dv.theo_xuong(ten, P, xuong) if xuong else dv.trong_so(P, dv.ung_vien(ten, la_tay)), 4 if xuong else 6); P = day_co(dv.nguoc(P, W)); N = phap(P, I)
        P = day_cau_vai(ten, P, N, L, n.head['upperarm01.L']); N = phap(P, I); P = thuon_delta(ten, P, N, L, n.head['upperarm01.L'], n.head['lowerarm01.L']); N = phap(P, I)
        _, j = cay.query(P, k=8); gan = muot(L, np.clip((C[:, 1] / (C[:, 0] + 1e-4) - .16) / .6, 0, 1), 2)
        tho_.append(dict(ten=ten, xuong=xuong, sau=sau, la_tay=la_tay, W=W, P=P, N=N, C=C, I=I, L=L, u=u, t=t, w=w, gan=gan, ngoai=U_(Nd[j].mean(1)), tam=any(hop(ten, q) for q in TAM_GAN)))
    # cỡ cơ: thay cơ nhiều chân thắt lưng bằng khối đầy, rồi đưa các cơ quá to, quá nhỏ về gần người thật
    P, I = nhieu_chan(tho_, xt); C = np.tile([.45, .05, .04], (len(P), 1)); P, C, I = vua_luoi(*han(P, C, I), 2.2, 160, 700); I = I[:, ::-1] if the_tich(P, I) < 0 else I
    for x in tho_:
        if 'multifidus lumborum' in x['ten']:
            sg = 1 if 'Left' in x['ten'] else -1; Q = P * [sg, 1, 1]; J = I if sg > 0 else I[:, ::-1]; L = ke(J, len(Q)); N = phap(Q, J); u, t, w = tho(dict(name=x['ten'], side='left' if sg > 0 else 'right'), Q, N, J); x.update(W=muot(L, dv.theo_xuong(x['ten'], Q, x['xuong']), 4), P=Q, I=J, C=C, L=L, N=N, u=u, t=t, w=w, gan=np.zeros(len(Q)), ngoai=U_(Nd[cay.query(Q, k=8)[1]].mean(1)))
    can_doi(tho_, xt, be_day)
    for x in tho_:
        ten, xuong, sau, la_tay, W, P, N, C, I, L, u, t, w = (x[k] for k in ('ten', 'xuong', 'sau', 'la_tay', 'W', 'P', 'N', 'C', 'I', 'L', 'u', 't', 'w'))
        # trọng số cuối lấy theo da ở tư thế nghỉ, để cơ, da và các cơ bên cạnh cùng đi một nhịp
        kd = np.flatnonzero(Wd @ np.array([b.endswith('.R' if 'left' in ten.lower() else '.L') and b.startswith(('upperleg', 'lowerleg', 'upperarm')) for b in n.bones]) < .4) if ('left' in ten.lower() or 'right' in ten.lower()) else np.arange(len(Pd))
        if not xuong: W = bam_vai(ten, P, muot(L, dv.trong_so(P, kd, .02, Pd, Wd), 2 if 'oblique' in ten else 6), L, n, neo)
        W, che = om_banh_che(ten, P, W, L, n, cay_xuong)
        neo_ = cho_bam.neo(dict(ten=ten, P=P, t=t), xt)
        if xuong:   # cơ ngắn áp xương: hai đầu theo hẳn xương bám, trừ cơ lưng bám nhiều đốt
            for dau, _, wx, *_ in neo_:
                if wx.max() > .6 and not n.bones[wx.argmax()][1:].isdigit(): a = 1 - buoc(.08, .34, t if dau == 0 else 1 - t); W = W * (1 - a)[:, None] + wx * a[:, None]
        xa, j = cay.query(P, k=8); ngoai = U_(Nd[j].mean(1))
        gan = np.clip((C[:, 1] / (C[:, 0] + 1e-4) - .16) / .6, 0, 1); tam = any(hop(ten, q) for q in TAM_GAN); gan = muot(L, gan, 10 if any(q in ten for q in ('oblique', 'trapezius')) else 2)
        if tam: gan = np.maximum(gan, .8)
        elif sau and 'plantaris' in ten: gan = np.maximum(gan, 1 - buoc(.44, .47, P[:, 1]))
        elif sau: pass
        elif any(hop(ten, q) for q in THUON): gan = np.maximum(gan, gan_thuon(P, N, t))
        if any(hop(ten, q) for q in ('iliotibial', 'calcaneal', 'Ascending part')): P = P + ngoai * ((.003 if 'calcaneal' in ten or 'Ascending' in ten else .0015) * (1 - np.clip((W[:, [n.ix['foot.L'], n.ix['foot.R']]].sum(1) - .5) / .3, 0, 1.6)))[:, None]   # tấm gân nằm ngoài cơ, không để hai mặt chạm nhau
        if 'external oblique' in ten: P = P - ngoai * (.007 * np.exp(-cKDTree(P[mep(I)]).query(P)[0] / .008) * (P[:, 2] > .03))[:, None]
        # gân dài chui xuống dưới da ở cổ tay, cổ chân, vì bàn tay và bàn chân là một khối liền
        chi = W[:, [a for a, b in enumerate(n.bones) if b.startswith(('wrist', 'finger', 'metacarpal', 'foot', 'toes'))]].sum(1) * ('calcaneal' not in ten); lan = np.clip((chi - .35) / .4, 0, 1); gan = np.maximum(gan, lan); P = P - ngoai * (lan * .009)[:, None] - N * RANH
        k = np.flatnonzero(lan > .6)
        for _ in range(3 if len(k) else 0): h, j = cay.query(P[k]); d = ((P[k] - da[0][j]) * da[1][j]).sum(1); P[k] -= da[1][j] * np.maximum(d + .004, 0)[:, None]; W[k] = Wd[j]   # nằm hẳn trong bàn tay, không ló ra kẽ ngón
        if not sau and nhom_cua(ten) in (nhom_cua('Left sternocleidomastoid'), nhom_cua('Descending part of left trapezius')): P = P - ngoai * (.010 * buoc(1.528, 1.550, P[:, 1]))[:, None]   # đầu trên chui xuống dưới da đầu
        v = huong_phong(P, N, I, L, t, gan, ngoai, tam); N = phap(P, I); ds = duong_giua(P, W, t); bam = []
        for dau, p, wx, k, phan in neo_: bam.append((dau, p, wx, k, phan)); ds[-dau] = (p, wx)   # đường đo đi từ xương này tới xương kia
        nhom = nhom_cua(ten)
        ra.append(dict(ten=ten, nhom=nhom, P=P, N=N, I=I, W=W, L=L, bam=bam, che=che, ngoai=ngoai, u=u * w, t=t, gan=gan, v=v, ds=ds if sau and 'internal oblique' not in ten else gan_dai(n, ten, ds), tam=tam, sau=sau, lop=(2 if any(hop(ten, q) for q in GIUA) else 3) if sau else 1 if any(hop(ten, q) for q in NGOAI_CUNG) else 2))
    ep_duoi([x for x in ra if not x['sau']]); ep_duoi([x for x in ra if x['sau']])
    for x in ra:   # đầu dài cơ nhị đầu vòng qua chỏm xương, đường đo bị gấp khúc: đo theo đầu ngắn
        if 'Long head' in x['ten'] and 'biceps brachii' in x['ten']: x['ds'] = next(y for y in ra if y['ten'] == x['ten'].replace('Long', 'Short'))['ds']
    return ra
