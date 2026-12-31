"""Dựng da gốc theo dáng người của Blender Studio: python dung-hinh/xuat_dang.py. Chạy sau xuat_da.py, mất khoảng 2 phút, ghi dung-hinh/lop-da/da-goc.bin và dung-hinh/dang-nguoi/cho-cu.npz. Chạy tiếp xuat_vo.py để có model/lop-da.bin.

Cần biến môi trường BOOCA: kho marcohildebrandmh-ops/booca-all-sports, nơi có lưới người CC0 của Blender Studio đã gắn khớp."""
import os, subprocess, sys, tempfile

BUOC = [
    ('dat_dang', 'đặt dáng người vào khung xương của mình'),
    ('ep_da', 'ép lớp da cũ lên dáng mới để biết chỗ nào ứng với chỗ nào'),
    ('ghep', 'lấp chậu bằng mảng nhẵn, chia lưới đều, nối bàn tay của mình'),
    ('gan_xuong', 'hạ vai, nổi múi bụng, gắn xương và cơ, đặt mắt, ghi tệp'),
]

if __name__ == '__main__':
    noi = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dang-nguoi'); moi = dict(os.environ)
    moi['BOOCA'] = os.path.abspath(moi.get('BOOCA', os.path.join('..', 'booca-all-sports')))
    with tempfile.TemporaryDirectory() as tam:
        for tep, viec in BUOC:
            print('-', viec, flush=True); subprocess.run([sys.executable, '-W', 'ignore', os.path.join(noi, tep + '.py')], cwd=tam, env=moi, check=True)
