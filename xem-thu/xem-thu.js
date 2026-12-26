import { createClip, loadFigure, readMotion, unpack, Viewer } from '../dist/nguoi-mau-3d.min.js';

const MOTIONS = { 'cuon-ta': 'Cuốn tạ tay trước', squat: 'Squat', 'chong-day': 'Chống đẩy', 'gap-bung': 'Gập bụng', 'nhon-got-dung': 'Nhón gót', 'nang-ngang': 'Nâng tạ sang ngang' };
const FIRST = { 'cuon-ta': 'tay_truoc', squat: 'dui_truoc', 'chong-day': 'nguc', 'gap-bung': 'bung', 'nhon-got-dung': 'bap_chan', 'nang-ngang': 'vai' };
const VIEWS = { skin: 'Da', muscles: 'Cơ', shell: 'Cơ kiểu mới, liền khối', blocks: 'Cơ kiểu mới, tách khối', deep: 'Bóc lớp cơ ngoài', core: 'Chỉ cơ sâu', both: 'Xương với cơ mờ', bones: 'Bộ xương' };
const [status, motion, speed, view, group, muscle, tension, readout] = ['status', 'motion', 'speed', 'view', 'group', 'muscle', 'tension', 'readout'].map(id => document.getElementById(id));
const fill = (select, entries) => select.replaceChildren(...entries.map(([value, label]) => new Option(label, value)));

try {
  const figure = await loadFigure('model/nguoi-mau.glb', 'model/lop-da.bin');
  status.remove();
  const viewer = new Viewer(document.getElementById('stage'), figure);
  fill(motion, [['', 'Đứng yên'], ...Object.entries(MOTIONS)]);
  fill(view, Object.entries(VIEWS));
  fill(group, [['', 'Không tô'], ...figure.groups.map(({ id, name }) => [id, name])]);
  fill(muscle, [['', 'Cả nhóm'], ...figure.muscles.map(({ name, label }) => [name, label]).sort((a, b) => a[1].localeCompare(b[1], 'vi'))]);

  const chosen = () => muscle.value || group.value;
  const paint = () => {
    figure.unpaint();
    if (/muscles|deep|core/.test(view.value)) { // cơ được chọn nằm khuất thì tự bóc lớp ngoài
      view.value = chosen() ? figure.viewFor(chosen()) : 'muscles';
      viewer.show(view.value);
    }
    if (chosen()) figure.paint(chosen(), { color: '#f03e16', tension: Number(tension.value) });
  };
  const play = async () => {
    const id = motion.value;
    if (!id) return viewer.play(null);
    const response = await fetch(`xem-thu/chuyen-dong/${id}.bin`);
    if (!response.ok) throw new Error(`Không tải được chuyển động ${id}`);
    if (motion.value === id) viewer.play(createClip(readMotion(await response.arrayBuffer())));
  };
  viewer.onFrame = () => {
    const [first] = chosen() ? figure.find(chosen()).filter(item => !item.isSheet) : [];
    readout.textContent = first ? `${first.label}: dài ${Math.round(figure.lengthOf(first) / first.rest * 100)}% so với lúc nghỉ` : '';
  };
  motion.onchange = () => { group.value = FIRST[motion.value] ?? group.value; muscle.value = ''; paint(); play().catch(console.error); };
  const pick = () => {
    if (view.value === 'skin' && chosen()) view.value = 'muscles'; // lớp da không tô nhóm cơ
    paint();
  };
  group.onchange = () => { muscle.value = ''; pick(); };
  muscle.onchange = pick;
  tension.oninput = paint;
  speed.oninput = () => { viewer.speed = Number(speed.value); };
  let shell = null; // vỏ cơ nặng 11 MB nên chỉ tải khi chọn tới
  const loadShell = async () => {
    const response = await fetch('model/vo-co.bin');
    if (!response.ok) throw new Error(`Không tải được vỏ cơ: ${response.status}`);
    figure.addShell(await unpack(await response.arrayBuffer()));
  };
  view.onchange = async () => {
    const wanted = view.value;
    if (/shell|blocks/.test(wanted)) {
      try { await (shell ??= loadShell()); } catch (error) { shell = null; console.error(error); view.value = 'muscles'; return viewer.show('muscles'); }
    }
    if (view.value === wanted) viewer.show(wanted);
  };
  speed.oninput();
  motion.value = 'cuon-ta';
  motion.onchange();
  window.viewer = viewer;
} catch (error) {
  console.error(error);
  status.textContent = 'Không mở được người mẫu. Hãy kiểm tra mạng rồi tải lại trang.';
}
