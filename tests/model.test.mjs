import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { gunzipSync } from 'node:zlib';

const buffer = readFileSync(new URL('../model/nguoi-mau.glb', import.meta.url));
const size = buffer.readUInt32LE(12);
const gltf = JSON.parse(buffer.subarray(20, 20 + size));
const binary = buffer.subarray(28 + size);
const [body, flesh, skeleton] = gltf.meshes;
const read = (index, Type, width) => {
  const { bufferView, count } = gltf.accessors[index], { byteOffset, byteStride = width * Type.BYTES_PER_ELEMENT } = gltf.bufferViews[bufferView];
  return Array.from({ length: count }, (_, i) => new Type(binary.buffer.slice(binary.byteOffset + byteOffset + i * byteStride, binary.byteOffset + byteOffset + i * byteStride + width * Type.BYTES_PER_ELEMENT)));
};

test('có đủ thân, khối cơ, số liệu theo đỉnh', () => {
  assert.deepEqual([body.name, flesh.name, skeleton.name], ['than', 'co', 'xuong']);
  for (const mesh of [body, flesh]) for (const name of ['_TAM', '_CO', '_XUONG', '_NANG']) assert.ok(name in mesh.primitives[0].attributes, name);
  for (const name of ['_THO', '_PHONG', '_DOI']) assert.ok(name in flesh.primitives[0].attributes, name);
  assert.match(gltf.asset.copyright, /CC BY-SA 4\.0/);
});

test('mỗi cơ có tên, nhóm và đường đo bám vào xương thật', () => {
  const { co: muscles, nhom: groups } = flesh.extras;
  assert.ok(muscles.length > 150 && muscles.length < 255);
  assert.equal(new Set(muscles.map(item => item.ten)).size, muscles.length);
  assert.equal(new Set(muscles.map(item => item.viet)).size, muscles.length);
  groups.forEach((group, i) => assert.ok(muscles.some(item => item.nhom === i), group.ma));
  for (const { ten: name, diem: points } of muscles) {
    assert.ok(points.length >= 2, name);
    for (const [, , , ...pull] of points) for (let i = 0; i < pull.length; i += 2) assert.ok(gltf.nodes[gltf.skins[0].joints[pull[i]]], name);
  }
});

test('mỗi cơ là khối có thể tích, không phải tấm phẳng', () => {
  const { attributes, indices } = flesh.primitives[0], { co: muscles } = flesh.extras;
  const points = read(attributes.POSITION, Int16Array, 3), owner = read(attributes._CO, Uint8Array, 4);
  const { count, componentType } = gltf.accessors[indices], corners = read(indices, componentType === 5123 ? Uint16Array : Uint32Array, 1);
  const volume = new Float64Array(muscles.length);
  for (let i = 0; i < count; i += 3) {
    const [a, b, c] = [0, 1, 2].map(k => points[corners[i + k][0]]);
    volume[owner[corners[i][0]][0]] += (a[0] * (b[1] * c[2] - b[2] * c[1]) + a[1] * (b[2] * c[0] - b[0] * c[2]) + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6;
  }
  const litres = [...volume].map(value => value * (2 / 32767) ** 3 * 1000);
  // Cơ chéo bụng ngoài đã cắt bỏ bao gân phía trước nên lưới hở, không tính được thể tích.
  muscles.forEach(({ ten: name }, i) => { if (!name.includes('oblique')) assert.ok(litres[i] > 0.0005, `${name}: ${litres[i]}`); });
  const total = litres.reduce((sum, value) => sum + value, 0);
  assert.ok(total > 8 && total < 30, `tổng ${total} lít`);
});

test('đủ 24 đốt sống nối nhau, tay hai bên đối xứng, chiều dài xương đúng người thật', () => {
  const { nodes, skins: [{ joints }] } = gltf, chain = [];
  for (let node = nodes[joints[0]]; node.name !== 'head'; node = nodes[node.children.find(i => /^([CTL]\d+|head)$/.test(nodes[i].name))]) chain.push(node.name);
  assert.equal(chain.length, 25); // khớp gốc và 5 thắt lưng, 12 ngực, 7 cổ
  const place = {}, walk = (i, from) => {
    const { name, translation = [0, 0, 0], children = [] } = nodes[i], at = from.map((value, k) => value + translation[k]);
    place[name] = at;
    for (const child of children) walk(child, at);
  };
  walk(joints[0], [0, 0, 0]);
  const long = (a, b) => Math.hypot(...place[a].map((value, k) => value - place[b][k]));
  for (const side of ['.L', '.R']) {
    assert.ok(Math.abs(long(`upperarm01${side}`, `lowerarm01${side}`) - 0.274) < 0.01);
    assert.ok(Math.abs(long(`lowerarm01${side}`, `wrist${side}`) - 0.25) < 0.01);
    assert.ok(Math.abs(long(`upperleg01${side}`, `foot${side}`) - 0.8155) < 0.01);
  }
});

test('khung xương: số đo nằm trong khoảng người thật, vai rộng đúng, có hộp sọ ở cuối lưới', () => {
  const { skeleton: { measures, count: { vertebrae } } } = JSON.parse(readFileSync(new URL('../chuan/chuan.json', import.meta.url)));
  for (const { name, figure, mean, sd } of measures) assert.ok(Math.abs(figure - mean) <= 2 * sd, `${name}: ${figure}, người thật ${mean} ± ${sd}`);
  const names = gltf.skins[0].joints.map(i => gltf.nodes[i].name), { attributes, indices } = skeleton.primitives[0], { than: core, so: skull } = skeleton.extras;
  assert.equal(names.filter(name => /^[CTL]\d+$/.test(name)).length, vertebrae);
  const points = read(attributes.POSITION, Int16Array, 3).map(point => [...point].map(value => value * 2 / 32767)), held = read(attributes.JOINTS_0, Uint8Array, 4), weight = read(attributes.WEIGHTS_0, Uint8Array, 4);
  const span = (bone, axis) => { const values = points.filter((_, i) => names[held[i][0]] === bone && weight[i][0] > 200).map(point => point[axis]); return [Math.min(...values), Math.max(...values)]; };
  const wanted = Object.fromEntries(measures.map(({ id, figure }) => [id, figure / 1000]));
  assert.ok(Math.abs(span('shoulder01.L', 0)[1] - span('shoulder01.R', 0)[0] + 0.008 - wanted.biacromial) < 0.006);
  const [low, high] = span('upperleg02.L', 1);
  assert.ok(Math.abs(high - low - wanted.femur) < 0.006);
  const { count, componentType } = gltf.accessors[indices], corners = read(indices, componentType === 5123 ? Uint16Array : Uint32Array, 1);
  assert.ok(core > 0 && skull > 5000 && core + skull < count / 3);
  for (const [corner] of corners.slice(-skull * 3)) assert.equal(names[held[corner][0]], 'head');
});

test('lớp da: đủ mảng, đi theo đúng bộ xương, đỉnh nào cũng có trọng số', () => {
  const data = gunzipSync(readFileSync(new URL('../model/lop-da.bin', import.meta.url))), length = data.readUInt32LE(0);
  const parts = Object.fromEntries(JSON.parse(data.subarray(4, 4 + length)).map(part => [part.ten, part]));
  const bytes = name => data.subarray(4 + length + parts[name].o, 4 + length + parts[name].o + parts[name].so);
  for (const name of ['position', 'normal', '_tam', 'skinIndex', '_xuong', 'skinWeight', '_nang', '_co', '_chu', '_phan', '_day', 'index', 'dau']) assert.ok(parts[name], name);
  const count = parts.position.so / 4, [first, more, bonesA, bonesB] = ['skinWeight', '_nang', 'skinIndex', '_xuong'].map(bytes);
  assert.ok(count > 50000);
  for (let i = 0; i < count; i++) {
    let sum = 0;
    for (let k = i * 4; k < i * 4 + 4; k++) sum += first[k] + more[k];
    assert.ok(Math.abs(sum - 255) <= 4, `đỉnh ${i}: ${sum}`);
  }
  for (const bone of [...new Set([...bonesA, ...bonesB])]) assert.ok(bone < gltf.skins[0].joints.length);
});

test('lớp da: đùi bên nào đi theo chân bên đó, không bị chân kia kéo', () => {
  const data = gunzipSync(readFileSync(new URL('../model/lop-da.bin', import.meta.url))), length = data.readUInt32LE(0);
  const parts = Object.fromEntries(JSON.parse(data.subarray(4, 4 + length)).map(part => [part.ten, part])), joints = gltf.skins[0].joints.map(joint => gltf.nodes[joint].name);
  const start = name => 4 + length + parts[name].o, meters = value => (value / 32767) * 2;
  for (let i = 0; i < parts.position.so / 4; i++) {
    const x = meters(data.readInt16LE(start('position') + 8 * i)), y = meters(data.readInt16LE(start('position') + 8 * i + 2));
    if (y > 0.72) continue;
    const other = x > 0 ? '.R' : '.L';
    for (const [bones, weights] of [['skinIndex', 'skinWeight'], ['_xuong', '_nang']]) for (let k = 4 * i; k < 4 * i + 4; k++) {
      if (joints[data[start(bones) + k]].endsWith(other)) assert.ok(data[start(weights) + k] < 13, `đỉnh ${i} (${x.toFixed(3)}, ${y.toFixed(3)})`);
    }
  }
});
