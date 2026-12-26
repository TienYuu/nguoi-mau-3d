import { Color, DoubleSide, FrontSide, DataTexture, FloatType, MeshDepthMaterial, NearestFilter, Quaternion, RGBADepthPacking, RGBAFormat, Vector3 } from 'three';
import { dress, dressBones } from './shader.js';
import { Outfit } from './outfit.js';
import { Shell } from './shell.js';
import { Skin } from './skin.js';
import { measureJoints } from './standard/joints.js';
import { STANDARD } from './standard/data.js';
import { balanceFibre, muscleData, stretchOf } from './standard/muscles.js';
import { creasePlane, CREASES } from './standard/press.js';
import { Skeleton } from './standard/skeleton.js';

const BELLY = 0.6; // phần dài co giãn được của một cơ, còn lại là gân
const BULGE = 2.6; // tô đậm độ phồng so với thật cho dễ thấy
const WORK = 0.35; // độ phồng thêm khi cơ gồng hết sức mà không đổi chiều dài
const THINNEST = -0.4, THICKEST = 0.95;
const STILL = new Quaternion();
const WIDTH = 256; // hàng 0: góc xoay xương, 1: dời chỗ, 2: độ co của cơ, cơ có đang ẩn không, có đang bóc lớp không, 3: màu tô của cơ, 4: xương thuộc khối nào ở từng nếp gấp, 5: mặt ngăn ở từng nếp gấp, 6 và 7: hai đầu của cơ còn cách chỗ bám thật bao nhiêu
const TURN = 0, SHIFT = 1, SWELL = 2, PAINT = 3, CREASE = 4, PLANE = 5, PULL = 6, ROWS = 8;

/** Tên xương trong tệp có dấu chấm trước L, R; three.js bỏ dấu chấm đi. */
const fileName = name => name.replace(/(?<=\w)([LR])$/, '.$1');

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
    }
    const { phong: reach, nhom: groups, co: muscles } = flesh.userData;
    this.muscles = [];
    this.groups = groups.map(({ ma: id, ten: name }) => ({ id, name }));
    this.bones = bones.map((bone, i) => ({
      bone, parent: bones.indexOf(bone.parent), turn: new Quaternion(), shift: new Vector3(),
      head: new Vector3().setFromMatrixPosition(boneInverses[i]).negate(),
    }));
    this.rig = new Skeleton(this.bones.map(({ bone, parent, head }) => ({ name: fileName(bone.name), parent: parent < 0 ? null : fileName(bones[parent].name), head: head.toArray() })));
    this.angles = measureJoints(this.rig, this.rig.place());
    this.muscles = muscles.map(({ ten: name, viet: label, nhom, tam: isSheet, lop: layer = 1, diem, bam = [] }) => ({
      name, label, group: groups[nhom]?.ma ?? null, isSheet, layer, tension: 0, work: 0, swell: 0, data: muscleData(name),
      points: diem.map(([x, y, z, ...pull]) => {
        return { rest: new Vector3(x, y, z), holds: this.holdsOf(pull) };
      }),
      anchors: bam.map(({ dau: end, vuon: reach, vt, tam, nach: slack, xuong, co }) => ({ end, reach, slack, rest: new Vector3(...vt), center: new Vector3(...tam), bone: this.holdsOf(xuong), flesh: this.holdsOf(co) })),
    }));
    for (const muscle of this.muscles) {
      const { data } = muscle;
      muscle.rest = this.lineOf(muscle);
      if (data) data.atRest = stretchOf(data, this.angles);
      if (data?.fibre) data.restAlong = balanceFibre(data, data.atRest).along;
    }
    this.data = new Float32Array(WIDTH * ROWS * 4);
    this.bones.forEach((_, i) => {
      const name = this.rig.names[i].replace(/\.[LR]$/, '');
      this.data.set(CREASES.map(({ upper, lower }) => (upper.includes(name) ? 1 : lower.includes(name) ? -1 : 0)), (WIDTH * CREASE + i) * 4);
    });
    this.texture = new DataTexture(this.data, WIDTH, ROWS, RGBAFormat, FloatType);
    this.texture.minFilter = this.texture.magFilter = NearestFilter;
    const uniforms = this.uniforms = { view: this.view, figure: { value: this.texture }, figureSize: { value: { x: boneInverses[0].elements[0], y: reach } } };
    for (const mesh of [body, flesh]) {
      const isMuscle = mesh === flesh;
      mesh.castShadow = mesh.receiveShadow = true;
      mesh.frustumCulled = false;
      dress(mesh.material, uniforms, { isMuscle });
      mesh.customDepthMaterial = new MeshDepthMaterial({ depthPacking: RGBADepthPacking });
      dress(mesh.customDepthMaterial, uniforms, { isMuscle, visible: false });
    }
    if (this.skeleton?.geometry.attributes._tam) {
      this.skeleton.customDepthMaterial = new MeshDepthMaterial({ depthPacking: RGBADepthPacking });
      for (const material of [this.skeleton.material, this.skeleton.customDepthMaterial]) dressBones(material, uniforms);
    }
    this.show('muscles');
  }

  /** [xương, trọng số, xương, trọng số...] trong tệp thành từng cặp, tổng trọng số bằng 1. */
  holdsOf(pull) {
    const total = pull.reduce((sum, value, i) => sum + (i % 2 ? value : 0), 0);
    return pull.flatMap((value, i) => (i % 2 ? [] : [[this.bones[value], pull[i + 1] / total]]));
  }

  /** Thêm lớp da và đầu người (model/lop-da.bin). Sau đó show('skin') xem được lớp da, và đầu trơn được thay ở mọi cách xem. */
  addSkin(buffer) {
    this.skin = new Skin(this, buffer);
    this.show('skin');
  }

  /** Thêm vỏ cơ (model/vo-co.bin, hoặc bản nhẹ vo-co-nhe.bin chỉ có dáng liền khối), phiên bản lớp cơ thứ hai: show('shell') các cơ nằm khít nhau, show('blocks') tách khối. Lớp cơ thường vẫn giữ nguyên. */
  addShell(buffer) {
    this.shell = new Shell(this, buffer);
    return this.shell;
  }

  /** Mặc quần áo (model/ao-luyen-cong.bin). Chỉ thấy khi xem lớp da. options: { color } màu vải. */
  addOutfit(buffer, options) {
    if (!this.skin) throw new Error('Quần áo mặc ngoài lớp da, hãy gọi addSkin trước');
    this.outfit = new Outfit(this, buffer, options);
    this.wear(true);
    return this.outfit;
  }

  /** Mặc hay cởi. */
  wear(isWorn) {
    this.isWorn = isWorn;
    if (this.outfit) this.outfit.visible = isWorn && this.isSkin;
  }

  /** Chọn phần nhìn thấy: 'skin' lớp da (chỉ khi đã addSkin), 'shell' và 'blocks' vỏ cơ liền khối và tách khối (chỉ khi đã addShell), 'muscles' cơ (xương lộ ra ở chỗ không có cơ che, trừ bàn tay và bàn chân), 'bones' chỉ bộ xương, có cả hộp sọ, 'both' xương với cơ mờ, 'deep' bóc lớp cơ ngoài để thấy lớp giữa và lớp sâu, 'core' bóc cả hai, chỉ còn lớp sâu sát xương. */
  show(view) {
    const isSkin = view === 'skin';
    if (isSkin && !this.skin) throw new Error('Chưa có lớp da, hãy gọi addSkin trước');
    const isShell = view === 'shell' || view === 'blocks';
    if (isShell && !this.shell) throw new Error('Chưa có vỏ cơ, hãy gọi addShell trước');
    this.shell?.show(isShell, view === 'blocks');
    const ghost = view === 'both', peeled = { deep: 1, core: 2 }[view] ?? 0;
    if (this.skeleton) { // cuối lưới xương là hộp sọ: chỉ hiện khi xem riêng bộ xương, thay cho đầu trơn
      const { geometry, userData: { than: core, so: skull = 0 } } = this.skeleton;
      geometry.setDrawRange(0, view === 'muscles' ? core * 3 : view === 'bones' ? Infinity : geometry.index.count - skull * 3);
    }
    const isSkull = view === 'bones' && this.skeleton?.userData.so > 0;
    this.skin?.show(isSkin, !isSkull && !isShell);
    this.isSkin = isSkin;
    this.wear(this.isWorn);
    this.body.visible = !isSkin && !isSkull && !isShell;
    if (this.skeleton) this.skeleton.visible = !isSkin && !isShell;
    this.flesh.visible = view !== 'bones' && !isSkin && !isShell;
    this.flesh.geometry.setDrawRange(0, peeled ? Infinity : (this.flesh.userData.lop_tren ?? Infinity) * 3); // cơ sâu nằm cuối lưới, lúc bị che thì khỏi vẽ
    this.muscles.forEach(({ layer }, i) => { this.data.set([layer <= peeled ? 1 : 0, peeled ? 1 : 0], (WIDTH * SWELL + i) * 4 + 1); });
    this.texture.needsUpdate = true;
    this.view.value = { skin: 0, shell: 0, blocks: 0, muscles: 0, bones: 1, both: 2, deep: 1, core: 1 }[view];
    this.flesh.castShadow = this.body.castShadow = !ghost;
    this.body.material.side = view === 'bones' || peeled ? DoubleSide : FrontSide;
    this.body.material.needsUpdate = true;
    Object.assign(this.flesh.material, { transparent: ghost, opacity: ghost ? 0.22 : 1, depthWrite: !ghost });
    this.flesh.material.needsUpdate = true;
  }

  /** Các cơ khớp với mã nhóm (vd 'nguc') hoặc tên cơ (vd 'Left soleus'). */
  find(id) { return this.muscles.filter(muscle => muscle.group === id || muscle.name === id); }

  /** Kiểu xem để thấy được nhóm hoặc cơ này: 'muscles' nếu nằm ngoài, 'deep' hoặc 'core' nếu bị cơ khác che kín. */
  viewFor(id) { return ['muscles', 'deep', 'core'][Math.min(...this.find(id).map(({ layer }) => layer)) - 1] ?? 'muscles'; }

  /** Tô màu một nhóm hoặc một cơ. strength 0..1; tension: độ gồng thêm khi cơ không đổi chiều dài, 0..1. */
  paint(id, { color, strength = 1, tension = 0 }) {
    const { r, g, b } = new Color(color);
    this.muscles.forEach((muscle, i) => {
      if (muscle.group !== id && muscle.name !== id) return;
      muscle.tension = tension;
      this.data.set([r, g, b, muscle.isSheet && muscle.group === 'lung_duoi' ? 1 + strength : strength], (WIDTH * PAINT + i) * 4);
    });
    if (id === 'lung_duoi') { // cơ dựng sống bị mạc và phần gân cơ lưng rộng phủ kín: tô lên hai tấm đó (số âm: chỉ tô gân), không thì chẳng thấy gì
      this.muscles.forEach(({ name }, i) => {
        const at = (WIDTH * PAINT + i) * 4;
        if (/latissimus/.test(name) && this.data[at + 3] <= 0) this.data.set([r, g, b, -strength], at);
      });
    }
    this.texture.needsUpdate = true;
  }

  /** Tô từng cơ theo số liệu: pick(muscle) trả về [đỏ, lục, lam, độ đậm], mỗi số 0..1. */
  tint(pick) {
    this.muscles.forEach((muscle, i) => this.data.set(pick(muscle), (WIDTH * PAINT + i) * 4));
    this.texture.needsUpdate = true;
  }

  /** Bỏ mọi màu tô và độ gồng. */
  unpaint() {
    this.data.fill(0, WIDTH * PAINT * 4, WIDTH * (PAINT + 1) * 4);
    for (const muscle of this.muscles) muscle.tension = muscle.work = 0;
    this.texture.needsUpdate = true;
  }

  /**
   * Chiều dài (m) của một cơ kể cả gân, ở tư thế của lần update() gần nhất.
   * Cơ có số đo cánh tay đòn trong quy chuẩn thì tính từ góc khớp, cơ khác đo theo đường giữa của khối cơ.
   */
  lengthOf(muscle) {
    return muscle.data ? muscle.rest + stretchOf(muscle.data, this.angles) - muscle.data.atRest : this.lineOf(muscle);
  }

  /** Chiều dài (m) đường giữa của khối cơ. */
  lineOf({ points }) {
    const last = new Vector3(), now = new Vector3(), held = new Vector3();
    let length = 0;
    points.forEach(({ rest, holds }, i) => {
      now.set(0, 0, 0);
      for (const [{ turn, shift }, weight] of holds) now.addScaledVector(held.copy(rest).applyQuaternion(turn).add(shift), weight);
      if (i) length += now.distanceTo(last);
      last.copy(now);
    });
    return length;
  }

  /** Chỗ bám của cơ trên xương (xương đi đâu nó đi đó) trừ đi chỗ mà khối cơ tự tới được: phần gân còn phải kéo theo. */
  pullOf({ rest, center, slack, bone, flesh }) {
    const held = new Vector3(), onBone = new Vector3(), moved = new Vector3(), spread = new Vector3(), turn = new Quaternion(0, 0, 0, 0);
    for (const [{ turn: q, shift }, weight] of bone) onBone.addScaledVector(held.copy(rest).applyQuaternion(q).add(shift), weight);
    for (const [{ turn: q, shift }, weight] of flesh) {
      moved.addScaledVector(held.copy(center).applyQuaternion(q).add(shift), weight);
      spread.addScaledVector(held.copy(rest).applyQuaternion(q).add(shift), weight);
      turn.set(turn.x + q.x * weight, turn.y + q.y * weight, turn.z + q.z * weight, turn.w + q.w * weight);
    }
    return onBone.sub(rest.clone().sub(center).applyQuaternion(turn.normalize()).add(moved).lerp(spread, slack));
  }

  /** Tư thế hiện tại, dùng cho các hàm trong quy chuẩn (checkPose, balance, efforts...). */
  get pose() {
    const pose = { at: {}, turn: {} };
    this.bones.forEach(({ bone, turn }, i) => { const name = this.rig.names[i]; pose.at[name] = new Vector3().setFromMatrixPosition(bone.matrixWorld); pose.turn[name] = turn; });
    return pose;
  }

  /** Cho cơ gồng theo mức gắng sức của từng nhóm (kết quả `groups` của efforts), 0..1. Không truyền gì thì thả lỏng hết. */
  drive(groups = {}) {
    for (const muscle of this.muscles) muscle.work = Math.min(1, groups[`${muscle.group}.${/left/i.test(muscle.name) ? 'L' : 'R'}`] ?? 0);
  }

  /** Đặt tư thế từ kết quả của buildPose. root: vị trí khớp gốc, bỏ trống thì giữ nguyên. */
  setTurns(turns, root) {
    this.bones.forEach(({ bone }, i) => { bone.quaternion.copy(turns[this.rig.names[i]] ?? STILL); });
    if (root) this.bones[0].bone.position.copy(root);
  }

  /** Cơ ép vào nhau ở khuỷu, gối, háng: ghi mặt ngăn cho shader, để hai khối không đi xuyên qua nhau mà phình sang bên. */
  press(pose) {
    const { spread, soft } = STANDARD.press;
    CREASES.forEach((area, k) => ['L', 'R'].forEach((side, s) => {
      const { pivot, normal, inner, strength } = creasePlane(area, pose, side), at = (WIDTH * PLANE + (k * 2 + s) * 3) * 4;
      this.data.set([...normal, strength, ...pivot, spread, ...inner, soft], at);
    }));
  }

  /** Gọi sau mỗi lần đổi tư thế, khi ma trận của xương đã cập nhật. delta: số giây từ lần gọi trước, để vải rơi đúng nhịp. */
  update(delta = 1 / 60) {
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
    const { pose } = this;
    this.press(pose);
    this.angles = measureJoints(this.rig, pose);
    this.muscles.forEach((muscle, i) => {
      for (const anchor of muscle.anchors) data.set([...this.pullOf(anchor), anchor.reach], (WIDTH * (PULL + anchor.end) + i) * 4);
      if (muscle.isSheet) return;
      const { data: known, rest, work } = muscle;
      let change = this.lengthOf(muscle) - rest;
      if (known?.fibre) { // phần gân giãn ra không làm bụng cơ dài thêm, và cơ gồng thì kéo gân dài ra còn bụng cơ ngắn lại
        Object.assign(muscle, balanceFibre(known, stretchOf(known, this.angles), work));
        change = muscle.along - known.restAlong;
      }
      // Thể tích cơ không đổi: ngắn lại bao nhiêu thì tiết diện to lên bấy nhiêu.
      const belly = Math.max(0.35, 1 + change / rest / BELLY);
      if (!known?.fibre) muscle.fibre = belly;
      const swell = (belly ** -0.5 - 1) * BULGE + muscle.tension + work * WORK;
      const limit = swell < 0 ? THINNEST : THICKEST;
      muscle.swell = limit * Math.tanh(swell / limit);
      data[(WIDTH * SWELL + i) * 4] = muscle.swell;
    });
    this.texture.needsUpdate = true;
    this.outfit?.update(delta);
  }
}
