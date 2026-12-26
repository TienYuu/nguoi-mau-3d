"""Các động tác thử từng khớp, để kiểm tra bộ xương. Chạy: python -I dung-hinh/thu_khop.py <bo_xuong.pkl> <thư mục ra>"""
import json, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

from tu_the import Rig, U, euler, rot

GIAY, FPS = 4.0, 15


def tay(sd, dang=8, truoc=4, khuyu=12, sap=0):
    """Tay buông: dang ra bên, đưa ra trước, gập khuỷu (độ); sap: 0 là lòng bàn tay hướng vào đùi, dương là sấp."""
    sg = 1 if sd == 'L' else -1; R = rot([0, 0, 1], sg * dang) @ rot([1, 0, 0], -truoc); u = R @ [0, -1., 0]; ngang = R @ [-1., 0, 0]; l = rot(ngang, khuyu) @ u; p = rot(l, -sg * sap) @ (R @ [-sg * 1., 0, 0])
    return dict(u=u, l=l, f=l, p=p, pole=np.array([0, 0, -1.]), tay='thu')


def dung(rig, cao=0., rong=None, got=0., goi=(.12, 1), Gp=None, Gc=None, Gh=None, lui=0., L=None, R=None):
    Gp = np.eye(3) if Gp is None else Gp; Gc = Gp if Gc is None else Gc; Gh = Gc if Gh is None else Gh; h = rig.h; c = dict(pelvis=h['root'] - [0, .004 + cao, lui], Gp=Gp, Gc=Gc, Gh=Gh)
    for sd, sg, t in (('L', 1, L), ('R', -1, R)):
        a = h['foot.' + sd].copy()
        if rong: a[0] = sg * rong
        F = rot([0, 1, 0], sg * (4 if not rong else 14)) @ rot([1, 0, 0], got); mui = h['toes.' + sd] - h['foot.' + sd]; a = a + mui - rot([1, 0, 0], got) @ mui   # xoay quanh khớp ngón chân
        c[sd] = {**(t or tay(sd)), 'an': a, 'chan': F, 'goi': np.array([sg * goi[0], 0, goi[1]])}
    return c


def cac_bai(rig):
    E = lambda **k: euler(**k); hai = lambda **k: dict(L=tay('L', **k), R=tay('R', **k)); s = lambda t: (1 - np.cos(2 * np.pi * t)) / 2; d = lambda t: np.sin(2 * np.pi * t)
    return {
        'gap-lung': ('Cúi: gập cột sống', lambda t: dung(rig, Gp=E(p=14 * s(t)), Gc=E(p=74 * s(t)), Gh=E(p=108 * s(t)), lui=.05 * s(t), L=tay('L', truoc=4 + 66 * s(t)), R=tay('R', truoc=4 + 66 * s(t)))),
        'ngua-lung': ('Ngửa: ưỡn cột sống', lambda t: dung(rig, Gp=E(p=-6 * s(t)), Gc=E(p=-34 * s(t)), Gh=E(p=-74 * s(t)), lui=-.03 * s(t))),
        'nghieng': ('Nghiêng hai bên', lambda t: dung(rig, Gc=E(r=-34 * d(t)), Gh=E(r=-56 * d(t)), L=tay('L', dang=8 + 26 * max(-d(t), 0)), R=tay('R', dang=8 + 26 * max(d(t), 0)))),
        'xoay': ('Xoay thân và cổ', lambda t: dung(rig, Gc=E(y=38 * d(t)), Gh=E(y=100 * d(t)))),
        'gio-tay': ('Dang tay lên cao', lambda t: dung(rig, **hai(dang=8 + 166 * s(t), khuyu=10, sap=-60 * s(t)))),
        'gio-truoc': ('Đưa tay ra trước lên cao', lambda t: dung(rig, **hai(truoc=4 + 168 * s(t), khuyu=10))),
        'khuyu': ('Gập khuỷu', lambda t: dung(rig, **hai(khuyu=6 + 136 * s(t), sap=-75))),
        'sap-ngua': ('Sấp ngửa cẳng tay', lambda t: dung(rig, **hai(khuyu=90, sap=78 * d(t)))),
        'squat': ('Ngồi xổm', lambda t: dung(rig, cao=.42 * s(t), lui=.17 * s(t), rong=.14, goi=(.32, 1), Gp=E(p=30 * s(t)), Gc=E(p=42 * s(t)), Gh=E(p=14 * s(t)), L=tay('L', truoc=4 + 80 * s(t), dang=6), R=tay('R', truoc=4 + 80 * s(t), dang=6))),
        'nhon-got': ('Nhón gót', lambda t: dung(rig, cao=-.078 * s(t), lui=-.035 * s(t), got=38 * s(t))),
    }


def ghi(f, rig, Q, R, fps=FPS):
    """Tệp chuyển động .bin, dạng ghi ở đầu src/motion.js."""
    for i in range(1, len(Q)): k = (Q[i] * Q[i - 1]).sum(-1) < 0; Q[i][k] *= -1
    I = np.round(Q * 32767).astype('<i2'); dong = np.ptp(I, axis=0).max(1) > 6; h = dict(fps=fps, frames=len(Q), bones=[b for b, m in zip(rig.b, dong) if m], still={b: np.round(Q[0, i], 5).tolist() for i, b in enumerate(rig.b) if not dong[i]}, props=0)
    j = json.dumps(h, separators=(',', ':')).encode(); j += b' ' * (-(len(j) + 4) % 4); open(f, 'wb').write(struct.pack('<I', len(j)) + j + np.asarray(R, '<f4').tobytes() + I[:, dong].tobytes())


if __name__ == '__main__':
    import pickle
    rig = Rig(pickle.load(open(sys.argv[1], 'rb'))); ra = sys.argv[2]; os.makedirs(ra, exist_ok=True); ten = {}
    for k, (nhan, f) in cac_bai(rig).items():
        Q, R = [], []
        for t in np.arange(int(GIAY * FPS) + 1) / (GIAY * FPS): G, P = rig.solve(f(t)); Q.append(rig.local(G)); R.append(P['root'])
        ghi(f'{ra}/{k}.bin', rig, np.array(Q), R); ten[k] = nhan
    json.dump(ten, open(ra + '/ten.json', 'w'), ensure_ascii=False)
