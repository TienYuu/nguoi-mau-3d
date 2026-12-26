// Phần shader chung cho thân và khối cơ. Số liệu theo đỉnh do dung-hinh/ tính sẵn:
// `_tam` tâm xoay; `_co` (số cơ, với thân là 0 ở đầu và 255 ở chỗ khác, gân, độ thoáng, da nách); `_xuong` và `_nang` bốn xương phụ;
// với thân, ô `gân` là chỗ lộ hẳn ra ngoài (bàn tay, bàn chân, đầu);
// riêng khối cơ có `_tho` (toạ độ ngang và dọc thớ), `_phong` độ dời khi co một đơn vị, `_doi` pháp tuyến đổi theo.

const pose = isMuscle => `#include <common>
attribute vec3 _tam;
attribute vec4 _co;
attribute vec4 _xuong;
attribute vec4 _nang;
uniform sampler2D figure;
uniform vec2 figureSize; // đơn vị của toạ độ đỉnh (m), độ dời ghi bằng 1 (m)
vec4 figureTurn;
vec3 figurePlace, figureNormal;
${isMuscle ? 'attribute vec3 _phong; attribute vec3 _doi;' : ''}
vec3 turnBy(vec4 q, vec3 v) { return v + 2.0 * cross(q.xyz, cross(q.xyz, v) + q.w * v); }
void poseFigure() {
  float inner = dot(_nang, vec4(1.0)) / 255.0;
  vec4 far = _nang / 255.0 / max(1.0 - inner, 0.01);
  float total = dot(skinWeight, vec4(1.0)) + dot(far, vec4(1.0));
  vec3 rest = position * figureSize.x, facing = normal;
  ${isMuscle ? `float swell = texelFetch(figure, ivec2(int(_co.x + 0.5), 2), 0).x;
  rest += _phong * figureSize.y * swell;
  facing = normalize(normal + _doi * 2.0 * swell);` : ''}
  vec3 center = _tam * figureSize.x, moved = vec3(0.0), spread = vec3(0.0);
  vec4 turn = vec4(0.0);
  for (int i = 0; i < 8; i++) {
    float weight = (i < 4 ? skinWeight[i] : far[i - 4]) / total;
    if (weight <= 0.0) continue;
    int bone = int((i < 4 ? skinIndex[i] : _xuong[i - 4]) + 0.5);
    vec4 q = texelFetch(figure, ivec2(bone, 0), 0);
    vec3 place = texelFetch(figure, ivec2(bone, 1), 0).xyz;
    turn += weight * q;
    moved += weight * (turnBy(q, center) + place);
    spread += weight * (turnBy(q, rest) + place);
  }
  figureTurn = normalize(turn);
  figurePlace = mix(turnBy(figureTurn, rest - center) + moved, spread, _co.w / 255.0);
  figureNormal = turnBy(figureTurn, facing);
}`;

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
float relief = fibres(), tendon = smoothstep(0.25, 0.85, vMuscle.x), open = vMuscle.y;
vec3 flesh = vec3(0.30 + 0.24 * (relief - 0.5));
flesh = mix(flesh, vPaint.rgb * (0.80 + 0.75 * (relief - 0.5)), vPaint.a * (1.0 - 0.75 * tendon));
diffuseColor.rgb = mix(flesh, mix(vec3(0.70), vPaint.rgb, vPaint.a * 0.10), tendon * 0.9) * mix(0.22, 1.08, open);`;

const BUMP = `
#include <normal_fragment_maps>
{
  float height = relief * 0.0011 * (1.0 - 0.8 * tendon) * clamp(1.0 + 0.8 * vMuscle.z, 0.5, 1.8);
  vec3 px = dFdx(-vViewPosition), py = dFdy(-vViewPosition), rx = cross(py, normal), ry = cross(normal, px);
  float det = dot(px, rx) * faceDirection;
  normal = normalize(abs(det) * normal - sign(det) * (dFdx(height) * rx + dFdy(height) * ry));
}`;

const swap = (text, pairs) => pairs.reduce((all, [from, to]) => all.replace(from, to), text);

/** Gắn cách đi theo xương vào một vật liệu. visible: false cho vật liệu đổ bóng. */
export function dress(material, uniforms, { isMuscle, visible = true }) {
  material.onBeforeCompile = shader => {
    Object.assign(shader.uniforms, uniforms);
    const shown = visible && isMuscle, cover = visible && !isMuscle;
    shader.vertexShader = swap(shader.vertexShader, [
      ['#include <common>', `${pose(isMuscle)}
${shown ? 'attribute vec2 _tho; varying vec4 vPaint; varying vec3 vMuscle; varying vec2 vFibre;' : ''}${cover ? 'varying vec2 vCover; varying float vHead;' : ''}`],
      ['#include <skinbase_vertex>', `poseFigure();
${shown ? `vPaint = texelFetch(figure, ivec2(int(_co.x + 0.5), 3), 0);
vMuscle = vec3(_co.yz / 255.0, swell(_co.x)); vFibre = _tho;` : ''}${cover ? 'vCover = _co.yz / 255.0; vHead = 1.0 - _co.x / 255.0;' : ''}`],
      ['#include <skinnormal_vertex>', 'objectNormal = figureNormal;'],
      ['#include <skinning_vertex>', 'transformed = figurePlace;'],
    ]).replace('swell(_co.x)', 'texelFetch(figure, ivec2(int(_co.x + 0.5), 2), 0).x');
    if (shown) {
      shader.fragmentShader = swap(shader.fragmentShader, [
        ['#include <common>', `#include <common>\n${FIBRES}`], ['#include <color_fragment>', COLOR], ['#include <normal_fragment_maps>', BUMP]]);
    } else if (cover) {
      shader.fragmentShader = swap(shader.fragmentShader, [
        ['#include <common>', '#include <common>\nvarying vec2 vCover;\nvarying float vHead;\nuniform float view;'],
        ['#include <color_fragment>', `#include <color_fragment>
if (view > 0.5 && vHead < 0.5) discard; // xem xương: chỉ giữ đầu
diffuseColor.rgb = mix(vec3(0.42), diffuseColor.rgb, 0.35 + 0.65 * vCover.x) * mix(0.12, 1.05, smoothstep(0.05, 0.85, vCover.y));`],
        // Ảnh nổi vẽ cho da cũ, chỉ giữ đủ ở chỗ lộ hẳn ra ngoài.
        ['#include <normal_fragment_maps>', `
vec3 grain = texture2D(normalMap, vNormalMapUv).xyz * 2.0 - 1.0;
grain.xy *= normalScale * (0.25 + 0.75 * vCover.x);
normal = normalize(tbn * grain);`]]);
    }
  };
  material.customProgramCacheKey = () => `nguoi-mau-${isMuscle}-${visible}`;
  material.needsUpdate = true;
}
