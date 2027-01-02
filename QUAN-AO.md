# Quy luật may quần áo cho người mẫu

Rút ra từ bộ quần áo luyện công đã duyệt. Muốn thêm bộ mới thì chỉ cần thêm số đo vào `chuan/quan-ao.json`, không phải viết lại mã. Các số bên dưới là số đã thử và thấy đẹp trên người mẫu này, không phải số đo may thật.

## Yêu cầu chung

1. Vải mềm, rộng, mịn. Chỉ có nếp lớn, không nhàu.
2. Không vẽ sẵn nếp. Nếp phải tự sinh ra do vải rũ và do người cử động.
3. Quần áo chỉ hiện ở lớp da. Chuyển sang lớp cơ thì tự ẩn. Mặc hay không là tuỳ chọn.
4. Mọi mép vải có dải viền sẫm hơn vải, để thấy rõ cổ, nẹp, cổ tay, gấu.
5. Tay chân không được lòi ra khỏi vải ở bất cứ động tác nào.

## Quy luật cắt may

| # | Quy luật | Số đang dùng | Vì sao |
|---|---|---|---|
| 1 | Cắt ở thế dang chéo tay, chân mở nhẹ | tay giơ 52 độ, chân dang 11 độ | Ở giữa tầm cử động, nên giơ tay hay khép tay đều không dồn vải quá nhiều. Thế này nằm trong `dung-hinh/the_may_ao.mjs` |
| 2 | Vải bám theo bao lồi của thân, không theo từng khối cơ | nhích ra 1,2 cm | Theo từng khối cơ thì ngực, bụng hằn cục |
| 3 | Thân áo rộng dần xuống gấu | nửa bề ngang 17,4 cm ở ngực, 24,5 cm ở gấu | Phần dư ở gấu tự thành nếp dọc. Bản đầu để gấu 26,8 cm thì quá rộng; dưới 23 cm thì xuống tấn sâu vạt áo bị hất lên |
| 4 | Ống tay, ống quần rộng khoảng gấp rưỡi tay, chân, rồi thu lại ở chỗ bo | tay 7,0 thu còn 3,6 cm; quần 10,0 thu còn 4,6 cm (bán kính) | Vải thừa phồng ngay trên chỗ bo |
| 5 | Tam giác vải đều nhau | cạnh 2,7 cm | To hơn thì nếp gãy góc, nhỏ hơn thì vải nhàu và chạy chậm |
| 6 | Mép cổ trước thấp hơn sau | dốc 0,30 | Cổ người nghiêng ra trước |
| 7 | Chỗ khâu cứng chỉ có cổ áo và cạp quần | 100% | Mọi chỗ khác phải để vải tự do. Cổ tay, cổ chân chỉ giữ 25% |

## Quy luật vải (`src/cloth.js`)

| Tính chất | Số | Quy luật |
|---|---|---|
| `stretch` chịu kéo | 1 | Vải không giãn |
| `squash` chịu nén | 0,12 | Càng nhỏ vải dồn càng êm. Tăng lên là nhàu |
| `bend` độ cứng khi uốn | 0,10 | Càng lớn nếp càng to |
| `drag` không khí hãm | 2,2 | Càng nhỏ vải bay càng nhiều và càng lâu dừng |
| `slip` ma sát với da | 0,35 | Thấp quá thì áo trôi khỏi vai |
| `leash` xa nhất khỏi chỗ của nó | 16 cm | Chặn vải bay mất khi động tác quá nhanh |
| `YOKE` quanh chỗ khâu | trong 9 cm chỉ xê dịch 0,7 cm, ra xa nới dần | Không có thì giơ tay là vải đùn lên cổ |

### Chống xuyên

- Vải chỉ tựa vào chỗ da **quay cùng phía** với nó. Thiếu điều này, tay sẽ chui ra khỏi ống áo.
- Thứ tự lớp từ trong ra: da, quần, áo. Vạt áo tựa lên quần, cách 1 cm. Tay áo cách thân 2,4 cm.
- Vải ở ngực và sườn luồn dưới tay áo, không được vắt lên cánh tay.
- Da nằm dưới vải co vào 1,2 cm, trừ sát mép cổ, cổ tay, cổ chân. Chỗ nằm sâu trong áo thì không vẽ nữa, nên vải có lún vào da cũng không lòi ra mảng xám.
- Sàn chặn vải, nhưng nếu người ép xuống thấp hơn sàn thì vải xuống theo.
- Da đẩy vải ra nhưng không làm vải nảy lên, nên đứng yên thì vải nằm yên.

## Quy luật viền và màu (`src/outfit.js`)

- Dải viền rộng 0,95 cm, chạy theo khoảng cách tới mép của chính áo hay quần đó nên chỗ nào cũng đều.
- Nẹp áo rộng 1 cm, lệch 1,2 cm sang trái. Chân cổ cách mép trên 3,6 cm. Đường tra tay áo mảnh hơn viền.
- Không đặt màu viền thì viền lấy tông sẫm của vải (độ sáng còn 28%). Vải tối thì viền sáng hơn vải.
- Chỗ vải quay đi khỏi mắt thì sẫm lại còn 45%, để tay áo tách khỏi thân áo dù cùng một màu.
- Vải mờ (`roughness` 0,78), có ánh nhẹ cùng tông màu. Bóng quá thì thành nhựa.

## Ý nghĩa các ô trong `chuan/quan-ao.json`

Đơn vị mét. Cao tính từ sàn, người mẫu cao khoảng 1,7 m.

| Ô | Nghĩa |
|---|---|
| `canh_vai` | cạnh tam giác vải |
| `ao.co`, `ao.doc_co` | độ cao mép cổ và độ dốc: `y + doc_co · z = co` |
| `ao.co_dung` | bán kính ngang, dọc của cổ đứng. `null` là cổ thường |
| `ao.gau` | độ cao gấu áo |
| `ao.than` | các vòng thân áo: `[cao, nửa ngang, nửa dày, lệch ra trước]` |
| `ao.ong_tay` | bán kính ống tay ở vai, khuỷu, trước chỗ bo, chỗ bo, cổ tay |
| `ao.tay_cach_co_tay` | cắt tay áo cách cổ tay bao xa. 0,34 là tay ngắn |
| `ao.bo_tay`, `quan.bo_chan` | độ giữ ở chỗ bo, 0 là ống mở |
| `quan.lung`, `quan.mong` | độ cao cạp, các vòng hông (như `ao.than`) |
| `quan.ong`, `quan.ong_cach_co_chan` | như tay áo: háng, gối, trước chỗ bo, chỗ bo, cổ chân. 0,33 là quần đùi |
| `kieu` | `mau` màu vải, `nep` vị trí nẹp (`null` là không nẹp), `khuy` độ cao các khuy, `chan_co` chân cổ, `tra_tay` đường tra tay cách cổ tay, `vien` bề rộng viền |

## Thêm một bộ mới

1. Chép mục `luyen-cong` trong `chuan/quan-ao.json` thành mã mới, sửa số đo, tăng `version`.
2. Chạy `python -I dung-hinh/xuat_ao.py <mã>`, được `model/ao-<mã>.bin`. Dòng in ra phải có `lỗi 0`.
3. Chạy `npm run build` và `npm test`.
4. Mở trên người mẫu: `figure.addOutfit(await unpack(tệp))`.
5. Soi theo danh sách dưới đây rồi đưa người dùng duyệt trước khi ghép vào app.

Đã thử cách này với một bộ áo cộc tay, quần đùi (chỉ để kiểm tra, không giữ lại). Kiểu có tà xẻ, váy, áo hở ngực thì bộ cắt hiện chưa làm được, phải viết thêm.

## Danh sách phải soi

| Tư thế | Nhìn chỗ nào |
|---|---|
| Đứng yên, trước và sau | vải nằm yên, gấu bằng, viền liền |
| Hai tay giơ thẳng lên đầu | vải không đùn lên cổ |
| Tay đưa ra trước (squat, đơn tiên) | vải ngực không trồi qua tay áo |
| Giương cung, tấn rộng | tay không lòi khỏi ống áo, vạt áo phủ ngoài đùi |
| Nhấc một chân cao | vạt áo vắt lên đùi, không cắt ngang |
| Chống đẩy, nằm, cầu mông | da không lòi ở lưng, vai sát sàn |
| Trồng chuối | vạt áo đổ xuống, không dựng cứng |

`tests/cloth.test.mjs` tự kiểm: vải giãn dưới 20% ở 99% số cạnh, đứng yên thì rung dưới 1 cm mỗi giây, dưới 1% số đỉnh chìm vào da.
