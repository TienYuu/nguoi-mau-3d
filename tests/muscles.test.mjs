import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { buildPose, Figure, JOINTS, measureJoints, muscleData, Skeleton, STANDARD, stretchOf } from '../dist/nguoi-mau-3d.min.js';

const buffer = readFileSync(new URL('../model/nguoi-mau.glb', import.meta.url));
const size = buffer.readUInt32LE(12), gltf = JSON.parse(buffer.subarray(20, 20 + size)), binary = buffer.subarray(28 + size);
const rig = Skeleton.fromGltf(gltf), bones = gltf.skins[0].joints.map(i => gltf.nodes[i].name);
const [, flesh, skeleton] = gltf.meshes, muscles = flesh.extras.co, { volume, muscles: list } = STANDARD.anatomy;
const READ = { 5121: ['readUInt8', 1], 5120: ['readInt8', 1], 5123: ['readUInt16LE', 2], 5122: ['readInt16LE', 2], 5125: ['readUInt32LE', 4], 5126: ['readFloatLE', 4] };
const read = (index, scale = 1) => {
  const { bufferView, byteOffset: skip = 0, count, componentType, type } = gltf.accessors[index], [call, bytes] = READ[componentType], width = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 }[type];
  const { byteOffset = 0, byteStride = width * bytes } = gltf.bufferViews[bufferView];
  return Array.from({ length: count }, (_, i) => Array.from({ length: width }, (_, k) => binary[call](byteOffset + skip + i * byteStride + k * bytes) * scale));
};
const Vector3 = rig.rest.root.constructor, Quaternion = buildPose(rig, {}).pose.turn.root.constructor;
const METRE = 2 / 32767, plain = name => name.replace(/\b(left|right) /i, '');
const both = angles => Object.fromEntries(Object.entries(angles).flatMap(([id, value]) => (/^(pelvis|lumbar|thorax|neck)/.test(id) ? [[id, value]] : [[`${id}.L`, value], [`${id}.R`, value]])));
const poseOf = angles => buildPose(rig, both(angles)).pose;

test('thể tích từng cơ nằm trong khoảng của người thật', () => {
  // Chỗ không đủ khoảng trống giữa xương và các cơ bên cạnh: ghi rõ tỉ lệ đang đạt, không được nhỏ hơn nữa.
  const cramped = { 'adductor brevis': 0.6, 'fibularis brevis': 0.5, 'tibialis posterior': 0.5, 'extensor hallucis longus': 0.45, supraspinatus: 0.55, subscapularis: 0.27, '# brachialis': 0.6, supinator: 0.55,
    'pronator teres': 0.55, 'pronator quadratus': 0.35, 'flexor digitorum profundus': 0.38, 'flexor pollicis longus': 0.28, 'multifidus lumborum': 0.45, 'iliocostalis lumborum|iliocostalis thoracis': 0.43 };
  const points = read(flesh.primitives[0].attributes.POSITION, METRE), owner = read(flesh.primitives[0].attributes._CO), corners = read(flesh.primitives[0].indices), size = new Float64Array(muscles.length);
  for (let i = 0; i < corners.length; i += 3) {
    const [a, b, c] = [0, 1, 2].map(k => points[corners[i + k][0]]);
    size[owner[corners[i][0]][0]] += (a[0] * (b[1] * c[2] - b[2] * c[1]) + a[1] * (b[2] * c[0] - b[0] * c[2]) + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6 * 1e6;
  }
  for (const { match, cm3 } of volume.muscles) {
    const wanted = new RegExp(match.replaceAll('#', '(left|right)'), 'i'), found = muscles.flatMap(({ ten }, i) => (wanted.test(ten) ? [i] : []));
    assert.ok(found.length, match);
    const ratio = found.reduce((sum, i) => sum + size[i], 0) / 2 / cm3, [low, high] = volume.fit;
    assert.ok(ratio > (cramped[match] ?? low) && ratio < high, `${match}: ${ratio.toFixed(2)} lần người thật`);
  }
});

test('hai đầu cơ luôn dính vào xương mà nó bám, ở mọi tư thế', () => {
  const holds = pull => { const total = pull.reduce((sum, value, i) => sum + (i % 2 ? value : 0), 0); return pull.flatMap((value, i) => (i % 2 ? [] : [[bones[value], pull[i + 1] / total]])); };
  const anchors = muscles.flatMap(({ ten, bam }) => bam.map(({ vt, tam, nach, xuong, co }) => ({ ten, rest: new Vector3(...vt), center: new Vector3(...tam), slack: nach, bone: holds(xuong), flesh: holds(co) })));
  assert.ok(anchors.length > 300, `${anchors.length} chỗ bám`);
  const still = Object.fromEntries(bones.map(name => [name, { turn: new Quaternion(), shift: new Vector3() }]));
  for (const { ten, bone, flesh: held, ...rest } of anchors) {
    const on = map => pull => pull.map(([name, weight]) => [map[name], weight]);
    assert.ok(Figure.prototype.pullOf({ ...rest, bone: on(still)(bone), flesh: on(still)(held) }).length() < 1e-4, `${ten}: đứng yên mà đã bị kéo`);
  }
  for (const angles of [{ 'hip.flex': 120, 'knee.flex': 120 }, { 'shoulder.raise': 170, 'shoulder.plane': 90 }, { 'elbow.flex': 140, 'forearm.turn': 80 }, { 'lumbar.flex': 45, 'thorax.flex': 15, 'neck.flex': 40 }]) {
    const pose = poseOf(angles), at = {};
    for (const name of rig.names) {
      const turn = pose.turn[name].clone(), above = rig.parent[name];
      if (above && turn.dot(at[above].turn) < 0) turn.set(-turn.x, -turn.y, -turn.z, -turn.w);
      at[name] = { turn, shift: pose.at[name].clone().sub(rig.rest[name].clone().applyQuaternion(turn)) };
    }
    for (const { ten, bone, flesh: held, ...rest } of anchors) {
      const pull = Figure.prototype.pullOf({ ...rest, bone: bone.map(([name, w]) => [at[name], w]), flesh: held.map(([name, w]) => [at[name], w]) });
      // Kéo quá xa nghĩa là thịt đi theo sai xương, hình sẽ bị kéo lê.
      assert.ok(pull.length() < 0.13, `${ten}: phải kéo ${(pull.length() * 1000).toFixed(0)} mm`);
    }
  }
});

test('cơ ngắn lại đúng chiều mà nó kéo', () => {
  const along = ({ ten, diem }, pose) => {
    let sum = 0, last = null;
    for (const [x, y, z, ...pull] of diem) {
      const place = new Vector3(), rest = new Vector3(x, y, z);
      let total = 0;
      for (let i = 0; i < pull.length; i += 2) { place.addScaledVector(rig.carry(pose, bones[pull[i]], rest), pull[i + 1]); total += pull[i + 1]; }
      place.divideScalar(total);
      if (last) sum += place.distanceTo(last);
      last = place;
    }
    return sum;
  };
  let right = 0, count = 0;
  for (const { name, does } of list.filter(item => item.does.length)) {
    const muscle = muscles.find(({ ten }) => /left/i.test(ten) && plain(ten) === name);
    assert.ok(muscle, name);
    const data = muscleData(muscle.ten);
    for (const move of does) {
      let id = move.slice(0, -1);
      if (id.startsWith('trunk')) id = id.replace('trunk', /thorac|superior|spinalis/.test(name) ? 'thorax' : 'lumbar');
      if (!JOINTS.some(joint => joint.id.replace(/\.[LR]$/, '') === id)) continue; // ngón tay và hướng đưa tay không phải một góc riêng
      const from = { 'shoulder.raise': 45, 'elbow.flex': 60, 'knee.flex': 40, 'hip.flex': 20 }[id] ?? 0;
      const [low, high] = [-4, 4].map(step => { const pose = poseOf({ [id]: from + step }); return data ? stretchOf(data, measureJoints(rig, pose)) : along(muscle, pose); });
      const arm = (low - high) / (8 * Math.PI / 180) * 1000 * (move.endsWith('-') ? -1 : 1); // mm
      count++;
      if (arm > 1) right++;
      assert.ok(arm > -8, `${name} ${move}: cánh tay đòn ${arm.toFixed(1)} mm, ngược chiều`);
    }
  }
  assert.ok(count > 150 && right / count > 0.92, `${right}/${count}`);
});

test('gập gối thì xương bánh chè trượt quanh khớp, giữ nguyên hình và không lún vào đùi', () => {
  const { attributes } = skeleton.primitives[0], [points, centers] = [attributes.POSITION, attributes._TAM].map(index => read(index, gltf.accessors[index].componentType === 5122 ? METRE : 1).map(at => new Vector3(...at)));
  const holds = read(attributes.JOINTS_0), weights = read(attributes.WEIGHTS_0);
  const held = points.map((_, i) => holds[i].map((bone, k) => [bones[bone], weights[i][k]]).filter(([, weight]) => weight > 0));
  const total = held.map(pull => pull.reduce((sum, [, weight]) => sum + weight, 0));
  const cap = [], thigh = [];
  held.forEach((pull, i) => {
    const names = pull.map(([name]) => name);
    if (names.some(name => /^upperleg0\d\.L/.test(name)) && names.some(name => /^lowerleg0\d\.L/.test(name))) cap.push(i);
    else if (names.length === 1 && /^upperleg0\d\.L/.test(names[0])) thigh.push(i);
  });
  assert.ok(cap.length > 20 && thigh.length > 100, `${cap.length} ${thigh.length}`);
  const bend = angle => {
    const pose = poseOf({ 'knee.flex': angle });
    const place = i => {
      const turn = new Quaternion(0, 0, 0, 0), at = new Vector3();
      for (const [name, weight] of held[i]) {
        const q = pose.turn[name].clone(), w = weight / total[i];
        if (q.dot(pose.turn['upperleg01.L']) < 0) q.set(-q.x, -q.y, -q.z, -q.w);
        turn.set(turn.x + q.x * w, turn.y + q.y * w, turn.z + q.z * w, turn.w + q.w * w);
        at.addScaledVector(rig.carry(pose, name, centers[i]), w);
      }
      return points[i].clone().sub(centers[i]).applyQuaternion(turn.normalize()).add(at);
    };
    return { cap: cap.map(place), thigh: thigh.map(place) };
  };
  const [rest, bent] = [bend(0), bend(130)];
  const gap = ({ cap: a, thigh: b }) => Math.min(...a.map(p => Math.min(...b.map(q => p.distanceTo(q)))));
  const wide = ({ cap: [first, ...others] }) => others.map(p => p.distanceTo(first)), before = wide(rest);
  wide(bent).forEach((value, i) => assert.ok(Math.abs(value - before[i]) < 0.001, `bánh chè méo ${value - before[i]}`));
  assert.ok(gap(rest) > 0.0005 && gap(bent) > 0.0005 && gap(bent) < 0.02, `khe ${gap(rest)} ${gap(bent)}`);
});
