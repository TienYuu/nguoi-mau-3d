import { balance, bendRhythm, buildMotion, buildPose, checkPose, createClip, efforts, jointLimits, JOINTS, loadFigure, PhysicsOverlay, pressedAreas, readMotion, stand, Viewer } from '../dist/nguoi-mau-3d.min.js';

const $ = id => document.getElementById(id);
const fill = (select, entries) => select.replaceChildren(...entries.map(([value, label]) => new Option(label, value)));
const both = angles => Object.fromEntries(Object.entries(angles).flatMap(([id, value]) => ['L', 'R'].map(side => [`${id}.${side}`, value])));
const there = (angles, time = 2, hold = .6) => [{ time: 0, angles: {} }, { time, angles }, { time: time + hold, angles }, { time: 2 * time + hold, angles: {} }];

const bend = bendRhythm(105), prayer = both({ 'shoulder.raise': 85, 'shoulder.plane': 85 });
/** Các động tác dựng hoàn toàn từ góc khớp, để thấy quy chuẩn tự thêm những gì. */
const BUILT = {
  squat: ['Squat', there({ 'pelvis.flex': 32, 'lumbar.flex': 4, 'neck.flex': -22, ...prayer, ...both({ 'hip.flex': 108, 'knee.flex': 112, 'hip.out': 14, 'hip.turn': 16 }) }), { width: .34, toeOut: 16 }],
  bend: ['Cúi người', there({ 'pelvis.flex': bend.hip, 'lumbar.flex': bend.lumbar, 'thorax.flex': 12, ...both({ 'hip.flex': bend.hip, 'shoulder.raise': 95, 'shoulder.plane': 90, 'knee.flex': 4 }) }, 2.6)],
  heel: ['Nhón gót', [{ time: 0, angles: {} }, { time: 1, angles: { shift: 1 } }, { time: 2.4, angles: { shift: 1, heel: 38 } }, { time: 3, angles: { shift: 1, heel: 38 } }, { time: 4.4, angles: { shift: 1 } }, { time: 5.4, angles: {} }]],
  side: ['Dang tay lên cao', there(both({ 'shoulder.raise': 168, 'shoulder.plane': 8, 'shoulder.turn': 70 }), 2.4)],
  front: ['Đưa tay ra trước lên cao', there(both({ 'shoulder.raise': 165, 'shoulder.plane': 88, 'shoulder.turn': 60 }), 2.4)],
  curl: ['Gập khuỷu, ngửa bàn tay', there(both({ 'elbow.flex': 142, 'forearm.turn': 80, 'shoulder.raise': 6, 'shoulder.plane': 60 }), 1.6)],
  blades: ['Khép, mở và nhún bả vai', [{ time: 0, angles: {} }, { time: 1.4, angles: both({ 'scapula.out': -18 }) }, { time: 2, angles: both({ 'scapula.out': -18 }) }, { time: 4, angles: both({ 'scapula.out': 15 }) }, { time: 5.4, angles: {} }, { time: 6.4, angles: both({ 'scapula.lift': 26 }) }, { time: 7.6, angles: {} }]],
  kick: ['Nâng chân thẳng', there({ 'hip.flex.L': 88, 'knee.flex.L': 0, 'ankle.flex.L': 0, 'hip.flex.R': 0, 'knee.flex.R': 6, ...both({ 'shoulder.raise': 35, 'shoulder.plane': 0 }) }, 2.4)],
  twist: ['Xoay thân và cổ', [{ time: 0, angles: {} }, { time: 1.6, angles: { 'lumbar.turn': 7, 'thorax.turn': 34, 'neck.turn': 55 } }, { time: 4.6, angles: { 'lumbar.turn': -7, 'thorax.turn': -34, 'neck.turn': -55 } }, { time: 6.2, angles: {} }]],
};
const FILES = { 'cuon-ta': 'Cuốn tạ tay trước', 'chong-day': 'Chống đẩy', 'nang-ngang': 'Nâng tạ sang ngang' };
const REGIONS = { hip: 'Háng', knee: 'Gối', ankle: 'Cổ chân', lumbar: 'Thắt lưng', thorax: 'Lưng trên', neck: 'Cổ', shoulder: 'Vai', scapula: 'Bả vai', elbow: 'Khuỷu', forearm: 'Cẳng tay', wrist: 'Cổ tay', pelvis: 'Khung chậu' };
const EXTRA = [['pelvis.flex', 'Nghiêng khung chậu ra trước', -90, 90], ['shoulder.plane', 'Hướng giơ tay: 0 sang bên, 90 ra trước', -90, 130]];
const COLOURS = { fibre: 'Độ dài của thớ cơ', effort: 'Sức gắng để giữ tư thế', none: 'Không tô' };
const LEGENDS = { fibre: 'Đỏ: đang co ngắn. Xanh: đang bị kéo dài. Xám: gần độ dài khoẻ nhất.', effort: 'Càng đỏ thì cơ càng phải gắng sức chống lại trọng lực (người 70 kg, tay không).', none: '' };
const VIEWS = { muscles: 'Cơ', deep: 'Bóc lớp cơ ngoài', core: 'Chỉ cơ sâu', both: 'Xương với cơ mờ', bones: 'Bộ xương' };
const GROUPS = {};

const tidy = value => String(Math.round(value)).replace('-', '−');

try {
  const figure = await loadFigure('model/nguoi-mau.glb'), { rig } = figure;
  $('status').remove();
  for (const { id, name } of figure.groups) GROUPS[id] = name;
  const viewer = new Viewer($('stage'), figure), overlay = new PhysicsOverlay();
  viewer.scene.add(overlay.object);
  fill($('motion'), [['', 'Tự chỉnh từng khớp'], ...Object.entries(BUILT).map(([id, [name]]) => [id, name]), ...Object.entries(FILES)]);
  fill($('region'), Object.entries(REGIONS));
  fill($('colour'), Object.entries(COLOURS));
  fill($('view'), Object.entries(VIEWS));

  let angles = {}, sliders = [];
  const pose = () => {
    const isStanding = $('standing').checked, made = isStanding ? stand(rig, angles) : buildPose(rig, angles);
    figure.setTurns(made.turns, made.root ?? rig.rest.root);
    const { limits, reason } = jointLimits(made.angles, { level: 'reach', loaded: new Set(['L', 'R'].filter(side => made.planted?.[side] > .5).map(side => `ankle.flex.${side}`)) });
    for (const { ids, note } of sliders) {
      const [id] = ids, used = made.angles[id] ?? 0, limit = limits[id], rule = { hamstrings: 'do cơ đùi sau căng', rectus: 'do cơ thẳng đùi căng', gastrocnemius: 'do cơ bụng chân căng' }[reason[id]];
      note.textContent = `${tidy(used)}°${limit ? `, tầm ${tidy(limit[0])} tới ${tidy(limit[1])}${rule ? ` (${rule})` : ''}` : ''}`;
    }
  };
  const showSliders = () => {
    const region = $('region').value, own = JOINTS.filter(({ id }) => id.startsWith(`${region}.`)), seen = new Map();
    for (const { id, plus, reach } of own) {
      const pair = id.replace(/\.[LR]$/, ''), isSided = pair !== id;
      if (isSided && $('mirrored').checked) { if (!seen.has(pair)) seen.set(pair, { ids: [`${pair}.L`, `${pair}.R`], label: plus, reach }); }
      else seen.set(id, { ids: [id], label: `${plus}${isSided ? (id.endsWith('.L') ? ', bên trái' : ', bên phải') : ''}`, reach });
    }
    for (const [id, label, low, high] of EXTRA) if (id.startsWith(`${region}.`)) seen.set(id, { ids: id === 'pelvis.flex' ? [id] : [`${id}.L`, `${id}.R`], label, reach: [low, high] });
    sliders = [...seen.values()].map(({ ids, label, reach }) => {
      const box = document.createElement('label'), input = document.createElement('input'), note = document.createElement('small');
      Object.assign(input, { type: 'range', min: Math.floor(reach[0]), max: Math.ceil(reach[1]), step: 1, value: angles[ids[0]] ?? 0 });
      input.oninput = () => { for (const id of ids) angles[id] = Number(input.value); pose(); };
      box.append(label, input, note);
      return { ids, box, note };
    });
    $('sliders').replaceChildren(...sliders.map(({ box }) => box));
    pose();
  };
  const play = async () => {
    const id = $('motion').value;
    $('hand').hidden = Boolean(id);
    viewer.play(null);
    if (!id) return showSliders();
    if (BUILT[id]) return viewer.play(createClip(buildMotion(rig, BUILT[id][1], { fps: 24, stance: BUILT[id][2] ?? { width: .16, toeOut: 4 } })));
    const response = await fetch(`xem-thu/chuyen-dong/${id}.bin`);
    if (!response.ok) throw new Error(`Không tải được chuyển động ${id}`);
    if ($('motion').value === id) viewer.play(createClip(readMotion(await response.arrayBuffer())));
  };

  let count = 0;
  const lines = entries => entries.map(([text, tone]) => Object.assign(document.createElement('p'), { textContent: text, className: tone ?? '' }));
  viewer.onFrame = () => {
    const now = figure.pose, state = balance(rig, now), kind = $('colour').value;
    overlay.object.visible = $('overlay').checked;
    if (state.contacts.length) overlay.update(state);
    const work = efforts(rig, now, { contacts: state.contacts });
    figure.drive(work.groups);
    if (kind === 'fibre') figure.tint(({ fibre = 1 }) => (fibre > 1 ? [.16, .42, .86, Math.min(1, (fibre - 1) * 2.2)] : [.94, .24, .09, Math.min(1, (1 - fibre) * 2.2)]));
    else if (kind === 'effort') figure.tint(muscle => [.94, .24, .09, Math.min(1, muscle.work * 1.6)]);
    if (count++ % 12) return;
    const { faults, angles: measured } = checkPose(rig, now, { contacts: state.contacts }), best = {};
    for (const [key, share] of Object.entries(work.groups)) { const group = key.slice(0, -2); best[group] = Math.max(best[group] ?? 0, share); }
    const pressed = [...new Set(pressedAreas(measured).filter(({ amount }) => amount > .1).map(({ name }) => name.toLowerCase()))];
    const hard = Object.entries(best).filter(([, share]) => share > .08).sort((a, b) => b[1] - a[1]).slice(0, 4).map(([group, share]) => `${GROUPS[group]} ${Math.round(share * 100)}%`);
    $('report').replaceChildren(...lines([
      [state.contacts.length ? (state.margin >= 0 ? `Thăng bằng: trọng tâm cách mép vùng tì ${Math.round(state.margin * 100)} cm` : `Mất thăng bằng: trọng tâm ra ngoài vùng tì ${Math.round(-state.margin * 100)} cm`) : 'Không chạm sàn', state.margin < 0 ? 'bad' : 'good'],
      [hard.length ? `Gắng sức nhiều nhất: ${hard.join(', ')}` : 'Gần như không phải gắng sức'],
      [`Háng ${tidy(measured['hip.flex.L'])}°, gối ${tidy(measured['knee.flex.L'])}°, cổ chân ${tidy(measured['ankle.flex.L'])}°, vai ${tidy(measured['shoulder.raise.L'])}°, bả vai ${measured['scapula.back.L'] < 0 ? 'mở' : 'khép'} ${tidy(Math.abs(measured['scapula.back.L']))}°, khuỷu ${tidy(measured['elbow.flex.L'])}°`],
      ...(pressed.length ? [[`Đang ép vào nhau: ${pressed.join(', ')}`]] : []),
      ...faults.slice(0, 4).map(({ name, level, value, kind: type }) => [`${level === 'error' ? 'Sai' : 'Sát giới hạn'}: ${name}${type === 'range' ? ` ${tidy(value)}°` : ''}`, level === 'error' ? 'bad' : 'near']),
    ]));
  };
  $('motion').onchange = () => play().catch(console.error);
  $('region').onchange = $('mirrored').onchange = showSliders;
  $('standing').onchange = pose;
  $('colour').onchange = () => { if ($('colour').value === 'none') figure.unpaint(); $('legend').textContent = LEGENDS[$('colour').value]; };
  $('view').onchange = () => figure.show($('view').value);
  $('colour').onchange();
  $('motion').value = 'squat';
  viewer.speed = .8;
  await play();
  window.viewer = viewer;
} catch (error) {
  console.error(error);
  $('status')?.replaceChildren('Không mở được người mẫu. Hãy kiểm tra mạng rồi tải lại trang.');
}
