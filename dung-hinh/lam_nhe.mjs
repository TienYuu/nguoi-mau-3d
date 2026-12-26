// Bản nhẹ cho điện thoại: node dung-hinh/lam_nhe.mjs, chạy sau xuat_vo.py. Cần gói meshoptimizer.
// Ghi model/vo-co-nhe.bin (vỏ cơ chỉ có dáng liền khối, bớt tam giác) và model/khung.glb (người mẫu chỉ còn xương và số liệu cơ, không có hình; dùng khi app chỉ xem lớp da và vỏ cơ).
import { readFileSync, writeFileSync } from 'node:fs';
import { gunzipSync, gzipSync } from 'node:zlib';
import { MeshoptSimplifier } from 'meshoptimizer/simplifier';

const TRIANGLES = Number(process.env.TAM_GIAC ?? 140000);
const TYPES = { u1: Uint8Array, i1: Int8Array, i2: Int16Array, u4: Uint32Array };
const file = name => new URL(`../model/${name}`, import.meta.url);

const data = gunzipSync(readFileSync(file('vo-co.bin'))), start = 4 + data.readUInt32LE(0);
const parts = JSON.parse(data.subarray(4, start)).map(part => {
  const Type = TYPES[part.kieu], from = data.byteOffset + start + part.o;
  return { ...part, values: new Type(data.buffer.slice(from, from + part.so * Type.BYTES_PER_ELEMENT)) };
});
const of = name => parts.find(part => part.ten === name).values;
const count = of('position').length / 4, shell = of('index').slice(0, of('loi')[0]);

// Giữ hình, hướng mặt, độ sâu rãnh, gân và toạ độ ngang thớ. Mép giữa hai cơ là đường nối nên được giữ khít.
const place = new Float32Array(count * 3), look = new Float32Array(count * 6);
for (let i = 0; i < count; i++) {
  for (let k = 0; k < 3; k++) { place[3 * i + k] = of('position')[4 * i + k] / 32767; look[6 * i + k] = of('normal')[4 * i + k] / 127; }
  look.set([of('_ranh')[4 * i] / 250, of('_co')[4 * i + 1] / 255, of('_ngang')[2 * i] / 500], 6 * i + 3);
}
await MeshoptSimplifier.ready;
const [light, error] = MeshoptSimplifier.simplifyWithAttributes(shell, place, 3, look, 6, [0.5, 0.5, 0.5, 0.25, 0.25, 0.04], null, TRIANGLES * 3, 0.02, []);

const renamed = new Int32Array(count).fill(-1), kept = [];
const index = Uint32Array.from(light, corner => { if (renamed[corner] < 0) renamed[corner] = kept.push(corner) - 1; return renamed[corner]; });
const written = [];
for (const { ten, k, nm, values } of parts) {
  if (['_tach', '_huong', 'loi'].includes(ten)) continue;
  if (ten === 'index') { written.push({ ten, k, nm, values: index }); continue; }
  const part = new values.constructor(kept.length * k);
  kept.forEach((from, to) => part.set(values.subarray(from * k, (from + 1) * k), to * k));
  written.push({ ten, k, nm, values: part });
}
const kindOf = values => Object.keys(TYPES).find(key => values instanceof TYPES[key]);
const chunks = [], list = [];
let offset = 0;
for (const { ten, k, nm, values } of written) {
  list.push({ ten, kieu: kindOf(values), so: values.length, k, nm, o: offset });
  const size = Math.ceil(values.byteLength / 4) * 4, chunk = Buffer.alloc(size);
  chunk.set(new Uint8Array(values.buffer, values.byteOffset, values.byteLength));
  chunks.push(chunk);
  offset += size;
}
const text = JSON.stringify(list), head = Buffer.from(text.padEnd(Math.ceil(text.length / 4) * 4)), size = Buffer.alloc(4);
size.writeUInt32LE(head.length);
const packed = gzipSync(Buffer.concat([size, head, ...chunks]), { level: 9 });
writeFileSync(file('vo-co-nhe.bin'), packed);
console.log(`vo-co-nhe.bin: ${kept.length} đỉnh, ${index.length / 3} tam giác (gốc ${shell.length / 3}), lệch ${(error * 100).toFixed(2)}%, ${packed.length >> 10} KB`);

// Người mẫu không hình: mỗi lưới còn một tam giác rỗng, giữ nguyên xương và số liệu cơ.
const glb = readFileSync(file('nguoi-mau.glb')), jsonSize = glb.readUInt32LE(12), gltf = JSON.parse(glb.subarray(20, 20 + jsonSize)), binary = glb.subarray(28 + jsonSize);
const WIDTHS = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 }, BYTES = { 5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4 };
const accessors = [], views = [], pieces = [];
let total = 0;
const keep = (id, isWhole) => {
  const { sparse, bufferView, byteOffset = 0, ...accessor } = gltf.accessors[id], view = gltf.bufferViews[bufferView];
  const width = WIDTHS[accessor.type] * BYTES[accessor.componentType], stride = view.byteStride ?? width, items = isWhole ? accessor.count : 3, from = (view.byteOffset ?? 0) + byteOffset;
  const piece = Buffer.alloc(Math.ceil(items * stride / 4) * 4);
  binary.copy(piece, 0, from, from + items * stride);
  pieces.push(piece);
  views.push({ buffer: 0, byteOffset: total, byteLength: piece.length, ...(view.byteStride && { byteStride: stride }), ...(view.target && { target: view.target }) });
  total += piece.length;
  const { min, max } = accessor;
  return accessors.push({ ...accessor, bufferView: views.length - 1, count: items, ...(min && { min, max }) }) - 1;
};
for (const mesh of gltf.meshes) for (const primitive of mesh.primitives) {
  for (const name of Object.keys(primitive.attributes)) primitive.attributes[name] = keep(primitive.attributes[name]);
  primitive.indices = keep(primitive.indices);
  pieces.at(-1).fill(0); // ba góc cùng là đỉnh 0
}
for (const skin of gltf.skins) skin.inverseBindMatrices = keep(skin.inverseBindMatrices, true);
gltf.materials = gltf.materials.map(({ name }) => ({ name }));
for (const key of ['images', 'textures', 'samplers']) delete gltf[key];
for (const key of ['extensionsUsed', 'extensionsRequired']) {
  gltf[key] = gltf[key]?.filter(name => name === 'KHR_mesh_quantization');
  if (!gltf[key]?.length) delete gltf[key];
}
Object.assign(gltf, { accessors, bufferViews: views, buffers: [{ byteLength: total }] });
const json = Buffer.from(JSON.stringify(gltf)), body = Buffer.concat([json, Buffer.alloc(-json.length & 3, ' ')]), header = Buffer.alloc(20), second = Buffer.alloc(8);
header.write('glTF');
header.writeUInt32LE(2, 4);
header.writeUInt32LE(28 + body.length + total, 8);
header.writeUInt32LE(body.length, 12);
header.write('JSON', 16);
second.writeUInt32LE(total);
second.write('BIN\0', 4);
const small = Buffer.concat([header, body, second, ...pieces]);
writeFileSync(file('khung.glb'), small);
console.log(`khung.glb: ${small.length >> 10} KB`);
