import { Quaternion } from 'three';
import { clamp, ramp, SIDES, STANDARD } from './data.js';
import { measureJoints } from './joints.js';
import { centerOfMass, footPoints } from './physics.js';
import { anglesAt, buildPose } from './pose.js';
import { axis, spin } from './skeleton.js';

const X = axis(1, 0, 0), Y = axis(0, 1, 0), PLANTED = new Set(SIDES.map(([side]) => `ankle.flex.${side}`));

/**
 * Đặt người đứng trên sàn cho đúng vật lý: bàn chân của chân trụ phẳng (hoặc nhón gót một góc `heel`), không lún, không trượt,
 * và cả người nghiêng ở cổ chân vừa đủ để trọng tâm rơi vào giữa chỗ tì. Chỉ cần cho góc háng, gối, thân, tay; góc cổ chân trụ và ngón chân được tính ra.
 * Chân nào co lên cao hơn chân kia thì thành chân nhấc, trọng tâm tự dồn sang chân trụ.
 * Trong angles có thêm hai số: `heel` góc nhón gót (độ), `shift` dồn trọng tâm ra mũi chân (0..1). Trước khi nhón gót người thật luôn dồn ra trước đã.
 * stance { width, toeOut }: hai cổ chân cách nhau bao nhiêu mét, mũi chân xoay ra ngoài bao nhiêu độ. Có stance thì góc dang và xoay háng được tính ra để hai bàn chân ở yên một chỗ.
 */
export function stand(skeleton, angles, { heel = angles.heel ?? 0, stance, ...options } = {}) {
  const used = { ...angles }, up = Math.max(ramp(0, 5, heel), angles.shift ?? 0);
  let pitch = 0, roll = 0, result, planted, drift = 0;
  for (let round = 0; round < (stance ? 24 : 12); round++) {
    used['pelvis.flex'] = (angles['pelvis.flex'] ?? 0) + pitch;
    used['pelvis.lean'] = (angles['pelvis.lean'] ?? 0) + roll;
    result = buildPose(skeleton, used, { ...options, loaded: PLANTED });
    const { turns, pose } = result, low = Math.min(...SIDES.map(([side]) => pose.at[`foot.${side}`].y));
    planted = Object.fromEntries(SIDES.map(([side]) => [side, 1 - ramp(.01, .06, pose.at[`foot.${side}`].y - low)]));
    if (stance && Math.min(planted.L, planted.R) > .99) drift = keepStance(skeleton, used, stance, { ...options, loaded: PLANTED });
    for (const [side] of SIDES) {
      const share = planted[side], before = skeleton.sides[side].toe, free = pose.turn[`foot.${side}`], ahead = before.clone().applyQuaternion(free);
      const flat = spin(Y, (Math.atan2(ahead.x, ahead.z) - Math.atan2(before.x, before.z)) * 180 / Math.PI).multiply(spin(X, heel));
      turns[`foot.${side}`] = pose.turn[`lowerleg02.${side}`].clone().invert().multiply(free.clone().slerp(flat, share));
      turns[`toes.${side}`] = spin(X, -(heel * share + (used[`toe.flex.${side}`] ?? 0) * (1 - share)));
    }
    result.pose = skeleton.place(turns);
    const goal = axis(0, 0, 0), points = footPoints(skeleton, result.pose);
    for (const [side] of SIDES) { // đứng phẳng chân: trước cổ chân 4 đến 5 cm; nhón gót: trên khớp ngón chân
      const front = axis(0, 0, 0), balls = points.filter(({ name }) => name.endsWith(side) && !name.startsWith('heel')), foot = result.pose.at[`foot.${side}`];
      for (const { at } of balls) front.addScaledVector(at, 1 / balls.length);
      goal.addScaledVector(foot.clone().lerp(front, .4 + .6 * up), planted[side] / (planted.L + planted.R));
    }
    const off = centerOfMass(skeleton, result.pose).center.sub(goal);
    if (Math.hypot(off.x, off.z) < .002 && drift < .002) break;
    pitch = clamp(pitch - off.z * 55, -25, 25); // trọng tâm cao chừng 1 m: 1 độ dời gần 2 cm
    roll = clamp(roll - off.x * 55, -25, 25);
  }
  // Giữ khớp ngón chân của chân trụ ở nguyên chỗ trên sàn.
  const { rest } = skeleton, slip = axis(0, 0, 0), floor = Math.min(...footPoints(skeleton, result.pose).map(({ at }) => at.y));
  for (const [side] of SIDES) slip.addScaledVector(result.pose.at[`toes.${side}`].clone().sub(rest[`toes.${side}`]), planted[side] / (planted.L + planted.R));
  const root = rest.root.clone().sub(axis(slip.x, floor - .004, slip.z)), pose = skeleton.place(result.turns, root);
  return { ...result, root, pose, planted, angles: measureJoints(skeleton, pose) };
}

/** Bàn chân cách giữa người bao nhiêu mét sang bên, mũi chân xoay ra ngoài bao nhiêu (tính bằng phần trăm độ, để cùng cỡ với mét). */
function footPlace(skeleton, angles, options) {
  const { pose } = buildPose(skeleton, angles, options);
  return Object.fromEntries(SIDES.map(([side, sign]) => {
    const before = skeleton.sides[side].toe, ahead = before.clone().applyQuaternion(pose.turn[`foot.${side}`]);
    return [side, [sign * (pose.at[`foot.${side}`].x - pose.at.root.x), sign * (Math.atan2(ahead.x, ahead.z) - Math.atan2(before.x, before.z)) * 1.8 / Math.PI]];
  }));
}

/**
 * Chỉnh góc dang và xoay háng một bước để bàn chân về đúng chỗ; trả về độ lệch trước khi chỉnh.
 * Khi ngồi sâu hai góc này đổi vai cho nhau (xoay háng đưa cẳng chân sang bên, dang háng xoay mũi chân), nên phải giải cùng lúc.
 */
function keepStance(skeleton, used, { width, toeOut = 0 }, options) {
  const now = footPlace(skeleton, used, options), nudged = id => footPlace(skeleton, { ...used, ...Object.fromEntries(SIDES.map(([side]) => [`${id}.${side}`, (used[`${id}.${side}`] ?? 0) + 1])) }, options);
  const byOut = nudged('hip.out'), byTurn = nudged('hip.turn');
  let drift = 0;
  for (const [side] of SIDES) {
    const e = [width / 2 - now[side][0], toeOut / 100 - now[side][1]], a = [0, 1].map(k => byOut[side][k] - now[side][k]), b = [0, 1].map(k => byTurn[side][k] - now[side][k]);
    // Bình phương nhỏ nhất có hãm, để không vọt khi khớp đã chạm giới hạn.
    const aa = a[0] ** 2 + a[1] ** 2 + 1e-6, bb = b[0] ** 2 + b[1] ** 2 + 1e-6, ab = a[0] * b[0] + a[1] * b[1], ae = a[0] * e[0] + a[1] * e[1], be = b[0] * e[0] + b[1] * e[1], det = aa * bb - ab * ab;
    used[`hip.out.${side}`] = clamp((used[`hip.out.${side}`] ?? 0) + clamp((ae * bb - be * ab) / det, -10, 10), -30, 45);
    used[`hip.turn.${side}`] = clamp((used[`hip.turn.${side}`] ?? 0) + clamp((be * aa - ae * ab) / det, -10, 10), -45, 45);
    drift = Math.max(drift, Math.hypot(...e));
  }
  return drift;
}

/**
 * Dựng cả động tác từ các mốc góc khớp: keys [{ time, angles }], giữa hai mốc đi theo nhịp giật ít nhất.
 * standing: true thì luôn giữ hai chân trên sàn và thăng bằng (hàm stand). Kết quả cùng dạng với readMotion, dùng được cho createClip và checkMotion.
 */
export function buildMotion(skeleton, keys, { fps = 15, standing = true, ...options } = {}) {
  const frames = Math.round((keys.at(-1).time - keys[0].time) * fps) + 1, bones = skeleton.names, root = new Float32Array(frames * 3), turns = new Int16Array(frames * bones.length * 4), last = [];
  for (let f = 0; f < frames; f++) {
    const angles = anglesAt(keys, keys[0].time + f / fps), made = standing ? stand(skeleton, angles, options) : { root: skeleton.rest.root, ...buildPose(skeleton, angles, options) };
    made.root.toArray(root, f * 3);
    bones.forEach((bone, b) => {
      const turn = made.turns[bone]?.clone() ?? new Quaternion();
      if (last[b]?.dot(turn) < 0) turn.set(-turn.x, -turn.y, -turn.z, -turn.w);
      last[b] = turn;
      turn.toArray().forEach((value, k) => { turns[(f * bones.length + b) * 4 + k] = Math.round(value * 32767); });
    });
  }
  return { fps, frames, bones, still: {}, props: 0, propData: new Float32Array(), root, turns, duration: (frames - 1) / fps, version: STANDARD.version };
}
