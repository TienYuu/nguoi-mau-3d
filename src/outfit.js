import { BufferAttribute, BufferGeometry, CapsuleGeometry, Color, DoubleSide, InstancedMesh, Matrix4, Mesh, MeshPhysicalMaterial, Quaternion, SphereGeometry, Vector3 } from 'three';
import { Cloth, STEP } from './cloth.js';
import { finer, SmoothSurface } from './smooth.js';
import { swap } from './shader.js';

const WHITE = new Color('#ffffff');
const TYPES = { f4: Float32Array, u1: Uint8Array, u2: Uint16Array };
const JUMP = 0.22; // người dời xa hơn chừng này (m) trong một khung hình là đổi động tác, không phải cử động
const SETTLE = 70; // số bước cho vải rũ xuống sau khi mặc
const BLUE = '#5b7ba6';

/** Đọc tệp quần áo: u32 độ dài phần đầu, JSON, rồi từng mảng số. */
function readOutfit(buffer) {
  const length = new DataView(buffer).getUint32(0, true), info = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 4, length)));
  return { ...info, ...Object.fromEntries(info.mang.map(({ ten, kieu, so, o }) => [ten, new TYPES[kieu](buffer, 4 + length + o, so)])) };
}

/** Các điểm đi theo xương: xoay trộn quanh tâm của mỗi điểm, như shader của người mẫu. */
class Carried {
  constructor(points, centers, bones, shares, facing) {
    Object.assign(this, { points, centers, bones, shares, facing, count: points.length / 3 });
    this.now = new Float32Array(points.length);
    this.before = new Float32Array(points.length);
    this.turned = facing && new Float32Array(points.length);
  }

  /** moves: 7 số mỗi xương, góc xoay và độ dời so với tư thế cắt may. */
  carry(moves) {
    const { points, centers, bones, shares, facing, now, turned } = this;
    this.before.set(now);
    for (let i = 0; i < this.count; i++) {
      const p = i * 3, cx = centers[p], cy = centers[p + 1], cz = centers[p + 2];
      let x = 0, y = 0, z = 0, qx = 0, qy = 0, qz = 0, qw = 0;
      for (let k = i * 4; k < i * 4 + 4; k++) {
        const w = shares[k], m = bones[k] * 7;
        if (!w) continue;
        const ax = moves[m], ay = moves[m + 1], az = moves[m + 2], aw = moves[m + 3], sign = qx * ax + qy * ay + qz * az + qw * aw < 0 ? -w : w;
        qx += ax * sign; qy += ay * sign; qz += az * sign; qw += aw * sign;
        const tx = 2 * (ay * cz - az * cy), ty = 2 * (az * cx - ax * cz), tz = 2 * (ax * cy - ay * cx);
        x += w * (cx + aw * tx + ay * tz - az * ty + moves[m + 4]); y += w * (cy + aw * ty + az * tx - ax * tz + moves[m + 5]); z += w * (cz + aw * tz + ax * ty - ay * tx + moves[m + 6]);
      }
      const size = 1 / Math.sqrt(qx * qx + qy * qy + qz * qz + qw * qw);
      qx *= size; qy *= size; qz *= size; qw *= size;
      const turn = (out, vx, vy, vz, ox, oy, oz) => {
        const tx = 2 * (qy * vz - qz * vy), ty = 2 * (qz * vx - qx * vz), tz = 2 * (qx * vy - qy * vx);
        out[p] = ox + vx + qw * tx + qy * tz - qz * ty; out[p + 1] = oy + vy + qw * ty + qz * tx - qx * tz; out[p + 2] = oz + vz + qw * tz + qx * ty - qy * tx;
      };
      turn(now, points[p] - cx, points[p + 1] - cy, points[p + 2] - cz, x, y, z);
      if (facing) turn(turned, facing[p], facing[p + 1], facing[p + 2], 0, 0, 0);
    }
  }
}

// Đường may vẽ theo toạ độ trên hình cắt may (vCut), để không trượt khi vải động. Số thứ tư: 0 áo, 1 quần.
const SEAMS = `
varying vec4 vCut;
uniform vec4 seams; // mép cổ, gấu áo, cạp quần
float line(float d, float width) { float soft = fwidth(d) + 0.0004; return 1.0 - smoothstep(width - soft, width + soft, abs(d)); }
float seamAt() {
  bool isCoat = vCut.w < 0.5;
  float depth = 0.0;
  if (isCoat) {
    float collar = vCut.y + 0.30 * vCut.z - seams.x + 0.037;
    if (vCut.z > 0.02) depth = max(depth, line(vCut.x - 0.012, 0.0011)); // nẹp áo
    if (length(vec2(vCut.x, vCut.z + 0.015)) < 0.115) depth = max(depth, line(collar, 0.0011));
    if (abs(vCut.x) < 0.27) depth = max(depth, 0.45 * line(vCut.y - seams.y - 0.022, 0.0008));
  }
  return depth;
}`;

/** Quần áo vải mềm, chỉ thấy khi xem lớp da. Tạo bằng figure.addOutfit(). */
export class Outfit {
  constructor(figure, buffer, { color = BLUE, fabric } = {}) {
    const data = this.data = readOutfit(buffer), { vai, mat } = data;
    this.figure = figure;
    this.order = data.xuong.map(name => figure.rig.names.indexOf(name));
    this.moves = new Float32Array(data.xuong.length * 7);
    this.guide = new Carried(vai, data.vaiTam, data.vaiXuong, data.vaiNang, data.huong);
    this.skin = new Carried(data.da, data.daTam, data.daXuong, data.daNang, data.daHuong);
    this.cloth = new Cloth({ rest: vai, faces: mat, hold: data.giu, touch: data.cham, part: data.phan, coat: data.ao, bodyPart: data.daPhan }, fabric);
    this.worn = true;
    this.isFresh = true; // chưa mặc lần nào, hoặc vừa đổi động tác
    this.wait = 0;
    this.build(color);
    this.hideSkin(data.che);
  }

  build(color) {
    const { vai, mat, ao, cat } = this.data, first = finer(mat, vai.length / 3);
    this.surface = new SmoothSurface(first);
    const geometry = this.geometry = new BufferGeometry(), { rows, faces } = this.surface;
    const cut = new Float32Array(rows * 4), at = this.surface.spread(vai);
    const isPants = this.surface.spread(Float32Array.from(vai, (_, k) => (Math.floor(k / 3) < ao ? 0 : 1)));
    for (let v = 0; v < rows; v++) cut.set([at[v * 3], at[v * 3 + 1], at[v * 3 + 2], isPants[v * 3]], v * 4);
    geometry.setAttribute('position', new BufferAttribute(this.surface.at, 3));
    geometry.setAttribute('normal', new BufferAttribute(this.surface.normals, 3));
    geometry.setAttribute('_cat', new BufferAttribute(cut, 4));
    geometry.setIndex(new BufferAttribute(faces, 1));
    this.material = new MeshPhysicalMaterial({ color, roughness: 0.78, sheen: 0.6, sheenRoughness: 0.5, side: DoubleSide });
    const seams = { value: [cat.co, cat.gau, cat.lung, 0] };
    this.material.onBeforeCompile = shader => {
      shader.uniforms.seams = seams;
      shader.vertexShader = swap(shader.vertexShader, [['#include <common>', '#include <common>\nattribute vec4 _cat;\nvarying vec4 vCut;'], ['#include <begin_vertex>', '#include <begin_vertex>\nvCut = _cat;']]);
      shader.fragmentShader = swap(shader.fragmentShader, [
        ['#include <common>', `#include <common>\n${SEAMS}`],
        ['#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb *= (gl_FrontFacing ? 1.0 : 0.55) * (1.0 - 0.55 * seamAt());'],
      ]);
    };
    this.object = new Mesh(geometry, this.material);
    Object.assign(this.object, { castShadow: true, receiveShadow: true, frustumCulled: false });
    this.addButtons();
    this.setColor(color);
    this.figure.object.add(this.object);
  }

  /** Khuy tết: một dây vải ngang và một hạt nút, dính vào vải ở giữa ngực. */
  addButtons() {
    const { vai, ao, cat } = this.data, { faces } = this.surface, at = this.surface.spread(vai), spots = [];
    const heights = [cat.co - 0.068, ...Array.from({ length: 5 }, (_, i) => 1.375 - i * 0.115)];
    for (const height of heights) {
      let best = -1, least = Infinity;
      for (let v = 0; v < this.surface.rows; v++) {
        if (at[v * 3 + 2] < 0.02 || this.geometry.attributes._cat.array[v * 4 + 3] > 0.5) continue;
        const d = Math.hypot(at[v * 3] - 0.012, at[v * 3 + 1] - height);
        if (d < least) { least = d; best = v; }
      }
      spots.push({ vertex: best, slide: [0.012 - at[best * 3], height - at[best * 3 + 1]] });
    }
    // Hướng ngang và dọc của vải ở mỗi khuy, tính từ hai đỉnh kề: across = a·(p - v) + b·(q - v), sao cho trên hình cắt may nó nằm ngang.
    for (const spot of spots) {
      const around = new Set();
      for (let f = 0; f < faces.length; f += 3) if (faces[f] === spot.vertex || faces[f + 1] === spot.vertex || faces[f + 2] === spot.vertex) for (let k = 0; k < 3; k++) around.add(faces[f + k]);
      const edge = other => [at[other * 3] - at[spot.vertex * 3], at[other * 3 + 1] - at[spot.vertex * 3 + 1]];
      let widest = 0;
      for (const p of around) for (const q of around) {
        const [px, py] = edge(p), [qx, qy] = edge(q), area = px * qy - py * qx;
        if (area > widest) { widest = area; Object.assign(spot, { p, q, across: [qy / area, -py / area], along: [-qx / area, px / area] }); }
      }
    }
    this.spots = spots;
    const cord = new CapsuleGeometry(0.0032, 0.062, 4, 8).rotateZ(Math.PI / 2), knot = new SphereGeometry(0.0062, 14, 10);
    this.buttons = [cord, knot].map(shape => {
      const mesh = new InstancedMesh(shape, new MeshPhysicalMaterial({ color: this.material.color.clone().multiplyScalar(0.72), roughness: 0.6, sheen: 0.4 }), spots.length);
      Object.assign(mesh, { castShadow: true, receiveShadow: true, frustumCulled: false });
      this.object.add(mesh);
      return mesh;
    });
  }

  moveButtons() {
    const { at, normals } = this.surface, x = new Vector3(), y = new Vector3(), z = new Vector3(), place = new Vector3(), toP = new Vector3(), toQ = new Vector3(), basis = new Matrix4();
    this.spots.forEach(({ vertex, slide, p, q, across, along }, i) => {
      z.fromArray(normals, vertex * 3);
      place.fromArray(at, vertex * 3);
      toP.fromArray(at, p * 3).sub(place);
      toQ.fromArray(at, q * 3).sub(place);
      x.copy(toP).multiplyScalar(across[0]).addScaledVector(toQ, across[1]);
      place.addScaledVector(x, slide[0]).addScaledVector(toP, along[0] * slide[1]).addScaledVector(toQ, along[1] * slide[1]);
      x.addScaledVector(z, -x.dot(z)).normalize();
      y.crossVectors(z, x);
      basis.makeBasis(x, y, z).setPosition(place.addScaledVector(z, 0.0025));
      this.buttons[0].setMatrixAt(i, basis);
      this.buttons[1].setMatrixAt(i, basis.setPosition(place.addScaledVector(z, 0.0035)));
    });
    for (const mesh of this.buttons) mesh.instanceMatrix.needsUpdate = true;
  }

  /** Da nằm dưới vải co vào một chút cho khỏi lòi ra. */
  hideSkin(covered) {
    const { skin } = this.figure, { geometry } = skin.mesh;
    if (covered.length !== geometry.attributes.position.count) throw new Error('Tệp quần áo không khớp với tệp lớp da');
    geometry.setAttribute('_che', new BufferAttribute(covered, 1, true));
  }

  get visible() { return this.object.visible; }
  set visible(value) {
    this.object.visible = value;
    this.figure.skin.dressed.value = value ? 1 : 0;
    if (value) this.isFresh = true;
  }

  setColor(color) {
    this.material.color.set(color);
    this.material.sheenColor.copy(this.material.color).lerp(WHITE, 0.55); // ánh vải cùng tông với màu vải
    for (const { material } of this.buttons) material.color.set(color).multiplyScalar(0.72);
  }

  /** Lấy tư thế hiện tại của người mẫu. */
  followBones() {
    const { xoay, dat } = this.data, { moves } = this, turn = new Quaternion(), start = new Quaternion(), head = new Vector3(), from = new Vector3();
    this.order.forEach((bone, i) => {
      const item = this.figure.bones[bone];
      turn.copy(item.turn).multiply(start.fromArray(xoay, i * 4).invert());
      head.setFromMatrixPosition(item.bone.matrixWorld).sub(from.fromArray(dat, i * 3).applyQuaternion(turn));
      turn.toArray(moves, i * 7);
      head.toArray(moves, i * 7 + 4);
    });
    this.guide.carry(moves);
    this.skin.carry(moves);
  }

  hasJumped() {
    const { now, before } = this.skin;
    for (let k = 0; k < now.length; k += 60) if (Math.hypot(now[k] - before[k], now[k + 1] - before[k + 1], now[k + 2] - before[k + 2]) > JUMP) return true;
    return false;
  }

  /** Chạy vải thêm delta giây theo tư thế hiện tại. Figure.update gọi vào đây. */
  update(delta) {
    if (!this.visible) return;
    this.followBones();
    const { cloth, guide, skin } = this, step = (guideBefore, skinBefore) => cloth.step({ guide: guide.now, guideBefore, skin: skin.now, skinBefore, facing: skin.turned, outward: guide.turned });
    if (this.isFresh || this.hasJumped()) {
      this.isFresh = false;
      this.wait = 0;
      cloth.place(guide.now);
      for (let i = 0; i < SETTLE; i++) step(guide.now, skin.now);
    } else {
      this.wait = Math.min(this.wait + delta, STEP * 2.5);
      const steps = Math.floor(this.wait / STEP);
      this.wait -= steps * STEP;
      if (!steps) { guide.now.set(guide.before); skin.now.set(skin.before); return; } // màn hình nhanh hơn 60 hình một giây: đợi đủ một bước
      const share = (carried, mix) => carried.before.map((from, k) => from + (carried.now[k] - from) * mix);
      if (steps === 1) step(guide.before, skin.before);
      else {
        const middle = share(guide, .5), skinMiddle = share(skin, .5);
        cloth.step({ guide: middle, guideBefore: guide.before, skin: skinMiddle, skinBefore: skin.before, facing: skin.turned, outward: guide.turned });
        step(middle, skinMiddle);
      }
    }
    this.surface.update(cloth.at);
    this.moveButtons();
    this.geometry.attributes.position.needsUpdate = this.geometry.attributes.normal.needsUpdate = true;
  }
}
