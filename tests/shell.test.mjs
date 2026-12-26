import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { gunzipSync } from 'node:zlib';

const TYPES = { u1: Uint8Array, i1: Int8Array, i2: Int16Array, u4: Uint32Array };
const data = gunzipSync(readFileSync(new URL('../model/vo-co.bin', import.meta.url))), length = data.readUInt32LE(0);
const parts = Object.fromEntries(JSON.parse(data.subarray(4, 4 + length)).map(part => [part.ten, part]));
const read = name => {
  const { kieu: kind, so: count, k: width, o: offset } = parts[name], Type = TYPES[kind], start = data.byteOffset + 4 + length + offset;
  return new Type(data.buffer.slice(start, start + count * Type.BYTES_PER_ELEMENT));
};
const glb = readFileSync(new URL('../model/nguoi-mau.glb', import.meta.url)), gltf = JSON.parse(glb.subarray(20, 20 + glb.readUInt32LE(12)));
const { co: muscles, nhom: groups } = gltf.meshes[1].extras, count = parts.position.so / parts.position.k;

test('vỏ cơ: số liệu đủ cho mọi đỉnh, tam giác không trỏ ra ngoài', () => {
  for (const name of ['normal', '_tam', 'skinIndex', '_xuong', 'skinWeight', '_nang', '_co', '_chu', '_phan', '_day', '_ranh', '_ngang', '_tach', '_huong']) assert.equal(parts[name]?.so, count * parts[name]?.k, name);
  const index = read('index'), [core] = read('loi');
  assert.equal(index.length % 3, 0);
  assert.ok(core > 0 && core % 3 === 0 && core < index.length);
  assert.ok(index.every(corner => corner < count));
});

test('vỏ cơ: mỗi đỉnh bám đủ vào xương có thật', () => {
  const joints = gltf.skins[0].joints.length, near = read('skinWeight'), far = read('_nang');
  for (const name of ['skinIndex', '_xuong']) assert.ok(read(name).every(joint => joint < joints), name);
  for (let i = 0; i < count; i++) {
    let sum = 0;
    for (let k = 0; k < 4; k++) sum += near[4 * i + k] + far[4 * i + k];
    assert.ok(Math.abs(sum / 255 - 1) < 0.05, `đỉnh ${i}: ${sum / 255}`);
  }
});

// Ba nhóm nằm khuất: cơ trám, thắt lưng chậu, và cơ dựng sống (tô lên mạc phủ bên ngoài).
test('vỏ cơ: cơ có thật, nhóm cơ mặt ngoài đều thấy được', () => {
  const { k: width } = parts._co, owner = read('_co'), seen = new Set();
  for (let i = 0; i < count; i++) {
    const muscle = owner[width * i];
    assert.ok(muscle === 255 || muscle < muscles.length);
    if (muscle < 255) seen.add(groups[muscles[muscle].nhom]?.ma);
  }
  const hidden = groups.map(({ ma: id }) => id).filter(id => !seen.has(id));
  assert.deepEqual(hidden.filter(id => !['giua_vai', 'gap_hong', 'lung_duoi'].includes(id)), []);
});
