"""Dựng vỏ cơ, phiên bản lớp cơ thứ hai (các cơ nằm khít nhau), rồi nổi khối lớp da theo đúng ranh giới cơ đó: python dung-hinh/xuat_vo.py. Chạy sau xuat_dang.py, mất khoảng 2 phút, ghi model/vo-co.bin và model/lop-da.bin.

Cần biến môi trường MAKEHUMAN, ECORCHE như xuat.py."""
import os, subprocess, sys, tempfile

BUOC = [
    ('lay_co', 'dựng từng cơ và khung xương'),
    ('chia_co', 'chia mặt ngoài thành từng cơ, tính chiều thớ'),
    ('ghi_vo', 'khoét rãnh, gắn xương, ghi tệp'),
    ('chi_tiet_da', 'vuốt phẳng da gốc, nổi khối da theo ranh giới cơ'),
]

if __name__ == '__main__':
    noi = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vo-co'); moi = dict(os.environ)
    for ten in ('MAKEHUMAN', 'ECORCHE'): moi[ten] = os.path.abspath(moi.get(ten, os.path.join('..', ten.lower())))
    with tempfile.TemporaryDirectory() as tam:
        for tep, viec in BUOC:
            print('-', viec, flush=True); subprocess.run([sys.executable, '-W', 'ignore', os.path.join(noi, tep + '.py')], cwd=tam, env=moi, check=True)
