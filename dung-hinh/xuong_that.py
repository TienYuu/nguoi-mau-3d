"""Bộ xương nhìn thấy được: từng xương thật gắn cứng vào khớp của nó."""
import numpy as np
import fast_simplification

from bo_xuong import THU_TU_SO, ten_dot, truoc
from giai_phau import phap
from khoi_co import dien_tich, han

NGON_TAY = ['thumb', 'index finger', 'middle finger', 'ring finger', 'little finger']
CO_TAY = ['scaphoid', 'lunate', 'triquetrum', 'pisiform', 'trapezium', 'trapezoid', 'capitate', 'hamate']
MOT = {'humerus': 'upperarm02', 'radius': 'lowerarm02', 'ulna': 'lowerarm01', 'scapula': 'shoulder01', 'clavicle': 'clavicle', 'femur': 'upperleg02', 'tibia': 'lowerleg01', 'fibula': 'lowerleg01'}


def gan(B, ten, P, ca_so=False):
    """Trọng số xương của một xương thật. None: không hiện (sọ, răng, sụn mũi, vì đầu là khối trơn), trừ khi cần cả sọ để tìm chỗ bám của cơ cổ."""
    W = np.zeros((len(P), len(B.bones))); t = ten.lower(); sd = '.L' if 'left' in t else '.R' if 'right' in t else ''; dat = lambda b, w=1.: W.__setitem__((slice(None), B.ix[b]), w)
    k = ten_dot(ten)
    if k: dat(k); return W
    if 'intervertebral disk' in t:
        q = ten.replace('Intervertebral disk of ', ''); tren = 'C2' if q == 'axis' else ten_dot(q[0].upper() + q[1:]); dat(tren, .5); dat(B.par[tren], .5); return W
    if t == 'sacrum' or 'hip bone' in t: dat('root'); return W
    if 'costal cartilage' in t and t.split()[1] in ('eighth', 'ninth', 'tenth'):   # nối tiếp đầu trước của xương sườn cùng số nên phải đi cùng nhịp với nó
        h = truoc(P)[1]; dat(f'T{THU_TU_SO[t.split()[1].capitalize()]}', 1 - h); dat('nguc', h); return W
    if t in ('body of sternum', 'manubrium', 'xiphoid process') or 'costal cartilage' in t: dat('nguc'); return W
    if t.endswith(' rib'):   # đầu sau theo đốt sống, đầu trước theo xương ức
        i = THU_TU_SO[t.split()[1].capitalize()]; x = np.clip((P[:, 2] - P[:, 2].min()) / max(np.ptp(P[:, 2]), 1e-6), 0, 1); a, h = truoc(P); x = np.maximum(x * x * (3 - 2 * x), a if 2 < i < 9 else 0) * (h if i <= 10 else 0); dat(f'T{i}', 1 - x); W[:, B.ix['nguc']] += x; return W
    if 'patella' in t: dat('upperleg02' + sd, .35); dat('lowerleg01' + sd, .65); return W
    if 'phalanx' in t:
        if 'toe' in t: dat('toes' + sd); return W
        i = next(i for i, n in enumerate(NGON_TAY) if t.endswith(n)); d = t.split()[0]; q = {'proximal': 2, 'distal': 3}[d] if i == 0 else {'proximal': 1, 'middle': 2, 'distal': 3}[d]; dat(f'finger{i+1}-{q}{sd}'); return W
    if 'metacarpal' in t: i = THU_TU_SO[t.split()[1].capitalize()]; dat('finger1-1' + sd if i == 1 else f'metacarpal{i-1}{sd}'); return W
    if any(x in t for x in ('metatarsal', 'talus', 'calcaneus', 'cuboid', 'cuneiform', 'navicular')): dat('foot' + sd); return W
    if any(x in t for x in CO_TAY): dat('wrist' + sd); return W
    for x, b in MOT.items():
        if t.endswith(' ' + x): dat(b + sd); return W
    if ca_so and any(x in t for x in ('temporal bone', 'occipital bone', 'parietal bone', 'mandible')): dat('head'); return W


SO = ('frontal bone', 'parietal bone', 'occipital bone', 'temporal bone', 'sphenoid', 'ethmoid', 'maxilla', 'mandible', 'zygomatic', 'nasal bone', 'lacrimal', 'palatine', 'vomer', 'inferior nasal concha', ' tooth')   # sọ và răng: chỉ hiện khi xem riêng bộ xương


def dung(B):
    la_so = lambda t: any(x in t.lower() for x in SO); so = 0; ra = []; n0 = 0; chi = lambda t: any(x in t.lower() for x in ('phalanx', 'metacarpal', 'metatarsal', 'talus', 'calcaneus', 'cuboid', 'cuneiform', 'navicular', *CO_TAY)); than = 0
    for ten, d in sorted(B.X.items(), key=lambda x: (la_so(x[0]), chi(x[0]))):   # xương bàn tay, bàn chân để sau, vì lúc xem cơ thì ẩn dưới da; sọ để cuối cùng
        if d['layer'] != 'skeleton': continue
        P, _, I = han(d['P'], d['C'], d['I'])
        if not la_so(ten) and gan(B, ten, P[:1]) is None: continue
        dich = int(np.clip(dien_tich(P, I) * 1e4 * 3.2, 60, 1500))
        if len(I) > dich * 1.1: P, I = fast_simplification.simplify(P.astype('f4'), I.astype('i4'), target_count=dich, agg=3); P, I = P.astype(float), I.astype(int)
        W = np.eye(len(B.bones))[np.full(len(P), B.ix['head'])] if la_so(ten) else gan(B, ten, P); P = B.ve_nghi(P, W); C = P
        if 'patella' in ten: C = np.tile(B.head['lowerleg01' + ('.L' if 'Left' in ten else '.R')], (len(P), 1))   # bánh chè lăn quanh trục gối
        if 'Intervertebral' in ten: C = np.tile(B.head[B.bones[max(np.flatnonzero(W[0]))]], (len(P), 1))
        ra.append((P, phap(P, I), W, I + n0, C)); n0 += len(P); than += 0 if chi(ten) or la_so(ten) else len(I); so += len(I) if la_so(ten) else 0
    P, N, W, I, C = map(np.concatenate, zip(*ra)); print(len(ra), 'xương', len(P), 'đỉnh', len(I), 'tam giác'); return dict(P=P, N=N, W=W, I=I, C=C, than=than, so=so)
