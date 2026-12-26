import { Quaternion } from 'three';
import { clamp, DEG, ramp, SIDES, STANDARD } from './data.js';
import { armReference, limitJoints, REGIONS } from './joints.js';
import { axis, between, inside, spin } from './skeleton.js';

const X = axis(1, 0, 0), Y = axis(0, 1, 0), Z = axis(0, 0, 1);
const { couplings, spine } = STANDARD;

/** Góc xoay từ véc tơ xoay (độ): gập, xoay sang trái, nghiêng sang trái. */
function threeWay(flex, turn, lean) {
  const v = axis(flex, turn, -lean), size = v.length();
  return size < 1e-9 ? new Quaternion() : spin(v.divideScalar(size), size);
}

/** Chia góc của một vùng cột sống cho từng đốt theo tầm riêng của đốt, kèm nghiêng do xoay kéo theo. */
function spineTurns(turns, get, coupled) {
  const extra = {};
  if (coupled) {
    const { lumbar, lumbarAt, neck, neckAt, neckShare } = couplings.spine, low = clamp(get('lumbar.turn') / lumbarAt, -1, 1), high = clamp(get('neck.turn') / neckAt, -1, 1) * neckShare;
    let sum = 0;
    for (const [bone, lean] of Object.entries(lumbar)) { extra[bone] = lean * low; sum += lean * low; }
    for (const bone of REGIONS.thorax.slice(1)) extra[bone] = (extra[bone] ?? 0) - sum / (REGIONS.thorax.length - 1); // lưng trên nghiêng bù lại cho vai ngang
    sum = 0;
    for (const [bone, lean] of Object.entries(neck)) { extra[bone] = lean * high; sum += lean * high; }
    for (const bone of ['C1', 'head']) extra[bone] = -sum / 2; // hai khớp trên cùng nghiêng bù cho đầu thẳng
  }
  for (const [region, bones] of Object.entries(REGIONS)) {
    const flex = get(`${region}.flex`), turn = get(`${region}.turn`), lean = get(`${region}.lean`), way = flex < 0 ? 1 : 0;
    const total = [way, 2, 3].map(i => bones.reduce((sum, bone) => sum + spine[bone][i], 0));
    for (const bone of bones) turns[bone] = threeWay(flex * spine[bone][way] / total[0], turn * spine[bone][2] / total[1], lean * spine[bone][3] / total[2] + (extra[bone] ?? 0));
  }
}

/** Nhịp vai: phần xương đòn và bả vai tự làm khi cánh tay đưa tới hướng u (hệ lồng ngực, x ra ngoài). */
export function shoulderRhythm(u) {
  const { start, span, clavicle, scapula, axis: [ax, ay, az] } = couplings.shoulder;
  const share = ramp(start, start + span, u.angleTo(axis(0, -1, 0)) * DEG), forward = clavicle.forward * ramp(0, 1, (u.z * .8 - u.x * .6 + .05) / 1.1) * (1 - share) - clavicle.back * share;
  return { share, lift: clavicle.up * share, forward, roll: clavicle.roll * share, upward: scapula.up * share, tilt: scapula.tilt * share, inward: Math.max(forward, 0) * scapula.follow[0] + Math.min(forward, 0) * scapula.follow[1] + scapula.back * share, plate: axis(ax, ay, az) };
}

function armTurns(skeleton, turns, get, side, sign, shrug) {
  const own = skeleton.sides[side], bone = name => `${name}.${side}`, raise = get('shoulder.raise') / DEG, plane = get('shoulder.plane') / DEG;
  const u = axis(Math.sin(raise) * Math.cos(plane), -Math.cos(raise), Math.sin(raise) * Math.sin(plane)), rhythm = shoulderRhythm(u), { rest } = skeleton;
  const roll = rest[bone('shoulder01')].clone().sub(rest[bone('clavicle')]).normalize(), plate = rhythm.plate.clone().setX(-sign * rhythm.plate.x), across = axis(rhythm.plate.z, 0, sign * rhythm.plate.x);
  const clavicle = spin(Y, -sign * rhythm.forward).multiply(spin(Z, sign * (rhythm.lift + shrug))).multiply(spin(roll, -sign * rhythm.roll));
  const scapula = spin(Y, -sign * rhythm.inward).multiply(spin(plate, sign * (rhythm.upward + shrug * .35))).multiply(spin(across, -rhythm.tilt));
  turns[bone('clavicle')] = clavicle;
  turns[bone('shoulder01')] = clavicle.clone().invert().multiply(scapula);

  // Cánh tay: đặt hướng xương trước, rồi xoay quanh trục của nó tới đúng góc xoay ngoài.
  const { low, shift } = armReference(u), bend = low.clone().applyQuaternion(spin(u, -(get('shoulder.turn') + shift)));
  for (const v of [u, bend]) v.x *= sign;
  const aim = between(own.upper, u), now = own.bend.clone().applyQuaternion(aim), twist = Math.atan2(now.clone().cross(bend).dot(u), now.dot(bend)) * DEG;
  const humerus = spin(u, twist).multiply(aim), half = spin(u, twist / 2).multiply(aim);
  turns[bone('upperarm01')] = scapula.clone().invert().multiply(half);
  turns[bone('upperarm02')] = half.clone().invert().multiply(humerus);

  const bentAtRest = own.upper.angleTo(own.lower) * DEG;
  turns[bone('lowerarm01')] = spin(own.hinge, get('elbow.flex') - bentAtRest);
  // Sấp, ngửa: xương quay lượn quanh xương trụ, trục đi từ chỏm quay tới cổ tay.
  const spindle = rest[bone('wrist')].clone().sub(rest[bone('lowerarm02')]).normalize(), inner = own.bend.clone().applyQuaternion(spin(own.hinge, bentAtRest));
  const flat = v => v.clone().addScaledVector(own.lower, -v.dot(own.lower)).normalize(), turnedAtRest = 90 - flat(own.palm).angleTo(inner) * DEG;
  turns[bone('lowerarm02')] = spin(spindle, -sign * (get('forearm.turn') - turnedAtRest));
  const bow = Math.sin(get('wrist.flex') / DEG), tilt = Math.sin(get('wrist.lean') / DEG);
  const along = own.finger.clone().multiplyScalar(Math.sqrt(Math.max(.05, 1 - bow * bow - tilt * tilt))).addScaledVector(own.palm, -bow).addScaledVector(own.thumb, -tilt).normalize();
  turns[bone('wrist')] = between(along, inside(turns[bone('lowerarm02')], own.lower));
  const curl = get('fingers.curl') || 0;
  for (let finger = 2; finger <= 5; finger++) {
    const joint = k => bone(`finger${finger}-${k}`), line = rest[joint(2)].clone().sub(rest[joint(1)]).normalize(), hinge = line.cross(own.palm).normalize();
    [62, 84, 45].forEach((degrees, k) => { turns[joint(k + 1)] = spin(hinge, degrees * curl); });
  }
}

function legTurns(skeleton, turns, get, side, sign) {
  const own = skeleton.sides[side], bone = name => `${name}.${side}`;
  const thigh = spin(X, -get('hip.flex')).multiply(spin(Z, sign * get('hip.out'))).multiply(spin(Y, sign * get('hip.turn')));
  const swing = between(own.thigh, own.thigh.clone().applyQuaternion(thigh)), half = swing.slerp(thigh, .5);
  turns[bone('upperleg01')] = half;
  turns[bone('upperleg02')] = half.clone().invert().multiply(thigh);
  const knee = get('knee.flex'), { turn, within, shown } = couplings.knee, unlock = turn * shown * ramp(0, within, knee); // gối vừa gập thì cẳng chân xoay vào trong
  turns[bone('lowerleg01')] = spin(X, knee).multiply(spin(own.shank, sign * unlock));
  const shin = get('shin.turn') + unlock;
  turns[bone('lowerleg02')] = spin(own.shank, -sign * shin);
  turns[bone('foot')] = spin(X, -get('ankle.flex'));
  turns[bone('toes')] = spin(X, -get('toe.flex'));
}

/**
 * Dựng tư thế từ góc khớp, tự thêm nhịp vai, chia đốt sống, khoá gối. Góc không ghi là 0 (đứng thẳng, tay buông).
 * limit: 'normal', 'reach' hoặc null (không giới hạn). coupled: false để bỏ phần nghiêng kéo theo ở cột sống.
 * Trả về { turns, pose, angles, changes }; turns dùng để đặt góc xoay của xương.
 */
export function buildPose(skeleton, angles, { limit = 'reach', loaded, coupled = true, root } = {}) {
  const { angles: used, changes } = limit ? limitJoints(angles, { level: limit, loaded }) : { angles: { ...angles }, changes: [] }, turns = {}, get = id => used[id] ?? 0;
  turns.root = threeWay(get('pelvis.flex'), get('pelvis.turn'), get('pelvis.lean'));
  spineTurns(turns, get, coupled);
  for (const [side, sign] of SIDES) {
    const own = id => get(`${id}.${side}`);
    armTurns(skeleton, turns, own, side, sign, own('scapula.lift'));
    legTurns(skeleton, turns, own, side, sign);
  }
  return { turns, pose: skeleton.place(turns, root), angles: used, changes };
}

/** Cúi người đúng nhịp: chia tổng góc cúi cho thắt lưng và háng. Lúc đầu thắt lưng gập nhiều hơn, về sau gần như chỉ còn háng. */
export function bendRhythm(total) {
  let lumbar = 0, from = 0;
  for (const [until, share] of couplings.bend.ratio) {
    lumbar += Math.max(0, Math.min(total, until) - from) * share / (1 + share);
    from = until;
  }
  return { lumbar, hip: total - lumbar };
}

/** Nhịp giật ít nhất: đi từ 0 tới 1, bắt đầu và dừng đều êm. */
export const smooth = t => { const x = clamp(t, 0, 1); return x * x * x * (10 - 15 * x + 6 * x * x); };

/** Thời gian ngắn nhất (giây) để đi từ bộ góc này sang bộ góc kia mà không khớp nào vượt tốc độ `fastest` (độ mỗi giây). */
export function shortestTime(from, to, fastest = STANDARD.motion.controlled) {
  return Object.keys({ ...from, ...to }).reduce((time, id) => Math.max(time, STANDARD.motion.peak * Math.abs((to[id] ?? 0) - (from[id] ?? 0)) / fastest), 0);
}

/** Góc khớp lúc `time` của một động tác. keys: [{ time, angles }], giữa hai mốc đi theo nhịp giật ít nhất. */
export function anglesAt(keys, time) {
  const next = keys.findIndex(key => key.time > time);
  if (next < 0) return { ...keys.at(-1).angles };
  if (!next) return { ...keys[0].angles };
  const a = keys[next - 1], b = keys[next], t = smooth((time - a.time) / (b.time - a.time));
  return Object.fromEntries(Object.keys({ ...a.angles, ...b.angles }).map(id => [id, (a.angles[id] ?? 0) * (1 - t) + (b.angles[id] ?? 0) * t]));
}
