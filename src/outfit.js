import { BufferAttribute, BufferGeometry, CapsuleGeometry, Color, DoubleSide, InstancedMesh, Matrix4, Mesh, MeshPhysicalMaterial, Quaternion, SphereGeometry, Vector3 } from 'three';
import { Cloth, STEP } from './cloth.js';
import { finer, SmoothSurface } from './smooth.js';
import { swap } from './shader.js';

const WHITE = new Color('#ffffff');
const TYPES = { f4: Float32Array, u1: Uint8Array, u2: Uint16Array };
const JUMP = 0.22; // người dời xa hơn chừng này (m) trong một khung hình là đổi động tác, không phải cử động
const SETTLE = 70, CATCH_UP = 12; // số bước cho vải rũ xuống sau khi mặc, và sau khi hình nhảy sang chỗ khác
const OUTLINE = 0.45; // độ sáng còn lại ở đường bao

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
varying float vRim; // cách mép vải gần nhất
uniform vec4 collar; // mép cổ (cao, dốc), chân cổ áo, bề rộng dải viền
uniform float placket; // nẹp áo, bên trái đường giữa
uniform vec3 sleeveSeam, sleeveLine; // chỗ tra tay áo, hướng ống tay
uniform vec3 trim;
float line(float d, float width) { float soft = fwidth(d) + 0.0003; return 1.0 - smoothstep(width - soft, width + soft, abs(d)); }
/* x: dải viền, y: đường chỉ may */
vec2 edgesAt() {
  bool isCoat = vCut.w < 0.5;
  vec3 side = vec3(abs(vCut.x), vCut.yz);
  float band = line(vRim, collar.w), stitch = 0.0;
  if (isCoat) {
    bool isNearCollar = collar.z > 0.0 && vCut.y + collar.y * vCut.z > collar.x - 0.12 && side.x < 0.15;
    if (isNearCollar) band = max(band, line(vRim - collar.z, 0.0026)); // chân cổ áo
    if (vCut.z > 0.02 && abs(vCut.x - placket) < 0.03) band = max(band, line(vCut.x - placket, 0.0048));
    if (side.x > 0.195 && side.y > 1.0) stitch = max(stitch, line(dot(side - sleeveSeam, sleeveLine), 0.0016));
  }
  if (vCut.y < 1.3) stitch = max(stitch, 0.6 * line(vRim - 0.026, 0.0009));
  return vec2(band, stitch);
}`;
const RIM_REACH = 0.05;

/** Khoảng cách từ mỗi điểm tới mép gần nhất của chính áo (hay quần) đó, đo trên hình cắt may. */
function distanceToRim(at, rows, border, isPants) {
  const far = new Float32Array(rows).fill(RIM_REACH);
  for (let v = 0; v < rows; v++) {
    const x = at[v * 3], y = at[v * 3 + 1], z = at[v * 3 + 2];
    for (let i = 0; i < border.length; i += 2) {
      if (isPants[border[i] * 3] !== isPants[v * 3]) continue; // gấu áo nằm sát quần, đừng vẽ viền sang quần
      const a = border[i] * 3, b = border[i + 1] * 3, px = x - at[a], py = y - at[a + 1], pz = z - at[a + 2];
      if (Math.abs(py) > RIM_REACH || Math.abs(px) > RIM_REACH) continue;
      const ex = at[b] - at[a], ey = at[b + 1] - at[a + 1], ez = at[b + 2] - at[a + 2], t = Math.min(1, Math.max(0, (px * ex + py * ey + pz * ez) / (ex * ex + ey * ey + ez * ez || 1)));
      far[v] = Math.min(far[v], Math.hypot(px - t * ex, py - t * ey, pz - t * ez));
    }
  }
  return far;
}

/** Quần áo vải mềm, chỉ thấy khi xem lớp da. Tạo bằng figure.addOutfit(). */
export class Outfit {
  constructor(figure, buffer, { color, trim, fabric } = {}) {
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
    this.build(color ?? data.kieu.mau, trim);
    this.hideSkin(data.che);
  }

  build(color, trim) {
    const { vai, mat, ao, cat, kieu } = this.data, first = finer(mat, vai.length / 3);
    this.surface = new SmoothSurface(first);
    const geometry = this.geometry = new BufferGeometry(), { rows, faces } = this.surface;
    const cut = new Float32Array(rows * 4), at = this.surface.spread(vai);
    const isPants = this.surface.spread(Float32Array.from(vai, (_, k) => (Math.floor(k / 3) < ao ? 0 : 1)));
    for (let v = 0; v < rows; v++) cut.set([at[v * 3], at[v * 3 + 1], at[v * 3 + 2], isPants[v * 3]], v * 4);
    geometry.setAttribute('position', new BufferAttribute(this.surface.at, 3));
    geometry.setAttribute('normal', new BufferAttribute(this.surface.normals, 3));
    geometry.setAttribute('_cat', new BufferAttribute(cut, 4));
    geometry.setAttribute('_mep', new BufferAttribute(distanceToRim(at, rows, first.border, isPants), 1));
    geometry.setIndex(new BufferAttribute(faces, 1));
    this.material = new MeshPhysicalMaterial({ color, roughness: 0.78, sheen: 0.4, sheenRoughness: 0.5, side: DoubleSide });
    const [wrist, down] = cat.cotay, sleeve = new Vector3(...down);
    this.trim = { value: new Color() };
    const uniforms = { collar: { value: [cat.co, kieu.doc_co, kieu.chan_co ?? 0, kieu.vien] }, placket: { value: kieu.nep ?? 9 }, sleeveSeam: { value: new Vector3(...wrist).addScaledVector(sleeve, -kieu.tra_tay) }, sleeveLine: { value: sleeve }, trim: this.trim };
    this.material.onBeforeCompile = shader => {
      Object.assign(shader.uniforms, uniforms);
      shader.vertexShader = swap(shader.vertexShader, [['#include <common>', '#include <common>\nattribute vec4 _cat;\nattribute float _mep;\nvarying vec4 vCut;\nvarying float vRim;'], ['#include <begin_vertex>', '#include <begin_vertex>\nvCut = _cat;\nvRim = _mep;']]);
      shader.fragmentShader = swap(shader.fragmentShader, [
        ['#include <common>', `#include <common>\n${SEAMS}`],
        ['#include <color_fragment>', '#include <color_fragment>\nvec2 edge = edgesAt();\ndiffuseColor.rgb = mix(diffuseColor.rgb, trim, edge.x) * (1.0 - 0.4 * edge.y) * (gl_FrontFacing ? 1.0 : 0.55);'],
        // Chỗ vải quay đi khỏi mắt thì sẫm lại, cho đường bao của tay áo, vạt áo tách khỏi phần phía sau.
        ['#include <normal_fragment_maps>', `#include <normal_fragment_maps>\nfloat facing = abs(dot(normalize(normal), normalize(vViewPosition)));\ndiffuseColor.rgb *= mix(${OUTLINE}, 1.0, smoothstep(0.08, 0.5, facing));`],
      ]);
    };
    this.object = new Mesh(geometry, this.material);
    Object.assign(this.object, { castShadow: true, receiveShadow: true, frustumCulled: false });
    this.addButtons();
    this.setColor(color, trim);
    this.figure.object.add(this.object);
  }

  /** Khuy tết: một dây vải ngang và một hạt nút, dính vào vải ở giữa ngực. */
  addButtons() {
    const { vai, kieu } = this.data, { faces } = this.surface, at = this.surface.spread(vai), spots = [];
    for (const height of kieu.khuy) {
      let best = -1, least = Infinity;
      for (let v = 0; v < this.surface.rows; v++) {
        if (at[v * 3 + 2] < 0.02 || this.geometry.attributes._cat.array[v * 4 + 3] > 0.5) continue;
        const d = Math.hypot(at[v * 3] - kieu.nep, at[v * 3 + 1] - height);
        if (d < least) { least = d; best = v; }
      }
      spots.push({ vertex: best, slide: [kieu.nep - at[best * 3], height - at[best * 3 + 1]] });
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
    if (value && !this.object.visible) this.isFresh = true;
    this.object.visible = value;
    this.figure.skin.dressed.value = value ? 1 : 0;
  }

  /** Màu vải và màu viền. Không nói màu viền thì lấy tông sẫm của màu vải, vải tối thì viền sáng hơn. */
  setColor(color, trim) {
    this.material.color.set(color);
    this.material.sheenColor.copy(this.material.color).lerp(WHITE, 0.55); // ánh vải cùng tông với màu vải
    if (trim) this.trim.value.set(trim);
    else { const { h, s, l } = this.material.color.getHSL({}); this.trim.value.setHSL(h, Math.min(1, s * 1.15), l < 0.1 ? l * 3 + 0.12 : l * 0.28); }
    for (const { material } of this.buttons) material.color.copy(this.trim.value);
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

  /** Cho vải rũ yên ở tư thế hiện tại, dùng khi chụp ảnh tĩnh. */
  settle() {
    this.isFresh = true;
    this.update(STEP);
  }

  /** Chạy vải thêm delta giây theo tư thế hiện tại. Figure.update gọi vào đây. delta 0: chỉ dò tư thế, vải đứng nguyên. */
  update(delta) {
    if (!this.visible || !delta) return;
    this.followBones();
    const { cloth, guide, skin } = this, step = (guideBefore, skinBefore) => cloth.step({ guide: guide.now, guideBefore, skin: skin.now, skinBefore, facing: skin.turned, outward: guide.turned });
    if (this.isFresh || this.hasJumped()) {
      const { isFresh } = this;
      this.isFresh = false;
      this.wait = 0;
      cloth.place(isFresh ? guide.now : cloth.at.map((value, k) => value + guide.now[k] - guide.before[k])); // đang mặc thì mang theo cả nếp vải
      for (let i = 0; i < (isFresh ? SETTLE : CATCH_UP); i++) step(guide.now, skin.now);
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
