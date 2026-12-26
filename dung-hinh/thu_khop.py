"""Đưa từng khớp tới hết tầm, để kiểm tra bộ xương. Ghi tệp chuyển động cho từng khớp và goc.json: góc đo được ở từng khung hình cùng tầm chuẩn.

Chạy: python -I dung-hinh/thu_khop.py <bo_xuong.pkl> <thư mục ra>. Báo lỗi nếu có khớp lệch tầm chuẩn quá 5 độ.
"""
import json, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

from bo_xuong import CO, LUNG
from do_goc import do
from tu_the import Rig, U, rot

GIAY, FPS = 4.0, 15
X, Y, Z = np.eye(3)
s1 = lambda t: (1 - np.cos(2 * np.pi * t)) / 2   # đi tới hết tầm rồi về
s2 = lambda t: np.sin(2 * np.pi * t)             # đi hết tầm bên này rồi bên kia
hai = lambda t, a, b: a * max(s2(t), 0) + b * min(s2(t), 0)


def tay(sd, dang=8, truoc=4, khuyu=12, ngua=0):
    """Tay buông: dang ra bên, đưa ra trước, gập khuỷu, ngửa cẳng tay (âm là sấp), độ."""
    sg = 1 if sd == 'L' else -1; R = rot(Z, sg * dang) @ rot(X, -truoc); ngang = R @ -X; l = rot(ngang, khuyu) @ R @ -Y; p = rot(l, -sg * ngua) @ (R @ (-sg * X))
    return dict(u=R @ -Y, l=l, f=l, p=p, pole=-Z, tay='thu')


def tay_ngang(sd, xoay):
    """Tay dang ngang, khuỷu gập vuông, cánh tay xoay ngoài (cẳng tay đi lên) hoặc xoay trong."""
    R = rot(X, -xoay); return dict(u=(1 if sd == 'L' else -1) * X, l=R @ Z, f=R @ Z, p=R @ -Y, pole=-Z, tay='thu')


def co_tay(rig, sd, gap=0, quay=0):
    """Khuỷu gập vuông, bàn tay sấp; gập cổ tay về phía lòng, nghiêng về phía ngón cái."""
    q = tay(sd, khuyu=90, ngua=-70); r = rig.R[sd]; l = r['l']; p = U(r['p'] - l * (r['p'] @ l)); a = np.cross(p, l); a = a * np.sign(a @ r['a'])
    k = {'L': 1, 'R': -1}[sd] * 67; A = rot(l, k) @ rot(np.cross(l, p), gap) @ rot(np.cross(l, a), quay) @ rot(l, -k); return {**q, 'co': (A, k)}


def chan(rig, c, sd, gap=0, dang=0, xoay=0, goi=0, len_=0):
    """Chân nhấc khỏi sàn: gập hông, dang hông, xoay ngoài, gập gối, gập mu bàn chân (độ)."""
    sg = 1 if sd == 'L' else -1; r = rig.R[sd]; R = c['Gp'] @ rot(Z, sg * dang) @ rot(X, -gap) @ rot(r['tu'], -sg * xoay); S = R @ rot(X, goi)
    hong = c['pelvis'] + c['Gp'] @ (rig.h['upperleg01.' + sd] - rig.h['root']); return dict(an=hong + R @ r['tu'] * r['T1'] + S @ r['tl'] * r['T2'], chan=S @ rot(X, -len_), goi=R @ Z)


def dung(rig, cao=0., rong=None, got=0., goi=(.12, 1), Gp=None, Gc=None, Gh=None, lui=0., L=None, R=None):
    """Đứng: bàn chân trên sàn. Gc, Gh: góc của ngực so với chậu, của đầu so với ngực."""
    I = np.eye(3); Gp = I if Gp is None else Gp; Gc = Gp @ (I if Gc is None else Gc); Gh = Gc @ (I if Gh is None else Gh); h = rig.h; c = dict(pelvis=h['root'] - [0, .004 + cao, lui], Gp=Gp, Gc=Gc, Gh=Gh)
    for sd, sg, t in (('L', 1, L), ('R', -1, R)):
        a = h['foot.' + sd].copy()
        if rong: a[0] = sg * rong
        F = rot(Y, sg * (4 if not rong else 14)) @ rot(X, got); mui = h['toes.' + sd] - h['foot.' + sd]; a = a + mui - rot(X, got) @ mui   # xoay quanh khớp ngón chân
        c[sd] = {**(t or tay(sd)), 'an': a, 'chan': F, 'goi': np.array([sg * goi[0], 0, goi[1]])}
    return c


def nhac(rig, c, sd, **k): c[sd].update(chan(rig, c, sd, **k)); return c


# Nguồn tầm chuẩn
CDC, UC, SONG, UOC = 'CDC, nam 20 đến 44 tuổi', 'Bộ Cựu chiến binh Úc', 'tổng số đo từng đốt', 'ước lượng'


def cac_bai(rig):
    """mã: (vùng, tên, hàm tư thế theo t, các số đo). Số đo: (tên, hàm lấy từ do(), tầm chuẩn, nguồn, thời điểm hết tầm)."""
    D = lambda **k: dung(rig, **k); doi = lambda f: dict(L=f('L'), R=f('R')); g = lambda ten, k=1: (lambda r: k * r[ten + '.L']); v = lambda ten, i, k=1: (lambda r: k * r[ten][i])
    cot = lambda i, k=1: [('Thắt lưng', v('that_lung', i, k)), ('Lưng', v('nguc', i, k))]
    def than(i, k, a, b, t): return [('Cả thân', v('than', i, k), a + b, SONG, t), ('Riêng thắt lưng', v('that_lung', i, k), a, SONG, t), ('Riêng lưng', v('nguc', i, k), b, SONG, t)]
    return {
        'than-gap': ('Cột sống', 'Cúi', lambda t: D(Gc=rot(X, 71 * s1(t)), **doi(lambda sd: tay(sd, truoc=4 + 56 * s1(t)))), than(0, 1, 52, 19, .5)),
        'than-ngua': ('Cột sống', 'Ngửa', lambda t: D(Gc=rot(X, -28.7 * s1(t))), than(0, -1, 16, 12.7, .5)),
        'than-nghieng': ('Cột sống', 'Nghiêng', lambda t: D(Gc=rot(Z, -34.5 * s2(t)), L=tay('L', dang=8 + 26 * max(-s2(t), 0)), R=tay('R', dang=8 + 26 * max(s2(t), 0))), than(2, 1, 19.5, 15, .25)),
        'than-xoay': ('Cột sống', 'Xoay', lambda t: D(Gc=rot(Y, 43.7 * s2(t))), than(1, 1, 7.7, 36, .25)),
        'co-gap': ('Cổ', 'Cúi, ngửa cổ', lambda t: D(Gh=rot(X, hai(t, 50, 60))), [('Cúi cổ', v('co', 0), 50, UC + ' ghi 45', .25), ('Ngửa cổ', v('co', 0, -1), 60, UC + ' ghi 45', .75)]),
        'co-nghieng': ('Cổ', 'Nghiêng cổ', lambda t: D(Gh=rot(Z, -45 * s2(t))), [('Nghiêng cổ', v('co', 2), 45, UC, .25)]),
        'co-xoay': ('Cổ', 'Xoay cổ', lambda t: D(Gh=rot(Y, 80 * s2(t))), [('Xoay cổ', v('co', 1), 80, UC, .25)]),
        'vai-truoc': ('Vai', 'Đưa tay ra trước', lambda t: D(**doi(lambda sd: tay(sd, dang=4, truoc=169 * s1(t), khuyu=8))), [('Cánh tay so với thân', g('vai'), 169, CDC, .5), ('Phần của bả vai', g('ba_vai'), None, '', .5), ('Phần của khớp vai', g('chom'), None, '', .5)]),
        'vai-dang': ('Vai', 'Dang tay', lambda t: D(**doi(lambda sd: tay(sd, dang=8 + 161 * s1(t), truoc=0, khuyu=8, ngua=70 * s1(t)))), [('Cánh tay so với thân', g('vai'), 169, 'lấy như đưa ra trước', .5), ('Phần của bả vai', g('ba_vai'), None, '', .5), ('Phần của khớp vai', g('chom'), None, '', .5)]),
        'vai-sau': ('Vai', 'Đưa tay ra sau', lambda t: D(**doi(lambda sd: tay(sd, dang=6, truoc=-40 * s1(t), khuyu=8))), [('Cánh tay ra sau', g('vai'), 40, UC, .5)]),
        'vai-xoay': ('Vai', 'Xoay cánh tay', lambda t: D(**doi(lambda sd: tay_ngang(sd, hai(t, 90, 40)))), [('Xoay ngoài', g('vai_xoay_ngoai'), 90, UC, .25), ('Xoay trong', g('vai_xoay_ngoai', -1), 40, UC, .75)]),
        'khuyu': ('Khuỷu và cổ tay', 'Gập khuỷu', lambda t: D(**doi(lambda sd: tay(sd, khuyu=145 * s1(t), ngua=78))), [('Gập khuỷu', g('khuyu'), 145, CDC, .5)]),
        'sap-ngua': ('Khuỷu và cổ tay', 'Sấp, ngửa', lambda t: D(**doi(lambda sd: tay(sd, khuyu=90, ngua=hai(t, 85, 77)))), [('Ngửa bàn tay', g('ngua'), 85, CDC, .25), ('Sấp bàn tay', g('ngua', -1), 77, CDC, .75)]),
        'co-tay-gap': ('Khuỷu và cổ tay', 'Gập cổ tay', lambda t: D(**doi(lambda sd: co_tay(rig, sd, gap=hai(t, 70, 60) - 3.5))), [('Gập về lòng bàn tay', g('co_tay_gap'), 70, UC, .25), ('Duỗi về mu bàn tay', g('co_tay_gap', -1), 60, UC, .75)]),
        'co-tay-nghieng': ('Khuỷu và cổ tay', 'Nghiêng cổ tay', lambda t: D(**doi(lambda sd: co_tay(rig, sd, quay=hai(t, 20, 30) - 4.4))), [('Về phía ngón cái', g('co_tay_quay'), 20, UC, .25), ('Về phía ngón út', g('co_tay_quay', -1), 30, UC, .75)]),
        'hong-gap': ('Hông', 'Gập hông', lambda t: nhac(rig, D(), 'L', gap=130 * s1(t), goi=130 * s1(t)), [('Gập hông', g('hong_gap'), 130, CDC, .5), ('Gập gối', g('goi'), None, '', .5)]),
        'hong-duoi': ('Hông', 'Đưa chân ra sau', lambda t: nhac(rig, D(), 'L', gap=-19 * s1(t)), [('Duỗi hông', g('hong_gap', -1), 17, CDC, .5)]),
        'hong-dang': ('Hông', 'Dang chân', lambda t: nhac(rig, D(), 'L', gap=6 * s1(t), dang=40 * s1(t)), [('Dang hông', g('hong_dang'), 40, UC, .5)]),
        'hong-xoay': ('Hông', 'Xoay hông', lambda t: nhac(rig, D(), 'L', goi=90, xoay=hai(t, 50, 40)), [('Xoay ngoài', g('hong_xoay_ngoai'), 50, UC, .25), ('Xoay trong', g('hong_xoay_ngoai', -1), 40, UC, .75)]),
        'goi': ('Gối và bàn chân', 'Gập gối', lambda t: nhac(rig, D(), 'L', goi=140.6 * s1(t)), [('Gập gối', g('goi'), 138, CDC, .5)]),
        'co-chan': ('Gối và bàn chân', 'Gập cổ chân', lambda t: nhac(rig, D(), 'L', gap=30, goi=30, len_=hai(t, 13, 55)), [('Kéo mũi chân lên', g('co_chan_len'), 13, CDC, .25), ('Duỗi mũi chân', g('co_chan_len', -1), 55, CDC, .75)]),
        'nhon-got': ('Gối và bàn chân', 'Nhón gót', lambda t: D(cao=-.092 * s1(t), lui=-.035 * s1(t), got=45 * s1(t)), [('Duỗi cổ chân', g('co_chan_len', -1), None, '', .5), ('Gập khớp ngón chân', g('ngon_chan'), None, '', .5)]),
        'squat': ('Cả người', 'Ngồi xổm', lambda t: D(cao=.42 * s1(t), lui=.17 * s1(t), rong=.14, goi=(.32, 1), Gp=rot(X, 30 * s1(t)), Gc=rot(X, 12 * s1(t)), Gh=rot(X, -28 * s1(t)), **doi(lambda sd: tay(sd, truoc=4 + 80 * s1(t), dang=8 - 4 * s1(t)))),
                  [('Gập hông', g('hong_gap'), None, '', .5), ('Gập gối', g('goi'), None, '', .5), ('Cổ chân gập lên khi chịu tải', g('co_chan_len'), None, '', .5)]),
    }


TRUC = {'than-gap': (LUNG, 0, 1), 'than-ngua': (LUNG, 0, -1), 'than-nghieng': (LUNG, 2, 1), 'than-xoay': (LUNG, 1, 1), 'co-gap': (CO + ['head'], 0, 1), 'co-nghieng': (CO + ['head'], 2, 1), 'co-xoay': (CO + ['head'], 1, 1)}


def ghi(f, rig, Q, R, fps=FPS):
    """Tệp chuyển động .bin, dạng ghi ở đầu src/motion.js."""
    for i in range(1, len(Q)): k = (Q[i] * Q[i - 1]).sum(-1) < 0; Q[i][k] *= -1
    I = np.round(Q * 32767).astype('<i2'); dong = np.ptp(I, axis=0).max(1) > 6; h = dict(fps=fps, frames=len(Q), bones=[b for b, m in zip(rig.b, dong) if m], still={b: np.round(Q[0, i], 5).tolist() for i, b in enumerate(rig.b) if not dong[i] and abs(Q[0, i, 3]) < .99999}, props=0)
    j = json.dumps(h, separators=(',', ':')).encode(); j += b' ' * (-(len(j) + 4) % 4); open(f, 'wb').write(struct.pack('<I', len(j)) + j + np.asarray(R, '<f4').tobytes() + I[:, dong].tobytes())


if __name__ == '__main__':
    import pickle
    rig = Rig(pickle.load(open(sys.argv[1], 'rb'))); ra = sys.argv[2]; os.makedirs(ra, exist_ok=True); so, sai = [], 0
    for k, (vung, nhan, f, do_gi) in cac_bai(rig).items():
        Q, R, V = [], [], []
        for t in np.arange(int(GIAY * FPS) + 1) / (GIAY * FPS): G, P = rig.solve(f(t)); Q.append(rig.local(G)); R.append(P['root']); V.append(do(rig, G, P))
        ghi(f'{ra}/{k}.bin', rig, np.array(Q), R); x = dict(ma=k, vung=vung, ten=nhan, do=[])
        for ten, lay, chuan, nguon, luc in do_gi:
            a = [round(float(lay(r)), 1) for r in V]; dat = a[round(luc * GIAY * FPS)]; lech = chuan is not None and abs(dat - chuan) > 5; sai += lech
            x['do'].append(dict(ten=ten, goc=a, chuan=chuan, nguon=nguon, dat=dat)); print(f"{'SAI ' if lech else '    '}{k:15s}{ten:32s} đo {dat:6.1f}  chuẩn {chuan if chuan is not None else '-'}")
        if k in TRUC: ds, i, dau = TRUC[k]; x['dot'] = dict(ten=ds, goc=[[round(float(dau * r[b][i]), 1) for b in ds] for r in V])
        so.append(x)
    json.dump(so, open(ra + '/goc.json', 'w'), ensure_ascii=False, separators=(',', ':')); sys.exit(bool(sai))
