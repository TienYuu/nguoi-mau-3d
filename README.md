# Người mẫu 3D

Người mẫu giải phẫu chạy trên web bằng three.js. 247 cơ và tấm gân, chia ba lớp ngoài, giữa, sâu, mỗi cái là một khối 3D kín có bề dày thật, bám vào bộ xương thật: đủ 24 đốt sống, xương sườn, bả vai, bàn tay, bàn chân. Khi người mẫu cử động, mỗi khối tự phồng lên lúc ngắn lại và dẹt đi lúc bị kéo dài. Hai khối bị kẹp vào nhau thì dẹt xuống và phình sang bên, không đi xuyên qua nhau. Cỡ của từng cơ được chỉnh theo số đo của người thật, hai đầu gân dính vào đúng xương mà nó bám.

![Người mẫu](xem-thu/anh.png)

Có thêm lớp da xám như tượng bọc ngoài khối cơ và đầu người, bật tắt được. Ngoài lớp da có thể mặc một bộ quần áo luyện công bằng vải mềm, tự rũ và bay theo động tác.

Từ bản 3.16, lớp da và vỏ cơ theo dáng người của Blender Studio (Human Base Meshes, CC0). Khung xương, tệp chuyển động và mã nhóm cơ không đổi. Lớp cơ mặc định trong `nguoi-mau.glb` vẫn là hình cũ.

**Xem thử:** https://tienyuu.github.io/nguoi-mau-3d/

**Quy chuẩn chuyển động:** tầm khớp, khớp kéo theo khớp, cơ và gân chạy theo khớp, trọng tâm, lực. Đọc [QUY-CHUAN.md](QUY-CHUAN.md), xem trực tiếp ở https://tienyuu.github.io/nguoi-mau-3d/quy-chuan.html, số liệu ở [chuan/chuan.json](chuan/chuan.json).

**Quy luật may quần áo:** số đo, chất vải, viền, cách thêm một bộ mới và danh sách phải soi. Đọc [QUAN-AO.md](QUAN-AO.md), số đo ở [chuan/quan-ao.json](chuan/quan-ao.json).

**Quy chuẩn kỹ thuật động tác:** 127 bài calisthenics, 23 bài Animal Flow, 11 động tác khởi động và 14 động tác giãn cơ, mỗi bài có các yêu cầu đo được (ví dụ cẳng tay vuông góc với mặt đất ở đáy chống đẩy) và hàm `checkTechnique` để soi. Đọc [KY-THUAT.md](KY-THUAT.md), số liệu ở [chuan/ky-thuat.json](chuan/ky-thuat.json).

![Bộ xương](xem-thu/xuong.jpg)

## Dùng trong app khác

### Cách 1: trang web thuần, không cần cài gì

Chép `dist/nguoi-mau-3d.min.js`, `model/nguoi-mau.glb` và (nếu muốn có lớp da) `model/lop-da.bin` vào app.

```js
import { loadFigure, Viewer, readMotion, createClip } from './nguoi-mau-3d.min.js';

const figure = await loadFigure('nguoi-mau.glb', 'lop-da.bin'); // bỏ tệp thứ hai nếu chỉ cần lớp cơ
const viewer = new Viewer(document.querySelector('#khung'), figure); // khung phải có chiều cao

viewer.show('muscles');                                              // hoặc 'skin'; đổi cả đèn cho hợp
figure.paint('tay_truoc', { color: '#f03e16', tension: 0.15 });      // tô và gồng một nhóm cơ
const file = await fetch('cuon-ta.bin');
viewer.play(createClip(readMotion(await file.arrayBuffer())));
```

### Cách 2: app đã có three.js và công cụ đóng gói

```
npm install github:TienYuu/nguoi-mau-3d three
```

```js
import { loadFigure } from 'nguoi-mau-3d';

const figure = await loadFigure('/nguoi-mau.glb');
scene.add(figure.object);

// mỗi khung hình, sau khi đổi góc xoay của xương:
figure.object.updateMatrixWorld(true);
figure.update();
```

## Các lệnh của `Figure`

| Lệnh | Việc |
|---|---|
| `object` | cây xương và lưới, đưa vào `scene`. Xương lấy bằng `getObjectByName('upperarm01L')`: tên trong tệp bỏ dấu chấm |
| `update(giây)` | tính lại độ co của mọi cơ và cho vải chạy thêm chừng ấy giây. Gọi sau mỗi lần đổi tư thế |
| `addSkin(dữ liệu)` | gắn lớp da và đầu người, khi không truyền tệp da cho `loadFigure` hay `parseFigure` |
| `addShell(dữ liệu)` | gắn vỏ cơ, phiên bản lớp cơ thứ hai. Dữ liệu là `await unpack(...)` của `model/vo-co.bin` |
| `addOutfit(dữ liệu, { color, trim })` | mặc quần áo ngoài lớp da, trả về `Outfit` (đổi màu vải và màu viền bằng `setColor(color, trim)`). Dữ liệu là `await unpack(...)` của `model/ao-luyen-cong.bin`. Chỉ hiện ở `show('skin')` |
| `wear(có)` | mặc hay cởi |
| `show(kiểu)` | `'skin'` lớp da (không tô màu nhóm cơ), `'muscles'` (mặc định) chỉ cơ, `'deep'` bóc lớp cơ ngoài, `'core'` chỉ còn cơ sâu, `'both'` xương với cơ mờ, `'bones'` chỉ bộ xương, có cả hộp sọ. Đã `addShell` thì có thêm `'shell'` vỏ cơ liền khối và `'blocks'` vỏ cơ tách khối |
| `viewFor(mã)` | kiểu xem để thấy được nhóm hay cơ đó: cơ trám bị cơ thang che kín nên trả về `'deep'` |
| `paint(mã, { color, strength, tension })` | tô một nhóm hoặc một cơ. `tension` 0 đến 1 là độ gồng thêm, dùng cho bài giữ yên như plank |
| `unpaint()` | bỏ mọi màu tô và độ gồng |
| `find(mã)` | các cơ thuộc nhóm, hoặc cơ có tên đó |
| `muscles` | `name` (tên gốc), `label` (tên tiếng Việt), `group`, `layer` (1 ngoài, 2 giữa, 3 sâu), `swell` (độ co lúc này, âm là đang bị kéo giãn) |
| `lengthOf(cơ)` | chiều dài hiện tại (m), so với `cơ.rest` lúc nghỉ. Cơ có trong quy chuẩn thì tính từ góc khớp, cơ khác thì đo theo hình |
| `rig` | bộ xương (`Skeleton`) để đưa vào các hàm quy chuẩn: `stand`, `buildMotion`, `checkMotion`... |
| `setTurns(turns, root)` | đặt người mẫu vào tư thế do `buildPose` hoặc `stand` tạo ra |
| `angles`, `pose` | góc khớp và tư thế lúc này |
| `drive({ nhóm: sức })` | cho nhóm cơ gồng theo sức gắng 0 đến 1, gân giãn và thớ ngắn lại theo |
| `tint(hàm)` | tô từng cơ theo một hàm, ví dụ theo độ dài thớ |
| `groups` | mã và tên nhóm: `nguc xo thang vai_sau vai tay_truoc tay_sau cang_tay bung lien_suon lung_duoi mong dui_truoc dui_sau dui_trong bap_chan cang_chan co giua_vai gap_hong` (hai nhóm cuối nằm khuất, có từ bản 3.1) |

### Tên xương

Thân: `root` (giữa hai khớp háng), `L5` đến `L1`, `T12` đến `T1`, `C7` đến `C1`, `head`; `nguc` là lồng ngực. Mỗi bên thêm `.L` hoặc `.R`: `clavicle shoulder01 upperarm01 upperarm02 lowerarm01 lowerarm02 wrist`, `metacarpal1..4`, `finger1-1..finger5-3` (1 là ngón cái), `upperleg01 upperleg02 lowerleg01 lowerleg02 foot toes`. Bản 1.x dùng `spine01..05`, `neck01..03`: tệp chuyển động cũ phải dựng lại cho bản 2.

Hệ trục: x sang trái người mẫu, y lên, z ra trước mặt, đơn vị mét. Dạng tệp chuyển động `.bin` ghi ở đầu `src/motion.js`; app có `AnimationClip` riêng cho cùng tên xương thì dùng thẳng được.

Chỉnh độ mạnh khi co: `BULGE`, `THINNEST`, `THICKEST` ở đầu `src/figure.js`.

## Hai phiên bản lớp cơ

| | Mặc định | Vỏ cơ (từ bản 3.9) |
|---|---|---|
| Tệp | có sẵn trong `nguoi-mau.glb` | thêm `model/vo-co.bin`, 11 MB |
| Kiểu xem | `'muscles'`, `'deep'`, `'core'`, `'both'` | `'shell'` liền khối, `'blocks'` tách khối |
| Hình | từng cơ là một khối riêng, cả cơ sâu | mặt ngoài chia thành các cơ nằm khít nhau, có rãnh, thớ, gân, đầu và cơ mặt |
| Bóc được lớp ngoài | có | không, chỉ có cơ nhìn thấy từ ngoài |

```js
import { unpack } from './nguoi-mau-3d.min.js';
figure.addShell(await unpack(await (await fetch('vo-co.bin')).arrayBuffer()));
viewer.show('shell'); // hoặc 'blocks'
```

**Bản nhẹ cho điện thoại:** app chỉ cần lớp da và vỏ cơ liền khối thì dùng `model/khung.glb` (0,2 MB, chỉ có xương và số liệu cơ) thay cho `nguoi-mau.glb`, và `model/vo-co-nhe.bin` (khoảng 4 MB, 140 nghìn tam giác, không tách khối được) thay cho `vo-co.bin`. Với `khung.glb` thì các kiểu xem `'muscles'`, `'deep'`, `'core'`, `'both'`, `'bones'` không có gì để hiện. Tập Đúng dùng cách này.

Hai phiên bản dùng chung bộ xương, tệp chuyển động, mã nhóm cơ và lệnh `paint`. Xem cạnh nhau với bài chống đẩy ở [thu-co.html](https://tienyuu.github.io/nguoi-mau-3d/thu-co.html).

## Giới hạn

- Vỏ cơ có khoảng 475 nghìn tam giác (tính cả lõi tối chỉ vẽ khi tách khối), bản nhẹ có 140 nghìn. Chưa đo tốc độ trên điện thoại. Bàn tay, bàn chân chỉ là khối trơn.

- Bản 3.8 dời khớp vai ra ngoài 18 mm mỗi bên, ra trước 22 mm, xuống 11 mm. Tệp chuyển động soạn cho bản cũ vẫn chạy, nhưng bài có tay chống sàn, nắm xà hay chạm vào người nên dựng lại để bàn tay đúng chỗ.
- Quần áo được tính bằng vật lý ngay lúc chạy, thêm khoảng 7 đến 9 mili giây mỗi khung hình trên máy đã thử, chưa đo trên điện thoại. Hai lớp vải ép sát nhau (nách, giữa hai đùi) có lúc lồng nhẹ vào nhau.
- Độ phồng tính từ chiều dài của cơ và được tô đậm khoảng 2,6 lần cho dễ thấy. Đây là hình minh hoạ, không phải số đo y học.
- Lớp da nở đầy hơn khối cơ bên trong cho giống người tập thể hình, nên chuyển từ da sang cơ thì người gọn lại.
- Bàn tay, bàn chân và đầu là một khối liền với thân, các cơ nhỏ ở đó không tách riêng.
- Tầm xoay từng đốt sống và cách chia góc giữa các khớp nhỏ ở bàn chân, cổ tay lấy theo số trung bình trong sách, có chỗ là ước lượng.
- Tệp người mẫu khoảng 10 MB. Lớp da thêm 4 MB (nén gzip, trình duyệt tự giải nén bằng `DecompressionStream`). Cơ sâu nằm cuối lưới và chỉ vẽ khi bóc lớp, nên lúc xem bình thường không nặng thêm. Chưa thử trên máy Android đời thấp.

## Dựng lại người mẫu

Chỉ cần khi muốn đổi hình. Cần Python với `numpy scipy pillow trimesh embreex fast-simplification scikit-image gpytoolbox` và ba bộ dữ liệu, chỉ đường bằng biến môi trường: `MAKEHUMAN` (kho makehumancommunity/makehuman) `ECORCHE` (kho Charleeh/ecorche) và `BOOCA` (kho marcohildebrandmh-ops/booca-all-sports, bản ba802ff, chỉ dùng lưới người CC0 của Blender Studio trong đó).

```
python -I dung-hinh/xuat.py     # khoảng 1,5 phút, ghi model/nguoi-mau.glb và dung-hinh/khung.json
python dung-hinh/xuat_da.py     # khoảng 3 phút, ghi dung-hinh/lop-da/da-khoi.bin, chỉ cần khi hình cơ thay đổi
python dung-hinh/xuat_dang.py   # khoảng 1,5 phút, ghi da gốc dung-hinh/lop-da/da-goc.bin theo dáng người Blender Studio
python dung-hinh/xuat_vo.py     # khoảng 2 phút, ghi model/vo-co.bin và model/lop-da.bin, chạy sau xuat_dang.py
python -I dung-hinh/xuat_ao.py  # khoảng 1 phút, may lại quần áo vì quần áo gắn theo từng đỉnh của lớp da
node dung-hinh/lam_nhe.mjs     # vài giây, ghi model/vo-co-nhe.bin và model/khung.glb, chạy sau xuat.py và xuat_vo.py (cần npm install trước)
npm install && npm run build    # ghi dist/
npm test
```

| Tệp | Việc |
|---|---|
| `chuan/chuan.json` | số liệu quy chuẩn chuyển động, có nguồn cho từng số |
| `chuan/ky-thuat.json` | quy chuẩn kỹ thuật từng động tác. Sửa xong chạy `npm run ky-thuat` để viết lại `KY-THUAT.md` |
| `src/standard/` | mã quy chuẩn: đo và giới hạn khớp, dựng tư thế, cơ và gân, vật lý, soi lỗi, soi kỹ thuật động tác (`technique.js`) |
| `src/overlay.js` | vẽ trọng tâm và vùng tì lên hình |
| `quy-chuan.html`, `xem-thu/quy-chuan.js` | trang xem thử quy chuẩn |
| `dung-hinh/khoi_co.py` | đặt từng khối cơ vào khung xương, thớ cơ, đường đo chiều dài, hướng phồng |
| `dung-hinh/ban_tay.py` | nắn bàn tay MakeHuman theo đúng khớp ngón của bộ xương thật |
| `dung-hinh/xuat_da.py`, `dung-hinh/lop-da/` | dựng lớp da bọc quanh khối cơ và bàn tay chi tiết; dáng mới lấy bàn tay, xương và cơ từ đây |
| `dung-hinh/xuat_dang.py`, `dung-hinh/dang-nguoi/` | từ bản 3.16: đặt lưới người của Blender Studio vào khung xương, nối bàn tay, hạ vai, nổi múi bụng, gắn xương. `cho-cu.npz` ghi mỗi chỗ trên dáng cũ nằm ở đâu trên dáng mới, `chia_co.py` cần để chia cơ; `mui-bung.npz` là phần nổi chìm của bụng |
| `dung-hinh/xuat_vo.py`, `dung-hinh/vo-co/` | dựng vỏ cơ từ mặt ngoài của da gốc; `chi_tiet_da.py` nổi khối lớp da theo ranh giới cơ của vỏ |
| `dung-hinh/lam_nhe.mjs` | bản nhẹ của vỏ cơ và tệp chỉ có khung xương, cho điện thoại |
| `src/shell.js` | vỏ cơ trong app: thớ, rãnh, gân, tách khối |
| `thu-co.html`, `xem-thu/thu-co.js` | trang so sánh hai phiên bản lớp cơ |
| `src/skin.js` | lớp da trong app: đi theo xương, phồng theo cơ nằm dưới |
| `dung-hinh/can_doi.py` | chỉnh cỡ từng cơ về gần số đo người thật, dựng cơ nhiều chân thắt lưng |
| `dung-hinh/cho_bam.py` | bảng nguyên uỷ và bám tận: đầu nào của cơ dính vào xương nào |
| `dung-hinh/than.py` | phần thân dưới cơ, độ tối ở khe giữa các cơ |
| `src/standard/press.js` | chỗ nào cơ ép vào nhau, mặt ngăn giữa hai khối |
| `dung-hinh/ten_co.py` | tên tiếng Việt và nhóm của từng cơ |
| `dung-hinh/giai_phau*.py`, `nguoi.py` | khớp thân MakeHuman với mô hình giải phẫu, đầu trơn |
| `dung-hinh/dai_vai.py`, `bu_xuong.py` | đưa xương đòn, bả vai, cánh tay về tư thế người đứng; bù đĩa đệm và sụn sườn mà mô hình gốc thiếu |
| `dung-hinh/do_xuong.py` | đo từng xương, so với người thật (mục `skeleton` của `chuan/chuan.json`) |
| `dung-hinh/bo_xuong.py`, `xuong_that.py` | tâm khớp lấy từ xương thật; xương nhìn thấy được, gắn cứng vào khớp |
| `dung-hinh/tu_the.py`, `khung.json` | bộ xương để dựng tư thế bằng Python, dùng khi soạn chuyển động. Đọc `khung.json` là đủ, không cần hai bộ dữ liệu trên. Có chia góc cho từng đốt sống, nhịp vai, tự chọn hướng khuỷu và giữ cổ tay trong tầm |
| `dung-hinh/do_goc.py`, `thu_khop.py` | đo góc khớp của một tư thế; đưa từng khớp tới hết tầm và so với tầm chuẩn |
| `src/shader.js`, `src/figure.js` | cho khối cơ đi theo xương và tự co giãn |

Giấy phép và dòng ghi nguồn bắt buộc: [LICENSE.md](LICENSE.md).
