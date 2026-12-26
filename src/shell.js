import { BufferGeometry, MeshDepthMaterial, MeshStandardMaterial, RGBADepthPacking, SkinnedMesh } from 'three';
import { swap } from './shader.js';
import { PUSH, readMesh, VERTEX } from './skin.js';

// Số liệu riêng của vỏ cơ, do dung-hinh/vo-co tính sẵn: `_co` (số cơ, gân, độ thoáng, da nách), `_ranh` (khoảng cách tới đường ranh 0,1 mm, độ sâu rãnh, loại, số mảnh),
// `_ngang` toạ độ ngang thớ, `_tach` và `_huong` là độ dời và pháp tuyến của dáng tách khối.
const SHAPE = `attribute vec4 _ranh;
attribute vec2 _ngang;
attribute vec3 _tach;
attribute vec3 _huong;
uniform float apart;
${VERTEX.replace('attribute float _che; // 1: nằm dưới quần áo\nuniform float dressed;\n', '')}`;
const PART = `${PUSH.replace(/\n.*_che.*/, '')}
  rest += _tach / 16000.0 * apart;
  facing = normalize(mix(normal, _huong, apart));`;

const SURFACE = `#include <common>
varying vec4 vPaint;
varying vec4 vEdge; // cách đường ranh (cm), độ sâu rãnh, loại (0 cơ, 1 và 2 xương, 3 bàn tay bàn chân, 4 tai, 5 mắt, 9 lõi), số mảnh
varying vec3 vFlesh; // gân, độ thoáng, toạ độ ngang thớ (cm)
varying vec3 vSpot;
float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float hash(vec3 p) { return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }
float noise(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
float noise(vec3 p) {
  vec3 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  vec4 near = vec4(hash(i), hash(i + vec3(1, 0, 0)), hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0))), far = vec4(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)));
  vec4 one = mix(near, far, f.z);
  return mix(mix(one.x, one.y, f.x), mix(one.z, one.w, f.x), f.y);
}
// Bó thớ mảnh hơn một điểm ảnh thì mờ dần để không bị rỗ.
float bundle(float across, float along) { return mix(0.5, noise(vec2(across, along)), clamp(1.2 - fwidth(across) * 1.1, 0.0, 1.0)); }
float fibres() {
  float u = vFlesh.z, t = floor(vEdge.w + 0.5) * 7.3 + noise(vSpot * 14.0) * 1.5;
  return 0.5 * bundle(u * 3.2, t) + 0.32 * bundle(u * 7.5, t + 9.0) + 0.18 * bundle(u * 16.0, t + 4.0);
}`;

const COLOR = `#include <color_fragment>
float relief = fibres(), kind = floor(vEdge.z + 0.5), muscle = 1.0 - step(0.5, kind), tint = clamp(vPaint.a, 0.0, 1.0) * muscle, sheet = clamp(-vPaint.a, 0.0, 1.0) * muscle; // số âm: chỉ tô phần gân, như lớp cơ thường
float tendon = smoothstep(0.28, 0.72, vFlesh.x + (relief - 0.5) * 0.75), groove = exp(-vEdge.x * vEdge.x / 0.03) * vEdge.y;
vec3 flesh = vec3(mix(0.195, 0.300, smoothstep(0.22, 0.78, relief)));
flesh = mix(flesh, vPaint.rgb * (0.72 + 0.56 * relief), tint * (1.0 - 0.75 * tendon));
vec3 stone = mix(flesh, vec3(mix(0.33, 0.40, relief)), tendon * (1.0 - 0.45 * tint));
stone = mix(stone, vPaint.rgb * (0.72 + 0.56 * relief), sheet * tendon);
if (kind > 0.5) stone = vec3(kind == 3.0 ? mix(0.27, 0.36, vFlesh.x) : 0.38);
if (kind > 8.0) stone = vec3(0.022);
diffuseColor.rgb = stone * (1.0 - 0.6 * groove * step(kind, 3.5)) * mix(0.30, 1.0, smoothstep(0.08, 0.95, vFlesh.y));`;

const BUMP = `#include <normal_fragment_maps>
{
  float height = relief * 0.0013 * muscle * (1.0 - 0.4 * tendon);
  vec3 px = dFdx(-vViewPosition), py = dFdy(-vViewPosition), rx = cross(py, normal), ry = cross(normal, px);
  float det = dot(px, rx) * faceDirection;
  normal = normalize(abs(det) * normal - sign(det) * (dFdx(height) * rx + dFdy(height) * ry));
}`;

/** Vỏ cơ: phiên bản lớp cơ thứ hai. Mặt ngoài của người mẫu chia thành từng cơ nằm khít nhau, có đầu và cơ mặt. Xem liền khối, hoặc tách khối để thấy kẽ giữa các cơ. Tô màu nhóm cơ như lớp cơ thường. */
export class Shell {
  constructor(figure, buffer) {
    const { index, loi: core, ...attributes } = readMesh(buffer);
    const geometry = new BufferGeometry();
    for (const [name, attribute] of Object.entries(attributes)) geometry.setAttribute(name, attribute);
    geometry.setIndex(index);
    this.coreStart = core?.array[0] ?? Infinity;
    this.canSplit = Boolean(core); // bản nhẹ (vo-co-nhe.bin) chỉ có dáng liền khối
    this.apart = { value: 0 };
    const { figure: texture, figureSize } = figure.uniforms;
    this.material = new MeshStandardMaterial({ roughness: 0.52 });
    const shade = new MeshDepthMaterial({ depthPacking: RGBADepthPacking });
    for (const one of [this.material, shade]) {
      const visible = one === this.material;
      one.onBeforeCompile = shader => {
        Object.assign(shader.uniforms, { figure: texture, figureSize, apart: this.apart });
        shader.vertexShader = swap(shader.vertexShader, [
          ['#include <common>', `${SHAPE.replace('facing = normal;', `facing = normal;\n  ${PART}`)}\nvarying vec4 vPaint; varying vec4 vEdge; varying vec3 vFlesh; varying vec3 vSpot;`],
          ['#include <skinbase_vertex>', `poseFigure();
vPaint = texelFetch(figure, ivec2(int(_co.x + 0.5), 3), 0);
vEdge = vec4(_ranh.x / 100.0, _ranh.y / 200.0, _ranh.z / 20.0, _ranh.w);
vFlesh = vec3(_co.y / 255.0, _co.z / 255.0, _ngang.x / 500.0);
vSpot = position * figureSize.x;`],
          ['#include <skinnormal_vertex>', 'objectNormal = figureNormal;'],
          ['#include <skinning_vertex>', 'transformed = figurePlace;'],
        ]);
        if (visible) shader.fragmentShader = swap(shader.fragmentShader, [['#include <common>', SURFACE], ['#include <color_fragment>', COLOR], ['#include <normal_fragment_maps>', BUMP]]);
      };
      one.customProgramCacheKey = () => `vo-co-${visible}`;
    }
    this.mesh = new SkinnedMesh(geometry, this.material);
    Object.assign(this.mesh, { castShadow: true, receiveShadow: true, frustumCulled: false, visible: false, customDepthMaterial: shade });
    this.mesh.bind(figure.body.skeleton, figure.body.bindMatrix);
    figure.object.add(this.mesh);
  }

  /** Figure.show gọi vào đây. isApart: tách khối. */
  show(isShown, isApart = false) {
    if (isApart && !this.canSplit) throw new Error('Bản nhẹ của vỏ cơ không có dáng tách khối, hãy dùng vo-co.bin');
    this.mesh.visible = isShown;
    this.apart.value = isApart ? 1 : 0;
    this.mesh.geometry.setDrawRange(0, isApart ? Infinity : this.coreStart); // lõi tối chỉ thấy qua kẽ
  }
}
