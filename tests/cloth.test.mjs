import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { Cloth, edgesOf } from '../src/cloth.js';

const TYPES = { f4: Float32Array, u1: Uint8Array, u2: Uint16Array };
const open = name => { const file = gunzipSync(readFileSync(new URL(`../model/${name}`, import.meta.url))); return file.buffer.slice(file.byteOffset, file.byteOffset + file.length); };
const buffer = open('ao-luyen-cong.bin'), size = new DataView(buffer).getUint32(0, true), info = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 4, size)));
const data = Object.fromEntries(info.mang.map(({ ten, kieu, so, o }) => [ten, new TYPES[kieu](buffer, 4 + size + o, so)]));
const count = data.vai.length / 3;

const dress = () => new Cloth({ rest: data.vai, faces: data.mat, hold: data.giu, touch: data.cham, part: data.phan, coat: info.ao, bodyPart: data.daPhan });
const shifted = (points, by) => points.map((value, k) => value + by[k % 3]);

/** Người mẫu đứng ở tư thế cắt may, trượt đi theo path(bước) mét. */
function run(cloth, steps, path = () => [0, 0, 0]) {
  for (let i = 1; i <= steps; i++) {
    const before = path(i - 1), now = path(i);
    cloth.step({ guide: shifted(data.vai, now), guideBefore: shifted(data.vai, before), skin: shifted(data.da, now), skinBefore: shifted(data.da, before), facing: data.daHuong, outward: data.huong });
  }
}
const stretches = cloth => Array.from(cloth.length, (rest, i) => { const [a, b] = [cloth.edges[i * 2] * 3, cloth.edges[i * 2 + 1] * 3]; return Math.hypot(...[0, 1, 2].map(k => cloth.at[a + k] - cloth.at[b + k])) / rest; }).sort((a, b) => a - b);

test('quần áo khớp với tệp lớp da, lưới vải lành', () => {
  const skin = open('lop-da.bin'), length = new DataView(skin).getUint32(0, true), [position] = JSON.parse(new TextDecoder().decode(new Uint8Array(skin, 4, length))).filter(part => part.ten === 'position');
  assert.equal(data.che.length, position.so / position.k);
  assert.ok(data.mat.every(v => v < count));
  const { edges, across } = edgesOf(data.mat), open_ = edges.length / 2 - across.length / 2;
  assert.ok(open_ > 60 && open_ < 250, `mép vải ${open_} cạnh: chỉ cổ, gấu, cổ tay, cạp, cổ chân là hở`);
});

test('vải rũ xuống rồi nằm yên, không giãn, không chui vào người', () => {
  const cloth = dress();
  run(cloth, 150);
  assert.ok(cloth.at.every(Number.isFinite));
  const list = stretches(cloth);
  assert.ok(list[Math.floor(list.length * 0.99)] < 1.2, `giãn ${list[Math.floor(list.length * 0.99)]}`);
  let speed = 0, sunk = 0;
  for (let v = 0; v < count; v++) {
    speed += Math.hypot(...cloth.speed.subarray(v * 3, v * 3 + 3)) / count;
    const p = cloth.plane.subarray(v * 8, v * 8 + 8);
    if (p[7] && [0, 1, 2].reduce((sum, k) => sum + (cloth.at[v * 3 + k] - p[k]) * p[3 + k], 0) < -0.004) sunk++;
  }
  assert.ok(speed < 0.01, `còn rung ${speed} m/s`);
  assert.ok(sunk < count * 0.01, `${sunk} đỉnh chìm vào da`);
});

test('người dời nhanh thì vải theo kịp, có trễ lại một chút', () => {
  const cloth = dress();
  run(cloth, 40);
  const path = i => [0.5 * (1 - Math.cos(i / 30 * Math.PI)) / 2, 0, 0];
  run(cloth, 15, path);
  const [reach] = path(15);
  let lag = 0, far = 0;
  for (let v = 0; v < count; v++) { const off = data.vai[v * 3] + reach - cloth.at[v * 3]; lag += off / count; far = Math.max(far, Math.hypot(off, data.vai[v * 3 + 1] - cloth.at[v * 3 + 1], data.vai[v * 3 + 2] - cloth.at[v * 3 + 2])); }
  assert.ok(lag > 0.002, `trễ ${lag} m`);
  assert.ok(far < 0.2, `xa nhất ${far} m`);
});

test('tệp quần áo được cắt đúng theo số đo đang ghi', () => {
  const { bo } = JSON.parse(readFileSync(new URL('../chuan/quan-ao.json', import.meta.url))), { ao, quan, kieu } = bo[info.ma];
  assert.deepEqual(info.kieu, { ...kieu, doc_co: ao.doc_co }, 'chạy lại dung-hinh/xuat_ao.py');
  assert.deepEqual([info.cat.co, info.cat.gau, info.cat.lung], [ao.co, ao.gau, quan.lung]);
});
