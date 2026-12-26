import STANDARD from '../../chuan/chuan.json' with { type: 'json' };

export { STANDARD };
export const SIDES = [['L', 1], ['R', -1]];
export const DEG = 180 / Math.PI;

/** Khớp có hai bên thì thêm '.L', '.R' vào mã. */
export const JOINTS = STANDARD.joints.flatMap(joint => (joint.side === false ? [joint] : SIDES.map(([side]) => ({ ...joint, id: `${joint.id}.${side}` }))));

export const clamp = (value, low, high) => Math.min(high, Math.max(low, value));
/** 0 khi x <= from, 1 khi x >= to, ở giữa đi mềm. */
export const ramp = (from, to, x) => { const t = clamp((x - from) / (to - from), 0, 1); return t * t * (3 - 2 * t); };
/** Đưa góc về khoảng -180 tới 180. */
export const wrap = angle => angle - 360 * Math.round(angle / 360);
/** Đọc bảng [[x, y], ...] theo đường gấp khúc, ngoài bảng thì giữ giá trị ở mép. */
export function lookup(table, x) {
  if (x <= table[0][0]) return table[0][1];
  for (let i = 1; i < table.length; i++) {
    const [a, b] = table[i - 1], [c, d] = table[i];
    if (x <= c) return b + (d - b) * (x - a) / (c - a);
  }
  return table.at(-1)[1];
}
