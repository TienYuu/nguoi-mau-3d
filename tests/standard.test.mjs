import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import {
  balance, creasePlane, CREASES, pressedAreas, bendRhythm, bodySegments, buildMotion, buildPose, centerOfMass, checkMotion, checkPose, collisions, efforts, jointLimits, JOINTS, limitJoints, measureJoints,
  muscleData, balanceFibre, readMotion, shortestTime, Skeleton, smooth, stand, STANDARD, strainedTendons, stretchOf,
} from '../dist/nguoi-mau-3d.min.js';

const buffer = readFileSync(new URL('../model/nguoi-mau.glb', import.meta.url));
const gltf = JSON.parse(buffer.subarray(20, 20 + buffer.readUInt32LE(12))), skeleton = Skeleton.fromGltf(gltf);
const both = angles => Object.fromEntries(Object.entries(angles).flatMap(([id, value]) => [[`${id}.L`, value], [`${id}.R`, value]]));
const near = (value, wanted, slack, name) => assert.ok(Math.abs(value - wanted) <= slack, `${name}: ${value}, cần ${wanted} ± ${slack}`);

test('số liệu nhất quán: nguồn có thật trong bảng, tầm lồng nhau, khối lượng đủ một người', () => {
  const walk = (value, key) => {
    if (key === 'source') for (const id of value) assert.ok(id === 'estimate' || STANDARD.sources[id], id);
    else if (value && typeof value === 'object') for (const [k, v] of Object.entries(value)) walk(v, k);
  };
  walk(STANDARD);
  for (const { id, normal, reach } of STANDARD.joints) assert.ok(reach[0] <= normal[0] && normal[0] < normal[1] && normal[1] <= reach[1], id);
  near(bodySegments(skeleton).reduce((sum, { mass }) => sum + mass, 0), 1, .001, 'tổng khối lượng');
  const names = gltf.meshes[1].extras.co.map(({ ten }) => ten);
  for (const { match } of STANDARD.muscles) assert.ok(names.some(name => new RegExp(match, 'i').test(name)), match);
});

test('dựng tư thế từ góc rồi đo lại ra đúng góc đó', () => {
  let seed = 7;
  const random = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  for (let n = 0; n < 150; n++) {
    const angles = Object.fromEntries(JOINTS.map(({ id, normal: [low, high] }) => [id, /^wrist/.test(id) ? (low + (high - low) * random()) * .8 : low + (high - low) * random()]));
    for (const side of ['L', 'R']) { angles[`shoulder.plane.${side}`] = -20 + 120 * random(); angles[`shoulder.raise.${side}`] = 5 + 140 * random(); }
    const measured = measureJoints(skeleton, buildPose(skeleton, angles, { limit: null, coupled: false }).pose);
    for (const [id, value] of Object.entries(angles)) near(measured[id], value, 1.5, id);
  }
});

test('cơ bắc qua hai khớp giới hạn đúng: đùi sau, thẳng đùi, bụng chân', () => {
  const top = (angles, id, loaded) => jointLimits(angles, { loaded: new Set(loaded) }).limits[id];
  near(top({ 'knee.flex.L': 0 }, 'hip.flex.L')[1], 70, 1, 'gập háng khi gối thẳng');
  near(top({ 'knee.flex.L': 95 }, 'hip.flex.L')[1], 130, 5, 'gập háng khi gối gập');
  assert.ok(top({ 'knee.flex.L': 90 }, 'hip.flex.L')[0] > top({ 'knee.flex.L': 0 }, 'hip.flex.L')[0] + 5);
  near(top({ 'knee.flex.L': 0 }, 'ankle.flex.L', ['ankle.flex.L'])[1], 25, 1, 'cổ chân chịu tải, gối thẳng');
  near(top({ 'knee.flex.L': 40 }, 'ankle.flex.L', ['ankle.flex.L'])[1], 40, 2, 'cổ chân chịu tải, gối gập');
  const { angles, changes } = limitJoints(both({ 'hip.flex': 120, 'knee.flex': 0 }));
  near(angles['hip.flex.L'], 70, 1, 'kéo về trong tầm'); assert.equal(changes[0].rule, 'hamstrings');
});

test('cơ và gân chạy theo khớp: gân kheo căng quá mức đúng lúc hết tầm nâng chân thẳng, cơ tứ đầu dài đều khi gập gối', () => {
  const passive = hip => { const data = muscleData('Left semimembranosus'); return balanceFibre(data, stretchOf(data, { 'hip.flex.L': hip })).passive; };
  assert.ok(passive(45) < .2 && passive(75) > .5 && passive(90) > 1);
  assert.equal(strainedTendons(both({ 'hip.flex': 120, 'knee.flex': 110 })).length, 0);
  assert.ok(strainedTendons(both({ 'hip.flex': 135, 'knee.flex': 0 })).length > 0);
  const quad = muscleData('Left vastus lateralis');
  for (let knee = 10; knee <= 140; knee += 10) assert.ok(stretchOf(quad, { 'knee.flex.L': knee }) > stretchOf(quad, { 'knee.flex.L': knee - 10 }));
  const calf = muscleData('Left soleus'), relaxed = balanceFibre(calf, 0, 0), working = balanceFibre(calf, 0, 1);
  assert.ok(working.fibre < relaxed.fibre && working.tendon > relaxed.tendon && working.tendon < .06, 'cơ gồng thì gân giãn, thớ ngắn lại');
});

test('trọng tâm, thăng bằng và mô men khớp', () => {
  const upright = skeleton.place(), { center } = centerOfMass(skeleton, buildPose(skeleton, {}).pose);
  near(center.y / STANDARD.body.stature, .555, .02, 'độ cao trọng tâm so với chiều cao');
  assert.ok(balance(skeleton, upright).margin > 0);
  assert.ok(balance(skeleton, skeleton.place({}, skeleton.rest.root.clone().setZ(.25)), { contacts: balance(skeleton, upright).contacts }).margin < 0, 'đổ người ra trước thì mất thăng bằng');
  // Cẳng tay nằm ngang cầm 10 kg: mô men ở khuỷu bằng lực nhân khoảng cách ngang.
  const { pose } = buildPose(skeleton, both({ 'elbow.flex': 90 })), at = pose.at['finger3-1.L'], load = { bone: 'wrist.L', at, mass: 10 }, elbow = pose.at['lowerarm01.L'];
  const extra = efforts(skeleton, pose, { loads: [load] }).torques['elbow.flex.L'] - efforts(skeleton, pose).torques['elbow.flex.L'];
  near(extra, 98.1 * Math.hypot(at.x - elbow.x, at.z - elbow.z), 1.5, 'mô men khuỷu');
  const low = stand(skeleton, { 'pelvis.flex': 30, ...both({ 'hip.flex': 105, 'knee.flex': 110 }) }), work = efforts(skeleton, low.pose);
  assert.ok(work.torques['knee.flex.L'] < -30 && work.torques['hip.flex.L'] < -20 && work.torques['trunk.flex'] < -40, 'squat: cần duỗi gối, duỗi háng, giữ lưng');
  near(work.support.reduce((sum, { force }) => sum + force, 0), 70 * 9.81, 1, 'lực đỡ bằng trọng lượng');
});

test('đứng tự giữ thăng bằng, kể cả nhón gót và một chân; động tác dựng ra không trượt, không lún', () => {
  for (const angles of [{}, { heel: 40 }, { 'pelvis.flex': 60, ...both({ 'hip.flex': 60 }) }, { 'hip.flex.L': 80, 'knee.flex.L': 90 }]) {
    const { pose } = stand(skeleton, angles), found = checkPose(skeleton, pose);
    assert.ok(balance(skeleton, pose).margin > 0, JSON.stringify(angles));
    assert.deepEqual(found.faults.filter(({ level }) => level === 'error'), [], JSON.stringify(angles));
  }
  const squat = { 'pelvis.flex': 32, ...both({ 'hip.flex': 108, 'knee.flex': 112, 'hip.out': 14, 'hip.turn': 16, 'shoulder.raise': 85, 'shoulder.plane': 85 }) };
  const { faults } = checkMotion(skeleton, buildMotion(skeleton, [{ time: 0, angles: {} }, { time: 2, angles: squat }, { time: 4, angles: {} }], { stance: { width: .34, toeOut: 16 } }));
  assert.deepEqual(faults, []);
});

test('phát hiện được lỗi cố tình gây ra', () => {
  const kinds = angles => checkPose(skeleton, buildPose(skeleton, angles, { limit: null }).pose).faults.map(({ kind, joint }) => joint ?? kind);
  assert.ok(kinds({ 'elbow.flex.L': -25 }).includes('elbow.flex.L'));
  assert.ok(kinds({ 'knee.flex.R': -20 }).includes('knee.flex.R'));
  assert.ok(collisions(skeleton, buildPose(skeleton, { 'hip.out.L': -10 }, { limit: null }).pose).length > 0, 'hai chân xuyên nhau');
  const keys = [{ time: 0, angles: {} }, { time: .1, angles: both({ 'knee.flex': 100, 'hip.flex': 100 }) }];
  assert.ok(checkMotion(skeleton, buildMotion(skeleton, keys, { fps: 60 })).faults.some(({ kind }) => kind === 'speed'));
});

test('nhịp chuyển động: cúi thắt lưng trước háng sau, nhịp êm, thời gian ngắn nhất', () => {
  const early = bendRhythm(30), late = bendRhythm(90);
  near(early.lumbar / early.hip, 1.9, .01, 'đoạn đầu'); near((late.lumbar - bendRhythm(60).lumbar) / (late.hip - bendRhythm(60).hip), .4, .01, 'đoạn cuối');
  assert.equal(smooth(0), 0); assert.equal(smooth(1), 1); near((smooth(.501) - smooth(.499)) / .002, 1.875, .001, 'tốc độ đỉnh');
  near(shortestTime({}, { 'knee.flex.L': 96 }, 180), 1, .001, 'thời gian');
});

test('các tệp chuyển động mẫu đọc và soi được, squat và cuốn tạ không có lỗi', () => {
  for (const id of ['squat', 'cuon-ta', 'nang-ngang']) {
    const file = readFileSync(new URL(`../xem-thu/chuyen-dong/${id}.bin`, import.meta.url)), { faults } = checkMotion(skeleton, readMotion(file.buffer.slice(file.byteOffset, file.byteOffset + file.length)));
    assert.deepEqual(faults.filter(({ level }) => level === 'error'), [], id);
  }
});

test('danh mục cơ khớp với người mẫu: đủ tên, đúng nhóm, đúng lớp', () => {
  const { co: muscles, nhom: groups, lop_tren: outer } = gltf.meshes[1].extras, plain = name => name.replace(/^Left /, '').replace(' left ', ' ');
  assert.deepEqual(STANDARD.anatomy.groups.map(({ id }) => id), groups.map(({ ma }) => ma));
  // App dùng lại nhớ mã và thứ tự: nhóm mới chỉ được thêm vào cuối.
  assert.deepEqual(groups.slice(0, 3).map(({ ma }) => ma), ['cang_chan', 'nguc', 'xo']);
  assert.deepEqual(groups.slice(18).map(({ ma }) => ma), ['giua_vai', 'gap_hong']);
  const oneSide = muscles.filter(({ ten }) => !/right/i.test(ten)), listed = STANDARD.anatomy.muscles;
  assert.deepEqual(listed.map(({ name }) => name), oneSide.map(({ ten }) => plain(ten)));
  oneSide.forEach(({ nhom, lop }, i) => { assert.equal(listed[i].group, groups[nhom]?.ma ?? null, listed[i].name); assert.equal(listed[i].layer, lop, listed[i].name); });
  assert.ok(outer * 3 < gltf.accessors[gltf.meshes[1].primitives[0].indices].count);
  for (const wanted of ['rhomboid major', 'subscapularis', 'psoas major', 'quadratus lumborum', 'Descending part of trapezius']) assert.ok(listed.some(({ name }) => name === wanted), wanted);
});

test('bả vai: đáy chống đẩy thì khép lại, đẩy lên thì mở ra, đứng yên thì không đổi', () => {
  const pose = angles => { const made = buildPose(skeleton, both(angles)).pose; return { back: measureJoints(skeleton, made)['scapula.back.L'], gap: made.at['shoulder01.L'].distanceTo(made.at['shoulder01.R']) }; };
  const still = pose({}), top = pose({ 'shoulder.raise': 62, 'shoulder.plane': 81, 'elbow.flex': 10, 'scapula.out': 7 }) /* chủ động đẩy sàn ra xa */, bottom = pose({ 'shoulder.raise': 38, 'shoulder.plane': -28, 'elbow.flex': 135 });
  near(still.back, 0, .5, 'đứng yên');
  assert.ok(top.back < -8 && bottom.back > 8, `${top.back} ${bottom.back}`);
  assert.ok(top.gap - bottom.gap > .045 /* xương đòn nghỉ ở 19 độ như người đứng thì cùng góc khép, vai vào ít hơn */, `hai vai gần lại ${top.gap - bottom.gap} m`);
  const squeezed = pose({ 'scapula.out': -18 });
  near(squeezed.back, 18, 1, 'chủ động khép'); assert.ok(squeezed.gap < still.gap - .02);
});

test('cơ ép vào nhau: đúng chỗ, đúng lúc, mặt ngăn nằm giữa hai đoạn chi', () => {
  const areas = angles => pressedAreas(measureJoints(skeleton, buildPose(skeleton, both(angles)).pose)).filter(({ side }) => side === 'L').map(({ id }) => id);
  assert.deepEqual(areas({}), []);
  assert.deepEqual(areas({ 'knee.flex': 120, 'hip.flex': 90 }), []);
  assert.deepEqual(areas({ 'knee.flex': 145, 'hip.flex': 120 }), ['knee', 'hip']);
  assert.deepEqual(areas({ 'elbow.flex': 140 }), ['elbow']);
  const { pose } = buildPose(skeleton, both({ 'knee.flex': 140, 'hip.flex': 100 }));
  for (const area of CREASES) for (const side of ['L', 'R']) {
    const { pivot, normal, inner, strength } = creasePlane(area, pose, side), at = name => (pose.at[`${name}.${side}`] ?? pose.at[name]).clone().sub(pivot).normalize();
    near(at(area.ends[0]).dot(normal), -at(area.ends[1]).dot(normal), 1e-6, area.id); near(normal.dot(inner), 0, 1e-6, area.id);
    if (area.id === 'knee') assert.equal(strength, 1); if (area.id === 'elbow') assert.equal(strength, 0);
  }
});
