import { Vector3 } from 'three';
import { clamp, DEG, SIDES } from './data.js';
import { measureJoints } from './joints.js';
import { bodyCapsules } from './physics.js';
import { motionPose } from './check.js';
import TECHNIQUE from '../../chuan/ky-thuat.json' with { type: 'json' };

export { TECHNIQUE };

const UP = new Vector3(0, 1, 0), CHIN = new Vector3(0, 1.5, 0.09);
const middle = (a, b) => a.clone().add(b).multiplyScalar(.5);
/** Góc (độ) của v so với phương ngang: 0 nằm ngang, 90 chỉ thẳng lên. */
const above = v => Math.asin(clamp(v.y / v.length(), -1, 1)) * DEG;

/**
 * Số đo kỹ thuật của một tư thế, theo phương của mặt đất chứ không theo khớp. Độ và centimet.
 * Tên và cách đọc từng số ở KY-THUAT.md. Số có hai bên thì thêm '.L', '.R'.
 */
export function measureTechnique(skeleton, pose, { capsules = bodyCapsules(skeleton) } = {}) {
  const { at, turn } = pose, joints = measureJoints(skeleton, pose), result = {}, both = name => [at[`${name}.L`], at[`${name}.R`]];
  const shoulders = middle(...both('upperarm01')), hips = middle(...both('upperleg01')), ankles = middle(...both('foot')), fists = middle(...both('finger3-1'));
  const bottom = name => Math.min(...capsules.filter(part => part.name === name).flatMap(({ bone, from, to, radius }) => [from, to].map(end => skeleton.carry(pose, bone, end).y - radius))) * 100;
  const trunk = shoulders.clone().sub(hips), front = new Vector3(0, 0, 1).applyQuaternion(turn.nguc);
  result.trunk = trunk.angleTo(UP) * DEG;
  result.back = joints['lumbar.flex'] + joints['thorax.flex'];
  result.twist = Math.abs(joints['lumbar.turn'] + joints['thorax.turn']);
  result.chest = bottom('chest'); result.head = bottom('head'); result.hips = hips.y * 100;
  result.chin = (skeleton.carry(pose, 'head', CHIN).y - fists.y) * 100;
  const [left, right] = both('upperarm01');
  result.grip = at['wrist.L'].distanceTo(at['wrist.R']) / left.distanceTo(right);
  result.feet = Math.abs(at['foot.L'].z - at['foot.R'].z) * 100;
  for (const [side] of SIDES) {
    const bone = name => at[`${name}.${side}`], set = (name, value) => { result[`${name}.${side}`] = value; };
    const shoulder = bone('upperarm01'), elbow = bone('lowerarm01'), wrist = bone('wrist'), hip = bone('upperleg01'), knee = bone('lowerleg01'), ankle = bone('foot');
    const upper = elbow.clone().sub(shoulder), lower = wrist.clone().sub(elbow), own = upper.clone().applyQuaternion(turn.nguc.clone().invert());
    set('elbow', joints[`elbow.flex.${side}`]); set('knee', joints[`knee.flex.${side}`]); set('hip', joints[`hip.flex.${side}`]);
    set('raise', joints[`shoulder.raise.${side}`]);
    set('forearm', Math.abs(above(lower)));
    set('upperarm', above(upper));
    set('flare', Math.atan2(Math.abs(own.x), -own.y) * DEG);
    set('thigh', above(knee.clone().sub(hip)));
    set('shin', Math.abs(above(ankle.clone().sub(knee))));
    // Thân, hông, cổ chân thẳng hàng: dương là hông nhô lên (gập), âm là hông võng (ưỡn).
    const leg = ankle.clone().sub(hip), way = trunk.clone().add(leg).dot(front);
    set('line', (180 - trunk.angleTo(leg) * DEG) * (way > 0 ? 1 : -1));
    const reach = wrist.clone().sub(shoulder);
    set('reach', Math.hypot(reach.x, reach.z) * 100);
    set('heel', (ankle.y - skeleton.rest[`foot.${side}`].y) * 100);
    const toe = skeleton.carry(pose, `toes.${side}`, skeleton.rest[`toes.${side}`]).sub(ankle).setY(0).normalize();
    set('kneeAhead', knee.clone().sub(ankle).dot(toe) * 100);
    set('kneeUp', knee.y * 100);
    set('hand', (wrist.y - shoulder.y) * 100);
  }
  return result;
}

const EITHER = /\.\*$/, mirror = side => (side === 'L' ? 'R' : 'L');

/** Quy chuẩn của một động tác, đã gộp phần chung của nhóm (like). Không có thì trả về null. */
export function techniqueOf(id) {
  const move = TECHNIQUE.moves[id];
  if (!move) return null;
  const family = TECHNIQUE.families[move.like] ?? {}, dropped = new Set(move.drop);
  return { id, name: move.name, phases: { ...family.phases, ...move.phases }, rules: [...(family.rules ?? []).filter(({ measure }) => !dropped.has(measure)), ...(move.rules ?? [])] };
}

/**
 * So một động tác với quy chuẩn kỹ thuật. motion là kết quả của readMotion, id là mã động tác trong chuan/ky-thuat.json.
 * Các thời điểm (tay thẳng, điểm thấp nhất...) tự tìm theo số đo, không cần mốc giây.
 * Trả về { phases, results }: mỗi yêu cầu kèm số đo xấu nhất và ok.
 */
export function checkTechnique(skeleton, motion, id) {
  const spec = techniqueOf(id);
  if (!spec) throw new Error(`Chưa có quy chuẩn cho động tác: ${id}`);
  const capsules = bodyCapsules(skeleton), frames = Array.from({ length: motion.frames }, (_, f) => measureTechnique(skeleton, motionPose(skeleton, motion, f).pose, { capsules }));
  // Mỗi thời điểm thành một hay hai chỗ (bài đổi bên thì mỗi bên một chỗ); near là bên đang làm chính.
  const moments = { all: frames.map((_, frame) => ({ frame })) };
  for (const [key, { by, take }] of Object.entries(spec.phases)) {
    const best = name => frames.reduce((top, now, f) => ((take === 'max' ? now[name] > frames[top][name] : now[name] < frames[top][name]) ? f : top), 0);
    moments[key] = EITHER.test(by) ? SIDES.map(([side]) => ({ frame: best(by.replace('*', side)), near: side })) : [{ frame: best(by) }];
  }
  const results = spec.rules.map(rule => {
    const { min = -Infinity, max = Infinity } = rule;
    let worst = null;
    for (const { frame, near } of moments[rule.at]) {
      const [measure, which] = rule.measure.split('.'), now = frames[frame];
      const sides = which === 'near' ? [near] : which === 'far' ? [mirror(near)] : which ? [which] : `${measure}.L` in now ? ['L', 'R'] : [null];
      for (const side of sides) {
        const value = now[side ? `${measure}.${side}` : measure], over = Math.max(min - value, value - max);
        if (!worst || over > worst.over) worst = { value, over, side, time: frame / motion.fps };
      }
    }
    return { ...rule, ...worst, ok: worst.over <= 0 };
  });
  return { phases: Object.fromEntries(Object.entries(moments).filter(([key]) => key !== 'all').map(([key, list]) => [key, list.map(({ frame }) => frame / motion.fps)])), results };
}
