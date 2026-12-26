import { DEG, ramp, SIDES, STANDARD } from './data.js';

const { press: PRESS } = STANDARD;
/** Các chỗ hai khối cơ kẹp vào nhau quanh một khớp (không kể hai bả vai). */
export const CREASES = PRESS.areas.filter(({ pivot }) => pivot);

/**
 * Chỗ nào trên người đang bị cơ ép vào nhau ở bộ góc này (kết quả của measureJoints), mạnh tới đâu.
 * Trả về [{ id, side, name, amount }], amount từ 0 (vừa chạm) tới 1 (ép hết mức).
 */
export function pressedAreas(angles) {
  return PRESS.areas.flatMap(({ id, name, joint, touch: [from, to] }) => SIDES.map(([side]) => ({ id, side, name, amount: Math.min(1, Math.max(0, ((angles[`${joint}.${side}`] ?? 0) - from) / (to - from))) }))).filter(({ amount }) => amount > 0);
}

/**
 * Mặt phẳng ngăn hai khối ở một nếp gấp: đi qua khớp, chia đôi góc giữa hai đoạn chi. Mỗi khối phải ở yên phía của mình.
 * Trả về { pivot, normal (hướng về đoạn trên), inner (hướng vào trong nếp gấp), strength }. strength 0: khớp còn mở, chưa cần ngăn.
 */
export function creasePlane({ pivot, ends, touch }, pose, side) {
  const at = name => pose.at[`${name}.${side}`] ?? pose.at[name], center = at(pivot), [up, down] = ends.map(name => at(name).clone().sub(center).normalize());
  const bend = 180 - up.angleTo(down) * DEG, strength = ramp(touch[0] - PRESS.ease, touch[0], bend);
  return { pivot: center, normal: up.clone().sub(down).normalize(), inner: up.add(down).normalize(), strength: bend > 5 ? strength : 0 };
}
