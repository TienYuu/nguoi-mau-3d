// Viết KY-THUAT.md từ chuan/ky-thuat.json: npm run ky-thuat
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const path = file => new URL(`../${file}`, import.meta.url);
const TECHNIQUE = JSON.parse(readFileSync(path('chuan/ky-thuat.json')));
const { families, measures, moves, sources, version } = TECHNIQUE, order = Object.keys(sources);

const SIDES = { L: ' bên trái', R: ' bên phải', near: ' bên làm chính', far: ' bên kia' };
const cite = key => (key === 'estimate' ? 'ước lượng' : `[${order.indexOf(key) + 1}]`);
const minus = value => String(value).replace('-', '−').replace('.', ',');
const range = ({ min, max }, unit) => (min === undefined ? `không quá ${minus(max)} ${unit}` : max === undefined ? `từ ${minus(min)} ${unit} trở lên` : `${minus(min)} đến ${minus(max)} ${unit}`);

function table(rules, phases) {
  return ['| Lúc | Số đo | Cần đạt | Ý nghĩa | Nguồn |', '|---|---|---|---|---|', ...rules.map(rule => {
    const [measure, side] = rule.measure.split('.'), [label, unit] = measures[measure];
    return `| ${rule.at === 'all' ? 'Suốt bài' : phases[rule.at].name} | ${label}${side ? SIDES[side] : ''} | ${range(rule, unit)} | ${rule.why} | ${cite(rule.source)} |`;
  })].join('\n');
}

const count = Object.values(moves).reduce((sum, { like, drop = [], rules = [] }) => sum + rules.length + (families[like]?.rules.filter(({ measure }) => !drop.includes(measure)).length ?? 0), 0);

const text = `# Quy chuẩn kỹ thuật động tác

Mỗi động tác calisthenics, Animal Flow, khởi động và giãn cơ phải trông thế nào mới đúng, viết thành số đo được: ${Object.keys(moves).length} bài, ${count} yêu cầu. Bộ [quy chuẩn chuyển động](QUY-CHUAN.md) nói khớp nào đi được tới đâu; bộ này nói trong từng bài khớp phải ở đâu.

- **Số liệu gốc:** [\`chuan/ky-thuat.json\`](chuan/ky-thuat.json), bản ${version}. Tài liệu này được viết ra từ tệp đó bằng \`npm run ky-thuat\`, đừng sửa tay.
- **Mã chạy sẵn:** \`checkTechnique\` trong \`src/standard/technique.js\`, có trong \`dist/nguoi-mau-3d.min.js\`.

Các khoảng số dùng để dựng và soi hình mẫu, đã chừa sai số vài độ. Chỗ ghi "ước lượng" là con số tự đặt theo cách mô tả chung của bài tập, chưa có nguồn nêu đúng số đó. Nguồn có đánh số là nơi nêu yêu cầu; nguồn thường viết bằng lời ("người thẳng", "tay thẳng"), còn sai số cho phép là tự đặt. Người tập có tỉ lệ tay chân và độ dẻo khác nhau nên không cần khớp từng độ. Bộ này không thay huấn luyện viên.

## 1. Nguyên tắc chung

1. **Cẳng tay vuông góc với mặt đất ở điểm thấp nhất của mọi bài đẩy.** Khuỷu nằm ngay trên cổ tay (chống đẩy, dip) hoặc ngay dưới tạ (đẩy vai, đẩy ngực), để lực đi thẳng qua xương. Chống đẩy tay hẹp là ngoại lệ: tay hẹp hơn vai nên cẳng tay phải ngả vào trong.
2. **Thân là một đường thẳng** từ vai qua hông tới gót trong chống đẩy, tấm ván, kéo người dưới xà. Hông không võng, mông không nhô.
3. **Đi hết tầm.** Bài đẩy kết thúc khi tay thẳng, bài kéo bắt đầu từ tay thẳng, kéo xà thì cằm qua xà.
4. **Khớp nào không làm việc thì đứng yên.** Tay thẳng khi treo co gối, góc khuỷu giữ nguyên khi ép ngực và kéo tạ qua đầu, cánh tay đứng yên khi cuốn tạ.
5. **Gập hông khác ngồi xuống.** Gập hông thì gối chỉ hơi chùng, lưng thẳng, mông đẩy ra sau. Squat thì đùi xuống ngang mặt đất, cả bàn chân bám sàn.
6. **Đủ bước.** Burpee có một lần chống đẩy thật sau khi bật chân ra sau, rồi mới thu chân và nhảy.

## 2. Các số đo

Góc so với mặt đất, không phải góc khớp, trừ khi ghi "độ gập". Số có hai bên thì trong mã thêm \`.L\` (trái), \`.R\` (phải). Ở bài đổi bên, \`.near\` là bên đang làm chính, \`.far\` là bên kia.

| Mã | Số đo | Đơn vị | Cách đọc |
|---|---|---|---|
${Object.entries(measures).map(([id, [label, unit, note]]) => `| \`${id}\` | ${label} | ${unit} | ${note} |`).join('\n')}

## 3. Dùng trong app

\`\`\`js
import { checkTechnique, readMotion, techniqueOf } from './nguoi-mau-3d.min.js';

const { phases, results } = checkTechnique(figure.rig, readMotion(dữLiệu), 'chong-day');
results.filter(({ ok }) => !ok);  // yêu cầu chưa đạt: at, measure, value, min, max, side, time, why
techniqueOf('chong-day').rules;   // danh sách yêu cầu, để in ra cho người tập
\`\`\`

Không cần cho biết giây nào là điểm thấp nhất: mỗi thời điểm được tìm bằng một số đo, ví dụ điểm thấp nhất của chống đẩy là lúc ngực gần sàn nhất (\`"by": "chest", "take": "min"\`). \`by\` có \`.*\` thì tìm riêng cho từng bên.

Thêm bài mới: thêm một mục vào \`moves\`. \`like\` lấy sẵn yêu cầu của một nhóm trong \`families\`, \`drop\` bỏ những số đo của nhóm không hợp với bài, \`rules\` thêm yêu cầu riêng. Không đổi mã bài đã có.

## 4. Yêu cầu của từng nhóm

${Object.values(families).map(({ name, phases, rules }) => `### ${name}\n\n${table(rules, phases)}`).join('\n\n')}

## 5. Yêu cầu của từng bài

${Object.entries(moves).map(([id, { name, like, drop = [], phases = {}, rules = [] }]) => {
  const family = families[like], notes = [];
  if (family) notes.push(`Theo nhóm **${family.name}**${drop.length ? `, trừ: ${drop.map(measure => measures[measure][0].toLowerCase()).join('; ')}` : ''}.`);
  return [`### ${name} (\`${id}\`)`, ...notes, ...(rules.length ? [table(rules, { ...family?.phases, ...phases })] : [])].join('\n\n');
}).join('\n\n')}

## 6. Nguồn

${order.map((key, i) => `${i + 1}. ${sources[key]}`).join('\n')}
`;

if (process.argv[1] === fileURLToPath(import.meta.url)) writeFileSync(path('KY-THUAT.md'), text);
export default text;
