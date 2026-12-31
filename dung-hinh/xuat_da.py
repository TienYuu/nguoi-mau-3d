"""Dựng lớp da và đầu người: python dung-hinh/xuat_da.py. Chạy sau xuat.py, mất khoảng 2 phút, ghi dung-hinh/lop-da/da-khoi.bin (lớp da bọc quanh khối cơ, để biết mỗi chỗ trên da thuộc cơ nào và theo xương nào). Chạy tiếp xuat_dang.py.

Cần biến môi trường MAKEHUMAN, ECORCHE như xuat.py, và thêm gói scikit-image."""
import os, subprocess, sys, tempfile

BUOC = [
    ('dau_goc', 'đầu dáng trung bình của MakeHuman, mắt trơn'),
    ('da_lien', 'mặt da liền ở cẳng tay và bàn tay'),
    ('ban_tay_da', 'nặn bàn tay: khớp, gân mu tay, chỉ tay'),
    ('boc_kin', 'bọc kín quanh khối cơ'),
    ('lap_khe', 'lấp khe hẹp giữa các cơ'),
    ('no_khoi', 'làm mượt, nở từng khối cơ, nối cổ và cổ tay'),
    ('ghep_luoi', 'tạo lưới, ghép thân, tay chân, đầu'),
    ('ghi_da', 'gắn xương, gắn cơ nằm dưới, ghi tệp'),
]

if __name__ == '__main__':
    noi = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lop-da'); moi = dict(os.environ)
    for ten in ('MAKEHUMAN', 'ECORCHE'): moi[ten] = os.path.abspath(moi.get(ten, os.path.join('..', ten.lower())))
    with tempfile.TemporaryDirectory() as tam:
        for tep, viec in BUOC:
            print('-', viec, flush=True); subprocess.run([sys.executable, '-W', 'ignore', os.path.join(noi, tep + '.py')], cwd=tam, env=moi, check=True)
