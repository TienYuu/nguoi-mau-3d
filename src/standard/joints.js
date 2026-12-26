import { Quaternion } from 'three';
import { clamp, DEG, JOINTS, ramp, SIDES, STANDARD, wrap } from './data.js';
import { axis, between, inside } from './skeleton.js';

const DOWN = axis(0, -1, 0), UP = axis(0, 1, 0), FRONT = axis(0, 0, 1);
export const REGIONS = { lumbar: ['L5', 'L4', 'L3', 'L2', 'L1'], thorax: Array.from({ length: 12 }, (_, i) => `T${12 - i}`), neck: ['C7', 'C6', 'C5', 'C4', 'C3', 'C2', 'C1', 'head'] };

/** Véc tơ xoay (độ) quanh ba trục: gập ra trước, xoay sang trái, nghiêng sang trái. */
function threeWays(turn) {
  const q = turn.w < 0 ? new Quaternion(-turn.x, -turn.y, -turn.z, -turn.w) : turn, half = Math.acos(clamp(q.w, -1, 1)), size = half < 1e-6 ? 2 * DEG : 2 * half * DEG / Math.sin(half);
  return [q.x * size, q.y * size, -q.z * size];
}

/** Tách góc xoay thành quay quanh x của xương gốc, rồi z ở giữa, rồi y của xương ngoài (thứ tự của ISB cho háng và gối). */
function hingeAngles({ x, y, z, w }) {
  const m00 = 1 - 2 * (y * y + z * z), m01 = 2 * (x * y - z * w), m02 = 2 * (x * z + y * w), m11 = 1 - 2 * (x * x + z * z), m21 = 2 * (y * z + x * w);
  return [Math.atan2(m21, m11) * DEG, Math.asin(clamp(-m01, -1, 1)) * DEG, Math.atan2(m02, m00) * DEG];
}

const signedAngle = (from, to, around) => Math.atan2(from.clone().cross(to).dot(around), from.dot(to)) * DEG;
const mirror = (v, sign) => v.setX(v.x * sign);

/**
 * Mốc 0 của xoay cánh tay, khi cánh tay hướng u (hệ lồng ngực, x ra ngoài).
 * Tay buông: khuỷu gập thì cẳng tay chỉ ra trước. Tay giơ ngang: cẳng tay nằm ngang. Ở giữa thì chuyển dần.
 */
export function armReference(u) {
  const low = FRONT.clone().applyQuaternion(between(DOWN, u)), level = u.clone().cross(UP);
  if (level.lengthSq() < 1e-6) return { low, shift: 0 };
  return { low, shift: ramp(20, 60, u.angleTo(DOWN) * DEG) * wrap(-signedAngle(low, level.normalize(), u)) };
}

/**
 * Nhịp vai: phần xương đòn và bả vai tự làm khi cánh tay đưa tới hướng u (hệ lồng ngực, x ra ngoài).
 * forward dương là bả vai trượt ra trước, âm là khép về phía cột sống. Khuỷu lùi về ngang hoặc sau thân (đáy chống đẩy, cuối nhịp kéo xà, chèo tạ) thì bả vai tự khép thêm.
 */
export function shoulderRhythm(u) {
  const { start, span, clavicle, scapula, pull, axis: [ax, ay, az] } = STANDARD.couplings.shoulder;
  const raise = u.angleTo(DOWN) * DEG, share = ramp(start, start + span, raise), base = clavicle.forward * ramp(0, 1, (u.z * .8 - u.x * .6 + .05) / 1.1) * (1 - share) - clavicle.back * share, [a, b, c, d] = pull.raise;
  const drawn = pull.most * ramp(-pull.front, -pull.behind, -u.z) * ramp(a, b, raise) * (1 - ramp(c, d, raise));
  return {
    share, lift: clavicle.up * share, forward: base - drawn, roll: clavicle.roll * share, upward: scapula.up * share, tilt: scapula.tilt * share,
    inward: Math.max(base, 0) * scapula.follow[0] + Math.min(base, 0) * scapula.follow[1] + scapula.back * share - drawn * pull.follow, plate: axis(ax, ay, az),
  };
}

/**
 * Đo mọi góc khớp của một tư thế, đơn vị độ. Mã góc giống trong chuan.json, thêm:
 * 'pelvis.flex', 'pelvis.turn', 'pelvis.lean' (khung chậu so với mặt đất), 'shoulder.plane' (0 là sang bên, 90 là ra trước) 'shin.turn' (cẳng chân và bàn chân xoay ngoài so với đùi)
 * và 'scapula.back' (cả nhịp vai lẫn phần chủ động, bả vai khép về cột sống bao nhiêu so với lúc đứng yên).
 */
export function measureJoints(skeleton, pose) {
  const { turn, at } = pose, angles = {}, relative = (a, b) => turn[a].clone().invert().multiply(turn[b]);
  [angles['pelvis.flex'], angles['pelvis.turn'], angles['pelvis.lean']] = threeWays(turn.root);
  for (const [region, bones] of Object.entries(REGIONS)) {
    const total = [0, 0, 0];
    for (const bone of bones) threeWays(relative(skeleton.parent[bone], bone)).forEach((value, i) => { total[i] += value; });
    ['flex', 'turn', 'lean'].forEach((way, i) => { angles[`${region}.${way}`] = total[i]; });
  }
  for (const [side, sign] of SIDES) {
    const own = skeleton.sides[side], bone = name => `${name}.${side}`, set = (id, value) => { angles[`${id}.${side}`] = value; };
    const to = (a, b) => at[bone(b)].clone().sub(at[bone(a)]).normalize();

    const upper = to('upperarm01', 'lowerarm01'), lower = to('lowerarm01', 'wrist'), u = mirror(inside(turn.nguc, upper), sign);
    const raise = u.angleTo(DOWN) * DEG, humerus = turn[bone('upperarm02')];
    set('shoulder.raise', raise);
    set('shoulder.plane', raise < 1 || raise > 179 ? 0 : Math.atan2(u.z, u.x) * DEG);
    // Bả vai: xem xương đòn chỉ hướng nào, bớt đi phần nhịp vai tự làm thì còn phần chủ động.
    const collar = mirror(inside(turn.nguc, to('clavicle', 'shoulder01')), sign), still = mirror(skeleton.rest[bone('shoulder01')].clone().sub(skeleton.rest[bone('clavicle')]).normalize(), sign), rhythm = shoulderRhythm(u);
    const lift = Math.asin(clamp(collar.y / Math.hypot(still.x, still.y), -1, 1)) * DEG - Math.atan2(still.y, still.x) * DEG, reach = still.x * Math.cos(lift / DEG) - still.y * Math.sin(lift / DEG);
    const forward = wrap((Math.atan2(collar.z, collar.x) - Math.atan2(still.z, reach)) * DEG);
    set('scapula.lift', lift - rhythm.lift); set('scapula.out', forward - rhythm.forward); set('scapula.back', -forward);
    const bend = mirror(inside(turn.nguc, own.bend.clone().applyQuaternion(humerus)), sign), { low, shift } = armReference(u);
    set('shoulder.turn', wrap(-signedAngle(low, bend, u) - shift));
    const elbow = signedAngle(upper, lower, own.hinge.clone().applyQuaternion(humerus));
    set('elbow.flex', elbow);
    const palm = own.palm.clone().applyQuaternion(turn[bone('lowerarm02')]), back = own.bend.clone().applyQuaternion(humerus);
    const inner = back.multiplyScalar(Math.cos(elbow / DEG)).addScaledVector(upper, -Math.sin(elbow / DEG)); // hướng gập khuỷu, vuông góc cẳng tay
    set('forearm.turn', 90 - Math.abs(signedAngle(inner, palm.addScaledVector(lower, -palm.dot(lower)).normalize(), lower)));
    const along = inside(turn[bone('wrist')], lower);
    set('wrist.flex', Math.asin(clamp(-along.dot(own.palm), -1, 1)) * DEG);
    set('wrist.lean', Math.asin(clamp(-along.dot(own.thumb), -1, 1)) * DEG);

    const [hipX, hipZ, hipY] = hingeAngles(relative('root', bone('upperleg02')));
    set('hip.flex', wrap(-hipX + 30) - 30); set('hip.out', sign * hipZ); set('hip.turn', sign * hipY);
    const [knee] = hingeAngles(relative(bone('upperleg02'), bone('lowerleg01')));
    set('knee.flex', wrap(knee - 90) + 90);
    set('shin.turn', sign * hingeAngles(relative(bone('upperleg02'), bone('lowerleg02')))[2]);
    const shank = to('lowerleg01', 'foot').negate(), foot = own.toe.clone().applyQuaternion(turn[bone('foot')]);
    set('ankle.flex', (own.shank.clone().negate().angleTo(own.toe) - shank.angleTo(foot)) * DEG);
    set('toe.flex', -hingeAngles(relative(bone('foot'), bone('toes')))[0]);
  }
  return angles;
}

/**
 * Tầm cho phép của mọi khớp ở tư thế này, có tính cơ bắc qua hai khớp và việc bàn chân, bàn tay có chịu lực hay không.
 * level: 'normal' (người bình thường) hoặc 'reach' (hết tầm). loaded: các mã khớp đang chịu lực, vd new Set(['ankle.flex.L']).
 */
export function jointLimits(angles, { level = 'normal', loaded = new Set() } = {}) {
  const pick = level === 'reach' ? 1 : 0, limits = {}, reason = {};
  for (const { id, normal, reach, loaded: heavy } of JOINTS) limits[id] = [...(heavy && loaded.has(id) ? heavy : pick ? reach : normal)];
  for (const [side] of SIDES) {
    const get = id => angles[`${id}.${side}`] ?? 0, plane = get('shoulder.plane') / DEG, high = get('shoulder.raise');
    const special = { front: Math.max(0, Math.sin(plane)) * Math.min(1, high / 60), raise: clamp(high / 90, 0, 1) };
    for (const rule of STANDARD.twoJoint) {
      const id = `${rule.joint}.${side}`, base = (rule.loaded && loaded.has(id) ? rule.loaded : rule.base)[pick];
      const value = base + Object.entries(rule.per).reduce((sum, [key, share]) => sum + share * (key in special ? special[key] : clamp(get(key), 0, rule.cap?.[key] ?? 180)), 0);
      const edge = rule.limit === 'max' ? 1 : 0;
      if (edge ? value < limits[id][1] : value > limits[id][0]) { limits[id][edge] = value; reason[id] = rule.id; }
    }
    const behind = ramp(0, .8, -Math.sin(plane)), raise = `shoulder.raise.${side}`;
    limits[raise][1] += (STANDARD.couplings.shoulder.behind[pick] - limits[raise][1]) * behind;
  }
  return { limits, reason };
}

/** Kéo mọi góc về trong tầm. Trả về bộ góc mới và danh sách chỗ đã sửa. */
export function limitJoints(angles, options) {
  const result = { ...angles }, changes = [];
  // Gối, khuỷu trước rồi tới háng, cổ chân, vì tầm của khớp sau phụ thuộc khớp trước.
  const order = id => (/^(knee|shoulder\.raise)/.test(id) ? 0 : 1);
  for (const { id } of [...JOINTS].sort((a, b) => order(a.id) - order(b.id))) {
    if (!(id in result)) continue;
    const { limits, reason } = jointLimits(result, options), [low, high] = limits[id], value = clamp(result[id], low, high);
    if (Math.abs(value - result[id]) > 1e-6) changes.push({ joint: id, from: result[id], to: value, rule: reason[id] ?? 'range' });
    result[id] = value;
  }
  return { angles: result, changes };
}
