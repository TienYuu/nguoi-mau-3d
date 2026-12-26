# Quy chuẩn chuyển động cơ thể người

Bộ quy tắc và số liệu để một người mẫu 3D cử động như người thật: khớp nào đi được tới đâu, khớp nào kéo theo khớp nào, cơ và gân dài ngắn ra sao theo góc khớp, đứng thế nào thì không ngã. Dùng được cho mọi app sau này, kể cả khi app vẽ hình bằng công cụ khác.

- **Số liệu gốc:** [`chuan/chuan.json`](chuan/chuan.json), bản 1.3.0. Ngôn ngữ nào cũng đọc được. Bảng trong tài liệu này chép từ đó; nếu khác nhau thì tệp JSON đúng.
- **Mã chạy sẵn:** `src/standard/`, có trong `dist/nguoi-mau-3d.min.js`.
- **Kỹ thuật từng động tác:** [`KY-THUAT.md`](KY-THUAT.md).
- **Xem thử:** https://tienyuu.github.io/nguoi-mau-3d/quy-chuan.html

Đây là số trung bình của người khoẻ, dùng để dựng hình và soi động tác. Không phải công cụ y tế, không thay lời khuyên của người có chuyên môn.

## 1. Quy ước

- Góc tính bằng độ, chiều dài bằng mét, cánh tay đòn bằng milimét, mô men bằng N·m.
- Trục x sang trái người mẫu, y lên trên, z ra trước.
- **Góc 0** là đứng thẳng, tay buông, khuỷu và gối thẳng, bàn chân vuông góc với cẳng chân.
- Tên góc: `khớp.chiều.bên`, ví dụ `knee.flex.L` là gập gối trái. Cột sống, cổ, khung chậu không có bên.
- Hai mức: **bình thường** là tầm của nam khoẻ, dùng cho bài phổ thông; **hết tầm** là người dẻo hoặc khi có tải ép. Vượt hết tầm là động tác sai.

Quy ước trục dựa theo khuyến nghị của Hội Cơ sinh học quốc tế [10], có đơn giản hoá.

## 2. Tầm của từng khớp

| Mã | Chiều dương / chiều âm | Bình thường | Hết tầm | Nhanh nhất (độ/giây) | Nguồn |
|---|---|---|---|---|---|
| `lumbar.flex` | Cúi thắt lưng / Ngửa thắt lưng | −16 đến 52 | −20 đến 58 | 250 | ước lượng |
| `lumbar.turn` | Xoay thắt lưng sang trái / Xoay thắt lưng sang phải | −7,7 đến 7,7 | −12 đến 12 | 150 | [1] |
| `lumbar.lean` | Nghiêng thắt lưng sang trái / Nghiêng thắt lưng sang phải | −19,5 đến 19,5 | −25 đến 25 | 200 | ước lượng |
| `thorax.flex` | Cúi lưng trên / Ngửa lưng trên | −12,7 đến 19 | −18 đến 26 | 250 | ước lượng |
| `thorax.turn` | Xoay lưng trên sang trái / Xoay lưng trên sang phải | −36 đến 36 | −42 đến 42 | 300 | ước lượng |
| `thorax.lean` | Nghiêng lưng trên sang trái / Nghiêng lưng trên sang phải | −15 đến 15 | −22 đến 22 | 200 | ước lượng |
| `neck.flex` | Cúi cổ / Ngửa cổ | −60 đến 50 | −70 đến 60 | 400 | [2] ước lượng |
| `neck.turn` | Xoay cổ sang trái / Xoay cổ sang phải | −80 đến 80 | −90 đến 90 | 500 | [2] |
| `neck.lean` | Nghiêng cổ sang trái / Nghiêng cổ sang phải | −45 đến 45 | −50 đến 50 | 400 | [2] |
| `shoulder.raise` | Giơ cánh tay / không có | 0 đến 169 | 0 đến 180 | 1000 | [3] |
| `scapula.out` | Đưa bả vai ra trước (mở) / Kéo bả vai ra sau (khép) | −18 đến 15 | −25 đến 25 | 300 | [36] ước lượng |
| `scapula.lift` | Nâng bả vai (nhún vai) / Hạ bả vai | −4 đến 33 | −10 đến 42 | 300 | [37] [36] ước lượng |
| `shoulder.turn` | Xoay ngoài cánh tay / Xoay trong cánh tay | −73 đến 107 | −90 đến 125 | 2000 | [4] |
| `elbow.flex` | Gập khuỷu / Duỗi khuỷu | 0 đến 145 | −6 đến 155 | 1450 | [3] [5] |
| `forearm.turn` | Ngửa bàn tay / Sấp bàn tay | −77 đến 85 | −88 đến 95 | 2000 | [3] |
| `wrist.flex` | Gập cổ tay về lòng bàn tay / Duỗi cổ tay về mu bàn tay | −60 đến 70 | −75 đến 82 (chịu tải −90 đến 82) | 1300 | [2] [5] |
| `wrist.lean` | Nghiêng cổ tay về ngón cái / Nghiêng cổ tay về ngón út | −30 đến 20 | −38 đến 27 | 1000 | [2] |
| `hip.flex` | Gập háng / Duỗi háng ra sau | −17 đến 130 | −30 đến 145 | 700 | [3] [5] |
| `hip.out` | Dang háng / Khép háng | −25 đến 40 | −32 đến 60 | 600 | [2] ước lượng |
| `hip.turn` | Xoay ngoài háng / Xoay trong háng | −40 đến 50 | −48 đến 65 | 700 | [2] |
| `knee.flex` | Gập gối / Duỗi gối quá thẳng | 0 đến 138 | −6 đến 155 | 1280 | [3] [5] |
| `ankle.flex` | Kéo mũi chân lên / Duỗi mũi chân | −55 đến 20 | −65 đến 28 (chịu tải −65 đến 46) | 610 | [3] [6] [5] |
| `toe.flex` | Gập ngón chân lên (nhón gót) / Gập ngón chân xuống | −30 đến 65 | −40 đến 75 | 600 | ước lượng |

Vai có thêm `shoulder.plane`, là hướng giơ tay: 0 là sang bên, 90 là ra trước, số âm là ra sau. Hai góc bả vai là phần chủ động, cộng thêm vào nhịp vai tự có; `scapula.back` đo cả hai phần gộp lại. Khung chậu có `pelvis.flex`, `pelvis.lean`, `pelvis.turn` để nghiêng cả người, không có giới hạn khớp.

Nguồn chung về tốc độ [5]. Tầm từng đốt sống ở mục `spine` của tệp JSON: thắt lưng gập nhiều nhưng xoay rất ít, lưng trên xoay nhiều, đốt cổ C1 một mình lo hơn 40 độ xoay đầu.

## 3. Khớp này giới hạn khớp kia

Cơ bắc qua hai khớp thì khớp này duỗi, khớp kia bị giữ lại. Đây là lý do nâng chân thẳng khó hơn nâng chân co.

- Cơ đùi sau căng: gối càng thẳng thì háng gập càng ít. [7] [8]
- Cơ thẳng đùi căng: gối càng gập thì chân đưa ra sau càng ít. [9] [3]
- Cơ bụng chân căng: gối thẳng thì cổ chân gập lên ít hơn. [6]
- Tay đưa ra trước thì xoay trong được ít hơn tay dang ngang. [4]
- Tay buông sát thân thì xoay ngoài được ít hơn tay giơ ngang. [4]

## 4. Khớp kéo theo khớp

- **Nhịp vai.** Giơ tay không chỉ là việc của khớp vai. Từ khoảng 25 độ trở đi, bả vai xoay lên tới 48 độ và xương đòn tự xoay 31 độ. [11] ước lượng
- **Khép bả vai.** Khuỷu lùi về ngang hoặc ra sau thân (đáy chống đẩy, cuối nhịp chèo tạ, dip) thì hai bả vai tự trượt lại gần nhau, thêm tới 15 độ ở xương đòn, và phiến bả vai xoay ngoài gấp 1,4 lần để ôm sát xương sườn. Đẩy tay ra xa thì bả vai mở ra trước. Trong bài chống đẩy mẫu, từ lúc đẩy hết lên tới đáy hai mỏm vai gần lại khoảng 7 cm. [35] [36] ước lượng
- **Cúi người.** 30 độ đầu thắt lưng gập nhiều hơn háng (tỉ lệ 1,9), đoạn giữa gần bằng nhau (0,9), 30 độ cuối chủ yếu là háng (0,4). [12]
- **Cột sống.** Xoay thì tự kéo theo nghiêng: cổ giữa và lưng nghiêng cùng bên, thắt lưng nghiêng ngược bên. [1] [13] [14]
- **Khoá gối.** Trong 20 độ duỗi cuối, cẳng chân tự xoay ra ngoài chừng 15 độ. [15]
- **Xương bánh chè.** Gập gối thì bánh chè trượt trong rãnh xương đùi, quay quanh khớp gối theo cẳng chân khoảng 65% góc gập. Nó giữ nguyên hình, gân cơ tứ đầu ôm qua mặt trước của nó rồi mới xuống xương chày. ước lượng
- **Nhón gót.** Gót nhấc bao nhiêu thì khớp ngón chân gập ngược bấy nhiêu, tối đa 65 độ, để ngón chân vẫn áp sàn. ước lượng

## 5. Cơ và gân chạy theo khớp

1. **Khớp quay thì cơ đổi chiều dài.** Mỗi cơ có bảng *cánh tay đòn* (gân cách tâm khớp bao xa) theo góc. Chiều dài thay đổi bằng cánh tay đòn nhân góc quay, cộng dồn dọc đường đi.
2. **Cơ chia thành thớ và gân.** Thớ co giãn nhiều, gân rất cứng: ở lực lớn nhất gân chỉ dài thêm 4,9%, quá 9% thì báo quá căng. Khi cơ gồng mà khớp đứng yên, gân giãn ra và thớ ngắn lại. [16] [17] [18]
3. **Sức cơ phụ thuộc độ dài và tốc độ.** Thớ khoẻ nhất ở độ dài vừa phải (bằng 1), yếu dần khi quá ngắn hoặc quá dài. Dài hơn 1 thì tự căng lại như dây chun. Co càng nhanh càng yếu; hạ tạ chậm thì khoẻ hơn nâng, tới khoảng 1,4 lần. [19] [20] ước lượng
4. **Cơ căng quá thì khớp dừng.** Với chân thẳng, lực căng thụ động của cơ bán màng ở đùi sau vượt sức co lớn nhất của chính nó trong khoảng 75 đến 90 độ gập háng, khớp với tầm nâng chân thẳng đo trên người thật.

5. **Gân dính vào xương, không dính vào thịt bên cạnh.** Mỗi cơ có bảng nguyên uỷ và bám tận theo giải phẫu. Dù khớp quay tới đâu, hai đầu cơ đi đúng theo xương mà nó bám, còn bụng cơ ở giữa uốn theo. Cơ có hai đầu ở hai xương xa nhau (cơ đùi sau: xương ngồi và cẳng chân) thì mỗi đầu đi theo xương của mình.
6. **Cơ chỉ kéo, không đẩy.** Cơ gây ra chuyển động nào thì phải ngắn lại khi khớp đi theo chiều đó. Mục `does` của từng cơ ghi chiều, `npm test` đo lại từng cái.

Có số liệu cho 25 mẫu tên cơ hoặc nhóm cơ, gồm các cơ chính ở chân, vai và khuỷu. Nguồn cánh tay đòn: [16] [8] [21] [22] [23] [24] [25] [45] ước lượng. Các cơ còn lại tính theo hình học của người mẫu 3D.

**Danh mục cơ.** Mục `anatomy` của tệp JSON ghi 124 tên cơ (tính một bên): thuộc nhóm nào, nằm lớp nào (1 ngoài, 2 giữa, 3 sâu) và tạo ra chuyển động nào. Bản 1.1 bổ sung 40 cơ mỗi bên và hai nhóm mới `giua_vai`, `gap_hong`. [39] ước lượng

| Mã | Nhóm | Số cơ mỗi bên | Cơ bổ sung ở bản 1.1 |
|---|---|---|---|
| `cang_chan` | Cẳng chân | 9 | không |
| `nguc` | Ngực | 5 | ngực bé, dưới đòn |
| `xo` | Lưng xô | 2 | không |
| `thang` | Cơ thang | 3 | không |
| `vai_sau` | Vai sau | 5 | dưới vai |
| `vai` | Vai trước và giữa | 2 | không |
| `tay_truoc` | Tay trước | 4 | không |
| `tay_sau` | Tay sau | 4 | không |
| `cang_tay` | Cẳng tay | 23 | ngửa, sấp vuông, duỗi ngón trỏ |
| `bung` | Bụng | 1 | không |
| `lien_suon` | Liên sườn | 4 | chéo bụng trong, ngang bụng |
| `lung_duoi` | Lưng dưới | 10 | chậu sườn thắt lưng, chậu sườn ngực, dài ngực, bán gai ngực, gai ngực, nhiều chân thắt lưng, nhiều chân ngực, vuông thắt lưng, răng sau dưới |
| `mong` | Mông | 10 | mông bé, hình lê, sinh đôi dưới, sinh đôi trên, bịt ngoài, bịt trong, vuông đùi |
| `dui_truoc` | Đùi trước | 5 | rộng giữa |
| `dui_sau` | Đùi sau | 4 | không |
| `dui_trong` | Đùi trong | 6 | khép ngắn, khép bé |
| `bap_chan` | Bắp chân | 6 | khoeo, gan chân gầy |
| `co` | Cổ | 14 | chậu sườn cổ, dài đầu, dài cổ, bán gai đầu, bán gai cổ, gối cổ |
| `giua_vai` | Giữa hai bả vai | 3 | trám lớn, trám bé, răng sau trên |
| `gap_hong` | Cơ gập háng sâu | 2 | thắt lưng lớn, chậu |

Chưa có trong người mẫu: cơ hoành và cơ sàn chậu (không có trong nguồn dữ liệu); cơ liên sườn; cơ mặt và cơ nhai; các cơ nhỏ dưới chẩm, cơ nhiều chân ở cổ, cơ xoay đốt sống, cơ ức giáp; các cơ nhỏ trong bàn tay và bàn chân.

## 5a. Cỡ của từng cơ

Thể tích một bên của nam khoẻ cao khoảng 1,72 m, suy từ tỉ phần đo bằng cộng hưởng từ hoặc cân trên xác. Người thật chênh nhau cỡ 30%, nên người mẫu được phép nằm trong khoảng 0,7 đến 1,35 lần. Cột cuối cùng về cỡ là số người mẫu đang đạt, `npm test` canh cho nó không trôi đi.

| Cơ | Người thật (cm³) | Người mẫu (lần) | Nguồn |
|---|---|---|---|
| Cơ khép ngắn | 90 | 0,63 | [40] [41] |
| Cơ khép dài | 120 | 1,26 | [40] [41] |
| Cơ khép lớn + Cơ khép bé | 530 | 0,98 | [40] [41] |
| Cơ nhị đầu đùi, đầu dài | 175 | 1,26 | [40] [41] |
| Cơ nhị đầu đùi, đầu ngắn | 90 | 0,91 | [40] [41] |
| Cơ bụng chân, đầu ngoài | 110 | 1,26 | [40] [41] |
| Cơ bụng chân, đầu trong | 215 | 1,25 | [40] [41] |
| Cơ mông lớn | 890 | 0,79 | [40] [41] |
| Cơ mông nhỡ | 410 | 0,75 | [40] [41] |
| Cơ thon | 80 | 1,27 | [40] [41] |
| Cơ chậu | 180 | 0,89 | [40] [41] |
| Cơ mác ngắn | 46 | 0,53 | [40] [41] |
| Cơ thẳng đùi | 185 | 1,26 | [40] [41] |
| Cơ may | 130 | 0,90 | [40] [41] |
| Cơ bán màng | 205 | 1,26 | [40] [41] |
| Cơ bán gân | 160 | 0,94 | [40] [41] |
| Cơ dép | 485 | 0,87 | [40] [41] |
| Cơ chày trước | 140 | 0,90 | [40] [41] |
| Cơ chày sau | 105 | 0,55 | [40] [41] |
| Cơ rộng giữa | 345 | 0,73 | [40] [41] |
| Cơ rộng ngoài | 550 | 0,97 | [40] [41] |
| Cơ rộng trong | 360 | 0,89 | [40] [41] |
| Cơ thắt lưng lớn | 160 | 0,97 | [41] |
| Cơ mác dài | 95 | 0,96 | [41] |
| Cơ duỗi các ngón chân dài | 65 | 0,89 | [41] |
| Cơ duỗi ngón chân cái dài | 34 | 0,52 | [41] |
| Cơ gấp ngón chân cái dài | 65 | 0,86 | [41] |
| Cơ gấp các ngón chân dài | 33 | 0,94 | [41] |
| Cơ ngực lớn (cả ba phần) | 300 | 1,27 | [42] |
| Cơ lưng rộng | 275 | 0,85 | [42] |
| Cơ delta (cả ba phần) | 425 | 0,91 | [42] |
| Cơ trên gai | 55 | 0,63 | [42] |
| Cơ dưới gai | 135 | 1,26 | [42] |
| Cơ dưới vai | 185 | 0,43 | [42] |
| Cơ tròn bé | 31 | 1,26 | [42] |
| Cơ tròn lớn | 36 | 1,27 | [42] |
| Cơ quạ cánh tay | 25 | 1,21 | [42] |
| Cơ nhị đầu cánh tay, đầu dài + Cơ nhị đầu cánh tay, đầu ngắn | 155 | 1,14 | [42] |
| Cơ tam đầu tay | 405 | 0,91 | [42] |
| Cơ cánh tay | 160 | 0,66 | [42] |
| Cơ cánh tay quay | 70 | 1,21 | [42] |
| Cơ khuỷu | 11 | 1,04 | [42] |
| Cơ ngửa | 22 | 0,68 | [42] |
| Cơ duỗi cổ tay quay dài | 42 | 0,93 | [42] |
| Cơ duỗi cổ tay quay ngắn | 25 | 0,94 | [42] |
| Cơ duỗi cổ tay trụ + Cơ duỗi cổ tay trụ, đầu trụ | 20 | 1,02 | [42] |
| Cơ gấp cổ tay quay | 36 | 0,98 | [42] |
| Cơ gấp cổ tay trụ, đầu cánh tay + Cơ gấp cổ tay trụ, đầu trụ | 42 | 1,29 | [42] |
| Cơ gan tay dài | 11 | 1,08 | [42] |
| Cơ sấp tròn, đầu cánh tay + Cơ sấp tròn, đầu trụ | 42 | 0,63 | [42] |
| Cơ sấp vuông | 11 | 0,39 | [42] |
| Cơ gấp các ngón tay nông + Cơ gấp các ngón tay nông, đầu quay | 85 | 0,90 | [42] |
| Cơ gấp các ngón tay sâu | 105 | 0,46 | [42] |
| Cơ duỗi các ngón tay | 31 | 1,10 | [42] |
| Cơ duỗi ngón út | 8 | 1,08 | [42] |
| Cơ duỗi ngón trỏ | 6 | 0,79 | [42] |
| Cơ duỗi ngón cái dài | 8 | 0,99 | [42] |
| Cơ duỗi ngón cái ngắn | 6 | 0,93 | [42] |
| Cơ gấp ngón cái dài | 20 | 0,37 | [42] |
| Cơ dạng ngón cái dài | 14 | 1,27 | [42] |
| Cơ nhiều chân thắt lưng | 220 | 0,55 | [43] ước lượng |
| Cơ dài ngực | 220 | 0,74 | [43] ước lượng |
| Cơ chậu sườn thắt lưng + Cơ chậu sườn ngực | 185 | 0,49 | [43] ước lượng |
| Cơ vuông thắt lưng | 60 | 1,27 | [43] ước lượng |
| Cơ thẳng bụng | 280 | 0,87 | [43] ước lượng |
| Cơ bán gai ngực + Cơ gai ngực | 31 | 0,96 | [43] ước lượng |
| Cơ thang (cả ba phần) | 300 | 1,27 | [44] ước lượng |

Các cơ dưới 0,7 là chỗ người mẫu không đủ khoảng trống giữa xương và cơ bên cạnh. Cho to thêm thì chúng xuyên vào nhau, nên giữ nguyên và ghi rõ ở đây.

## 5b. Cơ ép vào nhau

Hai khối thịt không đi xuyên qua nhau. Khi khớp gập sâu, phần bị kẹp dẹt xuống và phình sang hai bên.

| Chỗ ép | Bắt đầu chạm | Ép hết mức | Nguồn |
|---|---|---|---|
| Cẳng tay và bắp tay | khuỷu gập 115° | 145° | ước lượng |
| Bắp chân và đùi sau | gối gập 130° | 152° | [38] |
| Đùi và bụng dưới | háng gập 100° | 130° | ước lượng |
| Giữa hai bả vai (cơ trám, cơ thang giữa) | bả vai khép 5° | 25° | [36] [35] ước lượng |

- Ở khuỷu, gối và háng, một mặt phẳng đi qua khớp chia đôi góc giữa hai đoạn chi. Mỗi khối phải ở yên phía của mình; phần lấn sang bị đẩy về và 45% độ lấn chuyển thành phình ngang (ước lượng).
- Giữa hai bả vai thì cơ trám và cơ thang giữa ngắn lại nên tự dồn lên thành gờ dọc hai bên cột sống.
- `pressedAreas(angles)` cho biết chỗ nào đang ép, mạnh tới đâu. App vẽ bằng công cụ khác có thể dùng `creasePlane` để tự ngăn hai khối.

## 6. Tác động vật lý

- **Trọng tâm** cộng từ khối lượng từng phần cơ thể; khi đứng nằm ở khoảng 55% chiều cao. [26]
- **Thăng bằng.** Đường dóng từ trọng tâm phải rơi trong vùng bao quanh các chỗ tì. Khi đang di chuyển thì tính cả đà. [27] Trọng tâm ở ngoài vùng tì quá 5 cm trong khi gần như đứng yên (dưới 0,15 m/s) là lỗi; đang bước hay nhảy thì chỉ nhắc.
- **Sức gắng.** Trọng lực của phần cơ thể và tạ, cùng lực sàn đẩy lên, tạo ra mô men ở khớp. Chia cho sức lớn nhất của khớp đó thì ra phần trăm gắng sức của nhóm cơ. [28] [29] [30]
- **Chạm sàn.** Lún quá 1 cm hoặc bàn chân trụ trượt quá 10 cm mỗi giây là lỗi hoặc cần xem lại. [31] Ngưỡng chính xác là lựa chọn của bộ này.
- **Va chạm.** Mỗi phần cơ thể bọc trong một khối con nhộng. Đè lên nhau quá 2,5 cm thì nhắc (có thể là da thịt ép), quá 5 cm là lỗi.

## 7. Nhịp của động tác

- Giữa hai mốc, khớp đi theo đường **giật ít nhất**: khởi đầu êm, nhanh nhất ở giữa (gấp 1,875 lần tốc độ trung bình), dừng êm. [32]
- Dưỡng sinh nên dưới 60 độ/giây, bài tập có kiểm soát dưới 180 độ/giây (ước lượng).
- Muốn nhón gót hay nhấc một chân thì phải **dồn trọng tâm trước**, rồi mới nhấc.
- Thân và khớp lớn gần thân đi trước, tay chân theo sau. Đây là gợi ý khi soạn, bộ này chưa tự soi.

## 8. Tỉ lệ cơ thể

Người mẫu cao 1,717 m, đầu cao 22,5 cm, rộng 15,9 cm, tức cả người khoảng 7,6 đầu. [33] [34]

### Khung xương so với người thật

Mô hình giải phẫu gốc chụp từ người nằm ngửa nên hai vai rơi ra sau và khép lại. Khi dựng, xương đòn được quay về tư thế đứng, bả vai và cánh tay đi theo, cơ giãn theo. Người thật ở đây là nam trẻ cao khoảng 1,71 m, số sau dấu ± là độ lệch chuẩn. Mục nào cũng phải lệch dưới 2 độ lệch chuẩn.

| Số đo | Mô hình gốc | Người mẫu | Người thật | Nguồn |
|---|---|---|---|---|
| Xương đùi, dài nhất (mm) | 467,5 | 467,5 | 448 ± 21 | [47] |
| Mấu chuyển lớn cách sàn (mm) | 886,5 | 886,5 | 865 ± 36 | [46] |
| Chỗ nhô nhất của mắt cá trong cách sàn (mm) | 86,3 | 86,3 | 83 ± 5,1 | [46] |
| Xương quay, dài nhất (mm) | 238,6 | 238,6 | 241 ± 12 | [46] |
| Mỏm vai tới chỏm xương quay (mm) | 307,9 | 306,8 | 308 ± 16 | [46] |
| Xương đòn, đầu tới đầu (mm) | 153 | 157,6 | 156 ± 8 | [48] |
| Xương đòn ngả ra sau khi đứng (độ) | 28,6 | 19,6 | 19,2 ± 6 | [11] ước lượng |
| Xương đòn ngóc lên khi đứng (độ) | 11,3 | 7 | 5,9 ± 4 | [11] ước lượng |
| Hai mỏm vai cách nhau, cộng 8 mm da (mm) | 341 | 381,7 | 397 ± 15 | [46] ước lượng |
| Hai mào chậu cách nhau (mm) | 289,6 | 289,6 | 270 ± 13 | [46] |
| Đỉnh mào chậu cách sàn (mm) | 1036,1 | 1036,1 | 996 ± 39 | [46] |
| Một đốt thắt lưng L2 đến L4 cộng đĩa đệm (mm) | 32,3 | 32,3 | 35,8 ± 3,4 | [49] |

- Độ rộng hai mỏm vai ở người thật đo ngoài da, nên cộng thêm khoảng 8 mm da và mô (ước lượng) trước khi so. Độ lệch chuẩn của hai góc xương đòn cũng là ước lượng.
- Đủ 24 đốt sống, 23 đĩa đệm, 12 đôi xương sườn, 10 đôi sụn sườn (sụn 1 đến 7 nối thẳng xương ức, 8 đến 10 dính vào sụn ở trên, sườn 11 và 12 để tự do), xương bánh chè, 8 xương cổ tay, 7 xương cổ chân, hộp sọ và răng.
- Đĩa đệm dưới T12 và sụn sườn 8 đến 10 không có trong mô hình gốc: đĩa đệm chép từ đốt kề bên, sụn vẽ theo đường cong nối đầu xương sườn với sụn trên. Không có xương móng, xương con trong tai và các xương vừng nhỏ.
- Đo lại: `python -I dung-hinh/do_xuong.py`.

## 9. Kiểm tra một động tác mới

1. Chạy `checkMotion`: không còn lỗi mức `error`.
2. Đọc các lời nhắc mức `stretch`: có chủ ý (bài giãn cơ) thì giữ, không thì sửa.
3. Bàn chân trụ có đứng yên không? Dùng `stance` khi dựng.
4. Trước khi nhấc gót hoặc nhấc chân, trọng tâm đã dồn chưa?
5. Giơ tay thì vai có đi theo không? Dùng `buildPose` hoặc `stand` là có sẵn.
6. Nhóm cơ gắng sức nhiều nhất theo `efforts` có đúng nhóm cơ bài này định tập không?
7. Nhìn từ trước, bên cạnh và phía sau. Máy không thấy hết mọi chỗ sai.

## 10. Dùng trong mã

```js
import { loadFigure, Viewer, PhysicsOverlay, stand, buildMotion, checkMotion, efforts, createClip, readMotion } from './nguoi-mau-3d.min.js';

const figure = await loadFigure('nguoi-mau.glb');
const body = figure.rig; // bộ xương dùng cho mọi hàm quy chuẩn

// 1. Dựng squat từ góc khớp: góc cổ chân và độ nghiêng người tự tính để không ngã
const both = angles => Object.fromEntries(Object.entries(angles).flatMap(([id, v]) => [[`${id}.L`, v], [`${id}.R`, v]]));
const low = { 'pelvis.flex': 32, ...both({ 'hip.flex': 108, 'knee.flex': 112 }) };
const motion = buildMotion(body, [{ time: 0, angles: {} }, { time: 2, angles: low }, { time: 4, angles: {} }], { stance: { width: 0.34, toeOut: 16 } });

// 2. Soi lỗi: mỗi lỗi có tên tiếng Việt, mức, lúc xảy ra
for (const { level, name, time } of checkMotion(body, motion).faults) console.log(level, name, time);

// 3. Cho người mẫu tập
new Viewer(document.querySelector('#khung'), figure).play(createClip(motion));

// 4. Tư thế này nhóm cơ nào phải gắng nhiều?
const { pose } = stand(body, low);
console.log(efforts(body, pose).groups);
```

| Hàm | Việc |
|---|---|
| `pressedAreas(angles)`, `creasePlane(area, pose, side)` | chỗ cơ ép vào nhau; mặt ngăn giữa hai khối |
| `Skeleton.fromGltf(json)` | lấy bộ xương từ tệp GLB, không cần vẽ hình (chạy được trong Node) |
| `measureJoints(body, pose)` | đo mọi góc khớp của một tư thế |
| `jointLimits(angles)`, `limitJoints(angles)` | tầm của từng khớp khi xét cả các khớp khác; kéo góc quá tầm về trong tầm |
| `buildPose(body, angles)` | dựng tư thế từ góc, có nhịp vai và các khớp kéo theo |
| `stand(body, angles, { stance })` | như trên, đặt chân lên sàn và giữ thăng bằng |
| `buildMotion(body, keys, options)` | dựng cả động tác từ vài mốc |
| `checkPose`, `checkMotion` | soi lỗi |
| `muscleData`, `stretchOf`, `balanceFibre`, `strainedTendons` | độ dài thớ cơ, gân, gân nào quá căng |
| `centerOfMass`, `balance`, `efforts`, `collisions` | trọng tâm, thăng bằng, sức gắng, va chạm |
| `bendRhythm`, `shortestTime`, `smooth` | chia góc cúi, thời gian ngắn nhất, nhịp êm |
| `PhysicsOverlay` | vẽ trọng tâm và vùng tì lên hình |

Đưa một tư thế vào người mẫu: `figure.setTurns(turns, root)` với kết quả của `buildPose` hoặc `stand`.

## 11. Chỗ còn yếu

- Chỗ nào ghi `estimate` trong tệp JSON (ở đây là "ước lượng") là số tự chọn cho hợp lý, chưa có nghiên cứu đứng sau.
- Hai chuyển động kèm được làm nhẹ còn 40%: xoay cẳng chân khi khoá gối và nghiêng kèm khi xoay cổ.
- Ép cơ mới tính ở khuỷu, gối, háng và giữa hai bả vai. Nách, bàn tay chạm vai và hai đùi chạm nhau chưa tính. Bộ này chưa tính lực ép.
- Vài cơ sâu còn nhỏ hơn người thật vì thiếu chỗ, nặng nhất là dưới vai và gấp ngón cái dài (khoảng 0,3 lần), sấp vuông và gấp các ngón sâu (0,4 lần).
- Cơ có chỗ bám trải rộng (lưng xô, thang, răng trước) và gân ở cổ tay vẫn có thể trượt trên xương một hai centimét ở tư thế rất sâu.
- Một số cơ nhỏ không thấy rõ chiều kéo trong mô hình vì đường đi sát trục khớp: gấp ngón chân, bậc thang, xoay háng của cơ thắt lưng lớn và mông bé.
- Tầm mở bả vai ra trước là ước lượng; tầm khép suy từ các bài tập khép bả vai [36].
- Chưa có: nghiêng bàn chân vào trong và ra ngoài, ngón tay tự co khi ngửa cổ tay, lực ngang ở sàn, lực đạp khi nhảy.
- Sức gắng tính cho lúc giữ yên tư thế, chia theo nhóm cơ chứ không từng cơ. Bám xà, vòng hay ghế thì phần thăng bằng không được soi.
- Cổ tay gập và nghiêng cùng lúc tới sát giới hạn thì đo lại có thể lệch tới khoảng 6 độ; các khớp khác dưới 1,5 độ.
- Khi tay gần thẳng đứng, sát thân, hoặc vắt chéo qua ngực, góc xoay vai không xác định rõ nên không bị soi.
- Số liệu phần lớn đo trên người trẻ khoẻ. Người già, người đau khớp cần tầm nhỏ hơn.

## 12. Sửa quy chuẩn

Đổi số trong `chuan/chuan.json`, ghi nguồn (hoặc `estimate`), tăng `version`, rồi `npm run build` và `npm test`. Không đổi mã khớp đã có, vì app khác đang dùng.

## Nguồn

1. [Fujii 2007, xoay từng đốt thắt lưng trên người sống](https://pmc.ncbi.nlm.nih.gov/articles/PMC2223353)
2. [Average ranges of joint movements, Bộ Cựu chiến binh Úc](https://clik.dva.gov.au/revocation-garp-4/medical-impairment/part-system-specific-assessment/chapter-3-impairment-spine-and-limbs/part-35-ranges-joint-movement/table-351-average-ranges-joint-movements)
3. [Joint Range of Motion Study, CDC (nam 20 đến 44 tuổi)](https://archive.cdc.gov/www_cdc_gov/ncbddd/jointrom/index.html)
4. [McCully 2005, xoay cánh tay theo độ giơ tay](https://pages.uoregon.edu/biomech/obl/articles/2005_mccully_jses.pdf)
5. [Tốc độ góc lớn nhất của các khớp, 7 vận động viên nam](https://pmc.ncbi.nlm.nih.gov/articles/PMC5260637)
6. [Baumbach 2014, ảnh hưởng của góc gối lên gập cổ chân](https://pmc.ncbi.nlm.nih.gov/articles/PMC4118219/)
7. [Tầm khớp háng của 200 người khoẻ](https://pmc.ncbi.nlm.nih.gov/articles/PMC2505147)
8. [Tổng quan cơ đùi sau, bảng cánh tay đòn](https://pmc.ncbi.nlm.nih.gov/articles/PMC9446565)
9. [Van Dillen 2000, duỗi háng khi gối gập và gối thẳng](https://profiles.wustl.edu/en/publications/effect-of-knee-and-hip-position-on-hip-extension-range-of-motion-/)
10. [Quy ước hệ trục khớp của Hội Cơ sinh học quốc tế (ISB)](https://www.ece.uvic.ca/~bctill/papers/mocap/Wu_etal_2002.pdf)
11. [Ludewig 2009, chuyển động xương đòn và bả vai đo bằng đinh gắn xương](https://pmc.ncbi.nlm.nih.gov/articles/PMC2657311)
12. [Esola 1996, cột sống thắt lưng và háng khi cúi](https://pubmed.ncbi.nlm.nih.gov/9122766/)
13. [Ishii 2004, xoay và nghiêng kèm của từng đốt cổ](https://read.qxmd.com/read/15599286/kinematics-of-the-subaxial-cervical-spine-in-rotation-in-vivo-three-dimensional-analysis)
14. [Xoay và nghiêng kèm ở cột sống ngực trên người sống](https://research.polyu.edu.hk/en/publications/an-in-vivo-study-of-the-primary-and-coupled-rotations-of-the-thor/)
15. [Cẳng chân xoay ngoài ở 20 độ duỗi gối cuối](https://pmc.ncbi.nlm.nih.gov/articles/PMC4553277/)
16. [Rajagopal 2016, thông số cơ và gân của chân](https://swap.stanford.edu/was/20151211033644mp_/http://nmbl.stanford.edu/wp-content/uploads/Rajagopal2016.pdf)
17. [Độ giãn gân gót đo trên người sống](https://pmc.ncbi.nlm.nih.gov/articles/PMC2375561)
18. [Độ giãn gân gót khi đi và chạy](https://pmc.ncbi.nlm.nih.gov/articles/PMC7332733)
19. [Millard 2013, mô hình cơ và gân](https://pmc.ncbi.nlm.nih.gov/articles/PMC3705831)
20. [OpenSim, đường lực thụ động của thớ cơ](https://simtk.org/api_docs/opensim/api_docs/classOpenSim_1_1FiberForceLengthCurve.html)
21. [Cánh tay đòn gân bánh chè theo góc gối, trên người sống](https://www.pubmed.gov/33088867/)
22. [Cánh tay đòn cơ chân, có cột người (Visser, Thorpe)](https://pmc.ncbi.nlm.nih.gov/articles/PMC2100229/table/tbl3)
23. [Cánh tay đòn gân gót, 15 đường cong từ các nghiên cứu](https://pmc.ncbi.nlm.nih.gov/articles/PMC7658232/)
24. [Murray 2000, các cơ qua khuỷu](https://swap.stanford.edu/was/20151211033644mp_/http://nmbl.stanford.edu/publications/pdf/Murray2000.pdf)
25. [Cánh tay đòn cơ vai](https://pmc.ncbi.nlm.nih.gov/articles/PMC6284439/table/joa12903-tbl-0002)
26. [de Leva 1996, khối lượng và trọng tâm từng phần cơ thể](https://nbviewer.jupyter.org/github/demotu/BMC/blob/master/notebooks/BodySegmentParameters.ipynb)
27. [Độ vững và trọng tâm ngoại suy (Hof), ghi chú 2023](https://cris.maastrichtuniversity.nl/files/177130543/Notes_on_the_margin_of_stability_2023_Curtze_Buurke_McCrum_Preprint_v2.pdf)
28. [Sức mạnh cơ của 178 người khoẻ (nam dưới 30)](https://paulogentil.com/pdf/Maximal%20isokinetic%20and%20isometric%20muscle%20strength%20of%20major%20muscle%20groups%20related%20to%20age,%20body%20mass,%20height,%20and%20sex%20in%20178%20healthy%20subjects.pdf)
29. [Arnold 2010, mô hình chân, mô men lớn nhất](https://pmc.ncbi.nlm.nih.gov/articles/PMC2903973)
30. [Sức gập và duỗi thân của nam](https://link.springer.com/content/pdf/10.1007/s12662-023-00904-8.pdf)
31. [PHUMA, ngưỡng lún sàn và trượt chân](https://arxiv.org/pdf/2510.26236)
32. [Flash và Hogan 1985, quỹ đạo giật ít nhất](https://pmc.ncbi.nlm.nih.gov/articles/PMC6565116)
33. [Số đo đầu mặt người châu Á (nam cao 1,725 m)](https://pmc.ncbi.nlm.nih.gov/articles/PMC3897424/table/pone-0085299-t002)
34. [Chiều cao đầu so với chiều cao người, nam Nhật](https://www.jstage.jst.go.jp/article/jshhe1931/23/2/23_2_55/_article)
35. [Suprak 2013, bả vai xoay thế nào khi chống đẩy](https://nata.kglmeridian.com/view/journals/attr/48/6/article-p826.xml)
36. [Oyama 2010, xương đòn và bả vai trong các bài khép bả vai](https://chs.uky.edu/sites/default/files/2023-12/Oyama_2010_Three-Dimensional%20Scapular%20and%20Clavicular%20Kinematics.pdf)
37. [Tầm nâng và hạ bả vai của 907 nam khoẻ](https://jointdrs.org/abstract/517)
38. [Zelle 2007, đùi và bắp chân chạm nhau khi gập gối sâu](https://www.pubmed.gov/17512647/)
39. [OpenStax, Giải phẫu và sinh lý, chương hệ cơ](https://openstax.org/books/anatomy-and-physiology/pages/11-5-muscles-of-the-pectoral-girdle-and-upper-limbs)
40. [Thể tích 23 cơ chân đo bằng cộng hưởng từ](https://pmc.ncbi.nlm.nih.gov/articles/PMC7707470)
41. [Khối lượng và cấu trúc 28 cơ chân (Ward 2009)](https://pmc.ncbi.nlm.nih.gov/articles/PMC2650051)
42. [Thể tích 32 cơ tay và vai đo bằng cộng hưởng từ (Holzbaur 2007)](https://mobl.wordpress.ncsu.edu/files/2018/06/Holzbaur2007b.pdf)
43. [Khối lượng cơ nhiều chân và các cơ lưng, bụng (Ward 2009)](https://muscle.ucsd.edu/pubs/pdf/Ward_JBJSA_2009.pdf)
44. [Thể tích cơ thang: đo xác và đo cộng hưởng từ](https://dergipark.org.tr/en/download/article-file/1406349)
45. [Cánh tay đòn của 23 bó cơ tay khi gập khuỷu và xoay cẳng tay (Ettema 1998)](https://people.stfx.ca/smackenz/Courses/DirectedStudy/Articles/Ettema%201998%20The%20moment%20arms%20of%2023%20muscle%20segments%20of%20the%20upper%20limb.pdf)
46. [AIST 1997-98, số đo cơ thể 110 nam trẻ Nhật (cao 1,706 m)](https://www.airc.aist.go.jp/dhrt/97-98/stat-ym.pdf)
47. [Chiều dài xương đùi của 150 nam đo bằng cắt lớp (cao khoảng 1,70 m)](https://pmc.ncbi.nlm.nih.gov/articles/PMC9902306)
48. [Hình dạng xương đòn đo ba chiều trên xác](https://visielab.uantwerpen.be/sites/default/files/ca.22288.pdf)
49. [Kích thước đốt sống và đĩa đệm thắt lưng đo bằng cắt lớp](https://link.springer.com/content/pdf/10.1007/s00276-021-02865-9.pdf)
