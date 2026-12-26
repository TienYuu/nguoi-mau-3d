import { clamp, DEG, lookup, STANDARD } from './data.js';

const { tendon: TENDON, fibre: FIBRE } = STANDARD;
const STEEP = Math.exp(TENDON.shape) - 1;

/** Lực gân (phần của lực cơ lớn nhất) theo độ giãn: đoạn đầu mềm, sau cứng dần, bằng 1 khi giãn 4,9%. */
export const tendonForce = strain => (strain <= 0 ? 0 : (Math.exp(TENDON.shape * strain / TENDON.strainAtMax) - 1) / STEEP);
/** Lực kéo thụ động của thớ cơ bị căng quá chiều dài tốt nhất. length: chiều dài thớ chia cho chiều dài tốt nhất. */
export const passiveForce = length => (length <= FIBRE.passiveFrom ? 0 : (Math.exp(4 * (length - FIBRE.passiveFrom) / FIBRE.passiveAtMax) - 1) / (Math.exp(4) - 1));
/** Phần lực còn sinh ra được theo chiều dài thớ: mạnh nhất ở 1, yếu dần khi quá ngắn hoặc quá dài. */
export const activeForce = length => Math.exp(-((length - 1) ** 2) / .2) * (length > FIBRE.active[0] && length < FIBRE.active[1] ? 1 : 0);
/** Phần lực theo tốc độ co (chiều dài thớ mỗi giây, dương là đang ngắn lại): co nhanh thì yếu, bị kéo dài khi gồng thì khoẻ hơn. */
export const velocityForce = speed => { const v = speed / FIBRE.fastest; return v >= 1 ? 0 : v >= 0 ? (1 - v) / (1 + 4 * v) : Math.min(FIBRE.slowest, 1 - v * 7.5 / (1 - v * 14) ); };

/** Tích phân cánh tay đòn: cơ ngắn lại bao nhiêu mét khi khớp đi từ 0 tới angle. */
function travel(table, angle) {
  const sign = Math.sign(angle);
  let sum = 0, from = 0;
  const stops = table.map(([x]) => x).filter(x => (sign > 0 ? x > 0 && x < angle : x < 0 && x > angle)).sort((a, b) => sign * (a - b));
  for (const stop of [...stops, angle]) { sum += (lookup(table, from) + lookup(table, stop)) / 2 * (stop - from); from = stop; }
  return sum / DEG / 1000;
}

/** Tìm số liệu của một cơ trong quy chuẩn theo tên gốc. Không có thì trả về null: cơ đó đo theo đường nối các chỗ bám. */
export function muscleData(name) {
  const found = STANDARD.muscles.find(({ match }) => new RegExp(match, 'i').test(name));
  return found ? { ...found, side: /left/i.test(name) ? 'L' : 'R' } : null;
}

/** Cơ và gân dài thêm bao nhiêu mét so với lúc mọi khớp ở góc 0. */
export function stretchOf(data, angles) {
  return Object.entries(data.arms).reduce((sum, [joint, table]) => sum - travel(table, angles[`${joint}.${data.side}`] ?? 0), 0);
}

/**
 * Chia độ dài cho thớ cơ và gân sao cho hai bên kéo nhau bằng lực.
 * activation 0..1. Trả về fibre (chiều dài thớ so với chiều dài tốt nhất), tendon (độ giãn gân), passive, active (lực, phần của lực lớn nhất).
 */
export function balanceFibre(data, stretch, activation = 0) {
  const { fibre: best, tendon: slack, zero, pennation } = data, thick = best * Math.sin(pennation / DEG);
  const along = length => Math.sqrt(Math.max(1e-8, (length * best) ** 2 - thick ** 2)), whole = along(zero) + slack + stretch;
  const strainAt = length => (whole - along(length)) / slack - 1, pull = length => Math.max(activation, .01) * activeForce(length) + passiveForce(length);
  let low = Math.max(FIBRE.active[0], Math.sin(pennation / DEG) + .02), high = 2.2;
  for (let i = 0; i < 28; i++) {
    const middle = (low + high) / 2;
    if (pull(middle) * along(middle) / (middle * best) < tendonForce(strainAt(middle))) low = middle; else high = middle;
  }
  const length = (low + high) / 2;
  return { fibre: length, tendon: Math.max(0, strainAt(length)), passive: passiveForce(length), active: activeForce(length), along: along(length) };
}

/** Các gân đang bị kéo giãn quá mức an toàn chỉ vì tư thế, chưa kể cơ gồng. */
export function strainedTendons(angles) {
  return STANDARD.muscles.filter(({ fibre }) => fibre).flatMap(data => ['L', 'R'].map(side => {
    const own = { ...data, side }, state = balanceFibre(own, stretchOf(own, angles));
    return { match: data.match, side, strain: state.tendon, passive: state.passive };
  })).filter(({ strain }) => strain > TENDON.strainWarn);
}
