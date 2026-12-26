import { Quaternion, Vector3 } from 'three';
import { JOINTS, STANDARD } from './data.js';
import { jointLimits, measureJoints } from './joints.js';
import { strainedTendons } from './muscles.js';
import { balance, bodyCapsules, centerOfMass, collisions, floorContacts, footPoints } from './physics.js';

const { physics: PHYSICS } = STANDARD;
const NAMES = Object.fromEntries(JOINTS.map(joint => [joint.id, joint]));
/** Tên tiếng Việt của một chiều chuyển động: jointName('knee.flex.L') là 'Gập gối (trái)'. */
export function jointName(id, isPlus = true) {
  const joint = NAMES[id];
  return joint ? `${(isPlus ? joint.plus : joint.minus) || joint.plus}${id.endsWith('.L') ? ' (trái)' : id.endsWith('.R') ? ' (phải)' : ''}` : id;
}

const PARTS = { head: 'đầu', chest: 'ngực', belly: 'bụng', pelvis: 'hông', thigh: 'đùi', shank: 'cẳng chân', upperarm: 'cánh tay', forearm: 'cẳng tay', hand: 'bàn tay' };
const partName = id => { const [part, side] = id.split('.'); return `${PARTS[part]}${side === 'L' ? ' trái' : side === 'R' ? ' phải' : ''}`; };

/** Khớp nào đang chịu sức nặng: cổ chân của chân tì sàn, cổ tay của tay tì sàn. Các khớp này gập được sâu hơn. */
export function loadedJoints(contacts) {
  const loaded = new Set();
  for (const { bone } of contacts) {
    const side = bone.at(-1);
    if (/^(foot|toes)/.test(bone)) loaded.add(`ankle.flex.${side}`);
    if (/^wrist/.test(bone)) loaded.add(`wrist.flex.${side}`);
  }
  return loaded;
}

/** Soi một tư thế: góc khớp ngoài tầm, thăng bằng, lún sàn, các phần đâm vào nhau. */
export function checkPose(skeleton, pose, { floor = 0, contacts, capsules } = {}) {
  const angles = measureJoints(skeleton, pose), touching = contacts ?? floorContacts(skeleton, pose, { floor, capsules }), loaded = loadedJoints(touching), faults = [];
  const wide = jointLimits(angles, { level: 'normal', loaded }), full = jointLimits(angles, { level: 'reach', loaded });
  for (const { id } of JOINTS) {
    if (/^shoulder\.turn/.test(id)) { // tay gần thẳng đứng, đưa ra sau lưng hay vắt chéo qua ngực: không tách rõ được xoay với hướng giơ
      const raise = angles[id.replace('turn', 'raise')], plane = angles[id.replace('turn', 'plane')];
      if (raise < 20 || raise > 150 || plane < -45 || plane > 120) continue;
    }
    const value = angles[id], over = ({ limits }) => Math.max(value - limits[id][1], limits[id][0] - value);
    if (over(wide) > 2) faults.push({ kind: 'range', level: over(full) > 2 ? 'error' : 'stretch', joint: id, name: jointName(id, value > wide.limits[id][1]), value, limit: (over(full) > 2 ? full : wide).limits[id][value > wide.limits[id][1] ? 1 : 0], over: over(over(full) > 2 ? full : wide), rule: full.reason[id] ?? wide.reason[id] ?? null });
  }
  const lowest = Math.min(...footPoints(skeleton, pose).map(({ at }) => at.y)) - floor;
  if (lowest < -PHYSICS.sink) faults.push({ kind: 'sink', level: 'error', name: 'Bàn chân lún xuống sàn', value: -lowest, limit: PHYSICS.sink });
  for (const { match, side, strain } of strainedTendons(angles)) faults.push({ kind: 'tendon', level: 'error', name: `Gân giãn quá mức (${side === 'L' ? 'trái' : 'phải'}): ${match}`, parts: [match, side], value: strain, limit: STANDARD.tendon.strainWarn });
  for (const { parts, depth } of collisions(skeleton, pose, { capsules })) faults.push({ kind: 'collision', level: depth > .05 ? 'error' : 'stretch', name: `Đâm vào nhau: ${parts.map(partName).join(' và ')}`, value: depth, parts });
  return { angles, contacts: touching, faults };
}

/** Tư thế ở một khung hình của tệp chuyển động (kết quả của readMotion). */
export function motionPose(skeleton, { bones, still, turns, root }, frame) {
  const own = Object.fromEntries(Object.entries(still).map(([bone, turn]) => [bone, new Quaternion(...turn)]));
  bones.forEach((bone, b) => { own[bone] = new Quaternion().fromArray(turns, (frame * bones.length + b) * 4).normalize(); });
  return { turns: own, pose: skeleton.place(own, new Vector3().fromArray(root, frame * 3)) };
}

/**
 * Soi cả động tác. motion là kết quả của readMotion. props: true nếu người tập bám xà, vòng, ghế, tức không chỉ tì sàn (khi đó bỏ phần thăng bằng).
 * Trả về { frames, faults }: mỗi lỗi gộp lại theo khớp, ghi lúc nặng nhất và số khung hình bị.
 */
export function checkMotion(skeleton, motion, { props = motion.props > 0, floor = 0 } = {}) {
  const { fps, frames } = motion, poses = Array.from({ length: frames }, (_, f) => motionPose(skeleton, motion, f).pose), capsules = bodyCapsules(skeleton), found = new Map();
  const note = (key, fault, frame) => {
    const old = found.get(key), size = Math.abs(fault.over ?? fault.value);
    if (!old) return found.set(key, { ...fault, size, time: frame / fps, frames: 1 });
    old.frames++;
    if (size > old.size) Object.assign(old, fault, { size, time: frame / fps, level: old.level === 'error' ? 'error' : fault.level });
  };
  const checks = poses.map(pose => checkPose(skeleton, pose, { floor, capsules })), centers = poses.map(pose => centerOfMass(skeleton, pose).center), feet = poses.map(pose => footPoints(skeleton, pose));
  checks.forEach(({ faults }, f) => { for (const fault of faults) note(`${fault.kind}-${fault.joint ?? fault.parts ?? ''}`, fault, f); });
  for (let f = 1; f < frames; f++) {
    for (const { id, speed } of JOINTS) {
      if (/^shoulder\.turn/.test(id)) continue; // góc này nhảy khi tay đi qua phương thẳng đứng
      const value = Math.abs(checks[f].angles[id] - checks[f - 1].angles[id]) * fps;
      if (value > speed) note(`speed-${id}`, { kind: 'speed', level: 'error', joint: id, name: `Quá nhanh: ${jointName(id)}`, value, limit: speed }, f);
    }
    // Trượt chân: một điểm ở lại sát sàn mà vẫn trôi ngang.
    feet[f].forEach(({ name, at }, i) => {
      const last = feet[f - 1][i].at, value = Math.hypot(at.x - last.x, at.z - last.z) * fps;
      if (at.y < floor + PHYSICS.sink && last.y < floor + PHYSICS.sink && value > PHYSICS.slide) note(`slide-${name.at(-1)}`, { kind: 'slide', level: 'stretch', name: `Bàn chân ${name.endsWith('L') ? 'trái' : 'phải'} trượt trên sàn`, value, limit: PHYSICS.slide }, f);
    });
    if (props || !checks[f].contacts.length) continue;
    // Đang bước hay nhảy thì trọng tâm được phép chạy trước chân. Chỉ là sai khi gần như đứng yên mà trọng tâm vẫn ở ngoài chỗ tì.
    const next = Math.min(frames - 1, f + 1), velocity = centers[next].clone().sub(centers[f - 1]).multiplyScalar(fps / (next - f + 1)), { contacts } = checks[f];
    const isStill = Math.hypot(velocity.x, velocity.z) < PHYSICS.still, { margin } = balance(skeleton, poses[f], { velocity: isStill ? undefined : velocity, contacts });
    if (margin < -PHYSICS.touch) note('balance', { kind: 'balance', level: isStill && margin < -.05 ? 'error' : 'stretch', name: isStill ? 'Trọng tâm ra ngoài chỗ tì khi gần như đứng yên' : 'Trọng tâm chạy ra trước chỗ tì khi di chuyển', value: -margin, limit: 0 }, f);
  }
  return { frames: checks, faults: [...found.values()].sort((a, b) => (a.level === b.level ? b.frames - a.frames : a.level === 'error' ? -1 : 1)) };
}
