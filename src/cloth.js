// Vải mềm: mỗi đỉnh là một hạt có quán tính, nối với các đỉnh bên cạnh bằng dây không giãn, uốn được, không chui vào da.
// Không dùng three.js để kiểm thử được ngoài trình duyệt.

export const STEP = 1 / 60;
const SPLIT = 5; // chia mỗi bước cho vải khỏi giãn
const GRAVITY = 9.81;
const FABRIC = {
  stretch: 1, squash: 0.12, // chịu kéo hết mức, chịu nén ít: vải dồn lại êm chứ không vò thành nếp nhỏ
  bend: 0.1, // càng lớn nếp càng to và tròn
  drag: 2.2, // không khí hãm vải về vận tốc của người (1/giây)
  slip: 0.35, // ma sát với da
  leash: 0.16, // vải không rời chỗ của nó quá chừng này (m)
};
const REACH = 0.05, CELL = REACH * 2, NEAR = 3; // tìm da trong khoảng này (m); số điểm da góp vào mặt chạm
const YOKE = { slack: 0.007, width: 0.09, spread: 0.3 }; // trong khoảng width quanh chỗ khâu, vải chỉ xê dịch được slack, xa ra thì rộng dần, nên giơ tay vải không đùn lên cổ
const SLOTS = 4096, slot = (x, y, z) => (x * 73856093 ^ y * 19349663 ^ z * 83492791) & (SLOTS - 1);
const INNER = 5; // số phần của lớp quần nằm dưới vạt áo (0..4 là thân, hai tay, hai chân)
const UNDER_FROM = 0.6; // quần từ độ cao này trở lên (m, trên hình cắt may) nằm dưới vạt áo
const BACKWARD = -0.25; // vải chỉ tựa vào chỗ da quay cùng phía với nó, nên không lọt qua tay rồi bị đẩy ra phía bên kia

/** Cạnh của lưới, và hai đỉnh đối diện qua mỗi cạnh (để giữ độ cứng khi uốn). */
export function edgesOf(faces) {
  const seen = new Map(), edges = [], across = [];
  for (let f = 0; f < faces.length; f += 3) {
    for (let k = 0; k < 3; k++) {
      const a = faces[f + k], b = faces[f + (k + 1) % 3], other = faces[f + (k + 2) % 3], key = a < b ? a * 65536 + b : b * 65536 + a;
      const before = seen.get(key);
      if (before === undefined) { seen.set(key, other); edges.push(a, b); } else across.push(before, other);
    }
  }
  return { edges: Uint16Array.from(edges), across: Uint16Array.from(across) };
}

export class Cloth {
  /**
   * rest: hình cắt may (3 số mỗi đỉnh), faces: tam giác, hold: 0..1 mỗi đỉnh, 1 là khâu dính vào người.
   * touch: bit k bật nếu đỉnh được chạm phần k của người; part: đỉnh thuộc phần nào; coat: số đỉnh của áo (đứng trước quần).
   * bodyPart: phần của từng điểm da.
   */
  constructor({ rest, faces, hold, touch, part, coat, bodyPart }, fabric = {}) {
    this.count = rest.length / 3;
    const inner = Array.from({ length: this.count - coat }, (_, i) => coat + i).filter(v => rest[v * 3 + 1] > UNDER_FROM);
    Object.assign(this, { faces, hold, part, coat, inner, fabric: { ...FABRIC, ...fabric } });
    this.skinCount = bodyPart.length;
    this.touch = Uint8Array.from(touch, (bits, v) => (v < coat ? bits | 1 << INNER : bits));
    this.bodyPart = Uint8Array.from([...bodyPart, ...inner.map(() => INNER)]);
    // Chỗ vải tựa vào: da, rồi tới lớp quần dưới vạt áo.
    this.body = { now: new Float32Array(this.bodyPart.length * 3), before: new Float32Array(this.bodyPart.length * 3), facing: new Float32Array(this.bodyPart.length * 3) };
    this.normals = new Float32Array(rest.length);
    const { edges, across } = edgesOf(faces), span = list => Float32Array.from({ length: list.length / 2 }, (_, i) => Math.hypot(...[0, 1, 2].map(k => rest[list[i * 2] * 3 + k] - rest[list[i * 2 + 1] * 3 + k])));
    Object.assign(this, { edges, across, length: span(edges), reach: span(across) });
    const sewn = Array.from({ length: this.count }, (_, v) => v).filter(v => hold[v] > 0.9);
    this.leash = Float32Array.from({ length: this.count }, (_, v) => sewn.filter(s => (s < coat) === (v < coat)).reduce((least, s) => Math.min(least, YOKE.slack + YOKE.spread * Math.max(0, Math.hypot(rest[v * 3] - rest[s * 3], rest[v * 3 + 1] - rest[s * 3 + 1], rest[v * 3 + 2] - rest[s * 3 + 2]) - YOKE.width)), this.fabric.leash));
    this.at = Float32Array.from(rest);
    this.old = Float32Array.from(rest);
    this.speed = new Float32Array(rest.length);
    this.plane = new Float32Array(this.count * 8);
    this.drift = new Float32Array(rest.length);
    this.near = new Int32Array(this.count * NEAR);
    this.share = new Float32Array(this.count * NEAR);
    this.heads = new Int32Array(SLOTS);
    this.next = new Int32Array(this.bodyPart.length);
  }

  /** Đặt vải theo đúng chỗ may trên người, đứng yên. */
  place(guide) {
    this.at.set(guide);
    this.speed.fill(0);
  }

  /** Bề dày giữa vải và da: áo phủ ngoài quần nên đứng xa đùi hơn, tay áo đứng xa thân hơn. */
  gap(vertex, bodyPart) {
    if (bodyPart === INNER) return 0.007;
    const own = this.part[vertex], isCoat = vertex < this.coat;
    if (isCoat) return bodyPart > 2 ? 0.026 : own && bodyPart !== own ? 0.024 : 0.009;
    return bodyPart === own ? 0.007 : 0.012;
  }

  /** Ghép da với lớp quần thành một danh sách chỗ tựa. */
  gather(skin, skinBefore, facing) {
    const { body, at, speed, normals, faces, inner, coat, skinCount } = this;
    body.now.set(skin); body.before.set(skinBefore); body.facing.set(facing);
    normals.fill(0);
    for (let f = 0; f < faces.length; f += 3) {
      if (faces[f] < coat) continue;
      const a = faces[f] * 3, b = faces[f + 1] * 3, c = faces[f + 2] * 3;
      const ux = at[b] - at[a], uy = at[b + 1] - at[a + 1], uz = at[b + 2] - at[a + 2], vx = at[c] - at[a], vy = at[c + 1] - at[a + 1], vz = at[c + 2] - at[a + 2];
      const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
      normals[a] += nx; normals[a + 1] += ny; normals[a + 2] += nz; normals[b] += nx; normals[b + 1] += ny; normals[b + 2] += nz; normals[c] += nx; normals[c + 1] += ny; normals[c + 2] += nz;
    }
    for (let i = 0; i < inner.length; i++) {
      const from = inner[i] * 3, to = (skinCount + i) * 3, size = Math.hypot(normals[from], normals[from + 1], normals[from + 2]) || 1;
      for (let k = 0; k < 3; k++) { body.before[to + k] = at[from + k]; body.now[to + k] = at[from + k] + speed[from + k] * STEP; body.facing[to + k] = normals[from + k] / size; }
    }
  }

  /** Tìm chỗ da gần nhất của từng đỉnh vải. */
  findBody(skin, facing, outward) {
    const { heads, next, at, touch, bodyPart, near, share } = this;
    heads.fill(-1);
    for (let b = 0; b < next.length; b++) {
      const id = slot(Math.floor(skin[b * 3] / CELL), Math.floor(skin[b * 3 + 1] / CELL), Math.floor(skin[b * 3 + 2] / CELL));
      next[b] = heads[id];
      heads[id] = b;
    }
    for (let v = 0; v < this.count; v++) {
      const x = at[v * 3], y = at[v * 3 + 1], z = at[v * 3 + 2], ox = outward[v * 3], oy = outward[v * 3 + 1], oz = outward[v * 3 + 2], bits = touch[v];
      // Tám ô quanh đỉnh là đủ thấy mọi điểm da trong nửa ô.
      const cx = Math.floor(x / CELL - 0.5), cy = Math.floor(y / CELL - 0.5), cz = Math.floor(z / CELL - 0.5);
      let d0 = REACH * REACH, d1 = d0, d2 = d0, b0 = -1, b1 = -1, b2 = -1;
      for (let c = 0; c < 8; c++) {
        for (let b = heads[slot(cx + (c & 1), cy + (c >> 1 & 1), cz + (c >> 2))]; b >= 0; b = next[b]) {
          if (!(bits >> bodyPart[b] & 1)) continue;
          const dx = x - skin[b * 3], dy = y - skin[b * 3 + 1], dz = z - skin[b * 3 + 2], d = dx * dx + dy * dy + dz * dz;
          if (d >= d2 || b === b0 || b === b1 || facing[b * 3] * ox + facing[b * 3 + 1] * oy + facing[b * 3 + 2] * oz < BACKWARD) continue;
          if (d < d0) { d2 = d1; b2 = b1; d1 = d0; b1 = b0; d0 = d; b0 = b; } else if (d < d1) { d2 = d1; b2 = b1; d1 = d; b1 = b; } else { d2 = d; b2 = b; }
        }
      }
      if (b1 >= 0 && bodyPart[b1] !== bodyPart[b0]) { b1 = b2 >= 0 && bodyPart[b2] === bodyPart[b0] ? b2 : -1; d1 = d2; b2 = -1; }
      if (b2 >= 0 && bodyPart[b2] !== bodyPart[b0]) b2 = -1;
      const w0 = b0 < 0 ? 0 : 1 / (d0 + 1e-4), w1 = b1 < 0 ? 0 : 1 / (d1 + 1e-4), w2 = b2 < 0 ? 0 : 1 / (d2 + 1e-4), sum = w0 + w1 + w2 || 1;
      near[v * 3] = b0; near[v * 3 + 1] = b1; near[v * 3 + 2] = b2;
      share[v * 3] = w0 / sum; share[v * 3 + 1] = w1 / sum; share[v * 3 + 2] = w2 / sum;
    }
  }

  /** Mặt chạm của từng đỉnh: tám số là điểm da đầu bước, hướng da, bề dày, có chạm không; ba số trong drift là độ dời của da trong bước. */
  setPlanes(before, now, facing) {
    const { plane, drift, near, share } = this;
    for (let v = 0; v < this.count; v++) {
      const p = v * 8, m = v * 3;
      plane[p + 7] = near[m] < 0 ? 0 : 1;
      if (!plane[p + 7]) continue;
      let x = 0, y = 0, z = 0, mx = 0, my = 0, mz = 0, nx = 0, ny = 0, nz = 0;
      for (let k = 0; k < NEAR; k++) {
        const b = near[m + k] * 3, w = share[m + k];
        if (b < 0) continue;
        x += w * before[b]; y += w * before[b + 1]; z += w * before[b + 2];
        mx += w * (now[b] - before[b]); my += w * (now[b + 1] - before[b + 1]); mz += w * (now[b + 2] - before[b + 2]);
        nx += w * facing[b]; ny += w * facing[b + 1]; nz += w * facing[b + 2];
      }
      const size = Math.sqrt(nx * nx + ny * ny + nz * nz) || 1;
      plane[p] = x; plane[p + 1] = y; plane[p + 2] = z; plane[p + 3] = nx / size; plane[p + 4] = ny / size; plane[p + 5] = nz / size;
      plane[p + 6] = this.gap(v, this.bodyPart[near[m]]);
      drift[m] = mx; drift[m + 1] = my; drift[m + 2] = mz;
    }
  }

  pull(pairs, lengths, stretch, squash) {
    const { at, hold } = this;
    for (let i = 0; i < lengths.length; i++) {
      const a = pairs[i * 2], b = pairs[i * 2 + 1], wa = 1 - hold[a], wb = 1 - hold[b], w = wa + wb;
      if (w <= 0) continue;
      const dx = at[b * 3] - at[a * 3], dy = at[b * 3 + 1] - at[a * 3 + 1], dz = at[b * 3 + 2] - at[a * 3 + 2], now = Math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9, over = now - lengths[i];
      const push = over * (over > 0 ? stretch : squash) / (now * w), pa = push * wa, pb = push * wb;
      at[a * 3] += dx * pa; at[a * 3 + 1] += dy * pa; at[a * 3 + 2] += dz * pa;
      at[b * 3] -= dx * pb; at[b * 3 + 1] -= dy * pb; at[b * 3 + 2] -= dz * pb;
    }
  }

  /**
   * Chạy STEP giây. guide, outward: chỗ và hướng của từng đỉnh nếu vải dính theo xương; skin, facing: điểm và hướng da; hậu tố Before là ở bước trước.
   */
  step({ guide, guideBefore, skin, skinBefore, facing, outward }, floor = 0) {
    const { at, old, speed, hold, plane, drift, fabric, body, leash } = this, h = STEP / SPLIT, drag = Math.min(1, fabric.drag * h);
    this.gather(skin, skinBefore, facing);
    this.findBody(body.before, body.facing, outward);
    this.setPlanes(body.before, body.now, body.facing);
    // Người ép xuống thấp hơn mặt sàn một chút thì vải cũng được xuống theo, không thì da lòi ra khỏi áo.
    let ground = floor + 0.006;
    for (let k = 1; k < skin.length; k += 3) if (skin[k] - 0.012 < ground) ground = skin[k] - 0.012;
    for (let s = 1; s <= SPLIT; s++) {
      const mix = s / SPLIT;
      for (let v = 0; v < this.count; v++) {
        for (let k = v * 3; k < v * 3 + 3; k++) {
          const follow = (guide[k] - guideBefore[k]) / STEP;
          speed[k] += (follow - speed[k]) * drag;
          if (k % 3 === 1) speed[k] -= GRAVITY * h;
          old[k] = at[k];
          at[k] += speed[k] * h;
        }
      }
      this.pull(this.across, this.reach, fabric.bend, fabric.bend);
      this.pull(this.edges, this.length, fabric.stretch, fabric.squash);
      for (let v = 0; v < this.count; v++) {
        const k = v * 3, gx = guideBefore[k] + (guide[k] - guideBefore[k]) * mix, gy = guideBefore[k + 1] + (guide[k + 1] - guideBefore[k + 1]) * mix, gz = guideBefore[k + 2] + (guide[k + 2] - guideBefore[k + 2]) * mix;
        const grip = hold[v];
        if (grip > 0) { at[k] += (gx - at[k]) * grip; at[k + 1] += (gy - at[k + 1]) * grip; at[k + 2] += (gz - at[k + 2]) * grip; }
        const lx = at[k] - gx, ly = at[k + 1] - gy, lz = at[k + 2] - gz, far = Math.sqrt(lx * lx + ly * ly + lz * lz);
        if (far > leash[v]) { const back = 1 - leash[v] / far; at[k] -= lx * back; at[k + 1] -= ly * back; at[k + 2] -= lz * back; }
        if (at[k + 1] < ground) at[k + 1] = ground;
        const p = v * 8;
        if (plane[p + 7]) {
          const nx = plane[p + 3], ny = plane[p + 4], nz = plane[p + 5], sunk = plane[p + 6] - ((at[k] - plane[p] - drift[k] * mix) * nx + (at[k + 1] - plane[p + 1] - drift[k + 1] * mix) * ny + (at[k + 2] - plane[p + 2] - drift[k + 2] * mix) * nz);
          if (sunk > 0 && sunk < 0.12) {
            at[k] += nx * sunk; at[k + 1] += ny * sunk; at[k + 2] += nz * sunk;
            // Ma sát: bớt phần trượt ngang so với người.
            const mx = at[k] - old[k] - (guide[k] - guideBefore[k]) / SPLIT, my = at[k + 1] - old[k + 1] - (guide[k + 1] - guideBefore[k + 1]) / SPLIT, mz = at[k + 2] - old[k + 2] - (guide[k + 2] - guideBefore[k + 2]) / SPLIT, along = mx * nx + my * ny + mz * nz;
            at[k] -= (mx - along * nx) * fabric.slip; at[k + 1] -= (my - along * ny) * fabric.slip; at[k + 2] -= (mz - along * nz) * fabric.slip;
            if (along > 0) { old[k] += nx * along; old[k + 1] += ny * along; old[k + 2] += nz * along; } // da đẩy ra nhưng không làm vải nảy lên
          }
        }
      }
      for (let k = 0; k < at.length; k++) speed[k] = (at[k] - old[k]) / h;
    }
  }
}
