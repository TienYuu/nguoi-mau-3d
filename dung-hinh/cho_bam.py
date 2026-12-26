"""Chỗ bám của từng cơ trên xương thật: nguyên uỷ (đầu cố định) và bám tận (đầu kéo xương đi), theo giải phẫu.

Dùng để cho hai đầu cơ và gân đi đúng theo xương của nó, và để soi cơ có đặt đúng chỗ không.
Tên xương là tên trong mô hình giải phẫu, bỏ chữ Left, Right. `*` là mọi xương có chứa chữ đó.
"""
import numpy as np
from scipy.spatial import cKDTree

from giai_phau import hop

CHAU, SUON, SONG = ('hip bone', 'Sacrum'), ('* rib', '*costal cartilage'), ('* vertebra', 'Sacrum')
BAN_TAY, BAN_CHAN = ('* metacarpal', '*pisiform', '*hamate', '*trapezium', '*capitate', '* phalanx of finger'), ('* metatarsal', '*navicular', '*cuneiform', '*cuboid', '* phalanx of toe', '*talus', 'calcaneus')
CO_TAY, NGON_TAY, NGON_CHAN = BAN_TAY[:-1], BAN_TAY[-1:] + BAN_TAY[:1], BAN_CHAN[4:5]
# mẩu tên cơ, nguyên uỷ, bám tận. Cơ đầu tiên khớp tên được dùng. None: đầu đó bám vào cân, da hoặc cơ khác.
BANG = [
    # chân
    ('Long head of # biceps femoris', ('hip bone',), ('fibula',)), ('Short head of # biceps femoris', ('femur',), ('fibula',)), ('semimembranosus', ('hip bone',), ('tibia',)), ('semitendinosus', ('hip bone',), ('tibia',)),
    ('rectus femoris', ('hip bone',), ('tibia',)), ('vastus', ('femur',), ('tibia',)), ('sartorius', ('hip bone',), ('tibia',)), ('gracilis', ('hip bone',), ('tibia',)), ('adductor', ('hip bone',), ('femur',)), ('pectineus', ('hip bone',), ('femur',)),
    ('gluteus', CHAU, ('femur',)), ('tensor fasciae', ('hip bone',), None), ('iliotibial', None, ('tibia',)), ('piriformis', ('Sacrum',), ('femur',)), ('gemellus', ('hip bone',), ('femur',)), ('obturator', ('hip bone',), ('femur',)), ('quadratus femoris', ('hip bone',), ('femur',)),
    ('psoas major', SONG, ('femur',)), ('iliacus', CHAU, ('femur',)), ('gastrocnemius', ('femur',), None), ('soleus', ('fibula', 'tibia'), None), ('calcaneal tendon', None, ('calcaneus',)), ('plantaris', ('femur',), ('calcaneus',)), ('popliteus', ('femur',), ('tibia',)),
    ('tibialis', ('tibia', 'fibula'), BAN_CHAN), ('fibularis', ('fibula',), BAN_CHAN), ('extensor digitorum longus', ('tibia', 'fibula'), BAN_CHAN), ('extensor hallucis', ('fibula',), BAN_CHAN), ('flexor digitorum longus', ('tibia',), NGON_CHAN), ('flexor hallucis', ('fibula',), NGON_CHAN),
    # vai và tay
    ('Clavicular part of # deltoid', ('clavicle',), ('humerus',)), ('deltoid', ('scapula',), ('humerus',)), ('Clavicular part of # pectoralis', ('clavicle',), ('humerus',)), ('pectoralis major', ('Body of sternum', 'Manubrium', '*costal cartilage', '* rib'), ('humerus',)), ('latissimus dorsi', None, ('humerus',)),
    ('Descending part of # trapezius', ('Occipital bone', '* vertebra'), ('clavicle',)), ('trapezius', ('* vertebra',), ('scapula',)), ('levator scapulae', ('* vertebra', 'Atlas', 'Axis'), ('scapula',)), ('rhomboid', ('* vertebra',), ('scapula',)), ('serratus anterior', ('* rib',), ('scapula',)),
    ('pectoralis minor', ('* rib',), ('scapula',)), ('subclavius', ('First rib',), ('clavicle',)), ('teres major', ('scapula',), ('humerus',)), ('teres minor', ('scapula',), ('humerus',)), ('infraspinatus', ('scapula',), ('humerus',)), ('supraspinatus', ('scapula',), ('humerus',)), ('subscapularis', ('scapula',), ('humerus',)),
    ('coracobrachialis', ('scapula',), ('humerus',)), ('biceps brachii', ('scapula',), ('radius',)), ('brachialis', ('humerus',), ('ulna',)), ('Long head of # triceps', ('scapula',), ('ulna',)), ('triceps', ('humerus',), ('ulna',)), ('anconeus', ('humerus',), ('ulna',)),
    ('brachioradialis', ('humerus',), ('radius',)), ('Ulnar head of # pronator', ('ulna',), ('radius',)), ('pronator teres', ('humerus',), ('radius',)), ('pronator quadratus', ('ulna',), ('radius',)), ('supinator', ('humerus', 'ulna'), ('radius',)),
    ('extensor carpi radialis', ('humerus',), CO_TAY), ('extensor carpi ulnaris (2)', ('ulna',), CO_TAY), ('extensor carpi ulnaris', ('humerus',), CO_TAY), ('flexor carpi radialis', ('humerus',), CO_TAY), ('Ulnar head of # flexor carpi', ('ulna',), CO_TAY), ('flexor carpi ulnaris', ('humerus',), CO_TAY), ('palmaris', ('humerus',), CO_TAY),
    ('extensor digitorum', ('humerus',), NGON_TAY), ('extensor digiti', ('humerus',), NGON_TAY), ('digitorum superficialis (2)', ('radius',), None), ('digitorum superficialis', ('humerus', 'ulna'), NGON_TAY), ('digitorum profundus', ('ulna',), NGON_TAY), ('extensor indicis', ('ulna',), NGON_TAY),
    ('flexor pollicis longus', ('radius',), NGON_TAY), ('pollicis', ('radius', 'ulna'), NGON_TAY + CO_TAY),
    # thân, cổ
    ('rectus abdominis', ('hip bone',), ('*costal cartilage', 'Xiphoid process', '* rib')), ('external oblique', ('* rib',), ('hip bone',)), ('internal oblique', ('hip bone',), SUON), ('transversus abdominis', ('hip bone',), SUON),
    ('quadratus lumborum', ('hip bone',), ('* rib', '* vertebra')), ('iliocostalis', CHAU + ('* rib',), ('* rib', '* vertebra')), ('longissimus capitis', ('* vertebra',), ('temporal bone', 'Occipital bone')), ('longissimus', SONG, ('* rib', '* vertebra')),
    ('semispinalis capitis', ('* vertebra',), ('Occipital bone',)), ('spinalis', ('* vertebra',), ('* vertebra', 'Axis')), ('multifidus', SONG, ('* vertebra',)), ('splenius capitis', ('* vertebra',), ('Occipital bone', 'temporal bone')), ('splenius cervicis', ('* vertebra',), ('* vertebra', 'Atlas', 'Axis')),
    ('serratus posterior', ('* vertebra',), ('* rib',)), ('sternocleidomastoid', ('Manubrium', 'clavicle'), ('temporal bone', 'Occipital bone')), ('sternohyoid', ('Manubrium', 'clavicle'), None), ('omohyoid', ('scapula',), None), ('scalenus', ('* vertebra',), ('First rib', 'Second rib')),
]
KHONG_KEO = ('oblique', 'transversus abdominis', 'trapezius', 'iliotibial', 'thoracolumbar', 'Linea alba')   # tấm rộng, đã có trọng số riêng: không kéo cả đầu theo một điểm


def dung_xuong(xuong, mau, ben):
    """Các xương khớp mẫu, đúng bên."""
    ra = []
    for d in xuong:
        t = d['ten']; b = 'left' if 'left' in t.lower() else 'right' if 'right' in t.lower() else None
        if b and ben and b != ben: continue
        g = t.replace('Left ', '').replace('Right ', '').replace('left ', '').replace('right ', ''); la_chan = 'toe' in g or 'metatarsal' in g
        for q in mau:
            if q.endswith('of finger') or q.endswith('of toe'): dat = 'phalanx' in g and la_chan == q.endswith('toe')
            else: dat = q[1:].strip().lower() in g.lower() if q[0] == '*' else g.lower() == q.lower()
            if dat: ra.append(d); break
    return ra


def bang_cua(ten): return next(((a, b) for q, a, b in BANG if hop(ten, q)), (None, None))


def tim(x, xuong, con=None):
    """Hai chỗ bám của cơ x: [(đầu 0 hay 1 theo t, khoảng cách tới xương, tên xương, số thứ tự các đỉnh bám, trọng số của xương ở đó)]."""
    ben = 'left' if 'left' in x['ten'].lower() else 'right' if 'right' in x['ten'].lower() else None; ra = []; o = []
    for mau in bang_cua(x['ten']):
        ds = dung_xuong(xuong, mau, ben) if mau else []
        if not ds: o.append(None); continue
        X = np.concatenate([d['P'] for d in ds]); ten = np.concatenate([[k] * len(d['P']) for k, d in enumerate(ds)]); W = np.concatenate([d['W'] for d in ds]); d, j = cKDTree(X).query(x['P'])
        o.append((d, j, W, [q['ten'] for q in ds], ten))
    gan = lambda q, dau: q[0][(x['t'] < .3) if dau == 0 else (x['t'] > .7)].min()
    if o[0] and o[1]: a = 0 if gan(o[0], 0) + gan(o[1], 1) <= gan(o[0], 1) + gan(o[1], 0) else 1
    elif o[0]: a = 0 if gan(o[0], 0) <= gan(o[0], 1) else 1
    elif o[1]: a = 1 if gan(o[1], 0) <= gan(o[1], 1) else 0
    else: return []
    for q, dau, loai in ((o[0], a, 'nguyên uỷ'), (o[1], 1 - a, 'bám tận')):
        if q is None: continue
        te = x['t'] if dau == 0 else 1 - x['t']; d, j, W, ds, ten = q; k = np.flatnonzero(te < .3); m = d[k].min(); k = k[d[k] < max(m + .004, .008)]; k = k[np.argsort(te[k])][:60]
        ra.append(dict(dau=dau, xa=float(m), xuong=ds[np.bincount(ten[j[k]]).argmax()], dinh=k, W=W[j[k]].mean(0), loai=loai))
    return ra


def neo(x, xuong):
    """Hai điểm neo của một cơ để lúc chạy kéo đầu cơ về đúng xương: (đầu 0 hay 1, vị trí, trọng số của xương thật, các đỉnh, phần cơ bị kéo theo)."""
    if any(hop(x['ten'], q) for q in KHONG_KEO): return []
    ra = []
    for q in tim(x, xuong):
        if q['xa'] < .04: ra.append((q['dau'], x['P'][q['dinh']].mean(0), q['W'], q['dinh'], vuon(x['ten'], q['xuong'])))
    return ra


def vuon(ten, xuong):
    """Phần chiều dài cơ được kéo theo khi đầu bám vào `xuong` dời đi. Cơ dạng quạt chỉ có dải gân ở đầu đi theo.
    Gân vòng qua bánh chè hay mỏm khuỷu thì chỉ đoạn sát chỗ bám bị kéo, phần trên trượt ôm theo mặt khớp."""
    if xuong.endswith(('tibia', 'ulna')) and any(hop(ten, q) for q in ('vastus', 'rectus femoris', 'triceps')): return .16
    return .3 if any(hop(ten, q) for q in ('latissimus', 'pectoralis major', 'gluteus', 'deltoid')) else .6
