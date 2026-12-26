import { Color, DoubleSide, FrontSide, DataTexture, FloatType, MeshDepthMaterial, NearestFilter, Quaternion, RGBADepthPacking, RGBAFormat, Vector3 } from 'three';
import { dress } from './shader.js';

const BELLY = 0.6; // phần dài co giãn được của một cơ, còn lại là gân
const BULGE = 2.6; // tô đậm độ phồng so với thật cho dễ thấy
const THINNEST = -0.4, THICKEST = 0.95;
const WIDTH = 256; // hàng 0: góc xoay xương, 1: dời chỗ, 2: độ co của cơ, 3: màu tô của cơ
const TURN = 0, SHIFT = 1, SWELL = 2, PAINT = 3, ROWS = 4;

/** Người mẫu: bộ xương, thân, và từng cơ là một khối riêng tự co giãn theo tư thế. */
export class Figure {
  constructor(scene) {
    this.object = scene;
    this.view = { value: 0 };
    const body = scene.getObjectByName('than'), flesh = scene.getObjectByName('co');
    const { bones, boneInverses } = body.skeleton;
    Object.assign(this, { body, flesh, skeleton: scene.getObjectByName('xuong') });
    if (this.skeleton) {
      Object.assign(this.skeleton, { castShadow: true, receiveShadow: true, frustumCulled: false });
      this.show('muscles');
    }
    const { phong: reach, nhom: groups, co: muscles } = flesh.userData;
    this.groups = groups.map(({ ma: id, ten: name }) => ({ id, name }));
    this.bones = bones.map((bone, i) => ({
      bone, parent: bones.indexOf(bone.parent), turn: new Quaternion(), shift: new Vector3(),
      head: new Vector3().setFromMatrixPosition(boneInverses[i]).negate(),
    }));
    this.muscles = muscles.map(({ ten: name, viet: label, nhom, tam: isSheet, diem }) => ({
      name, label, group: groups[nhom]?.ma ?? null, isSheet, tension: 0, swell: 0,
      points: diem.map(([x, y, z, ...pull]) => {
        const holds = [];
        for (let i = 0; i < pull.length; i += 2) holds.push([this.bones[pull[i]], pull[i + 1]]);
        return { rest: new Vector3(x, y, z), holds };
      }),
    }));
    for (const muscle of this.muscles) muscle.rest = this.lengthOf(muscle);
    this.data = new Float32Array(WIDTH * ROWS * 4);
    this.texture = new DataTexture(this.data, WIDTH, ROWS, RGBAFormat, FloatType);
    this.texture.minFilter = this.texture.magFilter = NearestFilter;
    const uniforms = { view: this.view, figure: { value: this.texture }, figureSize: { value: { x: boneInverses[0].elements[0], y: reach } } };
    for (const mesh of [body, flesh]) {
      const isMuscle = mesh === flesh;
      mesh.castShadow = mesh.receiveShadow = true;
      mesh.frustumCulled = false;
      dress(mesh.material, uniforms, { isMuscle });
      mesh.customDepthMaterial = new MeshDepthMaterial({ depthPacking: RGBADepthPacking });
      dress(mesh.customDepthMaterial, uniforms, { isMuscle, visible: false });
    }
  }

  /** Chọn phần nhìn thấy: 'muscles' cơ (xương lộ ra ở chỗ không có cơ che, trừ bàn tay và bàn chân), 'bones' chỉ xương và đầu, 'both' xương với cơ mờ. */
  show(view) {
    const ghost = view === 'both';
    this.skeleton.geometry.setDrawRange(0, view === 'muscles' ? this.skeleton.userData.than * 3 : Infinity);
    this.flesh.visible = view !== 'bones';
    this.view.value = { muscles: 0, bones: 1, both: 2 }[view];
    this.flesh.castShadow = this.body.castShadow = !ghost;
    this.body.material.side = view === 'bones' ? DoubleSide : FrontSide;
    this.body.material.needsUpdate = true;
    Object.assign(this.flesh.material, { transparent: ghost, opacity: ghost ? 0.22 : 1, depthWrite: !ghost });
    this.flesh.material.needsUpdate = true;
  }

  /** Các cơ khớp với mã nhóm (vd 'nguc') hoặc tên cơ (vd 'Left soleus'). */
  find(id) { return this.muscles.filter(muscle => muscle.group === id || muscle.name === id); }

  /** Tô màu một nhóm hoặc một cơ. strength 0..1; tension: độ gồng thêm khi cơ không đổi chiều dài, 0..1. */
  paint(id, { color, strength = 1, tension = 0 }) {
    const { r, g, b } = new Color(color);
    this.muscles.forEach((muscle, i) => {
      if (muscle.group !== id && muscle.name !== id) return;
      muscle.tension = tension;
      this.data.set([r, g, b, strength], (WIDTH * PAINT + i) * 4);
    });
    this.texture.needsUpdate = true;
  }

  /** Bỏ mọi màu tô và độ gồng. */
  unpaint() {
    this.data.fill(0, WIDTH * PAINT * 4);
    for (const muscle of this.muscles) muscle.tension = 0;
    this.texture.needsUpdate = true;
  }

  /** Chiều dài (m) đường giữa của một cơ ở tư thế hiện tại. */
  lengthOf({ points }) {
    const last = new Vector3(), now = new Vector3(), held = new Vector3();
    let length = 0;
    points.forEach(({ rest, holds }, i) => {
      let total = 0;
      now.set(0, 0, 0);
      for (const [{ turn, shift }, weight] of holds) {
        now.addScaledVector(held.copy(rest).applyQuaternion(turn).add(shift), weight);
        total += weight;
      }
      now.divideScalar(total);
      if (i) length += now.distanceTo(last);
      last.copy(now);
    });
    return length;
  }

  /** Gọi sau mỗi lần đổi tư thế, khi ma trận của xương đã cập nhật. */
  update() {
    const { data } = this;
    this.bones.forEach((item, i) => {
      const { bone, parent, turn, shift, head } = item;
      turn.setFromRotationMatrix(bone.matrixWorld);
      // Cùng dấu với xương cha, để trộn góc xoay luôn đi đường ngắn.
      if (parent >= 0 && turn.dot(this.bones[parent].turn) < 0) turn.set(-turn.x, -turn.y, -turn.z, -turn.w);
      shift.setFromMatrixPosition(bone.matrixWorld).sub(head.clone().applyQuaternion(turn));
      turn.toArray(data, (WIDTH * TURN + i) * 4);
      shift.toArray(data, (WIDTH * SHIFT + i) * 4);
    });
    this.muscles.forEach((muscle, i) => {
      if (muscle.isSheet) return;
      // Thể tích cơ không đổi: ngắn lại bao nhiêu thì tiết diện to lên bấy nhiêu.
      const belly = Math.max(0.35, 1 + (this.lengthOf(muscle) / muscle.rest - 1) / BELLY);
      const swell = (belly ** -0.5 - 1) * BULGE + muscle.tension;
      const limit = swell < 0 ? THINNEST : THICKEST;
      muscle.swell = limit * Math.tanh(swell / limit);
      data[(WIDTH * SWELL + i) * 4] = muscle.swell;
    });
    this.texture.needsUpdate = true;
  }
}
