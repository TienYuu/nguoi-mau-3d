// Chia nhỏ mặt vải theo cách của Loop cho nếp vải cong mượt, và gập mép vào trong cho thấy bề dày.
const HEM = 0.0035; // bề dày mép vải (m)

/** Một lần chia: mỗi tam giác thành bốn. Trả về tam giác mới và công thức của từng đỉnh mới theo đỉnh cũ (hàng thưa: from, share, start). */
export function finer(faces, count) {
  const edges = new Map(), key = (a, b) => (a < b ? a * 65536 + b : b * 65536 + a), around = Array.from({ length: count }, () => new Set()), rim = Array.from({ length: count }, () => []);
  let total = count;
  for (let f = 0; f < faces.length; f += 3) for (let k = 0; k < 3; k++) {
    const a = faces[f + k], b = faces[f + (k + 1) % 3], c = faces[f + (k + 2) % 3], id = key(a, b);
    around[a].add(b); around[b].add(a);
    if (edges.has(id)) edges.get(id).far.push(c); else edges.set(id, { index: total++, ends: [a, b], far: [c] });
  }
  for (const { ends: [a, b], far } of edges.values()) if (far.length === 1) { rim[a].push(b); rim[b].push(a); }
  const recipes = Array.from({ length: count }, (_, v) => {
    if (rim[v].length === 2) return [[v, .75], ...rim[v].map(n => [n, .125])];
    const near = [...around[v]], n = near.length, share = (.625 - (.375 + .25 * Math.cos(2 * Math.PI / n)) ** 2) / n;
    return [[v, 1 - n * share], ...near.map(other => [other, share])];
  });
  for (const { ends, far } of edges.values()) recipes.push(far.length === 2 ? [...ends.map(v => [v, .375]), ...far.map(v => [v, .125])] : ends.map(v => [v, .5]));
  const small = [], border = [];
  for (let f = 0; f < faces.length; f += 3) {
    const [a, b, c] = faces.subarray(f, f + 3), [ab, bc, ca] = [[a, b], [b, c], [c, a]].map(([p, q]) => edges.get(key(p, q)).index);
    small.push(a, ab, ca, ab, b, bc, ca, bc, c, ab, bc, ca);
    for (const [p, q, m] of [[a, b, ab], [b, c, bc], [c, a, ca]]) if (edges.get(key(p, q)).far.length === 1) border.push(p, m, m, q);
  }
  return { faces: small, recipes, border };
}

export class SmoothSurface {
  constructor({ faces, recipes, border }) {
    const inner = this.inner = recipes.length, twin = new Map();
    for (const v of border) if (!twin.has(v)) twin.set(v, inner + twin.size);
    this.rows = inner + twin.size;
    this.twins = Uint32Array.from([...twin.keys()]);
    const all = [...faces];
    for (let i = 0; i < border.length; i += 2) { const [a, b] = [border[i], border[i + 1]]; all.push(b, a, twin.get(a), b, twin.get(a), twin.get(b)); }
    this.faces = Uint32Array.from(all);
    this.main = faces.length;
    this.start = new Uint32Array(inner + 1);
    recipes.forEach((recipe, v) => { this.start[v + 1] = this.start[v] + recipe.length; });
    this.from = Uint32Array.from(recipes.flatMap(recipe => recipe.map(([v]) => v)));
    this.share = Float32Array.from(recipes.flatMap(recipe => recipe.map(([, w]) => w)));
    this.at = new Float32Array(this.rows * 3);
    this.normals = new Float32Array(this.rows * 3);
  }

  /** Số liệu ba cột của đỉnh cũ thành của đỉnh mới. */
  spread(values, out = new Float32Array(this.rows * 3)) {
    const { start, from, share, inner, twins } = this;
    for (let v = 0; v < inner; v++) {
      let x = 0, y = 0, z = 0;
      for (let i = start[v]; i < start[v + 1]; i++) { const k = from[i] * 3, w = share[i]; x += w * values[k]; y += w * values[k + 1]; z += w * values[k + 2]; }
      out[v * 3] = x; out[v * 3 + 1] = y; out[v * 3 + 2] = z;
    }
    twins.forEach((v, i) => { for (let k = 0; k < 3; k++) out[(inner + i) * 3 + k] = out[v * 3 + k]; });
    return out;
  }

  update(values) {
    const { at, normals, faces, main, inner, twins } = this;
    this.spread(values, at);
    normals.fill(0);
    for (let f = 0; f < main; f += 3) {
      const a = faces[f] * 3, b = faces[f + 1] * 3, c = faces[f + 2] * 3;
      const ux = at[b] - at[a], uy = at[b + 1] - at[a + 1], uz = at[b + 2] - at[a + 2], vx = at[c] - at[a], vy = at[c + 1] - at[a + 1], vz = at[c + 2] - at[a + 2];
      const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
      for (const p of [a, b, c]) { normals[p] += nx; normals[p + 1] += ny; normals[p + 2] += nz; }
    }
    for (let k = 0; k < inner * 3; k += 3) { const size = Math.hypot(normals[k], normals[k + 1], normals[k + 2]) || 1; normals[k] /= size; normals[k + 1] /= size; normals[k + 2] /= size; }
    twins.forEach((v, i) => { for (let k = 0; k < 3; k++) { normals[(inner + i) * 3 + k] = normals[v * 3 + k]; at[(inner + i) * 3 + k] -= normals[v * 3 + k] * HEM; } });
  }
}
