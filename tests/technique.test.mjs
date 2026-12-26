import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { buildMotion, checkTechnique, measureTechnique, Skeleton, stand, TECHNIQUE, techniqueOf } from '../dist/nguoi-mau-3d.min.js';
import text from '../dung-hinh/viet_ky_thuat.mjs';

const read = file => readFileSync(new URL(`../${file}`, import.meta.url));
const buffer = read('model/nguoi-mau.glb'), skeleton = Skeleton.fromGltf(JSON.parse(buffer.subarray(20, 20 + buffer.readUInt32LE(12))));
const near = (value, wanted, slack, name) => assert.ok(Math.abs(value - wanted) <= slack, `${name}: ${value}, cần ${wanted} ± ${slack}`);

test('quy chuẩn kỹ thuật nhất quán: thời điểm, số đo và nguồn đều có thật', () => {
  const measured = measureTechnique(skeleton, stand(skeleton, {}).pose), known = name => name in TECHNIQUE.measures;
  for (const name of Object.keys(TECHNIQUE.measures)) assert.ok(name in measured || `${name}.L` in measured, name);
  for (const id of Object.keys(TECHNIQUE.moves)) {
    const { like, drop = [] } = TECHNIQUE.moves[id], { name, phases, rules } = techniqueOf(id);
    assert.ok(name && rules.length && (!like || TECHNIQUE.families[like]), id);
    for (const measure of drop) assert.ok(TECHNIQUE.families[like].rules.some(rule => rule.measure === measure), `${id}: bỏ ${measure}`);
    for (const { by, take } of Object.values(phases)) assert.ok(known(by.split('.')[0]) && ['min', 'max'].includes(take), `${id}: ${by}`);
    for (const { at, measure, min, max, why, source } of rules) {
      assert.ok(at === 'all' || phases[at], `${id}: ${at}`);
      assert.ok(known(measure.split('.')[0]), `${id}: ${measure}`);
      if (/\.(near|far)$/.test(measure)) assert.match(phases[at].by, /\.\*$/, `${id}: ${measure}`);
      assert.ok((min ?? max) !== undefined && (min ?? -Infinity) < (max ?? Infinity), `${id}: ${measure}`);
      assert.ok(why && (source === 'estimate' || TECHNIQUE.sources[source]), `${id}: ${measure}`);
    }
  }
});

test('KY-THUAT.md khớp với chuan/ky-thuat.json (chạy npm run ky-thuat)', () => assert.equal(read('KY-THUAT.md').toString(), text));

test('đo tư thế đứng: thân, đùi, cẳng chân thẳng đứng, tay buông', () => {
  const now = measureTechnique(skeleton, stand(skeleton, {}).pose);
  near(now.trunk, 0, 6, 'thân'); near(now['thigh.L'], -90, 8, 'đùi'); near(now['shin.R'], 90, 8, 'cẳng chân'); near(now['heel.L'], 0, .5, 'gót'); near(now['line.L'], 0, 10, 'đường thẳng');
  assert.ok(now['upperarm.L'] < -70 && now['forearm.L'] > 70);
});

test('soi squat: ngồi đủ sâu thì đùi đạt, ngồi nửa vời thì báo đùi chưa tới ngang', () => {
  const both = (hip, knee) => ({ 'hip.flex.L': hip, 'hip.flex.R': hip, 'knee.flex.L': knee, 'knee.flex.R': knee, 'shoulder.raise.L': 80, 'shoulder.raise.R': 80 });
  const thigh = (hip, knee) => checkTechnique(skeleton, buildMotion(skeleton, [{ time: 0, angles: both(4, 6) }, { time: 1.5, angles: both(hip, knee) }, { time: 3, angles: both(4, 6) }]), 'squat').results.find(({ measure }) => measure === 'thigh');
  assert.equal(thigh(115, 120).ok, true);
  const shallow = thigh(55, 60);
  assert.equal(shallow.ok, false);
  near(shallow.time, 1.5, .2, 'lúc thấp nhất');
  assert.throws(() => techniqueOf('khong-co').rules);
  assert.throws(() => checkTechnique(skeleton, buildMotion(skeleton, [{ time: 0, angles: {} }, { time: 1, angles: {} }]), 'khong-co'), /Chưa có quy chuẩn/);
});
