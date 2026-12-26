# Quy chuẩn chuyển động cơ thể người

Bộ quy tắc và số liệu để một người mẫu 3D cử động như người thật: khớp nào đi được tới đâu, khớp nào kéo theo khớp nào, cơ và gân dài ngắn ra sao theo góc khớp, đứng thế nào thì không ngã. Dùng được cho mọi app sau này, kể cả khi app vẽ hình bằng công cụ khác.

- **Số liệu gốc:** [`chuan/chuan.json`](chuan/chuan.json), bản 1.0.0. Ngôn ngữ nào cũng đọc được. Bảng trong tài liệu này chép từ đó; nếu khác nhau thì tệp JSON đúng.
- **Mã chạy sẵn:** `src/standard/`, có trong `dist/nguoi-mau-3d.min.js`.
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

Vai có thêm `shoulder.plane`, là hướng giơ tay: 0 là sang bên, 90 là ra trước, số âm là ra sau. Khung chậu có `pelvis.flex`, `pelvis.lean`, `pelvis.turn` để nghiêng cả người, không có giới hạn khớp.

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
- **Cúi người.** 30 độ đầu thắt lưng gập nhiều hơn háng (tỉ lệ 1,9), đoạn giữa gần bằng nhau (0,9), 30 độ cuối chủ yếu là háng (0,4). [12]
- **Cột sống.** Xoay thì tự kéo theo nghiêng: cổ giữa và lưng nghiêng cùng bên, thắt lưng nghiêng ngược bên. [1] [13] [14]
- **Khoá gối.** Trong 20 độ duỗi cuối, cẳng chân tự xoay ra ngoài chừng 15 độ. [15]
- **Nhón gót.** Gót nhấc bao nhiêu thì khớp ngón chân gập ngược bấy nhiêu, tối đa 65 độ, để ngón chân vẫn áp sàn. ước lượng

## 5. Cơ và gân chạy theo khớp

1. **Khớp quay thì cơ đổi chiều dài.** Mỗi cơ có bảng *cánh tay đòn* (gân cách tâm khớp bao xa) theo góc. Chiều dài thay đổi bằng cánh tay đòn nhân góc quay, cộng dồn dọc đường đi.
2. **Cơ chia thành thớ và gân.** Thớ co giãn nhiều, gân rất cứng: ở lực lớn nhất gân chỉ dài thêm 4,9%, quá 9% thì báo quá căng. Khi cơ gồng mà khớp đứng yên, gân giãn ra và thớ ngắn lại. [16] [17] [18]
3. **Sức cơ phụ thuộc độ dài và tốc độ.** Thớ khoẻ nhất ở độ dài vừa phải (bằng 1), yếu dần khi quá ngắn hoặc quá dài. Dài hơn 1 thì tự căng lại như dây chun. Co càng nhanh càng yếu; hạ tạ chậm thì khoẻ hơn nâng, tới khoảng 1,4 lần. [19] [20] ước lượng
4. **Cơ căng quá thì khớp dừng.** Với chân thẳng, lực căng thụ động của cơ bán màng ở đùi sau vượt sức co lớn nhất của chính nó trong khoảng 75 đến 90 độ gập háng, khớp với tầm nâng chân thẳng đo trên người thật.

Có số liệu cho 20 mẫu tên cơ hoặc nhóm cơ, gồm các cơ chính ở chân, vai và khuỷu. Nguồn cánh tay đòn: [16] [8] [21] [22] [23] [24] [25]. Các cơ còn lại tính theo hình học của người mẫu 3D.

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
