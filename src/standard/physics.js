import { Vector3 } from 'three';
import { clamp, SIDES, STANDARD } from './data.js';
import { axis } from './skeleton.js';

const { physics: PHYSICS, segments, contacts: CONTACTS, collide } = STANDARD;
const both = (list, make) => SIDES.flatMap(([side, sign]) => list.map(item => make(item, side, sign)));

/** Từng phần cơ thể với khối lượng (phần của cả người) và trọng tâm ở tư thế nghỉ. */
export function bodySegments(skeleton) {
  const { rest } = skeleton, trunk = segments.trunk.map(([name, bone, mass, center]) => ({ name, bone, mass, center: axis(...center) }));
  const limbs = both(segments.limb, ([name, bone, mass, from, to, share], side) => {
    const at = id => (id === 'heel' ? rest[`foot.${side}`].clone().add(axis(0, -.045, -.045)) : id === 'toe' ? rest[`toes.${side}`].clone().add(axis(0, 0, .07)) : rest[`${id}.${side}`]);
    return { name: `${name}.${side}`, bone: `${bone}.${side}`, mass, center: at(from).clone().lerp(at(to), share) };
  });
  return [...trunk, ...limbs];
}

/** Các ống tròn đầu tương ứng từng phần cơ thể, dùng để dò chạm nhau và chạm đất. */
export function bodyCapsules(skeleton) {
  const place = (p, side) => (Array.isArray(p) ? axis(...p) : skeleton.rest[`${p}.${side}`].clone());
  return [
    ...collide.filter(([, , from]) => Array.isArray(from)).map(([name, bone, from, to, radius]) => ({ name, bone, from: place(from), to: place(to), radius })),
    ...both(collide.filter(([, , from]) => !Array.isArray(from)), ([name, bone, from, to, radius], side) => ({ name: `${name}.${side}`, bone: `${bone}.${side}`, from: place(from, side), to: place(to, side), radius })),
  ];
}

/** Trọng tâm của cả người, và trọng tâm từng phần. */
export function centerOfMass(skeleton, pose, parts = bodySegments(skeleton)) {
  const center = new Vector3(), places = parts.map(({ bone, center: point, mass }) => { const at = skeleton.carry(pose, bone, point); center.addScaledVector(at, mass); return at; });
  return { center, places };
}

/** Các điểm trên bàn chân có thể tì xuống sàn: { name, bone, at }. */
export function footPoints(skeleton, pose) {
  return both(CONTACTS, ([name, bone, [x, y, z]], side, sign) => ({ name: `${name}.${side}`, bone: `${bone}.${side}`, at: skeleton.carry(pose, `${bone}.${side}`, axis(sign * x, y, z)) }));
}

/** Mọi điểm đang chạm sàn: bàn chân, và bàn tay, đầu gối, khuỷu, hông, lưng, đầu nếu thấp tới sàn. */
export function floorContacts(skeleton, pose, { floor = 0, touch = PHYSICS.touch, touchBody = PHYSICS.touchBody, capsules = bodyCapsules(skeleton) } = {}) {
  const points = footPoints(skeleton, pose).filter(({ at }) => at.y < floor + touch);
  for (const { name, bone, from, to, radius } of capsules) [from, to].forEach((end, i) => { if (!/^shank/.test(name) || !i) points.push({ name: `${name}-${i}`, bone, at: skeleton.carry(pose, bone, end).add(axis(0, -radius, 0)) }); });
  return points.filter(({ at, name }) => /^(heel|ball|toe)/.test(name) || at.y < floor + touchBody);
}

/** Đa giác bao quanh các điểm, nhìn từ trên xuống: [[x, z], ...] ngược chiều kim đồng hồ. */
export function supportPolygon(points) {
  const sorted = points.map(({ at }) => [at.x, at.z]).sort((a, b) => a[0] - b[0] || a[1] - b[1]), cross = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  if (sorted.length < 3) return sorted;
  const half = list => { const hull = []; for (const p of list) { while (hull.length > 1 && cross(hull.at(-2), hull.at(-1), p) <= 0) hull.pop(); hull.push(p); } return hull.slice(0, -1); };
  return [...half(sorted), ...half([...sorted].reverse())];
}

/** Khoảng cách (m) từ một điểm tới mép đa giác: dương là ở trong, âm là đã ra ngoài. */
export function marginInside(polygon, x, z) {
  if (!polygon.length) return -Infinity;
  let nearest = Infinity, isInside = polygon.length > 2;
  polygon.forEach(([ax, az], i) => {
    const [bx, bz] = polygon[(i + 1) % polygon.length], dx = bx - ax, dz = bz - az, size = dx * dx + dz * dz, t = size ? clamp(((x - ax) * dx + (z - az) * dz) / size, 0, 1) : 0;
    nearest = Math.min(nearest, Math.hypot(x - ax - t * dx, z - az - t * dz));
    if (dx * (z - az) - dz * (x - ax) < 0) isInside = false;
  });
  return isInside ? nearest : -nearest;
}

/**
 * Thăng bằng. velocity là vận tốc trọng tâm (m/s): khi đang di chuyển thì xét trọng tâm ngoại suy (Hof), tức điểm mà cơ thể sẽ đổ tới.
 * loads: tạ đang cầm, như ở hàm efforts. Trả về trọng tâm, đa giác tì, và margin (m, âm là sẽ ngã).
 */
export function balance(skeleton, pose, { velocity, loads = [], mass = PHYSICS.mass, contacts = floorContacts(skeleton, pose) } = {}) {
  const center = centerOfMass(skeleton, pose).center.multiplyScalar(mass);
  let whole = mass;
  for (const load of loads) { center.addScaledVector(load.at, load.mass); whole += load.mass; }
  center.divideScalar(whole);
  const polygon = supportPolygon(contacts), floor = contacts.length ? Math.min(...contacts.map(({ at }) => at.y)) : 0;
  const reach = velocity ? Math.sqrt(Math.max(.2, center.y - floor) / PHYSICS.gravity) : 0, ahead = center.clone().addScaledVector(velocity ?? axis(0, 0, 0), reach);
  return { center, ahead, polygon, contacts, margin: marginInside(polygon, ahead.x, ahead.z) };
}

/** Giải hệ 3 ẩn. */
function solve3(m, b) {
  const [r0, r1, r2] = m.map(row => axis(...row)), det = r0.dot(r1.clone().cross(r2));
  return r1.clone().cross(r2).multiplyScalar(b[0]).add(r2.clone().cross(r0).multiplyScalar(b[1])).add(r0.clone().cross(r1).multiplyScalar(b[2])).divideScalar(det);
}

/** Chia lực đỡ thẳng đứng cho các điểm tì sao cho không quay, không điểm nào kéo ngược xuống. */
export function shareSupport(points, weight, center) {
  let active = points.map((_, i) => i), force = points.map(() => 0);
  while (active.length) {
    const rows = active.map(i => [1, points[i].at.x - center.x, points[i].at.z - center.z]);
    const square = [0, 1, 2].map(a => [0, 1, 2].map(b => rows.reduce((sum, row) => sum + row[a] * row[b], a === b ? 1e-7 : 0))), k = solve3(square, [weight, 0, 0]);
    const share = rows.map(([a, b, c]) => a * k.x + b * k.y + c * k.z), bad = share.findIndex(value => value === Math.min(...share));
    if (share[bad] >= -1e-6 || active.length === 1) { force = points.map(() => 0); active.forEach((i, n) => { force[i] = Math.max(0, share[n]); }); break; }
    active = active.filter((_, n) => n !== bad);
  }
  return force;
}

/**
 * Mô men cơ cần sinh ra ở từng khớp để giữ hoặc tạo ra tư thế này, rồi quy ra mức gắng sức của từng nhóm cơ (0..1, trên 1 là quá sức người thường).
 * contacts: điểm tì (mặc định: chạm sàn). Treo xà thì đưa vào hai bàn tay. loads: [{ bone, at: Vector3, mass }] cho tạ, tính bằng kg.
 * unbalanced trong kết quả: mô men (N·m) không được chỗ tì nào đỡ. Lớn hơn vài N·m nghĩa là tư thế đang đổ hoặc đang đu, các số khác khi đó không còn đúng.
 * accelerations: gia tốc trọng tâm từng phần (m/s², cùng thứ tự bodySegments), để tính cả quán tính.
 */
export function efforts(skeleton, pose, { mass = PHYSICS.mass, contacts = floorContacts(skeleton, pose), loads = [], accelerations } = {}) {
  const parts = bodySegments(skeleton), { places } = centerOfMass(skeleton, pose, parts), forces = [];
  parts.forEach(({ bone, mass: share }, i) => forces.push({ bone, at: places[i], push: axis(0, -PHYSICS.gravity, 0).sub(accelerations?.[i] ?? axis(0, 0, 0)).multiplyScalar(mass * share) }));
  for (const { bone, at, mass: extra } of loads) forces.push({ bone, at, push: axis(0, -PHYSICS.gravity * extra, 0) });
  const total = new Vector3(), pressure = new Vector3();
  let down = 0;
  for (const { at, push } of forces) { total.add(push); pressure.addScaledVector(at, -push.y); down -= push.y; }
  const support = shareSupport(contacts, down, pressure.divideScalar(down || 1));
  contacts.forEach(({ bone, at }, i) => forces.push({ bone, at, push: axis(0, support[i], 0) }));

  const need = (start, joint) => forces.reduce((sum, { bone, at, push }) => (skeleton.isBeyond(bone, start) ? sum.sub(at.clone().sub(joint).cross(push)) : sum), new Vector3());
  const along = (moment, bone, v) => moment.dot(v.clone().applyQuaternion(pose.turn[bone])), torques = {};
  const trunk = need('L5', pose.at.L5), neck = need('C7', pose.at.C7);
  torques['trunk.flex'] = along(trunk, 'root', axis(1, 0, 0)); torques['trunk.lean'] = along(trunk, 'root', axis(0, 0, -1));
  torques['neck.flex'] = along(neck, 'nguc', axis(1, 0, 0));
  for (const [side, sign] of SIDES) {
    const own = skeleton.sides[side], bone = name => `${name}.${side}`, at = name => need(bone(name), pose.at[bone(name)]);
    const arm = at('upperarm01'), hip = at('upperleg01');
    torques[bone('shoulder.front')] = along(arm, 'nguc', axis(-1, 0, 0)); torques[bone('shoulder.out')] = along(arm, 'nguc', axis(0, 0, sign)); torques[bone('shoulder.across')] = along(arm, 'nguc', axis(0, -sign, 0));
    torques[bone('elbow.flex')] = along(at('lowerarm01'), bone('upperarm02'), own.hinge);
    torques[bone('wrist.flex')] = along(at('wrist'), bone('wrist'), own.finger.clone().cross(own.palm));
    torques[bone('hip.flex')] = along(hip, 'root', axis(-1, 0, 0)); torques[bone('hip.out')] = along(hip, 'root', axis(0, 0, sign));
    torques[bone('knee.flex')] = along(at('lowerleg01'), bone('upperleg02'), axis(1, 0, 0));
    torques[bone('ankle.flex')] = along(at('foot'), bone('lowerleg02'), axis(-1, 0, 0));
  }
  const groups = {};
  for (const { id, plus, minus, max: [up, back] } of STANDARD.effort) for (const [side] of /^(trunk|neck)/.test(id) ? [['L'], ['R']] : SIDES) {
    const torque = torques[id] ?? torques[`${id}.${side}`], share = torque > 0 ? torque / up : -torque / back;
    for (const group of torque > 0 ? plus : minus) groups[`${group}.${side}`] = Math.max(groups[`${group}.${side}`] ?? 0, share);
  }
  return { torques, groups, unbalanced: Math.max(0, -marginInside(supportPolygon(contacts), pressure.x, pressure.z)) * down, support: contacts.map((contact, i) => ({ ...contact, force: support[i] })) };
}

/** Khoảng cách ngắn nhất giữa hai đoạn thẳng. */
function gapBetween(p1, q1, p2, q2) {
  const d1 = q1.clone().sub(p1), d2 = q2.clone().sub(p2), r = p1.clone().sub(p2), a = d1.dot(d1), e = d2.dot(d2), f = d2.dot(r), c = d1.dot(r), b = d1.dot(d2), det = a * e - b * b;
  let s = det > 1e-9 ? clamp((b * f - c * e) / det, 0, 1) : 0, t = (b * s + f) / e;
  if (t < 0 || t > 1) { t = clamp(t, 0, 1); s = clamp((b * t - c) / a, 0, 1); }
  return p1.clone().addScaledVector(d1, s).distanceTo(p2.clone().addScaledVector(d2, t));
}

const NEAR = [['chest', 'head'], ['chest', 'pelvis'], ['chest', 'belly'], ['belly', 'pelvis'], ['belly', 'thigh'], ['belly', 'upperarm'], ['chest', 'upperarm'], ['pelvis', 'thigh'], ['thigh', 'shank'], ['upperarm', 'forearm'], ['forearm', 'hand'], ['head', 'upperarm'], ['thigh', 'thigh'], ['hand', 'hand']];

/** Các phần cơ thể đâm vào nhau, sâu hơn `depth` mét (chạm nhẹ, tì nhau thì thịt lún nên bỏ qua). */
export function collisions(skeleton, pose, { depth = .025, capsules = bodyCapsules(skeleton) } = {}) {
  const ends = capsules.map(({ bone, from, to }) => [skeleton.carry(pose, bone, from), skeleton.carry(pose, bone, to)]), kind = name => name.split('.')[0], hits = [];
  capsules.forEach((a, i) => capsules.slice(i + 1).forEach((b, k) => {
    const pair = [kind(a.name), kind(b.name)];
    if (NEAR.some(([x, y]) => (x === pair[0] && y === pair[1]) || (x === pair[1] && y === pair[0]))) return;
    const sunk = a.radius + b.radius - gapBetween(...ends[i], ...ends[i + 1 + k]);
    if (sunk > depth) hits.push({ parts: [a.name, b.name], depth: sunk });
  }));
  return hits;
}
