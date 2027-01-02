# Quy chuẩn kỹ thuật động tác

Mỗi động tác calisthenics, Animal Flow, khởi động và giãn cơ phải trông thế nào mới đúng, viết thành số đo được: 201 bài, 771 yêu cầu. Bộ [quy chuẩn chuyển động](QUY-CHUAN.md) nói khớp nào đi được tới đâu; bộ này nói trong từng bài khớp phải ở đâu.

- **Số liệu gốc:** [`chuan/ky-thuat.json`](chuan/ky-thuat.json), bản 7. Tài liệu này được viết ra từ tệp đó bằng `npm run ky-thuat`, đừng sửa tay.
- **Mã chạy sẵn:** `checkTechnique` trong `src/standard/technique.js`, có trong `dist/nguoi-mau-3d.min.js`.

Các khoảng số dùng để dựng và soi hình mẫu, đã chừa sai số vài độ. Chỗ ghi "ước lượng" là con số tự đặt theo cách mô tả chung của bài tập, chưa có nguồn nêu đúng số đó. Nguồn có đánh số là nơi nêu yêu cầu; nguồn thường viết bằng lời ("người thẳng", "tay thẳng"), còn sai số cho phép là tự đặt. Người tập có tỉ lệ tay chân và độ dẻo khác nhau nên không cần khớp từng độ. Bộ này không thay huấn luyện viên.

## 1. Nguyên tắc chung

1. **Cẳng tay vuông góc với mặt đất ở điểm thấp nhất của mọi bài đẩy.** Khuỷu nằm ngay trên cổ tay (chống đẩy, dip) hoặc ngay dưới tạ (đẩy vai, đẩy ngực), để lực đi thẳng qua xương. Chống đẩy tay hẹp là ngoại lệ: tay hẹp hơn vai nên cẳng tay phải ngả vào trong.
2. **Thân là một đường thẳng** từ vai qua hông tới gót trong chống đẩy, tấm ván, kéo người dưới xà. Hông không võng, mông không nhô.
3. **Đi hết tầm.** Bài đẩy kết thúc khi tay thẳng, bài kéo bắt đầu từ tay thẳng, kéo xà thì cằm qua xà.
4. **Khớp nào không làm việc thì đứng yên.** Tay thẳng khi treo co gối, góc khuỷu giữ nguyên khi ép ngực và kéo tạ qua đầu, cánh tay đứng yên khi cuốn tạ.
5. **Gập hông khác ngồi xuống.** Gập hông thì gối chỉ hơi chùng, lưng thẳng, mông đẩy ra sau. Squat thì đùi xuống ngang mặt đất, cả bàn chân bám sàn.
6. **Đủ bước.** Burpee có một lần chống đẩy thật sau khi bật chân ra sau, rồi mới thu chân và nhảy.

## 2. Các số đo

Góc so với mặt đất, không phải góc khớp, trừ khi ghi "độ gập". Số có hai bên thì trong mã thêm `.L` (trái), `.R` (phải). Ở bài đổi bên, `.near` là bên đang làm chính, `.far` là bên kia.

| Mã | Số đo | Đơn vị | Cách đọc |
|---|---|---|---|
| `trunk` | Độ nghiêng của thân | độ | 0 là đứng thẳng, 90 là nằm ngang, 180 là chổng ngược |
| `back` | Độ gập của lưng | độ | dương là gù, âm là ưỡn |
| `twist` | Độ vặn của thân | độ | 0 là ngực và hông cùng hướng |
| `line` | Độ lệch khỏi đường thẳng vai, hông, cổ chân | độ | 0 là thẳng, dương là mông nhô (gập hông), âm là hông võng |
| `chest` | Ngực cách sàn | cm | chỗ thấp nhất của lồng ngực |
| `head` | Đầu cách sàn | cm | chỗ thấp nhất của đầu |
| `hips` | Hông cách sàn | cm | tâm khớp háng |
| `chin` | Cằm cao hơn chỗ nắm | cm | so với khớp đốt bàn tay, âm là cằm còn ở dưới xà |
| `grip` | Độ rộng hai tay | lần | khoảng cách hai cổ tay chia cho khoảng cách hai khớp vai |
| `feet` | Hai chân cách nhau theo chiều trước sau | cm | tính ở cổ chân |
| `elbow` | Độ gập khuỷu | độ | 0 là tay thẳng |
| `forearm` | Góc cẳng tay với mặt đất | độ | 90 là vuông góc với mặt đất, 0 là nằm ngang |
| `upperarm` | Góc cánh tay với mặt đất | độ | 0 là nằm ngang, 90 là khuỷu ở trên vai, −90 là buông xuống |
| `flare` | Khuỷu mở ra so với thân | độ | 0 là ép sát sườn, 90 là dang ngang vai |
| `raise` | Độ giơ cánh tay so với thân | độ | 0 là buông xuôi, 180 là thẳng qua đầu |
| `reach` | Bàn tay cách vai theo chiều ngang | cm | 0 là tay ở ngay trên hoặc ngay dưới vai |
| `hand` | Cổ tay cao hơn vai | cm | âm là tay ở dưới vai |
| `hip` | Độ gập háng | độ | 0 là hông mở thẳng |
| `knee` | Độ gập gối | độ | 0 là chân thẳng |
| `thigh` | Góc đùi với mặt đất | độ | 0 là nằm ngang, dương là gối cao hơn hông, −90 là đứng thẳng |
| `shin` | Góc cẳng chân với mặt đất | độ | 90 là vuông góc với mặt đất |
| `heel` | Cổ chân nâng khỏi sàn | cm | 0 là cả bàn chân áp sàn |
| `kneeAhead` | Gối vượt trước cổ chân | cm | theo hướng mũi chân |
| `kneeUp` | Gối cách sàn | cm | tâm khớp gối; quỳ hẳn xuống sàn là khoảng 5,5 |

## 3. Dùng trong app

```js
import { checkTechnique, readMotion, techniqueOf } from './nguoi-mau-3d.min.js';

const { phases, results } = checkTechnique(figure.rig, readMotion(dữLiệu), 'chong-day');
results.filter(({ ok }) => !ok);  // yêu cầu chưa đạt: at, measure, value, min, max, side, time, why
techniqueOf('chong-day').rules;   // danh sách yêu cầu, để in ra cho người tập
```

Không cần cho biết giây nào là điểm thấp nhất: mỗi thời điểm được tìm bằng một số đo, ví dụ điểm thấp nhất của chống đẩy là lúc ngực gần sàn nhất (`"by": "chest", "take": "min"`). `by` có `.*` thì tìm riêng cho từng bên.

Thêm bài mới: thêm một mục vào `moves`. `like` lấy sẵn yêu cầu của một nhóm trong `families`, `drop` bỏ những số đo của nhóm không hợp với bài, `rules` thêm yêu cầu riêng. Không đổi mã bài đã có.

## 4. Yêu cầu của từng nhóm

### Chống đẩy

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ lệch khỏi đường thẳng vai, hông, cổ chân | −12 đến 12 độ | Đầu, hông, gót là một đường thẳng: hông không võng, mông không nhô suốt cả lần tập. | [7] |
| Tay thẳng | Độ gập khuỷu | không quá 12 độ | Đẩy hết tầm, tay thẳng. | [7] |
| Điểm thấp nhất | Góc cẳng tay với mặt đất | từ 78 độ trở lên | Cẳng tay vuông góc với mặt đất, khuỷu nằm ngay trên cổ tay. | [1] |
| Điểm thấp nhất | Độ gập khuỷu | 80 đến 125 độ | Khuỷu gập khoảng vuông góc. | [1] |
| Điểm thấp nhất | Khuỷu mở ra so với thân | không quá 70 độ | Khuỷu chếch ra sau, không bè ngang vai. | [1] |
| Điểm thấp nhất | Ngực cách sàn | không quá 12 cm | Ngực xuống sát sàn. | [7] |
| Suốt bài | Độ rộng hai tay | 1,2 đến 2,4 lần | Tay rộng hơn vai một chút. | [7] |

### Dip

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Tay thẳng | Độ gập khuỷu | không quá 15 độ | Lên hết, tay thẳng, vai ấn xuống. | [9] |
| Điểm thấp nhất | Góc cẳng tay với mặt đất | từ 75 độ trở lên | Cẳng tay giữ thẳng đứng, khuỷu nằm ngay trên cổ tay. | [2] |
| Điểm thấp nhất | Độ gập khuỷu | 80 đến 110 độ | Khuỷu gập khoảng 90 độ. | [2] |
| Điểm thấp nhất | Góc cánh tay với mặt đất | −15 đến 20 độ | Cánh tay xuống tới ngang mặt đất. | [2] |
| Điểm thấp nhất | Khuỷu mở ra so với thân | không quá 45 độ | Khuỷu chỉ ra sau, không bung sang hai bên. | [9] |

### Giữ thế chống

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Thế giữ | Độ gập khuỷu | không quá 12 độ | Khoá thẳng khuỷu. | [5] |
| Thế giữ | Góc cẳng tay với mặt đất | từ 75 độ trở lên | Tay thẳng đứng, vai ở ngay trên bàn tay. | ước lượng |

### Kéo xà

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Treo | Độ gập khuỷu | không quá 15 độ | Bắt đầu từ tay duỗi thẳng. | [8] |
| Điểm cao nhất | Cằm cao hơn chỗ nắm | từ 0 cm trở lên | Cằm vượt qua thanh xà. | [8] |
| Điểm cao nhất | Góc cẳng tay với mặt đất | từ 50 độ trở lên | Cẳng tay gần dựng đứng, khuỷu kéo xuống hai bên sườn. | ước lượng |
| Suốt bài | Độ nghiêng của thân | không quá 25 độ | Không đu người, không ngửa quá nhiều. | [8] |

### Bài bụng khi treo xà

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập khuỷu | không quá 25 độ | Tay luôn thẳng, không kéo người lên. | ước lượng |
| Treo | Độ nghiêng của thân | không quá 12 độ | Hạ hết chân, thân thẳng đứng, không đu đưa. | ước lượng |

### Kéo người dưới xà hoặc vòng

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ lệch khỏi đường thẳng vai, hông, cổ chân | −12 đến 12 độ | Người thẳng từ vai tới gót như tấm ván ngửa. | ước lượng |
| Tay thẳng | Độ gập khuỷu | không quá 15 độ | Duỗi hết tay ở dưới. | [10] |

### Squat

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Đứng | Độ gập gối | không quá 20 độ | Đứng thẳng lại sau mỗi lần. | [11] |
| Điểm thấp nhất | Góc đùi với mặt đất | từ −10 độ trở lên | Đùi xuống tới ngang mặt đất hoặc thấp hơn. | [6] |
| Điểm thấp nhất | Độ nghiêng của thân | không quá 50 độ | Ngực mở, thân không đổ gập xuống. | ước lượng |
| Điểm thấp nhất | Cổ chân nâng khỏi sàn | −2 đến 2 cm | Cả bàn chân bám sàn, gót không nhấc. | [6] |

### Gập hông

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập của lưng | −20 đến 20 độ | Lưng thẳng, không gù. | [13] |
| Gập sâu nhất | Độ nghiêng của thân | 55 đến 95 độ | Đẩy hông ra sau tới khi thân gần ngang. | [13] |
| Gập sâu nhất | Độ gập gối | 8 đến 45 độ | Gối chỉ hơi chùng và giữ nguyên, không ngồi xuống như squat. | [13] |
| Gập sâu nhất | Cổ chân nâng khỏi sàn | −2 đến 2 cm | Bàn chân bám sàn. | ước lượng |

## 5. Yêu cầu của từng bài

### Chống đẩy (`chong-day`)

Theo nhóm **Chống đẩy**.

### Chống đẩy quỳ gối (`chong-day-goi`)

Theo nhóm **Chống đẩy**, trừ: độ lệch khỏi đường thẳng vai, hông, cổ chân.

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Góc đùi với mặt đất | −75 đến −3 độ | Gối là điểm tì, đùi nối thẳng với thân. | ước lượng |
| Suốt bài | Độ gập háng | không quá 20 độ | Hông mở, không gập lại dù đang quỳ. | ước lượng |

### Chống đẩy tay trên ghế (`chong-day-doc`)

Theo nhóm **Chống đẩy**, trừ: ngực cách sàn.

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Điểm thấp nhất | Ngực cách sàn | không quá 70 cm | Ngực xuống sát mép ghế (ghế cao 45 cm). | ước lượng |

### Chống đẩy chân trên ghế (`chong-day-chan-cao`)

Theo nhóm **Chống đẩy**.

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Điểm thấp nhất | Độ nghiêng của thân | 95 đến 110 độ | Chân cao hơn vai một chút, thân dốc về phía đầu. | ước lượng |

### Chống đẩy tay rộng (`chong-day-rong`)

Theo nhóm **Chống đẩy**, trừ: độ rộng hai tay; khuỷu mở ra so với thân.

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ rộng hai tay | 2,2 đến 3,2 lần | Tay rộng khoảng gấp rưỡi vai. | [7] |
| Điểm thấp nhất | Khuỷu mở ra so với thân | không quá 75 độ | Khuỷu ra ngang hơn thế thường nhưng vẫn dưới tầm vai. | ước lượng |

### Chống đẩy tay hẹp (`chong-day-kim-cuong`)

Theo nhóm **Chống đẩy**, trừ: độ rộng hai tay; khuỷu mở ra so với thân; góc cẳng tay với mặt đất; độ gập khuỷu.

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ rộng hai tay | không quá 0,8 lần | Hai bàn tay sát nhau dưới ngực. | [7] |
| Điểm thấp nhất | Khuỷu mở ra so với thân | không quá 45 độ | Khuỷu ép sát sườn. | [7] |
| Điểm thấp nhất | Góc cẳng tay với mặt đất | từ 60 độ trở lên | Tay hẹp hơn vai nên cẳng tay phải ngả vào trong, giữ dưới 30 độ. | ước lượng |
| Điểm thấp nhất | Độ gập khuỷu | 90 đến 135 độ | Khuỷu gập sâu. | ước lượng |

### Chống đẩy lệch một bên (`chong-day-lech`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ lệch khỏi đường thẳng vai, hông, cổ chân | −12 đến 12 độ | Người vẫn là một đường thẳng khi dịch sang bên. | [7] |
| Dồn sang một tay | Độ gập khuỷu bên làm chính | 80 đến 130 độ | Tay chịu lực gập khoảng vuông góc. | [1] |
| Dồn sang một tay | Độ gập khuỷu bên kia | không quá 15 độ | Tay kia duỗi thẳng. | ước lượng |
| Dồn sang một tay | Góc cẳng tay với mặt đất bên làm chính | từ 68 độ trở lên | Cẳng tay chịu lực gần thẳng đứng. | [1] |
| Dồn sang một tay | Ngực cách sàn | không quá 15 cm | Ngực xuống sát sàn. | [7] |

### Chống đẩy chữ V ngược (`chong-day-pike`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ lệch khỏi đường thẳng vai, hông, cổ chân | 55 đến 130 độ | Hông gấp và cao như chữ V ngược. | ước lượng |
| Tay thẳng | Độ gập khuỷu | không quá 12 độ | Đẩy tới khi tay thẳng. | [7] |
| Đầu gần sàn | Góc cẳng tay với mặt đất | từ 78 độ trở lên | Cẳng tay vuông góc với mặt đất. | [1] |
| Đầu gần sàn | Độ gập khuỷu | 80 đến 125 độ | Khuỷu gập khoảng vuông góc. | [1] |
| Đầu gần sàn | Đầu cách sàn | không quá 10 cm | Đầu xuống gần sàn, trước hai bàn tay. | ước lượng |
| Suốt bài | Độ gập gối | không quá 30 độ | Chân gần thẳng. | ước lượng |

### Chống đẩy trên rings (`chong-day-vong`)

Theo nhóm **Chống đẩy**, trừ: ngực cách sàn; độ rộng hai tay.

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ rộng hai tay | 0,8 đến 2,2 lần | Hai vòng rộng khoảng bằng vai. | ước lượng |
| Điểm thấp nhất | Ngực cách sàn | không quá 45 cm | Ngực xuống ngang hai vòng. | ước lượng |

### Ép ngực với rings (`ep-nguc-vong`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ lệch khỏi đường thẳng vai, hông, cổ chân | −12 đến 12 độ | Người là một đường thẳng. | [7] |
| Suốt bài | Độ gập khuỷu | 5 đến 35 độ | Khuỷu hơi chùng và giữ nguyên góc, không biến thành chống đẩy. | ước lượng |
| Mở rộng nhất | Khuỷu mở ra so với thân | 50 đến 95 độ | Tay mở ngang, không cao hơn vai. | ước lượng |

### Nhún tay sau với ghế (`dip-ghe`)

Theo nhóm **Dip**, trừ: khuỷu mở ra so với thân.

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Bàn tay cách vai theo chiều ngang | không quá 45 cm | Lưng trượt sát mép ghế. | ước lượng |

### Dip trên xà đơn (`dip-xa-don`)

Theo nhóm **Dip**.

### Dip trên xà kép (`dip-xa-kep`)

Theo nhóm **Dip**.

### Dip trên rings (`dip-vong`)

Theo nhóm **Dip**.

### Burpee (`burpee`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Đáy chống đẩy | Ngực cách sàn | không quá 12 cm | Sau khi bật chân ra sau phải hạ một lần chống đẩy, ngực sát sàn. | [3] |
| Đáy chống đẩy | Độ lệch khỏi đường thẳng vai, hông, cổ chân | −12 đến 12 độ | Người thẳng từ đầu tới gót khi chống đẩy. | [3] |
| Đáy chống đẩy | Góc cẳng tay với mặt đất | từ 78 độ trở lên | Cẳng tay vuông góc với mặt đất. | [1] |
| Đáy chống đẩy | Độ gập khuỷu | 80 đến 125 độ | Khuỷu gập khoảng vuông góc. | [1] |
| Bật nhảy | Cổ chân nâng khỏi sàn | từ 8 cm trở lên | Bật khỏi sàn. | [3] |
| Bật nhảy | Cổ tay cao hơn vai | từ 20 cm trở lên | Hai tay vươn qua đầu. | [3] |

### Giữ thế chống trên xà kép (`chong-xa-kep`)

Theo nhóm **Giữ thế chống**.

### Giữ thế chống trên rings (`chong-vong`)

Theo nhóm **Giữ thế chống**.

### Co gối trên xà kép (`co-goi-xa-kep`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập khuỷu | không quá 15 độ | Tay khoá thẳng suốt bài. | [5] |
| Gối cao nhất | Góc đùi với mặt đất | từ −5 độ trở lên | Gối lên ngang hông. | ước lượng |

### Giữ chữ L trên xà kép (`chu-l-xa-kep`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập khuỷu | không quá 15 độ | Tay khoá thẳng suốt bài. | [5] |
| Chữ L | Góc đùi với mặt đất | từ −12 độ trở lên | Đùi ngang mặt đất. | ước lượng |
| Chữ L | Độ gập gối | không quá 12 độ | Chân thẳng. | ước lượng |

### Trồng chuối dựa tường (`trong-chuoi`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập khuỷu | không quá 15 độ | Tay khoá thẳng. | ước lượng |
| Suốt bài | Góc cẳng tay với mặt đất | từ 70 độ trở lên | Tay thẳng đứng, vai trên cổ tay. | ước lượng |
| Đẩy vai lên | Độ nghiêng của thân | từ 165 độ trở lên | Thân thẳng đứng, đầu xuống dưới. | ước lượng |
| Đẩy vai lên | Độ lệch khỏi đường thẳng vai, hông, cổ chân | −20 đến 15 độ | Không ưỡn lưng thành hình quả chuối. | ước lượng |

### Thăng bằng con quạ (`tu-the-qua`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Giữ thăng bằng | Góc cẳng tay với mặt đất | từ 55 độ trở lên | Cẳng tay gần thẳng đứng, vai đưa qua phía trước cổ tay. | ước lượng |
| Giữ thăng bằng | Cổ chân nâng khỏi sàn | từ 20 cm trở lên | Hai chân nhấc khỏi sàn. | ước lượng |
| Giữ thăng bằng | Độ gập khuỷu | 20 đến 110 độ | Khuỷu gập để làm giá đỡ cho gối. | ước lượng |

### Treo người trên xà (`treo-nguoi`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập khuỷu | không quá 15 độ | Tay thẳng. | [8] |
| Suốt bài | Độ nghiêng của thân | không quá 12 độ | Thân thẳng đứng, không đu đưa. | ước lượng |

### Kéo bả vai trên xà (`keo-ba-vai`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập khuỷu | không quá 20 độ | Chỉ bả vai chuyển động, khuỷu luôn thẳng. | ước lượng |

### Kéo xà (`keo-xa`)

Theo nhóm **Kéo xà**.

### Hít xà ngửa tay (`hit-ngua`)

Theo nhóm **Kéo xà**.

### Kéo người trên rings (`keo-vong`)

Theo nhóm **Kéo xà**.

### Hạ xà chậm (`ha-cham`)

Theo nhóm **Kéo xà**.

### Kéo xà tay rộng (`keo-rong`)

Theo nhóm **Kéo xà**.

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ rộng hai tay | 2,4 đến 3,6 lần | Tay nắm rộng, khoảng gấp rưỡi vai. | ước lượng |

### Kéo xà chữ L (`keo-chu-l`)

Theo nhóm **Kéo xà**.

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Điểm cao nhất | Góc đùi với mặt đất | từ −20 độ trở lên | Đùi giữ ngang mặt đất khi kéo. | ước lượng |
| Điểm cao nhất | Độ gập gối | không quá 15 độ | Chân thẳng. | ước lượng |

### Kéo xà lệch một bên (`keo-cung-thu`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Treo | Độ gập khuỷu | không quá 15 độ | Bắt đầu từ tay duỗi thẳng. | [8] |
| Kéo sang một bên | Cằm cao hơn chỗ nắm | từ 0 cm trở lên | Cằm vượt qua thanh xà, ở phía tay kéo. | [8] |
| Kéo sang một bên | Độ gập khuỷu bên làm chính | từ 110 độ trở lên | Tay kéo gập hết. | ước lượng |
| Kéo sang một bên | Độ gập khuỷu bên kia | không quá 75 độ | Tay kia duỗi ra dọc xà. | ước lượng |

### Kéo người dưới xà thấp (`keo-nam`)

Theo nhóm **Kéo người dưới xà hoặc vòng**.

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Kéo hết | Góc cẳng tay với mặt đất | từ 70 độ trở lên | Cẳng tay gần vuông góc với mặt đất khi ngực chạm xà. | ước lượng |
| Kéo hết | Độ gập khuỷu | từ 90 độ trở lên | Kéo tới khi ngực chạm xà. | [10] |

### Kéo rings ngả người (`cheo-vong`)

Theo nhóm **Kéo người dưới xà hoặc vòng**.

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Kéo hết | Độ gập khuỷu | từ 85 độ trở lên | Kéo tới khi vòng chạm sườn. | [10] |
| Kéo hết | Khuỷu mở ra so với thân | không quá 45 độ | Khuỷu đi sát sườn. | [18] |

### Kéo rings về mặt (`keo-mat-vong`)

Theo nhóm **Kéo người dưới xà hoặc vòng**.

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Kéo hết | Góc cánh tay với mặt đất | −25 đến 30 độ | Khuỷu cao ngang vai. | ước lượng |
| Kéo hết | Độ gập khuỷu | từ 75 độ trở lên | Vòng về sát trán. | ước lượng |

### Cuốn tay trước với rings (`cuon-vong`)

Theo nhóm **Kéo người dưới xà hoặc vòng**.

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Kéo hết | Độ gập khuỷu | từ 100 độ trở lên | Cuốn hết tầm khuỷu. | ước lượng |
| Kéo hết | Độ giơ cánh tay so với thân | 50 đến 120 độ | Khuỷu giữ cao ngang vai, không tụt xuống sườn. | ước lượng |

### Nâng tay chữ Y với rings (`chu-y-vong`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ lệch khỏi đường thẳng vai, hông, cổ chân | −12 đến 12 độ | Người thẳng. | ước lượng |
| Suốt bài | Độ gập khuỷu | không quá 25 độ | Tay gần thẳng. | ước lượng |
| Chữ Y | Độ giơ cánh tay so với thân | từ 130 độ trở lên | Tay lên quá đầu thành chữ Y. | ước lượng |

### Duỗi tay sau với rings (`duoi-tay-vong`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ lệch khỏi đường thẳng vai, hông, cổ chân | −12 đến 12 độ | Người thẳng. | ước lượng |
| Tay thẳng | Độ gập khuỷu | không quá 15 độ | Duỗi hết tay. | ước lượng |
| Tay gập hết | Độ gập khuỷu | từ 85 độ trở lên | Gập khuỷu tới khi vòng ngang trán. | ước lượng |

### Lăn rings ra trước (`lan-vong`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập khuỷu | không quá 25 độ | Tay gần thẳng. | ước lượng |
| Điểm xa nhất | Độ gập của lưng | −12 đến 25 độ | Lưng không võng. | ước lượng |
| Điểm xa nhất | Độ giơ cánh tay so với thân | từ 110 độ trở lên | Tay vươn dài qua đầu. | ước lượng |

### Squat một chân có rings đỡ (`squat-vong`)

Theo nhóm **Squat**, trừ: cổ chân nâng khỏi sàn.

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Điểm thấp nhất | Cổ chân nâng khỏi sàn bên trái | −2 đến 2 cm | Gót chân trụ bám sàn. | ước lượng |
| Điểm thấp nhất | Độ gập gối bên phải | không quá 20 độ | Chân đưa ra trước duỗi thẳng. | ước lượng |

### Co gối khi treo xà (`co-goi-treo`)

Theo nhóm **Bài bụng khi treo xà**.

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Điểm cao nhất | Góc đùi với mặt đất | từ −5 độ trở lên | Gối lên ngang hông trở lên. | ước lượng |
| Điểm cao nhất | Độ gập gối | từ 70 độ trở lên | Gối gập. | ước lượng |

### Co gối xoay khi treo xà (`co-goi-xoay`)

Theo nhóm **Bài bụng khi treo xà**.

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Điểm cao nhất | Góc đùi với mặt đất | từ −10 độ trở lên | Gối lên ngang hông. | ước lượng |
| Điểm cao nhất | Độ vặn của thân | từ 8 độ trở lên | Xoay hông để siết sườn. | ước lượng |

### Nâng chân thẳng trên xà (`nang-chan-treo`)

Theo nhóm **Bài bụng khi treo xà**.

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Điểm cao nhất | Góc đùi với mặt đất | từ −12 độ trở lên | Chân lên ngang mặt đất. | ước lượng |
| Điểm cao nhất | Độ gập gối | không quá 20 độ | Chân thẳng. | ước lượng |

### Nâng mũi chân chạm xà (`cham-xa`)

Theo nhóm **Bài bụng khi treo xà**.

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Điểm cao nhất | Góc đùi với mặt đất | từ 40 độ trở lên | Mũi chân lên tới xà. | ước lượng |
| Điểm cao nhất | Độ gập gối | không quá 30 độ | Chân gần thẳng. | ước lượng |

### Front lever co gối (`front-lever-goi`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập khuỷu | không quá 15 độ | Tay khoá thẳng. | ước lượng |
| Giữ | Độ nghiêng của thân | 75 đến 105 độ | Lưng song song mặt đất. | ước lượng |
| Giữ | Độ gập háng | từ 80 độ trở lên | Gối co sát ngực. | ước lượng |

### Cuốn tạ tay trước (`cuon-ta`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Tay thẳng | Độ gập khuỷu | không quá 20 độ | Hạ hết tầm. | ước lượng |
| Cuốn hết | Độ gập khuỷu | từ 110 độ trở lên | Cuốn hết tầm. | ước lượng |
| Suốt bài | Góc cánh tay với mặt đất | không quá −60 độ | Cánh tay đứng yên sát sườn, chỉ cẳng tay chuyển động. | ước lượng |
| Suốt bài | Độ nghiêng của thân | không quá 8 độ | Không ngả lưng lấy đà. | ước lượng |

### Cuốn tạ kiểu búa (`cuon-bua`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Tay thẳng | Độ gập khuỷu | không quá 20 độ | Hạ hết tầm. | ước lượng |
| Cuốn hết | Độ gập khuỷu | từ 110 độ trở lên | Cuốn hết tầm. | ước lượng |
| Suốt bài | Góc cánh tay với mặt đất | không quá −60 độ | Cánh tay đứng yên sát sườn, chỉ cẳng tay chuyển động. | ước lượng |
| Suốt bài | Độ nghiêng của thân | không quá 8 độ | Không ngả lưng lấy đà. | ước lượng |

### Cuốn cổ tay (`cuon-co-tay`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Góc cẳng tay với mặt đất | không quá 25 độ | Cẳng tay đặt nằm trên đùi, chỉ cổ tay chuyển động. | ước lượng |
| Suốt bài | Độ gập khuỷu | 60 đến 125 độ | Góc khuỷu giữ nguyên. | ước lượng |

### Nâng tạ sang ngang (`nang-ngang`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Điểm cao nhất | Góc cánh tay với mặt đất | −15 đến 8 độ | Tay lên ngang vai thì dừng. | ước lượng |
| Suốt bài | Độ gập khuỷu | không quá 30 độ | Khuỷu hơi chùng. | ước lượng |
| Suốt bài | Độ nghiêng của thân | không quá 10 độ | Không lắc người. | ước lượng |

### Nâng tạ vai sau (`vai-sau-ta`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ nghiêng của thân | 55 đến 95 độ | Thân gập gần ngang, giữ yên. | ước lượng |
| Suốt bài | Độ gập của lưng | −20 đến 20 độ | Lưng thẳng. | [18] |
| Suốt bài | Độ gập khuỷu | không quá 35 độ | Khuỷu hơi chùng, giữ nguyên góc. | ước lượng |
| Điểm cao nhất | Góc cánh tay với mặt đất | −20 đến 15 độ | Tay mở tới ngang thân. | ước lượng |

### Nhún vai với tạ (`nhun-vai-ta`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập khuỷu | không quá 15 độ | Tay thẳng như dây treo, chỉ vai nhấc lên. | ước lượng |
| Suốt bài | Độ nghiêng của thân | không quá 8 độ | Đứng thẳng. | ước lượng |

### Kéo tạ một tay (`cheo-mot-tay`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ nghiêng của thân | 60 đến 95 độ | Lưng gần song song mặt đất. | [18] |
| Suốt bài | Độ gập của lưng | −20 đến 20 độ | Lưng giữ trung tính. | [18] |
| Tay thẳng | Độ gập khuỷu bên phải | không quá 15 độ | Duỗi hết tay ở dưới. | [18] |
| Kéo hết | Góc cánh tay với mặt đất bên phải | từ −10 độ trở lên | Khuỷu lên tới ngang lưng hoặc hơn. | [18] |
| Kéo hết | Khuỷu mở ra so với thân bên phải | không quá 40 độ | Khuỷu đi sát thân. | [18] |
| Suốt bài | Góc cẳng tay với mặt đất bên phải | từ 68 độ trở lên | Cẳng tay luôn thẳng đứng, chỉ khuỷu kéo lên. | ước lượng |
| Suốt bài | Độ gập khuỷu bên trái | không quá 15 độ | Tay chống thẳng. | ước lượng |

### Kéo tạ cúi người (`cheo-ta`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ nghiêng của thân | 50 đến 95 độ | Thân gập gần ngang và giữ yên. | [18] |
| Suốt bài | Độ gập của lưng | −20 đến 20 độ | Lưng giữ trung tính. | [18] |
| Tay thẳng | Độ gập khuỷu | không quá 15 độ | Duỗi hết tay ở dưới. | [18] |
| Kéo hết | Góc cánh tay với mặt đất | từ −15 độ trở lên | Khuỷu lên tới ngang lưng. | [18] |
| Suốt bài | Góc cẳng tay với mặt đất | từ 65 độ trở lên | Cẳng tay luôn gần thẳng đứng. | ước lượng |

### Kéo tạ trong thế tấm ván (`cheo-plank`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ lệch khỏi đường thẳng vai, hông, cổ chân | −15 đến 15 độ | Người là một đường thẳng, hông không xoay. | [16] |
| Kéo một tạ | Độ gập khuỷu bên làm chính | từ 80 độ trở lên | Khuỷu kéo lên ngang lưng. | [18] |
| Kéo một tạ | Độ gập khuỷu bên kia | không quá 15 độ | Tay chống thẳng. | ước lượng |
| Kéo một tạ | Góc cẳng tay với mặt đất bên kia | từ 75 độ trở lên | Tay chống vuông góc với mặt đất. | ước lượng |
| Suốt bài | Độ vặn của thân | không quá 12 độ | Thân không vặn. | ước lượng |

### Đẩy vai với tạ (`day-vai`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Tạ ngang vai | Góc cẳng tay với mặt đất | từ 75 độ trở lên | Cẳng tay vuông góc với mặt đất, khuỷu ngay dưới tạ. | ước lượng |
| Tay thẳng | Độ gập khuỷu | không quá 15 độ | Đẩy tới khi tay thẳng. | [14] |
| Tay thẳng | Góc cánh tay với mặt đất | từ 65 độ trở lên | Tạ ở trên đầu, tay gần thẳng đứng. | [14] |
| Suốt bài | Độ gập của lưng | −15 đến 15 độ | Không ưỡn lưng để đẩy. | ước lượng |

### Đẩy ngực nằm sàn (`ep-ta-san`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Bắp tay chạm sàn | Góc cẳng tay với mặt đất | từ 75 độ trở lên | Cẳng tay vuông góc với mặt đất, tạ ngay trên khuỷu. | ước lượng |
| Bắp tay chạm sàn | Khuỷu mở ra so với thân | không quá 75 độ | Khuỷu không bè ngang vai. | ước lượng |
| Tay thẳng | Độ gập khuỷu | không quá 15 độ | Đẩy tới khi tay thẳng. | ước lượng |
| Tay thẳng | Góc cẳng tay với mặt đất | từ 70 độ trở lên | Tạ ở ngay trên vai. | ước lượng |

### Duỗi tay sau nằm sàn (`duoi-tay-nam`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Góc cánh tay với mặt đất | từ 55 độ trở lên | Cánh tay đứng yên, gần thẳng đứng. | ước lượng |
| Gập khuỷu | Độ gập khuỷu | từ 85 độ trở lên | Tạ xuống cạnh tai. | ước lượng |
| Tay thẳng | Độ gập khuỷu | không quá 15 độ | Duỗi hết tay. | ước lượng |

### Duỗi tay sau qua đầu (`tay-sau-dau`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Góc cánh tay với mặt đất | từ 60 độ trở lên | Cánh tay sát tai, chỉ cẳng tay chuyển động. | ước lượng |
| Gập khuỷu | Độ gập khuỷu | từ 90 độ trở lên | Tạ xuống sau gáy. | ước lượng |
| Tay thẳng | Độ gập khuỷu | không quá 25 độ | Duỗi hết tay. | ước lượng |

### Kéo tạ qua đầu (`keo-qua-dau`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập khuỷu | 10 đến 45 độ | Khuỷu hơi chùng, giữ nguyên góc. | ước lượng |
| Tạ trên ngực | Góc cẳng tay với mặt đất | từ 55 độ trở lên | Tạ ở ngay trên ngực. | ước lượng |
| Tạ sau đầu | Góc cẳng tay với mặt đất | không quá 35 độ | Tay đưa ra sau tới gần ngang thân. | ước lượng |
| Suốt bài | Độ gập của lưng | −20 đến 20 độ | Lưng không ưỡn lên theo tạ. | ước lượng |

### Squat đẩy tạ qua đầu (`thruster`)

Theo nhóm **Squat**.

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Điểm thấp nhất | Góc cẳng tay với mặt đất | từ 65 độ trở lên | Khuỷu dưới tạ, cẳng tay gần thẳng đứng. | ước lượng |
| Tạ trên đầu | Độ gập khuỷu | không quá 15 độ | Khoá thẳng tay trên đầu. | [14] |
| Tạ trên đầu | Độ gập gối | không quá 20 độ | Hông và gối đã duỗi hết khi khoá tay. | ước lượng |

### Squat ôm tạ (`goblet`)

Theo nhóm **Squat**.

### Xách tạ đi bộ (`xach-ta`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập khuỷu | không quá 15 độ | Tay thẳng, tạ sát đùi. | ước lượng |
| Đang bước | Độ nghiêng của thân | không quá 8 độ | Thân thẳng đứng, không nghiêng. | ước lượng |

### Nghiêng sườn với tạ (`nghieng-suon`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập gối | không quá 15 độ | Hai chân đứng yên. | ước lượng |
| Suốt bài | Độ gập khuỷu bên phải | không quá 15 độ | Tay cầm tạ thẳng. | ước lượng |
| Nghiêng sâu nhất | Độ nghiêng của thân | 6 đến 30 độ | Chỉ nghiêng sang bên trong tầm sườn. | ước lượng |

### Gập hông với tạ (`rdl-ta`)

Theo nhóm **Gập hông**.

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Gập sâu nhất | Góc cẳng tay với mặt đất | từ 75 độ trở lên | Tay buông thẳng, tạ đi sát chân. | ước lượng |

### Gập hông một chân (`rdl-mot-chan`)

Theo nhóm **Gập hông**, trừ: độ gập gối; cổ chân nâng khỏi sàn.

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Gập sâu nhất | Độ gập gối bên trái | 8 đến 45 độ | Gối chân trụ hơi chùng. | [13] |
| Gập sâu nhất | Cổ chân nâng khỏi sàn bên trái | −2 đến 2 cm | Bàn chân trụ bám sàn. | ước lượng |
| Gập sâu nhất | Góc đùi với mặt đất bên phải | −20 đến 20 độ | Chân sau duỗi thẳng hàng với thân. | ước lượng |
| Gập sâu nhất | Độ gập gối bên phải | không quá 15 độ | Chân sau thẳng. | ước lượng |

### Vung tạ (`vung-ta`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập khuỷu | không quá 15 độ | Tay thẳng, chỉ là dây nối; lực đến từ hông. | ước lượng |
| Suốt bài | Độ gập của lưng | −20 đến 20 độ | Lưng thẳng. | [13] |
| Tạ ra sau | Độ nghiêng của thân | 45 đến 90 độ | Gập hông, không ngồi xuống. | [17] |
| Tạ ra sau | Độ gập gối | 15 đến 70 độ | Gối chùng vừa phải. | ước lượng |
| Đứng thẳng | Góc cánh tay với mặt đất | −15 đến 10 độ | Tạ lên ngang ngực. | [17] |
| Đứng thẳng | Độ lệch khỏi đường thẳng vai, hông, cổ chân | −15 đến 12 độ | Đứng thẳng hết hông. | [17] |

### Bước lùi khuỵu gối (`lunge`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Hai gối vuông góc | Độ gập gối bên làm chính | 75 đến 120 độ | Gối trước gập khoảng vuông góc. | [6] |
| Hai gối vuông góc | Góc đùi với mặt đất bên làm chính | từ −15 độ trở lên | Đùi trước gần ngang mặt đất. | [6] |
| Hai gối vuông góc | Cổ chân nâng khỏi sàn bên làm chính | −2 đến 2 cm | Bàn chân trước bám sàn. | [6] |
| Hai gối vuông góc | Gối vượt trước cổ chân bên làm chính | không quá 14 cm | Gối trước không vượt xa mũi chân. | [6] |
| Hai gối vuông góc | Độ nghiêng của thân | không quá 25 độ | Thân gần thẳng đứng. | [6] |
| Hai gối vuông góc | Độ gập gối bên kia | 70 đến 120 độ | Gối sau hạ sát sàn, gập khoảng vuông góc. | [6] |
| Đứng | Độ gập gối | không quá 25 độ | Đứng thẳng lại. | [12] |

### Bước lùi khuỵu gối với tạ (`lunge-ta`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Hai gối vuông góc | Độ gập gối bên làm chính | 75 đến 120 độ | Gối trước gập khoảng vuông góc. | [6] |
| Hai gối vuông góc | Góc đùi với mặt đất bên làm chính | từ −15 độ trở lên | Đùi trước gần ngang mặt đất. | [6] |
| Hai gối vuông góc | Cổ chân nâng khỏi sàn bên làm chính | −2 đến 2 cm | Bàn chân trước bám sàn. | [6] |
| Hai gối vuông góc | Gối vượt trước cổ chân bên làm chính | không quá 14 cm | Gối trước không vượt xa mũi chân. | [6] |
| Hai gối vuông góc | Độ nghiêng của thân | không quá 25 độ | Thân gần thẳng đứng. | [6] |
| Hai gối vuông góc | Độ gập gối bên kia | 70 đến 120 độ | Gối sau hạ sát sàn, gập khoảng vuông góc. | [6] |
| Đứng | Độ gập gối | không quá 25 độ | Đứng thẳng lại. | [12] |

### Khuỵu gối, chân sau trên ghế (`bulgarian-ta`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Điểm thấp nhất | Độ gập gối bên trái | 75 đến 125 độ | Gối trước gập khoảng vuông góc. | [6] |
| Điểm thấp nhất | Góc đùi với mặt đất bên trái | từ −15 độ trở lên | Đùi trước gần ngang mặt đất. | [6] |
| Điểm thấp nhất | Cổ chân nâng khỏi sàn bên trái | −2 đến 2 cm | Bàn chân trước bám sàn. | [6] |
| Điểm thấp nhất | Độ nghiêng của thân | không quá 35 độ | Thân hơi ngả, không đổ gập. | ước lượng |

### Xoay thân cầm tạ (`xoay-nga`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ nghiêng của thân | 20 đến 60 độ | Ngả thân ra sau và giữ yên. | ước lượng |
| Xoay hết | Độ vặn của thân | từ 15 độ trở lên | Xoay bằng thân, không chỉ đưa tay. | ước lượng |

### Squat tay không (`squat`)

Theo nhóm **Squat**.

### Squat bật nhảy (`nhay-squat`)

Theo nhóm **Squat**.

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Bật nhảy | Cổ chân nâng khỏi sàn | từ 10 cm trở lên | Bật khỏi sàn, chân duỗi. | ước lượng |

### Squat một chân (`squat-mot-chan`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Điểm thấp nhất | Góc đùi với mặt đất bên trái | từ −10 độ trở lên | Đùi chân trụ xuống tới ngang mặt đất. | [11] |
| Điểm thấp nhất | Cổ chân nâng khỏi sàn bên trái | −2 đến 2 cm | Gót chân trụ bám sàn. | ước lượng |
| Điểm thấp nhất | Độ gập gối bên phải | không quá 20 độ | Chân đưa ra trước duỗi thẳng. | ước lượng |

### Squat sang bên (`squat-ben`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Ngồi sang một bên | Góc đùi với mặt đất bên làm chính | từ −15 độ trở lên | Ngồi sâu trên chân gập. | [15] |
| Ngồi sang một bên | Độ gập gối bên kia | không quá 15 độ | Chân kia duỗi thẳng. | [15] |
| Ngồi sang một bên | Cổ chân nâng khỏi sàn bên làm chính | −2 đến 2 cm | Bàn chân bên gập áp sàn. | [15] |
| Ngồi sang một bên | Độ nghiêng của thân | không quá 45 độ | Ngực mở, thân không đổ. | [15] |

### Bước lên ghế (`buoc-len-ghe`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Đứng trên ghế | Độ gập gối bên trái | không quá 20 độ | Đứng thẳng hẳn trên ghế. | ước lượng |
| Suốt bài | Độ nghiêng của thân | không quá 40 độ | Thân hơi ngả, không gập. | ước lượng |

### Nhón gót (`nhon-got-dung`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Nhón cao nhất | Cổ chân nâng khỏi sàn | từ 5 cm trở lên | Cổ chân nâng ít nhất 5 cm (gót nâng khoảng 9 cm). | ước lượng |
| Suốt bài | Độ gập gối | không quá 20 độ | Gối thẳng, không nhún. | ước lượng |

### Ngồi tựa tường (`ngoi-tua-tuong`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Giữ | Độ gập gối | 80 đến 100 độ | Gối vuông góc. | ước lượng |
| Giữ | Góc đùi với mặt đất | −12 đến 12 độ | Đùi ngang mặt đất. | ước lượng |
| Giữ | Góc cẳng chân với mặt đất | từ 78 độ trở lên | Cẳng chân thẳng đứng. | ước lượng |
| Suốt bài | Độ nghiêng của thân | không quá 8 độ | Lưng áp tường. | ước lượng |

### Cầu mông (`cau-mong`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Hông cao nhất | Độ gập háng | không quá 15 độ | Hông mở hết, vai, hông, gối thẳng hàng. | ước lượng |
| Hông cao nhất | Góc cẳng chân với mặt đất | từ 70 độ trở lên | Cẳng chân thẳng đứng, gót dưới gối. | ước lượng |
| Hông cao nhất | Độ gập của lưng | −15 đến 15 độ | Không ưỡn thắt lưng. | ước lượng |

### Cầu mông một chân (`cau-mong-mot-chan`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Hông cao nhất | Độ gập háng bên trái | không quá 15 độ | Hông mở hết. | ước lượng |
| Hông cao nhất | Góc cẳng chân với mặt đất bên trái | từ 68 độ trở lên | Cẳng chân trụ thẳng đứng. | ước lượng |
| Hông cao nhất | Độ gập gối bên phải | không quá 20 độ | Chân kia duỗi thẳng. | ước lượng |
| Hông cao nhất | Độ gập của lưng | −15 đến 15 độ | Không ưỡn thắt lưng. | ước lượng |

### Plank khuỷu tay (`plank`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Giữ | Độ lệch khỏi đường thẳng vai, hông, cổ chân | −10 đến 10 độ | Một đường thẳng từ đầu tới gót. | [16] |
| Giữ | Góc cánh tay với mặt đất | không quá −72 độ | Khuỷu ngay dưới vai. | [16] |

### Plank nghiêng (`plank-nghieng`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Nâng hông | Độ lệch khỏi đường thẳng vai, hông, cổ chân | −12 đến 12 độ | Hông không gập, không ngả ra sau. | [16] |
| Nâng hông | Độ gập gối | không quá 15 độ | Chân thẳng. | ước lượng |

### Leo núi (`leo-nui`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập khuỷu | không quá 15 độ | Tay thẳng. | [16] |
| Suốt bài | Góc cẳng tay với mặt đất | từ 72 độ trở lên | Vai ở trên cổ tay. | [16] |
| Gối dưới ngực | Độ gập háng bên làm chính | từ 80 độ trở lên | Kéo gối lên dưới ngực. | ước lượng |
| Gối dưới ngực | Độ lệch khỏi đường thẳng vai, hông, cổ chân bên kia | −15 đến 25 độ | Chân kia thẳng với thân, mông không nhô. | [16] |

### Sâu đo (`sau-do`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Tấm ván | Độ lệch khỏi đường thẳng vai, hông, cổ chân | −12 đến 12 độ | Ra tới tấm ván thẳng người. | [16] |
| Tấm ván | Độ gập khuỷu | không quá 15 độ | Tay thẳng. | [16] |
| Tấm ván | Góc cẳng tay với mặt đất | từ 75 độ trở lên | Vai ở trên cổ tay. | [16] |
| Cúi chạm sàn | Độ gập gối | không quá 35 độ | Chân gần thẳng khi cúi. | ước lượng |

### Chim chó (`chim-cho`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Duỗi tay và chân đối diện | Góc đùi với mặt đất bên làm chính | −20 đến 20 độ | Chân duỗi ngang thân, không đá quá cao. | [4] |
| Duỗi tay và chân đối diện | Độ gập gối bên làm chính | không quá 20 độ | Chân duỗi thẳng. | ước lượng |
| Duỗi tay và chân đối diện | Độ gập khuỷu bên làm chính | không quá 15 độ | Tay chống thẳng. | ước lượng |
| Duỗi tay và chân đối diện | Độ gập của lưng | −15 đến 15 độ | Lưng phẳng, không võng. | [4] |

### Nâng tay chân nằm sấp (`sieu-nhan`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Nâng cao nhất | Độ gập gối | không quá 20 độ | Chân thẳng. | ước lượng |
| Nâng cao nhất | Góc đùi với mặt đất | từ 0 độ trở lên | Đùi nhấc khỏi sàn. | ước lượng |
| Nâng cao nhất | Độ gập của lưng | −45 đến −5 độ | Lưng ưỡn vừa phải. | ước lượng |

### Gập bụng (`gap-bung`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Cuộn vai lên | Độ gập của lưng | từ 15 độ trở lên | Cuộn cột sống, không nhấc cả lưng. | ước lượng |
| Cuộn vai lên | Độ nghiêng của thân | từ 55 độ trở lên | Thắt lưng vẫn sát sàn. | ước lượng |

### Nâng chân nằm ngửa (`nang-chan-nam`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Chân cao | Góc đùi với mặt đất | từ 70 độ trở lên | Chân lên gần thẳng đứng. | ước lượng |
| Suốt bài | Độ gập gối | không quá 20 độ | Chân thẳng. | ước lượng |
| Suốt bài | Độ gập của lưng | −10 đến 20 độ | Lưng ép sàn, không ưỡn. | ước lượng |

### Nằm rỗng người (`nam-rong`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Giữ hình lòng thuyền | Góc đùi với mặt đất | 5 đến 40 độ | Chân nhấc thấp khỏi sàn. | ước lượng |
| Giữ hình lòng thuyền | Độ gập gối | không quá 15 độ | Chân thẳng. | ước lượng |
| Giữ hình lòng thuyền | Độ gập của lưng | từ 5 độ trở lên | Lưng dưới ép sàn, thân hơi cuộn. | ước lượng |

### Duỗi tay chân khi nằm ngửa (`bo-lat`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Duỗi tay và chân đối diện | Độ gập gối bên làm chính | không quá 25 độ | Chân duỗi dài. | ước lượng |
| Duỗi tay và chân đối diện | Góc đùi với mặt đất bên làm chính | không quá 30 độ | Chân xuống gần sàn. | ước lượng |
| Duỗi tay và chân đối diện | Độ gập gối bên kia | từ 65 độ trở lên | Chân kia giữ gập. | ước lượng |
| Suốt bài | Độ gập của lưng | −10 đến 25 độ | Lưng dính sàn. | ước lượng |

### Gập bụng đạp xe (`dap-xe`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Xoay hết | Độ vặn của thân | từ 10 độ trở lên | Xoay cả vai về phía gối, không chỉ đưa khuỷu. | ước lượng |
| Xoay hết | Độ gập gối bên kia | không quá 30 độ | Chân kia duỗi dài. | ước lượng |
| Suốt bài | Độ gập của lưng | từ 5 độ trở lên | Vai luôn nhấc khỏi sàn. | ước lượng |

### Gập người chữ V (`gap-chu-v`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Chữ V | Góc đùi với mặt đất | từ 35 độ trở lên | Chân thẳng nhấc cao. | ước lượng |
| Suốt bài | Độ gập gối | không quá 20 độ | Chân thẳng. | ước lượng |
| Chữ V | Độ nghiêng của thân | 25 đến 60 độ | Thân nhấc lên gặp chân. | ước lượng |

### Lắc cổ tay quỳ (`af-co-tay`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập khuỷu | không quá 15 độ | Tay thẳng, chỉ cổ tay gập. | [19] |
| Suốt bài | Gối cách sàn | 4 đến 9 cm | Hai gối quỳ trên sàn suốt bài. | [19] |
| Suốt bài | Độ gập của lưng | −25 đến 25 độ | Lưng phẳng, không gù theo nhịp lắc. | ước lượng |

### Gấu giữ tĩnh (`af-gau-tinh`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Gối cách sàn | 6 đến 14 cm | Gối nhấc vừa khỏi sàn, không cao hơn. | [19] |
| Gối nhấc | Góc cẳng tay với mặt đất | từ 75 độ trở lên | Vai ngay trên cổ tay. | [19] |
| Gối nhấc | Độ nghiêng của thân | 70 đến 95 độ | Lưng ngang như mặt bàn. | [19] |
| Suốt bài | Độ gập của lưng | −25 đến 25 độ | Cột sống trung tính, không võng. | [19] |

### Cua giữ tĩnh (`af-cua-tinh`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Hông cách sàn | 8 đến 20 cm | Hông chỉ vừa rời sàn. | [19] |
| Hông nhấc | Độ gập khuỷu | không quá 30 độ | Tay chống thẳng. | [19] |
| Hông nhấc | Góc cẳng chân với mặt đất | từ 60 độ trở lên | Bàn chân dưới gối, cẳng chân gần dựng đứng. | ước lượng |

### Gấu lùi nạp lực (`af-gau-nap`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Hông lùi hết | Độ gập khuỷu | không quá 20 độ | Tay duỗi dài về trước. | [19] |
| Hông lùi hết | Độ gập gối | từ 110 độ trở lên | Hông lùi về sát gót. | [19] |
| Suốt bài | Gối cách sàn | 6 đến 24 cm | Gối thấp nhưng không chạm sàn. | [19] |
| Vai tới trước | Độ gập khuỷu | không quá 15 độ | Đẩy tới vẫn giữ tay thẳng. | [19] |
| Vai tới trước | Độ gập của lưng | từ 5 độ trở lên | Hông cuộn, lưng trên hơi tròn. | [19] |

### Sóng lưng gấu (`af-song-lung`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập khuỷu | không quá 20 độ | Tay thẳng suốt làn sóng. | [19] |
| Hông cao nhất | Độ gập gối | không quá 30 độ | Hông lên cao, gối duỗi. | [19] |
| Hông cao nhất | Độ nghiêng của thân | từ 120 độ trở lên | Hông là điểm cao nhất. | [19] |
| Lưng tròn | Độ gập của lưng | từ 20 độ trở lên | Cuộn hông và lưng trước khi hạ. | [19] |
| Ngực mở | Độ gập của lưng | không quá −10 độ | Hông hạ, ngực đi lên, lưng ưỡn đều. | [19] |
| Suốt bài | Gối cách sàn | từ 6 cm trở lên | Gối không chạm sàn. | [19] |

### Vượn vươn tay (`af-vuon-mo`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Cuộn người | Cổ chân nâng khỏi sàn | −2 đến 2 cm | Cả bàn chân áp sàn khi ngồi sâu. | [19] |
| Cuộn người | Góc đùi với mặt đất | từ 0 độ trở lên | Ngồi xổm sâu, hông thấp hơn gối. | [19] |
| Mở tay | Cổ tay cao hơn vai | −8 đến 8 cm | Hai tay dang ngang vai. | [19] |
| Mở tay | Độ nghiêng của thân | không quá 20 độ | Thân dựng thẳng khi mở. | [19] |
| Mở tay | Độ gập gối | từ 90 độ trở lên | Không đứng lên, hông vẫn thấp. | [19] |

### Cua vươn tay (`af-cua-vuon`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Cua | Hông cách sàn | 8 đến 20 cm | Bắt đầu và kết thúc ở thế cua, hông vừa rời sàn. | [19] |
| Vươn | Hông cách sàn | từ 38 cm trở lên | Đẩy hông lên cao trước khi vươn. | [19] |
| Vươn | Độ gập háng | không quá 45 độ | Hông mở, không gập lại. | ước lượng |
| Vươn | Độ gập khuỷu bên làm chính | 50 đến 115 độ | Tay vươn ôm quanh đầu, khuỷu khoảng 90 độ. | [19] |
| Vươn | Độ gập khuỷu bên kia | không quá 25 độ | Tay chống thẳng. | [19] |
| Vươn | Cổ chân nâng khỏi sàn | −2 đến 3 cm | Hai gót đạp xuống sàn. | [19] |

### Bọ cạp vươn chân (`af-bo-cap`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập khuỷu | không quá 20 độ | Hai tay thẳng, đẩy sàn. | [19] |
| Gối kéo vào | Độ gập háng bên làm chính | từ 95 độ trở lên | Kéo gối về phía cổ tay đối diện. | [19] |
| Chân lên cao | Góc đùi với mặt đất bên làm chính | từ 10 độ trở lên | Đùi nâng cao hơn hông. | [19] |
| Chân lên cao | Độ gập gối bên làm chính | 70 đến 110 độ | Gối gập khoảng 90 độ, cẳng chân chỉ lên trời. | [19] |
| Chân lên cao | Cổ chân nâng khỏi sàn bên kia | từ 3 cm trở lên | Chân trụ nhón gót cao. | [19] |

### Gấu vươn gối (`af-gau-vuon`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập khuỷu | không quá 20 độ | Hai tay thẳng. | [19] |
| Hông cao | Độ nghiêng của thân | từ 112 độ trở lên | Hông lên cao, thân thành dốc. | [19] |
| Hông cao | Cổ chân nâng khỏi sàn | từ 2 cm trở lên | Gót chân trụ cao. | [19] |

### Gấu bò (`af-gau-di`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Gối cách sàn | 6 đến 14 cm | Gối luôn sát sàn, không nhổm hông. | [19] |
| Suốt bài | Độ nghiêng của thân | 68 đến 95 độ | Lưng ngang, hông không lắc. | [19] |
| Suốt bài | Độ gập của lưng | −25 đến 25 độ | Cột sống trung tính. | [19] |

### Cua bò (`af-cua-di`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Hông cách sàn | 7 đến 20 cm | Hông vừa rời sàn, không chạm và không nhổm cao. | [19] |
| Suốt bài | Độ nghiêng của thân | không quá 65 độ | Ngực mở, mắt nhìn trước. | ước lượng |

### Vượn đi ngang (`af-vuon-ngang`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Vượn ngồi | Cổ chân nâng khỏi sàn | −2 đến 2 cm | Mỗi nhịp kết thúc với cả bàn chân áp sàn. | [19] |
| Vượn ngồi | Góc đùi với mặt đất | từ 0 độ trở lên | Ngồi sâu, hông thấp. | [19] |
| Suốt bài | Hông cách sàn | không quá 62 cm | Hông thấp suốt, không nhảy lên cao. | [19] |
| Chuyển người | Độ gập khuỷu | không quá 35 độ | Tay chống gần thẳng khi đỡ người. | [19] |

### Ếch bật tới (`af-ech`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Vượn ngồi | Góc đùi với mặt đất | từ 0 độ trở lên | Bắt đầu từ thế ngồi xổm sâu. | [19] |
| Suốt bài | Hông cách sàn | không quá 65 cm | Hông thấp, bật ra trước chứ không bật lên cao. | [19] |
| Hai tay đỡ người | Cổ tay cao hơn vai | không quá −38 cm | Vai ở trên bàn tay khi chân rời sàn. | [19] |

### Xoay người dưới (`af-xoay-duoi`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Gấu | Độ nghiêng của thân | từ 70 độ trở lên | Bắt đầu ở thế gấu, lưng ngang. | [19] |
| Gấu | Gối cách sàn | 6 đến 14 cm | Gối vừa rời sàn. | [19] |
| Cua | Hông cách sàn | 8 đến 24 cm | Kết thúc ở thế cua, hông vừa rời sàn. | [19] |
| Suốt bài | Hông cách sàn | không quá 60 cm | Xoay thấp, hông không nhổm cao. | [19] |

### Đá xuyên sang bên (`af-da-ngang`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Đá hết | Độ gập gối bên làm chính | không quá 20 độ | Chân đá duỗi thẳng. | [19] |
| Đá hết | Cổ chân nâng khỏi sàn bên làm chính | từ 4 cm trở lên | Chân đá không chạm sàn. | [19] |
| Đá hết | Cổ chân nâng khỏi sàn bên kia | −2 đến 3 cm | Gót chân trụ đã hạ xuống sàn. | [19] |
| Suốt bài | Hông cách sàn | không quá 60 cm | Hông ở lưng chừng, không nhổm cao. | [19] |

### Bước chân lên trước (`af-buoc-truoc`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Chân trước | Hai chân cách nhau theo chiều trước sau | từ 80 cm trở lên | Bước dài, bàn chân thay vào chỗ bàn tay. | [19] |
| Suốt bài | Gối cách sàn | từ 6 cm trở lên | Gối sau không quỳ xuống sàn. | [19] |
| Chân trước | Cổ chân nâng khỏi sàn | từ −2 cm trở lên | Chân trước đặt cả bàn. | ước lượng |

### Treo người chữ L (`treo-chu-l`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập khuỷu | không quá 25 độ | Tay luôn thẳng, không kéo người lên. | ước lượng |
| Giữ chữ L | Góc đùi với mặt đất | từ −12 độ trở lên | Chân lên ngang mặt đất. | [25] |
| Giữ chữ L | Độ gập gối | không quá 20 độ | Chân thẳng. | ước lượng |
| Giữ chữ L | Độ nghiêng của thân | không quá 25 độ | Thân gần thẳng đứng, không ngả nằm ra sau. | ước lượng |

### Nhún vai trên xà kép (`hit-xa-kep`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập khuỷu | không quá 20 độ | Khuỷu luôn khoá, chỉ bả vai chuyển động. | [32] |
| Suốt bài | Độ nghiêng của thân | không quá 12 độ | Thân thẳng đứng giữa hai tay. | ước lượng |
| Ấn vai xuống | Góc cẳng tay với mặt đất | từ 75 độ trở lên | Tay thẳng đứng, vai ở ngay trên bàn tay. | ước lượng |

### Nâng chân thẳng trên xà kép (`nang-chan-xa-kep`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập khuỷu | không quá 15 độ | Tay khoá thẳng suốt động tác. | ước lượng |
| Chân ngang hông | Góc đùi với mặt đất | từ −10 độ trở lên | Chân lên ngang hông. | [25] |
| Chân ngang hông | Độ gập gối | không quá 15 độ | Chân thẳng. | [25] |
| Suốt bài | Độ nghiêng của thân | không quá 20 độ | Thân thẳng, không ngả ra sau. | ước lượng |

### Kéo người giữa hai xà kép (`keo-xa-kep`)

Theo nhóm **Kéo người dưới xà hoặc vòng**.

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Kéo hết | Độ gập khuỷu | từ 75 độ trở lên | Kéo tới khi ngực gần ngang xà. | [10] |

### Nâng tạ ra trước (`nang-truoc-ta`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Điểm cao nhất | Góc cánh tay với mặt đất | −15 đến 8 độ | Tay lên ngang vai thì dừng. | [24] |
| Suốt bài | Độ gập khuỷu | không quá 25 độ | Tay gần thẳng. | [24] |
| Suốt bài | Độ nghiêng của thân | không quá 10 độ | Không ngả người lấy đà. | ước lượng |

### Chống đẩy đổ vai trước (`chong-day-gia-planche`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ lệch khỏi đường thẳng vai, hông, cổ chân | −12 đến 12 độ | Người thẳng từ vai tới gót. | [26] |
| Tay thẳng | Độ gập khuỷu | không quá 15 độ | Đẩy hết tầm, tay thẳng. | ước lượng |
| Tay thẳng | Bàn tay cách vai theo chiều ngang | từ 12 cm trở lên | Vai đổ ra trước bàn tay. | [26] |
| Điểm thấp nhất | Ngực cách sàn | không quá 13 cm | Ngực xuống sát sàn. | [7] |
| Điểm thấp nhất | Khuỷu mở ra so với thân | không quá 60 độ | Khuỷu không bè ngang. | [26] |

### Chống đẩy lặn (`chong-day-lan`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Chữ V ngược | Hông cách sàn | từ 62 cm trở lên | Hông là điểm cao nhất. | [27] |
| Chữ V ngược | Độ nghiêng của thân | từ 115 độ trở lên | Lưng và tay một đường dốc xuống. | [27] |
| Lặn sát sàn | Ngực cách sàn | không quá 15 cm | Ngực lướt sát sàn. | [27] |
| Ngẩng ngực | Độ gập khuỷu | không quá 28 độ | Kết thúc với tay gần thẳng, ngực mở. | [27] |
| Suốt bài | Độ gập gối | không quá 30 độ | Chân gần thẳng suốt bài, gối không chạm sàn. | ước lượng |

### Plank chạm vai (`plank-cham-vai`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ lệch khỏi đường thẳng vai, hông, cổ chân | −14 đến 14 độ | Hông ngang vai, không nhô, không võng. | [29] |
| Suốt bài | Độ vặn của thân | không quá 12 độ | Hông không xoay theo tay. | [29] |
| Chạm vai | Độ gập khuỷu bên làm chính | từ 90 độ trở lên | Bàn tay chạm tới vai bên kia. | [29] |
| Chạm vai | Độ gập khuỷu bên kia | không quá 15 độ | Tay chống thẳng, ngay dưới vai. | [29] |

### Plank ngửa (`plank-ngua`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Giữ | Độ lệch khỏi đường thẳng vai, hông, cổ chân | −12 đến 12 độ | Người thẳng từ vai tới gót. | [28] |
| Giữ | Độ gập khuỷu | không quá 15 độ | Tay thẳng. | [28] |
| Giữ | Độ gập gối | không quá 12 độ | Chân thẳng. | [28] |

### Nằm nghiêng nâng chân dưới (`nang-dui-trong`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Chân cao nhất | Góc đùi với mặt đất bên trái | từ 10 độ trở lên | Chân dưới nhấc hẳn khỏi sàn. | [31] |
| Suốt bài | Độ gập gối bên trái | không quá 12 độ | Chân dưới thẳng. | [31] |
| Suốt bài | Độ nghiêng của thân | 78 đến 100 độ | Nằm nghiêng yên, thân không ngả. | [31] |

### Squat chân rộng (`squat-sumo`)

Theo nhóm **Squat**.

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Điểm thấp nhất | Độ nghiêng của thân | không quá 35 độ | Thân đứng thẳng hơn squat thường. | [21] |

### Bước lùi chéo chân (`lunge-cheo`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Điểm thấp nhất | Độ gập gối bên làm chính | 75 đến 125 độ | Gối trước gập khoảng vuông góc. | ước lượng |
| Điểm thấp nhất | Cổ chân nâng khỏi sàn bên làm chính | −2 đến 2 cm | Bàn chân trước bám sàn. | [22] |
| Điểm thấp nhất | Độ nghiêng của thân | không quá 30 độ | Thân thẳng. | [22] |
| Điểm thấp nhất | Độ gập gối bên kia | 65 đến 130 độ | Gối sau hạ gần sàn. | [22] |
| Đứng | Độ gập gối | không quá 25 độ | Đứng thẳng lại. | ước lượng |

### Bật đổi chân (`lunge-nhay`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Khuỵu gối | Độ gập gối bên làm chính | 70 đến 120 độ | Gối trước gập khoảng vuông góc. | [23] |
| Khuỵu gối | Góc đùi với mặt đất bên làm chính | từ −20 độ trở lên | Đùi trước gần ngang mặt đất. | ước lượng |
| Khuỵu gối | Gối cách sàn bên kia | từ 6 cm trở lên | Gối sau không đập xuống sàn. | [23] |
| Trên không | Cổ chân nâng khỏi sàn | từ 10 cm trở lên | Cả hai chân rời sàn. | [23] |
| Suốt bài | Độ nghiêng của thân | không quá 25 độ | Thân thẳng. | [23] |

### Gập hông tay không (`gap-hong`)

Theo nhóm **Gập hông**.

### Quỳ hạ người chậm (`ha-dui-sau`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập háng | không quá 20 độ | Hông mở thẳng, không đẩy mông ra sau. | [20] |
| Sát sàn | Độ nghiêng của thân | từ 65 độ trở lên | Hạ tới gần sàn mới dùng tay đỡ. | [20] |

### Cầu mông bước gót (`cau-mong-buoc`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Cầu mông | Độ gập của lưng | −15 đến 15 độ | Không ưỡn thắt lưng. | ước lượng |
| Cầu mông | Độ gập háng | không quá 25 độ | Hông mở. | [30] |
| Cầu mông | Hông cách sàn | từ 28 cm trở lên | Hông cao trước khi bước. | [30] |

### Nhón gót một chân (`nhon-got-mot-chan`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Nhón cao nhất | Cổ chân nâng khỏi sàn bên trái | từ 5 cm trở lên | Cổ chân nâng ít nhất 5 cm. | ước lượng |
| Suốt bài | Độ gập gối bên trái | không quá 20 độ | Gối chân trụ thẳng. | ước lượng |
| Suốt bài | Cổ chân nâng khỏi sàn bên phải | từ 10 cm trở lên | Chân kia không chạm sàn. | ước lượng |

### Gấu lớn (`af-gau-lon`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt đường đi | Hông cách sàn | từ 55 cm trở lên | Hông cao suốt đường đi. | [33] |
| Suốt bài | Cổ chân nâng khỏi sàn | từ 2 cm trở lên | Gót nhấc cao. | [33] |

### Báo rình (`af-bao`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Hông cách sàn | không quá 58 cm | Người thấp suốt đường đi. | [33] |
| Suốt bài | Gối cách sàn | 6 đến 22 cm | Gối gần sàn mà không chạm. | [33] |
| Thấp nhất | Độ gập khuỷu | từ 30 độ trở lên | Khuỷu gập, người hạ thấp. | [33] |

### Gấu đi ngang (`af-gau-ngang`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Gối cách sàn | 6 đến 20 cm | Gối sát sàn mà không chạm. | [19] |
| Gấu | Độ gập khuỷu | không quá 30 độ | Tay chống gần thẳng. | [19] |
| Suốt bài | Độ nghiêng của thân | 75 đến 105 độ | Lưng phẳng, hông không nhổm. | [19] |

### Vượn bật tới (`af-vuon-tien`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Hông cách sàn | không quá 75 cm | Hông thấp khi bật. | [19] |
| Tay chống | Độ gập khuỷu | không quá 35 độ | Tay thẳng khi đỡ người. | [19] |
| Suốt bài | Độ gập gối | từ 60 độ trở lên | Chân luôn co, gối gần ngực. | [19] |

### Xoay chạm nhanh (`af-cham-xoay`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Gấu | Độ nghiêng của thân | từ 70 độ trở lên | Bắt đầu ở thế gấu, lưng ngang. | [19] |
| Gấu | Gối cách sàn | 6 đến 14 cm | Gối vừa rời sàn. | [19] |
| Chạm sàn | Hông cách sàn | 8 đến 30 cm | Hông thấp khi chạm. | [19] |
| Suốt bài | Hông cách sàn | không quá 60 cm | Xoay thấp, hông không nhổm cao. | [19] |

### Bước xuyên chân (`af-buoc-xuyen`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Hông cách sàn | không quá 62 cm | Hông thấp suốt động tác. | ước lượng |
| Suốt bài | Cổ chân nâng khỏi sàn | từ −3 cm trở lên | Bàn chân lướt trên sàn, không lún. | [19] |

### Đá trước (`af-da-truoc`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Hông cách sàn | không quá 65 cm | Hông thấp suốt động tác. | ước lượng |
| Suốt bài | Cổ chân nâng khỏi sàn | từ −3 cm trở lên | Bàn chân lướt trên sàn, không lún. | [19] |

### Nâng gối tại chỗ (`kd-nang-goi`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Gối cao nhất | Góc đùi với mặt đất bên làm chính | từ −15 độ trở lên | Gối lên gần ngang hông. | [34] |
| Suốt bài | Độ nghiêng của thân | không quá 10 độ | Thân thẳng, không ngả ra sau. | ước lượng |

### Nhảy dang tay chân (`kd-nhay-dang`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Tay cao nhất | Độ giơ cánh tay so với thân | từ 140 độ trở lên | Tay lên qua đầu. | [38] |
| Tay cao nhất | Độ gập gối | 10 đến 45 độ | Gối mềm khi chạm đất. | ước lượng |
| Suốt bài | Độ nghiêng của thân | không quá 10 độ | Thân thẳng. | ước lượng |

### Xoay vòng cánh tay (`kd-vong-tay`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Tay cao nhất | Độ giơ cánh tay so với thân | từ 155 độ trở lên | Vòng đi hết tầm, tay sát tai. | [35] |
| Suốt bài | Độ gập khuỷu | không quá 15 độ | Tay thẳng. | ước lượng |
| Suốt bài | Độ nghiêng của thân | không quá 10 độ | Lưng yên, chỉ tay chuyển động. | ước lượng |

### Vung tay mở ngực (`kd-dang-tay`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Hai tay mở | Độ giơ cánh tay so với thân | 75 đến 100 độ | Tay mở ngang vai. | [35] |
| Suốt bài | Độ giơ cánh tay so với thân | 65 đến 100 độ | Tay giữ gần ngang vai khi vung chéo. | [35] |
| Suốt bài | Độ nghiêng của thân | không quá 15 độ | Thân không ngả theo tay. | ước lượng |

### Xoay hông (`kd-xoay-hong`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ nghiêng của thân | không quá 12 độ | Vai gần như đứng yên, hông vẽ vòng. | [35] |
| Suốt bài | Độ gập gối | 5 đến 45 độ | Gối mềm, không khoá. | ước lượng |

### Vung chân trước sau (`kd-vung-chan`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Chân ra trước | Độ gập háng bên làm chính | từ 40 độ trở lên | Chân vung ra trước từ khớp háng. | [35] |
| Chân ra sau | Độ gập háng bên làm chính | không quá −5 độ | Chân đưa ra sau thân. | [35] |
| Suốt bài | Độ gập của lưng | −10 đến 10 độ | Lưng yên, không cong theo chân. | ước lượng |

### Đẩy gối qua mũi chân (`kd-co-chan`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Gối tới trước | Gối vượt trước cổ chân | từ 12 cm trở lên | Gối đi qua phía trên mũi chân. | [39] |
| Gối tới trước | Cổ chân nâng khỏi sàn | không quá 7 cm | Gót chân trước không nhấc, gót chân sau chỉ nhấc nhẹ. | [39] |

### Mèo bò (`kd-meo-bo`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Cong lưng | Độ gập của lưng | từ 35 độ trở lên | Cả lưng cong lên. | [35] |
| Võng lưng | Độ gập của lưng | không quá −15 độ | Lưng võng nhẹ, ngực mở. | [35] |
| Suốt bài | Bàn tay cách vai theo chiều ngang | không quá 8 cm | Tay luôn ở dưới vai. | ước lượng |
| Suốt bài | Độ gập khuỷu | không quá 15 độ | Tay thẳng. | ước lượng |

### Quỳ xoay ngực (`kd-xoay-nguc`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Ngực mở nhất | Độ vặn của thân | từ 30 độ trở lên | Ngực xoay khỏi hông. | [40] |
| Suốt bài | Hông cách sàn | 45 đến 60 cm | Hông ở trên gối, không trôi. | ước lượng |

### Chống đẩy bả vai (`kd-ba-vai`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập khuỷu | không quá 18 độ | Khuỷu thẳng, chỉ bả vai chuyển động. | [42] |
| Suốt bài | Độ lệch khỏi đường thẳng vai, hông, cổ chân | −10 đến 12 độ | Người thẳng từ vai tới cổ chân. | [42] |

### Bước dài xoay ngực (`kd-lunge-xoay`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Ngực mở nhất | Độ vặn của thân | từ 35 độ trở lên | Ngực xoay về phía chân trước. | [41] |
| Ngực mở nhất | Hai chân cách nhau theo chiều trước sau | từ 90 cm trở lên | Bước dài, hai chân cách xa nhau. | [41] |

### Nghiêng cổ (`gc-co`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ nghiêng của thân | không quá 6 độ | Thân thẳng, chỉ đầu nghiêng. | [36] |
| Suốt bài | Độ giơ cánh tay so với thân | không quá 20 độ | Hai tay buông, vai thả. | ước lượng |

### Giãn ngực ở khung cửa (`gc-nguc-cua`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập khuỷu | 75 đến 100 độ | Khuỷu gập vuông. | [43] |
| Suốt bài | Độ giơ cánh tay so với thân | 75 đến 98 độ | Khuỷu ngang vai. | [43] |
| Ngực đưa tới | Độ nghiêng của thân | không quá 8 độ | Người thẳng, không ưỡn. | ước lượng |

### Kéo tay chéo ngực (`gc-vai-cheo`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Tay qua ngực | Độ giơ cánh tay so với thân bên làm chính | 60 đến 95 độ | Tay ngang ngực, thấp hơn vai một chút. | [36] |
| Suốt bài | Độ vặn của thân | không quá 8 độ | Ngực hướng trước, không xoay theo. | ước lượng |

### Kéo khuỷu sau đầu (`gc-tay-sau`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Khuỷu gập nhất | Độ gập khuỷu bên làm chính | từ 130 độ trở lên | Tay gập, bàn tay ở lưng trên. | [44] |
| Khuỷu gập nhất | Góc cánh tay với mặt đất bên làm chính | từ 55 độ trở lên | Khuỷu chỉ lên trần. | [44] |
| Suốt bài | Độ nghiêng của thân | không quá 8 độ | Lưng thẳng. | ước lượng |

### Giãn mặt trong cẳng tay (`gc-cang-tay`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Tay đưa ra trước | Độ giơ cánh tay so với thân bên làm chính | 40 đến 95 độ | Tay đưa ra trước người. | [45] |
| Suốt bài | Độ nghiêng của thân | không quá 12 độ | Thân thẳng. | ước lượng |

### Kéo gót về mông (`gc-dui-truoc`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Gối gập nhất | Độ gập gối bên làm chính | từ 130 độ trở lên | Gót về gần mông. | [37] |
| Gối gập nhất | Độ gập háng bên làm chính | không quá 10 độ | Đùi thẳng xuống, hai gối gần nhau. | [37] |
| Suốt bài | Độ nghiêng của thân | không quá 10 độ | Không đổ người. | ước lượng |

### Giãn bắp chân ở tường (`gc-bap-chan`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Chân sau duỗi nhất | Độ gập gối bên làm chính | không quá 12 độ | Gối sau thẳng. | [37] |
| Chân sau duỗi nhất | Cổ chân nâng khỏi sàn bên làm chính | không quá 1,5 cm | Gót sau áp sàn. | [37] |
| Suốt bài | Độ nghiêng của thân | không quá 18 độ | Người thẳng, không gập ở hông. | ước lượng |

### Quỳ đẩy hông tới trước (`gc-gap-hong`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Hông đưa tới nhất | Độ gập háng bên làm chính | không quá −10 độ | Háng chân sau mở. | [48] |
| Suốt bài | Độ nghiêng của thân | không quá 15 độ | Thân thẳng đứng. | [48] |

### Tư thế em bé (`gc-em-be`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Gập người | Độ nghiêng của thân | từ 75 độ trở lên | Ngực hạ về phía đùi. | [46] |
| Suốt bài | Hông cách sàn | không quá 32 cm | Mông giữ gần gót. | [46] |
| Gập người | Độ giơ cánh tay so với thân | từ 120 độ trở lên | Hai tay vươn ra trước. | [46] |

### Rắn hổ mang (`gc-ran-ho-mang`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Hông cách sàn | không quá 14 cm | Hông áp sàn. | [47] |
| Ngực cao nhất | Ngực cách sàn | từ 8 cm trở lên | Ngực rời sàn. | [47] |

### Ngồi gập một chân (`gc-dui-sau`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Gập người | Độ nghiêng của thân | từ 20 độ trở lên | Gập người ra trước từ hông. | [49] |
| Một chân co | Độ gập gối bên kia | không quá 20 độ | Chân đang giãn gần thẳng. | [49] |

### Con bướm (`gc-buom`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập gối | từ 100 độ trở lên | Hai gối gập, bàn chân gần người. | [36] |
| Nghiêng người | Độ nghiêng của thân | từ 15 độ trở lên | Nghiêng người từ hông. | ước lượng |

### Thế số 4 nằm ngửa (`gc-mong`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Chân kéo về ngực | Độ gập háng bên kia | từ 85 độ trở lên | Đùi được kéo về phía ngực. | [50] |
| Suốt bài | Đầu cách sàn | không quá 6 cm | Đầu nằm trên sàn. | [50] |

### Nằm vặn lưng (`gc-xoay-lung`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Vặn nhiều nhất | Độ vặn của thân | từ 30 độ trở lên | Hai gối thả sang bên. | [51] |
| Suốt bài | Ngực cách sàn | không quá 5 cm | Hai vai và lưng trên áp sàn. | [51] |
| Suốt bài | Độ gập gối | 75 đến 110 độ | Gối gập khoảng vuông góc. | ước lượng |

### Plank Copenhagen gập gối (`copenhagen-goi`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Góc cánh tay với mặt đất bên trái | không quá −72 độ | Khuỷu ở ngay dưới vai. | [52] |
| Chân dưới nâng cao nhất | Độ nghiêng của thân | 80 đến 100 độ | Thân nằm ngang, hông không rơi. | [52] |
| Chân dưới nâng cao nhất | Độ vặn của thân | không quá 8 độ | Ngực và hông cùng hướng. | [52] |
| Chân dưới nâng cao nhất | Độ gập háng | không quá 15 độ | Hông mở thẳng, không gập. | [52] |
| Suốt bài | Độ gập gối | 80 đến 105 độ | Gối gập khoảng vuông góc. | ước lượng |

### Plank Copenhagen (`copenhagen`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Góc cánh tay với mặt đất bên trái | không quá −72 độ | Khuỷu ở ngay dưới vai. | [53] |
| Chân dưới nâng cao nhất | Độ nghiêng của thân | 80 đến 100 độ | Thân nằm ngang, hông không rơi. | [53] |
| Chân dưới nâng cao nhất | Độ lệch khỏi đường thẳng vai, hông, cổ chân | −12 đến 12 độ | Người thẳng từ vai tới cổ chân. | [52] |
| Chân dưới nâng cao nhất | Độ gập gối | không quá 15 độ | Hai chân thẳng. | [53] |
| Chân dưới nâng cao nhất | Cổ chân nâng khỏi sàn bên trái | từ 15 cm trở lên | Chân dưới rời sàn, nâng về phía chân trên. | [53] |

### Nhón gót khi ngồi (`nhon-got-ngoi`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập gối | 75 đến 100 độ | Gối gập khoảng vuông góc. | [54] |
| Nhón cao nhất | Cổ chân nâng khỏi sàn | từ 4 cm trở lên | Cổ chân nâng ít nhất 4 cm. | ước lượng |
| Gót chạm sàn | Cổ chân nâng khỏi sàn | không quá 1,5 cm | Gót hạ hết xuống sàn. | [54] |
| Suốt bài | Độ nghiêng của thân | không quá 12 độ | Ngồi thẳng lưng. | ước lượng |

### Nảy cổ chân (`nhay-nhon`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập gối | không quá 30 độ | Gối hơi mềm, không nhún. | [55] |
| Suốt bài | Độ nghiêng của thân | không quá 10 độ | Thân thẳng, vai không đổ ra trước. | [55] |
| Cao nhất | Cổ chân nâng khỏi sàn | từ 8 cm trở lên | Hai chân rời sàn. | [55] |

### Nhấc mũi chân tựa tường (`nhac-mui-chan`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập gối | không quá 15 độ | Chân thẳng, chỉ cổ chân chuyển động. | ước lượng |
| Suốt bài | Độ nghiêng của thân | không quá 8 độ | Lưng tựa tường. | [56] |
| Suốt bài | Cổ chân nâng khỏi sàn | không quá 3 cm | Gót luôn tì sàn. | [56] |

### Đứng một chân (`dung-mot-chan`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Chân trái nhấc | Cổ chân nâng khỏi sàn bên trái | từ 10 cm trở lên | Chân nhấc hẳn khỏi sàn. | [57] |
| Chân trái nhấc | Độ gập gối bên phải | không quá 15 độ | Gối chân trụ thẳng. | [57] |
| Chân phải nhấc | Cổ chân nâng khỏi sàn bên phải | từ 10 cm trở lên | Chân nhấc hẳn khỏi sàn. | [57] |
| Chân phải nhấc | Độ gập gối bên trái | không quá 15 độ | Gối chân trụ thẳng. | [57] |
| Suốt bài | Độ nghiêng của thân | không quá 8 độ | Người thẳng. | ước lượng |

### Nâng chân khi nằm sấp trên ghế (`nang-chan-sap`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Chân thấp nhất | Độ gập háng | từ 20 độ trở lên | Chân buông thấp hơn hông. | [58] |
| Chân cao nhất | Góc đùi với mặt đất | −3 đến 18 độ | Chân lên ngang hông hoặc cao hơn một chút. | [58] |
| Suốt bài | Độ gập gối | không quá 15 độ | Chân thẳng. | [58] |
| Suốt bài | Độ gập của lưng | −12 đến 12 độ | Lưng gần như đứng yên, chỉ khớp háng chuyển động. | [58] |

### Nâng ngực khi nằm sấp (`nang-nguc-sap`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Ngực cao nhất | Ngực cách sàn | từ 5 cm trở lên | Ngực rời sàn. | [59] |
| Suốt bài | Hông cách sàn | không quá 14 cm | Hông áp sàn. | [59] |
| Suốt bài | Cổ chân nâng khỏi sàn | không quá 8 cm | Chân áp sàn. | [59] |
| Ngực cao nhất | Độ gập của lưng | −40 đến −10 độ | Lưng ưỡn vừa phải. | ước lượng |

### Squat tôm (`squat-tom`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Điểm thấp nhất | Gối cách sàn bên phải | 4,5 đến 10 cm | Gối sau chạm rất nhẹ hoặc sát sàn. | [60] |
| Điểm thấp nhất | Cổ chân nâng khỏi sàn bên trái | −2 đến 2 cm | Gót chân trụ bám sàn. | ước lượng |
| Suốt bài | Cổ chân nâng khỏi sàn bên phải | từ 2 cm trở lên | Bàn chân sau không tì sàn. | ước lượng |
| Điểm thấp nhất | Góc đùi với mặt đất bên trái | không quá 10 độ | Đùi chân trụ xuống gần ngang mặt đất. | ước lượng |

### Muscle-up trên xà (`muscle-up-xa`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Treo | Độ gập khuỷu | không quá 20 độ | Bắt đầu từ treo thẳng tay, không lấy đà. | [61] |
| Khuỷu gập nhiều nhất | Cằm cao hơn chỗ nắm | từ 5 cm trở lên | Kéo cao tới ngang ngực rồi mới lật tay. | [61] |
| Chống thẳng tay | Độ gập khuỷu | không quá 12 độ | Đẩy hết, khoá khuỷu ở trên. | [61] |
| Chống thẳng tay | Cổ tay cao hơn vai | không quá −45 cm | Vai ở trên bàn tay, xa khỏi tai. | ước lượng |
| Chống thẳng tay | Độ nghiêng của thân | không quá 18 độ | Người đứng thẳng ở trên. | ước lượng |

### Muscle-up trên rings (`muscle-up-vong`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Treo | Độ gập khuỷu | không quá 20 độ | Bắt đầu từ treo thẳng tay, không lấy đà. | [62] |
| Khuỷu gập nhiều nhất | Cằm cao hơn chỗ nắm | từ 5 cm trở lên | Kéo cao tới ngang ngực rồi mới lật tay. | [62] |
| Chống thẳng tay | Độ gập khuỷu | không quá 12 độ | Đẩy hết, khoá khuỷu ở trên. | [62] |
| Chống thẳng tay | Cổ tay cao hơn vai | không quá −45 cm | Vai ở trên bàn tay, xa khỏi tai. | ước lượng |
| Chống thẳng tay | Độ nghiêng của thân | không quá 18 độ | Người đứng thẳng ở trên. | ước lượng |

### Front lever duỗi một chân (`front-lever-mot-chan`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập khuỷu | không quá 15 độ | Tay khoá thẳng suốt động tác. | [63] |
| Một chân duỗi | Độ nghiêng của thân | 75 đến 102 độ | Lưng song song mặt đất. | [63] |

### Front lever (`front-lever`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập khuỷu | không quá 15 độ | Tay khoá thẳng suốt động tác. | [63] |
| Giữ | Độ nghiêng của thân | 80 đến 100 độ | Lưng song song mặt đất. | [63] |
| Giữ | Độ lệch khỏi đường thẳng vai, hông, cổ chân | −10 đến 10 độ | Vai, hông và chân một hàng. | [63] |
| Giữ | Độ gập gối | không quá 10 độ | Hai chân thẳng. | [64] |

### Back lever co gối (`back-lever-goi`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập khuỷu | không quá 15 độ | Tay khoá thẳng suốt động tác. | [63] |
| Giữ | Độ nghiêng của thân | 78 đến 100 độ | Lưng song song mặt đất. | [63] |
| Giữ | Độ gập háng | từ 75 độ trở lên | Gối co dưới bụng. | [64] |

### Back lever (`back-lever`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập khuỷu | không quá 15 độ | Tay khoá thẳng suốt động tác. | [63] |
| Giữ | Độ nghiêng của thân | 80 đến 100 độ | Thân song song mặt đất. | [63] |
| Giữ | Độ lệch khỏi đường thẳng vai, hông, cổ chân | −12 đến 10 độ | Vai, hông và chân một hàng. | [63] |
| Giữ | Độ gập gối | không quá 10 độ | Hai chân thẳng. | [64] |

### Planche co gối (`planche-goi`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Giữ | Độ gập khuỷu | không quá 15 độ | Tay khoá thẳng. | [65] |
| Giữ | Độ nghiêng của thân | 80 đến 102 độ | Hông ngang vai. | [65] |
| Giữ | Bàn tay cách vai theo chiều ngang | từ 15 cm trở lên | Vai đổ ra trước cổ tay. | [65] |
| Giữ | Cổ chân nâng khỏi sàn | từ 5 cm trở lên | Hai chân rời sàn. | [65] |

### Planche dang chân (`planche-mo-chan`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Giữ | Độ gập khuỷu | không quá 15 độ | Tay khoá thẳng. | [65] |
| Giữ | Độ nghiêng của thân | 80 đến 105 độ | Thân song song mặt đất. | [65] |
| Giữ | Góc đùi với mặt đất | −12 đến 12 độ | Chân ngang tầm hông. | [64] |
| Giữ | Bàn tay cách vai theo chiều ngang | từ 30 cm trở lên | Vai đổ xa ra trước cổ tay. | [65] |
| Giữ | Độ gập gối | không quá 10 độ | Hai chân thẳng. | [64] |

### Planche (`planche`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Giữ | Độ gập khuỷu | không quá 15 độ | Tay khoá thẳng. | [65] |
| Giữ | Độ nghiêng của thân | 80 đến 105 độ | Thân song song mặt đất. | [65] |
| Giữ | Độ lệch khỏi đường thẳng vai, hông, cổ chân | −12 đến 12 độ | Vai, hông và chân một hàng. | [65] |
| Giữ | Bàn tay cách vai theo chiều ngang | từ 30 cm trở lên | Vai đổ xa ra trước cổ tay. | [65] |
| Giữ | Độ gập gối | không quá 10 độ | Hai chân thẳng. | [64] |

### Cờ người co gối (`co-nguoi-goi`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập khuỷu | không quá 15 độ | Tay khoá thẳng suốt động tác. | [66] |
| Giữ | Độ nghiêng của thân | 80 đến 100 độ | Thân nằm ngang. | [66] |
| Giữ | Độ vặn của thân | không quá 10 độ | Ngực và hông cùng nhìn ra trước. | [66] |
| Giữ | Độ gập háng | từ 75 độ trở lên | Hai gối co trước bụng. | [66] |

### Cờ người (`co-nguoi`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập khuỷu | không quá 15 độ | Tay khoá thẳng suốt động tác. | [66] |
| Giữ | Độ nghiêng của thân | 80 đến 100 độ | Thân nằm ngang. | [66] |
| Giữ | Độ vặn của thân | không quá 10 độ | Ngực và hông cùng nhìn ra trước. | [66] |
| Giữ | Độ lệch khỏi đường thẳng vai, hông, cổ chân | −12 đến 12 độ | Vai, hông và chân một hàng. | [66] |
| Giữ | Độ gập gối | không quá 10 độ | Hai chân thẳng. | [66] |

### Trồng chuối không dựa tường (`trong-chuoi-tu-do`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Giữ | Độ gập khuỷu | không quá 15 độ | Tay khoá thẳng. | [67] |
| Giữ | Góc cẳng tay với mặt đất | từ 78 độ trở lên | Vai ở ngay trên cổ tay. | [67] |
| Giữ | Độ nghiêng của thân | từ 170 độ trở lên | Thân thẳng đứng, đầu xuống dưới. | [67] |
| Giữ | Độ lệch khỏi đường thẳng vai, hông, cổ chân | −12 đến 12 độ | Không ưỡn lưng thành hình quả chuối. | [67] |

### Giữ cằm trên xà (`treo-gap-tay`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Giữ | Cằm cao hơn chỗ nắm | từ 0 cm trở lên | Cằm ở trên thanh xà suốt lúc giữ. | [70] |
| Giữ | Góc cẳng tay với mặt đất | từ 60 độ trở lên | Khuỷu kéo xuống sát người, cẳng tay gần dựng đứng. | ước lượng |
| Suốt bài | Độ nghiêng của thân | không quá 25 độ | Người treo yên, không đu. | [70] |

### Kéo xà qua lại (`keo-qua-lai`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Treo | Độ gập khuỷu | không quá 15 độ | Bắt đầu từ tay duỗi thẳng. | [8] |
| Suốt bài | Độ rộng hai tay | 1,8 đến 3,6 lần | Tay nắm rộng hơn vai. | [71] |
| Suốt bài | Độ nghiêng của thân | không quá 25 độ | Không vung người lấy đà. | [71] |

### Gạt chân dưới xà (`gat-nuoc`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Treo | Độ nghiêng của thân | không quá 12 độ | Hạ hết chân, thân thẳng đứng, không đu đưa. | ước lượng |
| Chân trên cao | Góc đùi với mặt đất | từ 0 độ trở lên | Chân lên tới ngang mặt đất hoặc cao hơn. | [68] |
| Suốt bài | Độ gập gối | không quá 20 độ | Hai chân thẳng. | [68] |
| Suốt bài | Độ gập khuỷu | không quá 42 độ | Tay gần thẳng, không kéo người lên. | ước lượng |

### Lộn người qua tay (`lon-nguoi`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập khuỷu | không quá 18 độ | Tay khoá thẳng suốt động tác. | [69] |
| Lộn qua | Độ gập gối | từ 80 độ trở lên | Gối co gọn khi luồn qua tay. | [69] |
| Lộn qua | Độ nghiêng của thân | từ 120 độ trở lên | Hông lên cao hơn vai. | [69] |

### Đánh lăng trên xà kép (`danh-lang`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập khuỷu | không quá 15 độ | Khuỷu khoá thẳng suốt bài. | [74] |
| Suốt bài | Độ gập gối | không quá 12 độ | Gối thẳng, mũi chân duỗi. | [74] |
| Suốt bài | Độ gập của lưng | −20 đến 20 độ | Không ưỡn lưng để lấy đà. | [74] |
| Chân ra trước | Độ lệch khỏi đường thẳng vai, hông, cổ chân | −15 đến 40 độ | Hông nâng theo chân, không võng. | [74] |

### Giữ chữ L trên rings (`chu-l-vong`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập khuỷu | không quá 15 độ | Khuỷu khoá thẳng. | [72] |
| Chữ L | Góc đùi với mặt đất | từ −12 độ trở lên | Đùi ngang mặt đất. | [72] |
| Chữ L | Độ gập gối | không quá 12 độ | Chân thẳng. | [72] |
| Chữ L | Độ gập của lưng | không quá 25 độ | Ngực không sụp. | [72] |

### Kéo rings lệch một bên (`cheo-vong-lech`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ lệch khỏi đường thẳng vai, hông, cổ chân | −12 đến 12 độ | Người thẳng từ vai tới gót, hông không võng. | [73] |
| Kéo về một bên | Độ gập khuỷu bên làm chính | từ 80 độ trở lên | Kéo vòng về sát sườn. | [73] |
| Kéo về một bên | Độ gập khuỷu bên kia | không quá 20 độ | Tay kia duỗi thẳng. | [73] |

### Đẩy vai xoay tay (`day-xoay`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Tạ trước vai | Góc cẳng tay với mặt đất | từ 60 độ trở lên | Cẳng tay gần dựng đứng, tạ ở trên khuỷu. | ước lượng |
| Tạ trước vai | Khuỷu mở ra so với thân | không quá 50 độ | Khuỷu ở trước thân khi bắt đầu. | [75] |
| Tay thẳng | Độ gập khuỷu | không quá 15 độ | Đẩy tới khi tay thẳng. | [75] |
| Tay thẳng | Góc cánh tay với mặt đất | từ 65 độ trở lên | Tạ ở trên đầu. | [75] |
| Suốt bài | Độ gập của lưng | −15 đến 15 độ | Không ưỡn lưng để đẩy. | ước lượng |

### Chống đẩy xoay người (`chong-day-xoay`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ lệch khỏi đường thẳng vai, hông, cổ chân | −15 đến 15 độ | Người thẳng cả khi hạ và khi xoay. | [76] |
| Điểm thấp nhất | Góc cẳng tay với mặt đất | từ 78 độ trở lên | Cẳng tay vuông góc với mặt đất. | [1] |
| Điểm thấp nhất | Độ gập khuỷu | 80 đến 125 độ | Khuỷu gập khoảng vuông góc. | [1] |
| Điểm thấp nhất | Ngực cách sàn | không quá 12 cm | Ngực xuống sát sàn. | [7] |
| Chữ T | Độ vặn của thân | −20 đến 20 độ | Hông xoay cùng vai. | [76] |
| Chữ T | Góc cánh tay với mặt đất bên làm chính | từ 60 độ trở lên | Tay trên chỉ thẳng lên trần. | [76] |
| Chữ T | Độ gập khuỷu bên kia | không quá 15 độ | Tay trụ khoá thẳng. | ước lượng |

### Chống đẩy vỗ tay (`chong-day-vo-tay`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ lệch khỏi đường thẳng vai, hông, cổ chân | −15 đến 15 độ | Người thẳng suốt lúc bật. | [7] |
| Điểm thấp nhất | Ngực cách sàn | không quá 12 cm | Hạ ngực sát sàn trước khi bật. | [78] |
| Điểm thấp nhất | Góc cẳng tay với mặt đất | từ 75 độ trở lên | Cẳng tay vuông góc với mặt đất. | [1] |
| Bay lên | Ngực cách sàn | từ 38 cm trở lên | Bật đủ cao để hai tay rời sàn. | [78] |

### Chống đẩy một tay (`chong-day-mot-tay`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ lệch khỏi đường thẳng vai, hông, cổ chân | −18 đến 18 độ | Hông không võng, không nhô. | [77] |
| Suốt bài | Độ vặn của thân | −12 đến 12 độ | Người không vặn khi đẩy. | [77] |
| Tay thẳng | Độ gập khuỷu bên trái | không quá 15 độ | Đẩy tới khi tay thẳng. | [7] |
| Điểm thấp nhất | Độ gập khuỷu bên trái | 80 đến 130 độ | Khuỷu gập khoảng vuông góc. | [77] |
| Điểm thấp nhất | Góc cẳng tay với mặt đất bên trái | từ 75 độ trở lên | Cẳng tay vuông góc với mặt đất. | [1] |
| Điểm thấp nhất | Khuỷu mở ra so với thân bên trái | không quá 60 độ | Khuỷu ở gần sườn. | [77] |
| Điểm thấp nhất | Ngực cách sàn | không quá 16 cm | Ngực xuống gần sàn. | [7] |

### Chống đẩy trồng chuối (`chong-day-trong-chuoi`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Tay thẳng | Độ gập khuỷu | không quá 15 độ | Đẩy tới khi khoá khuỷu. | [79] |
| Tay thẳng | Độ nghiêng của thân | từ 165 độ trở lên | Thân thẳng đứng, đầu xuống dưới. | ước lượng |
| Đầu gần sàn | Đầu cách sàn | không quá 8 cm | Đầu xuống gần chạm sàn. | [79] |
| Đầu gần sàn | Độ gập khuỷu | 75 đến 130 độ | Khuỷu gập khoảng vuông góc. | ước lượng |
| Đầu gần sàn | Góc cẳng tay với mặt đất | từ 62 độ trở lên | Cẳng tay gần thẳng đứng. | ước lượng |
| Suốt bài | Độ rộng hai tay | 0,9 đến 1,8 lần | Tay rộng khoảng bằng vai. | [79] |
| Suốt bài | Độ lệch khỏi đường thẳng vai, hông, cổ chân | −22 đến 22 độ | Người gần thẳng, không thành hình quả chuối. | ước lượng |

### Chống đẩy chữ V chân trên ghế (`chong-day-pike-ghe`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ lệch khỏi đường thẳng vai, hông, cổ chân | 55 đến 130 độ | Hông cao, người như chữ V ngược. | [80] |
| Tay thẳng | Độ gập khuỷu | không quá 15 độ | Đẩy tới khi tay thẳng. | [80] |
| Đầu gần sàn | Góc cẳng tay với mặt đất | từ 78 độ trở lên | Cẳng tay vuông góc với mặt đất. | [80] |
| Đầu gần sàn | Đầu cách sàn | không quá 12 cm | Đầu xuống gần sàn, trước các ngón tay. | [80] |
| Suốt bài | Độ gập gối | không quá 40 độ | Chân gần thẳng. | [80] |

### Plank lên xuống khuỷu (`len-xuong-khuyu`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ lệch khỏi đường thẳng vai, hông, cổ chân | −14 đến 14 độ | Người thẳng suốt lúc đổi tay. | [83] |
| Tay thẳng | Độ gập khuỷu | không quá 15 độ | Chống lên hết, tay thẳng. | [83] |
| Plank khuỷu | Góc cánh tay với mặt đất | không quá −70 độ | Khuỷu ngay dưới vai. | [16] |
| Suốt bài | Độ vặn của thân | −12 đến 12 độ | Hông không xoay theo tay. | [83] |

### Dragon flag (`dragon-flag`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Người ở trên cao | Độ lệch khỏi đường thẳng vai, hông, cổ chân | −15 đến 15 độ | Người thẳng từ vai tới chân. | [81] |
| Người ở trên cao | Độ gập gối | không quá 15 độ | Chân thẳng khi bắt đầu hạ. | [81] |
| Suốt bài | Độ lệch khỏi đường thẳng vai, hông, cổ chân | −15 đến 95 độ | Khi hạ không võng lưng, chỉ lúc lên mới co gối. | [81] |

### Gập bụng ngược (`gap-nguoc`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Đùi thẳng đứng | Góc đùi với mặt đất | 70 đến 110 độ | Đùi dựng đứng khi bắt đầu. | [87] |
| Đùi thẳng đứng | Độ gập gối | 75 đến 110 độ | Cẳng chân ngang với sàn. | [87] |
| Hông cuộn lên | Hông cách sàn | 12 đến 35 cm | Hông rời sàn vừa phải, không hất cao. | [87] |
| Hông cuộn lên | Độ gập của lưng | từ 20 độ trở lên | Xương chậu cuộn về phía ngực. | [87] |
| Đùi thẳng đứng | Độ gập của lưng | từ −10 độ trở lên | Lưng dưới không cong lên khỏi sàn. | [87] |

### Quỳ ngả người ra sau (`quy-nga`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ gập háng | −15 đến 15 độ | Hông mở, không gập lại khi ngả. | [86] |
| Suốt bài | Độ gập của lưng | −15 đến 15 độ | Lưng không ưỡn. | [86] |
| Ngả sâu nhất | Độ nghiêng của thân | 30 đến 70 độ | Ngả cả người từ khớp gối. | [86] |

### Đẩy hông tựa ghế (`day-hong-ghe`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Hông cao nhất | Độ nghiêng của thân | 80 đến 98 độ | Thân ngang như mặt bàn. | [85] |
| Hông cao nhất | Độ gập gối | 75 đến 105 độ | Gối gập khoảng 90 độ. | [85] |
| Hông cao nhất | Góc cẳng chân với mặt đất | từ 72 độ trở lên | Cẳng chân thẳng đứng. | [85] |
| Hông cao nhất | Độ gập của lưng | −15 đến 15 độ | Không ưỡn thắt lưng. | [85] |
| Hông cao nhất | Độ gập háng | không quá 18 độ | Hông mở hết. | [85] |

### Cầu lưng (`cau-lung`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Cầu | Độ gập khuỷu | không quá 32 độ | Đẩy tới khi tay gần thẳng. | [84] |
| Cầu | Độ gập của lưng | không quá −25 độ | Cả lưng cong đều. | [84] |
| Cầu | Độ gập háng | không quá 10 độ | Hông mở hết, chân đẩy sàn. | [84] |
| Cầu | Độ rộng hai tay | 0,8 đến 1,6 lần | Tay rộng bằng vai. | [84] |

### Bật sang hai bên (`nhay-ngang`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Tiếp đất | Độ nghiêng của thân | không quá 50 độ | Thân chỉ hơi cúi khi tiếp đất. | [82] |
| Bay | Hông cách sàn | từ 80 cm trở lên | Bật rời sàn sang ngang. | [82] |
| Suốt bài | Độ gập của lưng | −20 đến 25 độ | Lưng thẳng. | ước lượng |

### Cá sấu trườn (`af-ca-sau`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Suốt bài | Độ nghiêng của thân | 76 đến 107 độ | Thân song song với sàn. | [33] |
| Suốt bài | Hông cách sàn | không quá 42 cm | Người đi thật thấp, hông không nhô. | [33] |
| Một bên mở | Độ gập gối bên làm chính | không quá 42 độ | Chân bên mở duỗi dài. | [33] |
| Một bên mở | Độ gập gối bên kia | từ 80 độ trở lên | Chân bên khép gập gối. | [33] |
| Suốt bài | Ngực cách sàn | 4 đến 24 cm | Ngực là là trên sàn. | [33] |

### Xoay người dưới có bật (`af-xoay-nhay`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Cua | Hông cách sàn | 8 đến 24 cm | Bắt đầu và kết thúc ở thế cua, hông vừa rời sàn. | [33] |
| Đổi chân | Cổ chân nâng khỏi sàn | từ 5 cm trở lên | Hai chân đổi chỗ khi đang rời sàn. | [33] |
| Suốt bài | Hông cách sàn | không quá 62 cm | Bật thấp, hông không cao hơn vai. | [33] |

### Đá xuyên có bật (`af-da-ngang-nhay`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Đá hết | Độ gập gối bên làm chính | không quá 20 độ | Chân đá duỗi thẳng. | [33] |
| Đá hết | Cổ chân nâng khỏi sàn bên làm chính | từ 4 cm trở lên | Chân đá không chạm sàn. | [33] |
| Đá hết | Cổ chân nâng khỏi sàn bên kia | −2 đến 3 cm | Gót chân trụ đã hạ xuống sàn. | [19] |
| Suốt bài | Hông cách sàn | không quá 62 cm | Hông không cao hơn vai khi bật. | [33] |

### Xoay ra thế vượn (`af-xoay-vuon`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Vượn ngồi | Cổ chân nâng khỏi sàn | −2 đến 2 cm | Hai gót hạ xuống sàn. | [33] |
| Vượn ngồi | Góc đùi với mặt đất | từ 0 độ trở lên | Ngồi sâu, hông thấp. | [19] |
| Vượn ngồi | Độ nghiêng của thân | không quá 50 độ | Ngực mở, thân dựng lên. | [33] |
| Vượn ngồi | Hai chân cách nhau theo chiều trước sau | không quá 12 cm | Hai bàn chân ngang hàng nhau. | [33] |

### Bọ cạp lật người (`af-bo-cap-lat`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Gối kéo vào | Độ gập háng bên làm chính | từ 95 độ trở lên | Kéo gối về phía tay đối diện. | [19] |
| Chân lên cao | Góc đùi với mặt đất bên làm chính | từ 10 độ trở lên | Đùi nâng cao hơn hông. | [19] |
| Chân lên cao | Cổ chân nâng khỏi sàn bên kia | từ 3 cm trở lên | Chân trụ nhón gót cao. | [33] |
| Cua một chân duỗi | Độ gập gối bên làm chính | không quá 15 độ | Chân đáp duỗi thẳng. | [33] |
| Cua một chân duỗi | Hông cách sàn | 10 đến 45 cm | Hông ở lưng chừng khi đáp. | [33] |

### Vượn đi ngang hông cao (`af-vuon-cao`)

| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |
|---|---|---|---|---|
| Vượn ngồi | Cổ chân nâng khỏi sàn | −2 đến 2 cm | Mỗi nhịp kết thúc với cả bàn chân áp sàn. | [33] |
| Vượn ngồi | Góc đùi với mặt đất | từ 0 độ trở lên | Ngồi sâu, hông thấp. | [19] |
| Hông trên vai | Độ nghiêng của thân | từ 150 độ trở lên | Hông lên ngay trên vai. | [33] |
| Hông trên vai | Độ gập khuỷu | không quá 20 độ | Tay khoá thẳng. | [33] |
| Hông trên vai | Độ gập gối | từ 100 độ trở lên | Gót thu sát mông. | [33] |

## 6. Nguồn

1. https://pushup.quest/blog/pushup-hand-placement
2. https://e3rehab.com/how-to-perform-dips/
3. https://www.healthline.com/health/how-to-do-a-burpee
4. https://www.healthline.com/health/bird-dog-exercise
5. https://www.crossfit.com/essentials/crossfit-ring-training-part-2
6. https://www.tn.gov/wfhtn/resources/physical-activity/how-to-properly-squat-and-lunge.html
7. https://www.strengthlog.com/push-up/
8. https://www.strengthlog.com/pull-up/
9. https://www.strengthlog.com/bar-dip/
10. https://www.strengthlog.com/inverted-row/
11. https://www.strengthlog.com/air-squat/
12. https://www.strengthlog.com/reverse-dumbbell-lunge/
13. https://www.strengthlog.com/dumbbell-romanian-deadlift/
14. https://www.strengthlog.com/dumbbell-shoulder-press/
15. https://www.strengthlog.com/cossack-squat/
16. https://www.strengthlog.com/plank/
17. https://www.strengthlog.com/best-kettlebell-exercises/
18. https://www.strengthlog.com/dumbbell-row/
19. https://animalflow.com/wp-content/uploads/2024/03/Animal-Flow-Level-1-Manual-English-2023.pdf
20. https://www.strengthlog.com/nordic-hamstring-eccentric/
21. https://www.strengthlog.com/sumo-squat/
22. https://www.strengthlog.com/curtsy-lunge/
23. https://www.strengthlog.com/jumping-lunges/
24. https://www.strengthlog.com/dumbbell-front-raise/
25. https://www.strengthlog.com/captains-chair-leg-raise/
26. https://www.caliverse.app/exercises/18
27. https://www.caliverse.app/exercises/hindu-push-up-581
28. https://www.healthline.com/healthy/reverse-planks-how-to/
29. https://onepeloton.com/blog/shoulder-taps
30. https://catalystathletics.com/exercise/731/Glute-Ham-Bridge-Walkout
31. https://www.puregym.com/exercises/legs/inner-outer-thigh/side-lying-hip-adduction/
32. https://gmb.io/parallettes-straight-arm-strength/
33. https://animalflow.com/wp-content/uploads/2022/10/AF-Manual-L2-A4-English-Student-Download.pdf
34. https://www.nhs.uk/live-well/exercise/how-to-warm-up-before-exercising/
35. https://hrs.byu.edu/stretching/warmups
36. https://hrs.byu.edu/stretching/basic-stretches
37. https://www.mayoclinic.org/healthy-lifestyle/fitness/in-depth/stretching/art-20546848
38. https://www.healthline.com/health/fitness-exercise/jumping-jacks
39. https://www.hingehealth.com/resources/articles/dynamic-stretches
40. https://www.pdx.edu/recreation/sites/g/files/znldhr2076/files/2020-12/Week%201%20Mobility%20Routine.pdf
41. https://barbend.com/best-dynamic-warm-up-exercises/
42. https://catalystathletics.com/exercise/919/Scap-Push-Up/
43. https://www.acefitness.org/resources/everyone/blog/5657/5-chest-stretch-variations/
44. https://www.onepeloton.com/en-GB/blog/tricep-stretches
45. https://uofmhealth.org/health-library/acn5459
46. https://health.clevelandclinic.org/childs-pose
47. https://www.acefitness.org/resources/everyone/exercise-library/16/cobra/
48. https://www.acefitness.org/resources/everyone/exercise-library/142/kneeling-hip-flexor-stretch/
49. https://www.healthline.com/exercise-fitness/yoga-for-flexibility
50. https://www.hingehealth.com/gb/en/resources/articles/figure-four/
51. https://www.healthline.com/healthy/spinal-twist-how-to
52. https://ucalgary.ca/shred-injuries/all-sports/soccer/copenhagen-knee-supported-hold
53. https://www.tomsguide.com/how-to/how-to-do-the-copenhagen-plank-and-strengthen-your-core-and-thighs
54. https://www.puregym.com/exercises/legs/calf-exercises/seated-calf-raises/
55. https://support.runna.com/en/articles/7978978-pogo-jumps-exercise-tutorial
56. https://www.hingehealth.com/resources/articles/tibialis-raises
57. https://uofmhealth.org/health-library/acd9357
58. https://barbend.com/reverse-hyperextension/
59. https://www.tomsguide.com/wellness/fitness/forget-deadlifts-back-extensions-strengthen-your-back-glutes-and-hamstrings-without-weights
60. https://fitnessvolt.com/shrimp-squats/
61. https://www.strengthlog.com/bar-muscle-up/
62. https://gmb.io/muscle-up/
63. https://gmb.io/levers/
64. https://antranik.org/progression-exercises-for-static-holds/
65. https://gmb.io/planche/
66. https://antranik.org/human-flag-tutorial/
67. https://gmb.io/freestanding-handstand/
68. https://www.strengthlog.com/hanging-windshield-wiper/
69. https://www.caliverse.app/exercises/skin-the-cat-150
70. https://caliverse.app/exercises/flexed-arm-hang-530
71. https://www.gornation.com/blogs/calisthenics-exercises/typewriter-pull-up
72. https://www.gymnasticbodies.com/exercises/ring-l-sit/
73. https://www.caliverse.app/exercises/archer-rows-773
74. https://www.flashmavi.com/learn/parallel-bars-support-swing
75. https://www.strengthlog.com/?p=29254
76. https://www.onepeloton.com/blog/t-push-ups
77. https://fitbod.me/exercises/single-arm-push-up
78. https://www.strengthlog.com/clap-push-up/
79. https://bibleofcalisthenics.substack.com/p/wall-handstand-push-up-progression
80. https://antranik.org/pike-pushups/
81. https://www.strengthlog.com/dragon-flag/
82. https://www.masterclass.com/articles/skater-jump-exercise-guide
83. https://www.tomsguide.com/how-to/how-to-do-up-down-plank
84. https://www.hybridcalisthenics.com/full-bridges
85. https://breakingmuscle.com/hip-thrust/
86. https://www.strengthlog.com/reverse-nordic/
87. https://www.onepeloton.com/blog/reverse-crunches
