# Hướng dẫn cho Claude

- Đọc `README.md` trước. Sửa `src/` xong phải chạy `npm run build` (vì `dist/` được commit) và `npm test`.
- Vùng chậu là mảng nhẵn trung tính: giữ nguyên như vậy. Đầu người có ngũ quan nằm trong `model/lop-da.bin` (người dùng đã duyệt); `nguoi-mau.glb` một mình thì đầu trơn. Lớp da chỉ một màu xám tượng, không tô nhóm cơ.
- Khung xương: số người thật ở mục `skeleton` của `chuan/chuan.json`. Đổi vị trí hay cỡ xương thì chạy `dung-hinh/do_xuong.py` (không mục nào được lệch quá 2 độ lệch chuẩn) rồi dựng lại hết như dưới đây.
- Đổi hình cơ thì chạy lại `dung-hinh/xuat.py`, `dung-hinh/xuat_da.py` (ghi `dung-hinh/lop-da/da-khoi.bin`), `dung-hinh/xuat_dang.py` (dáng người Blender Studio, ghi da gốc `dung-hinh/lop-da/da-goc.bin`), `dung-hinh/xuat_vo.py` (ghi vỏ cơ và `model/lop-da.bin`) rồi `dung-hinh/xuat_ao.py` (quần áo gắn theo từng đỉnh của lớp da).
- Vỏ cơ (`model/vo-co.bin`, `src/shell.js`) là phiên bản lớp cơ thứ hai, màu xám tượng, có liền khối và tách khối. Lớp cơ cũ vẫn là mặc định, đừng đổi mặc định khi người dùng chưa duyệt. Chạy `dung-hinh/xuat_vo.py` xong thì chạy `node dung-hinh/lam_nhe.mjs`. Tập Đúng dùng bản nhẹ, liền khối (người dùng đã chọn).
- Quần áo: đọc `QUAN-AO.md` trước. Số đo ở `chuan/quan-ao.json`, sửa xong tăng `version` rồi chạy `dung-hinh/xuat_ao.py`. Vải chạy vật lý trong `src/cloth.js` (không dùng three.js để thử được trong Node), hiển thị ở `src/outfit.js`. Chỉ hiện ở lớp da, không hiện ở lớp cơ.
- Không đổi mã nhóm cơ đã có, vì các app dùng lại (Tập Đúng: kho `tap-dung`) trỏ tới. App chép tệp sang nên đổi ở đây chưa tự có trong app.
- Người mẫu theo CC BY-SA 4.0, phải giữ dòng ghi nguồn, có cả Blender Studio và Booca từ bản 3.16.
- Dáng và mặt của bản 3.16 người dùng đã duyệt. Hai đùi trên nằm sát nhau: sửa dáng hay trọng số xương thì phải xem lại bài `af-ech` và `af-cua-tinh`, đùi không được kéo theo chân bên kia.
- Kỹ thuật động tác: số liệu gốc ở `chuan/ky-thuat.json`, sửa xong tăng `version`, chạy `npm run ky-thuat` để viết lại `KY-THUAT.md` (đừng sửa tay) rồi build. Không đổi mã động tác đã có vì trùng mã bài của Tập Đúng.
- Chuyển động: số liệu gốc ở `chuan/chuan.json`, giải thích ở `QUY-CHUAN.md`. Đổi số thì ghi nguồn hoặc `estimate`, sửa cả hai tệp, tăng `version`. Không đổi mã khớp đã có.
