// Phần shader chung cho thân và khối cơ. Số liệu theo đỉnh do dung-hinh/ tính sẵn:
// `_tam` tâm xoay; `_co` (số cơ, với thân là 0 ở đầu và 255 ở chỗ khác, gân, độ thoáng, da nách); `_xuong` và `_nang` bốn xương phụ;
// với thân, ô `gân` là chỗ lộ hẳn ra ngoài (bàn tay, bàn chân, đầu);
// riêng khối cơ có `_tho` (toạ độ ngang và dọc thớ), `_phong` độ dời khi co một đơn vị, `_doi` pháp tuyến đổi theo.

export const pose = isMuscle => `#include <common>
attribute vec3 _tam;
attribute vec4 _co;
attribute vec4 _xuong;
attribute vec4 _nang;
uniform sampler2D figure;
uniform vec2 figureSize; // đơn vị của toạ độ đỉnh (m), độ dời ghi bằng 1 (m)
vec4 figureTurn;
vec3 figurePlace, figureNormal, figurePull;
${isMuscle ? 'attribute vec3 _phong; attribute vec3 _doi; attribute vec2 _tho;' : ''}
vec3 turnBy(vec4 q, vec3 v) { return v + 2.0 * cross(q.xyz, cross(q.xyz, v) + q.w * v); }
// Cơ ép vào nhau: mỗi khối ở lại phía của mình so với mặt chia đôi góc khớp, phần bị ép tràn sang hai bên. crease: thuộc khối trên (1) hay dưới (-1) ở khuỷu, gối, háng.
vec3 pressApart(vec3 place, vec3 crease) {
  for (int k = 0; k < 3; k++) {
    float share = smoothstep(0.3, 0.8, abs(crease[k])), way = sign(crease[k]);
    int at = (k * 2 + (position.x > 0.0 ? 0 : 1)) * 3;
    vec4 plane = texelFetch(figure, ivec2(at, 5), 0);
    if (share * plane.w <= 0.0) continue;
    vec4 pivot = texelFetch(figure, ivec2(at + 1, 5), 0), inner = texelFetch(figure, ivec2(at + 2, 5), 0);
    vec3 from = place - pivot.xyz, side = cross(plane.xyz, inner.xyz);
    float over = clamp(inner.w - dot(from, plane.xyz) * way, 0.0, 0.08), push = over * over / (over + inner.w);
    push *= share * plane.w * smoothstep(0.0, k == 2 ? 0.09 : 0.03, dot(from, inner.xyz));
    if (k == 2 && way > 0.0) push *= smoothstep(0.0, 0.04, abs(position.x) * figureSize.x); // thân: giữa bụng không thuộc bên nào
    place += push * (plane.xyz * way + side * pivot.w * clamp(dot(from, side) / 0.03, -1.0, 1.0));
  }
  return place;
}
void poseFigure() {
  float inner = dot(_nang, vec4(1.0)) / 255.0;
  vec4 far = _nang / 255.0 / max(1.0 - inner, 0.01);
  float total = dot(skinWeight, vec4(1.0)) + dot(far, vec4(1.0));
  vec3 rest = position * figureSize.x, facing = normal;
  ${isMuscle ? `float swell = texelFetch(figure, ivec2(int(_co.x + 0.5), 2), 0).x;
  rest += _phong * figureSize.y * swell;
  facing = normalize(normal + _doi * 2.0 * swell);` : ''}
  vec3 center = _tam * figureSize.x, moved = vec3(0.0), spread = vec3(0.0), crease = vec3(0.0);
  vec4 turn = vec4(0.0);
  for (int i = 0; i < 8; i++) {
    float weight = (i < 4 ? skinWeight[i] : far[i - 4]) / total;
    if (weight <= 0.0) continue;
    int bone = int((i < 4 ? skinIndex[i] : _xuong[i - 4]) + 0.5);
    vec4 q = texelFetch(figure, ivec2(bone, 0), 0);
    vec3 place = texelFetch(figure, ivec2(bone, 1), 0).xyz;
    crease += weight * texelFetch(figure, ivec2(bone, 4), 0).xyz;
    turn += weight * q;
    moved += weight * (turnBy(q, center) + place);
    spread += weight * (turnBy(q, rest) + place);
  }
  figureTurn = normalize(turn);
  figurePlace = mix(turnBy(figureTurn, rest - center) + moved, spread, _co.w / 255.0);
  ${isMuscle ? `// Hai đầu cơ và gân bám chặt vào xương, bụng cơ trượt theo ít dần.
  float along = _tho.y * 0.5 + 0.5;
  vec4 near = texelFetch(figure, ivec2(int(_co.x + 0.5), 6), 0), away = texelFetch(figure, ivec2(int(_co.x + 0.5), 7), 0);
  figurePull = near.xyz * (1.0 - smoothstep(0.06, max(near.w, 0.1), along)) + away.xyz * (1.0 - smoothstep(0.06, max(away.w, 0.1), 1.0 - along));
  figurePlace += figurePull;` : ''}
  figurePlace = pressApart(figurePlace, crease);
  figureNormal = turnBy(figureTurn, facing);
  ${isMuscle ? 'if (texelFetch(figure, ivec2(int(_co.x + 0.5), 2), 0).y > 0.5) figurePlace = vec3(0.0); // cơ đang ẩn: cả khối dồn về một điểm' : ''}
}`;

export const swap = (text, pairs) => pairs.reduce((all, [from, to]) => all.replace(from, to), text);

/** Xương: mỗi xương gắn cứng vào khớp. Xương nằm giữa hai khớp (bánh chè, đĩa đệm) xoay một phần quanh tâm khớp `_tam`, nên không bị lún vào trong khi gập. */
export function dressBones(material, uniforms) {
  material.onBeforeCompile = shader => {
    Object.assign(shader.uniforms, uniforms);
    shader.vertexShader = swap(shader.vertexShader, [
      ['#include <common>', `#include <common>
attribute vec3 _tam;
uniform sampler2D figure;
uniform vec2 figureSize;
vec4 figureTurn;
vec3 figurePlace;
vec3 turnBy(vec4 q, vec3 v) { return v + 2.0 * cross(q.xyz, cross(q.xyz, v) + q.w * v); }
void poseBone() {
  vec3 rest = position * figureSize.x, center = _tam * figureSize.x;
  figureTurn = vec4(0.0);
  figurePlace = vec3(0.0);
  for (int i = 0; i < 4; i++) {
    if (skinWeight[i] <= 0.0) continue;
    int bone = int(skinIndex[i] + 0.5);
    vec4 q = texelFetch(figure, ivec2(bone, 0), 0);
    figureTurn += skinWeight[i] * q;
    figurePlace += skinWeight[i] * (turnBy(q, center) + texelFetch(figure, ivec2(bone, 1), 0).xyz);
  }
  figureTurn = normalize(figureTurn);
  figurePlace += turnBy(figureTurn, rest - center);
}`],
      ['#include <skinbase_vertex>', 'poseBone();'],
      ['#include <skinnormal_vertex>', 'objectNormal = turnBy(figureTurn, normal);'],
      ['#include <skinning_vertex>', 'transformed = figurePlace;'],
    ]);
  };
  material.customProgramCacheKey = () => 'nguoi-mau-xuong';
  material.needsUpdate = true;
}

const FIBRES = `
varying vec4 vPaint;
varying vec3 vMuscle; // gân, độ thoáng, độ co
varying vec2 vFibre;
float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float noise(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
// Bó thớ chạy dọc cơ. Nhỏ hơn một điểm ảnh thì mờ dần để không bị rỗ.
float bundle(float across, float along) { return noise(vec2(across, along)) * (1.0 - smoothstep(0.35, 0.9, fwidth(across))) + 0.5 * smoothstep(0.35, 0.9, fwidth(across)); }
float fibres() {
  float u = vFibre.x * 0.15, t = vFibre.y;
  return 0.5 * bundle(u / 0.0034, t * 3.0) + 0.33 * bundle(u / 0.0014 + 31.0, t * 6.0) + 0.17 * bundle(u / 0.0007 + 77.0, t * 11.0);
}`;

const COLOR = `
#include <color_fragment>
float relief = fibres(), tendon = smoothstep(0.25, 0.85, vMuscle.x), open = vMuscle.y, tint = clamp(vPaint.a, 0.0, 1.0);
// Độ đậm trên 1: tô cả gân. Dưới 0: chỉ tô phần gân ở đầu gần thắt lưng.
float cover = vPaint.a < 0.0 ? -vPaint.a * smoothstep(0.35, -0.15, vFibre.y) : clamp(vPaint.a - 1.0, 0.0, 1.0);
vec3 flesh = vec3(0.30 + 0.24 * (relief - 0.5));
flesh = mix(flesh, vPaint.rgb * (0.80 + 0.75 * (relief - 0.5)), tint * (1.0 - 0.75 * tendon));
diffuseColor.rgb = mix(flesh, mix(vec3(0.70), vPaint.rgb, max(tint * 0.10, cover * 0.7)), tendon * 0.9) * mix(0.22, 1.08, open);`;

const BUMP = `
#include <normal_fragment_maps>
{
  float height = relief * 0.0011 * (1.0 - 0.8 * tendon) * clamp(1.0 + 0.8 * vMuscle.z, 0.5, 1.8);
  vec3 px = dFdx(-vViewPosition), py = dFdy(-vViewPosition), rx = cross(py, normal), ry = cross(normal, px);
  float det = dot(px, rx) * faceDirection;
  normal = normalize(abs(det) * normal - sign(det) * (dFdx(height) * rx + dFdy(height) * ry));
}`;

/** Gắn cách đi theo xương vào một vật liệu. visible: false cho vật liệu đổ bóng. */
export function dress(material, uniforms, { isMuscle, visible = true }) {
  material.onBeforeCompile = shader => {
    Object.assign(shader.uniforms, uniforms);
    const shown = visible && isMuscle, cover = visible && !isMuscle;
    shader.vertexShader = swap(shader.vertexShader, [
      ['#include <common>', `${pose(isMuscle)}
${shown ? 'varying vec4 vPaint; varying vec3 vMuscle; varying vec2 vFibre;' : ''}${cover ? 'varying vec2 vCover; varying float vHead;' : ''}`],
      ['#include <skinbase_vertex>', `poseFigure();
${shown ? `vPaint = texelFetch(figure, ivec2(int(_co.x + 0.5), 3), 0);
vec4 state = texelFetch(figure, ivec2(int(_co.x + 0.5), 2), 0);
vMuscle = vec3(_co.y / 255.0, mix(_co.z / 255.0, 1.0, max(0.65 * state.z, 0.8 * smoothstep(0.01, 0.04, length(figurePull)))), state.x); vFibre = _tho; // bóc lớp ngoài, hoặc đã trượt khỏi chỗ cũ, thì khe hết tối
` : ''}${cover ? 'vCover = _co.yz / 255.0; vHead = 1.0 - _co.x / 255.0;' : ''}`],
      ['#include <skinnormal_vertex>', 'objectNormal = figureNormal;'],
      ['#include <skinning_vertex>', 'transformed = figurePlace;'],
    ]);
    if (shown) {
      shader.fragmentShader = swap(shader.fragmentShader, [
        ['#include <common>', `#include <common>\n${FIBRES}`], ['#include <color_fragment>', COLOR], ['#include <normal_fragment_maps>', BUMP]]);
    } else if (cover) {
      shader.fragmentShader = swap(shader.fragmentShader, [
        ['#include <common>', '#include <common>\nvarying vec2 vCover;\nvarying float vHead;\nuniform float view;'],
        ['#include <color_fragment>', `#include <color_fragment>
if (view > 0.5 && vHead < 0.5) discard; // xem xương: chỉ giữ đầu
diffuseColor.rgb = mix(vec3(0.42), vec3(0.46), vCover.x) * mix(0.22, 1.05, smoothstep(0.05, 0.85, vCover.y));`],
        // Ảnh nổi vẽ cho da cũ, chỉ giữ đủ ở chỗ lộ hẳn ra ngoài.
        ['#include <normal_fragment_maps>', `
vec3 grain = texture2D(normalMap, vNormalMapUv).xyz * 2.0 - 1.0;
grain.xy *= normalScale * 0.25 * (1.0 - vCover.x); // bàn tay, bàn chân đã có khối thật nên không cần ảnh nổi
normal = normalize(tbn * grain);`]]);
    }
  };
  material.customProgramCacheKey = () => `nguoi-mau-${isMuscle}-${visible}`;
  material.needsUpdate = true;
}
