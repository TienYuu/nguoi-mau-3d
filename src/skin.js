import { BufferAttribute, BufferGeometry, MeshDepthMaterial, MeshStandardMaterial, RGBADepthPacking, SkinnedMesh } from 'three';
import { pose, swap } from './shader.js';

const TYPES = { i1: Int8Array, u1: Uint8Array, i2: Int16Array, u4: Uint32Array };

const STONE = '#8f9092', BESIDE_MUSCLES = '#a9aaa8'; // màu xám tượng; đầu sáng hơn một chút khi xem lớp cơ cho hợp màu cơ

/** Đọc tệp lưới: u32 độ dài phần đầu, JSON mô tả từng mảng, rồi dữ liệu. */
export function readMesh(buffer) {
  const length = new DataView(buffer).getUint32(0, true), start = 4 + length;
  const arrays = {};
  for (const { ten, kieu, so, k, nm, o } of JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 4, length)))) {
    arrays[ten] = new BufferAttribute(new TYPES[kieu](buffer, start + o, so), k, !!nm);
  }
  return arrays;
}

// Da dời theo cơ nằm dưới: `_chu` bốn cơ gần nhất, `_phan` phần của từng cơ, `_day` độ dời khi co một đơn vị.
export const VERTEX = `attribute vec4 _chu;
attribute vec4 _phan;
attribute vec3 _day;
attribute float _che; // 1: nằm dưới quần áo
uniform float dressed;
${pose(false)}`;
const UNDER = '0.012'; // da dưới quần áo co vào bao nhiêu (m)
export const PUSH = `float share = dot(_phan, vec4(1.0)), swell = 0.0;
  for (int i = 0; i < 4; i++) swell += _phan[i] * texelFetch(figure, ivec2(int(_chu[i] + 0.5), 2), 0).x;
  rest += _day * figureSize.y * swell / max(share, 0.01);
  rest -= normal * _che * dressed * ${UNDER};`;

/** Lớp da xám tượng bọc ngoài khối cơ, phồng lên theo cơ nằm dưới, và đầu người. Đầu dùng chung cho mọi cách xem. Lớp da không tô màu nhóm cơ. */
export class Skin {
  constructor(figure, buffer) {
    const { index, dau, ...attributes } = readMesh(buffer);
    const geometry = new BufferGeometry();
    for (const [name, attribute] of Object.entries(attributes)) geometry.setAttribute(name, attribute);
    geometry.setIndex(index);
    this.figure = figure;
    this.dressed = { value: 0 };
    geometry.setAttribute('_che', new BufferAttribute(new Uint8Array(attributes.position.count), 1, true));
    this.headStart = dau.array[0];
    const { figure: texture, figureSize } = figure.uniforms;
    this.material = new MeshStandardMaterial({ color: STONE, roughness: 0.52 });
    const shade = new MeshDepthMaterial({ depthPacking: RGBADepthPacking });
    for (const one of [this.material, shade]) {
      const visible = one === this.material;
      one.onBeforeCompile = shader => {
        Object.assign(shader.uniforms, { figure: texture, figureSize, dressed: this.dressed });
        shader.vertexShader = swap(shader.vertexShader, [
          ['#include <common>', `${VERTEX.replace('facing = normal;', `facing = normal;\n  ${PUSH}`)}\nvarying float vOpen, vUnder;`],
          ['#include <skinbase_vertex>', 'poseFigure(); vOpen = _co.z / 255.0; vUnder = _che * dressed;'],
          ['#include <skinnormal_vertex>', 'objectNormal = figureNormal;'],
          ['#include <skinning_vertex>', 'transformed = figurePlace;'],
        ]);
        if (!visible) return;
        shader.fragmentShader = swap(shader.fragmentShader, [
          ['#include <common>', '#include <common>\nvarying float vOpen, vUnder;'],
          // Da nằm sâu trong áo thì không vẽ, để tay gập hết cỡ cũng không có mảng da lòi qua vải.
          ['#include <clipping_planes_fragment>', '#include <clipping_planes_fragment>\nif (vUnder > 0.995) discard;'],
          ['#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb *= mix(vec3(0.30, 0.27, 0.26), vec3(1.0), smoothstep(0.08, 0.95, vOpen));'],
        ]);
      };
      one.customProgramCacheKey = () => `da-${visible}`;
    }
    this.mesh = new SkinnedMesh(geometry, this.material);
    Object.assign(this.mesh, { castShadow: true, receiveShadow: true, frustumCulled: false, customDepthMaterial: shade });
    this.mesh.bind(figure.body.skeleton, figure.body.bindMatrix);
    figure.object.add(this.mesh);
    this.dropOldHead();
  }

  /** Bỏ đầu trơn cũ trong lưới thân. */
  dropOldHead() {
    const { geometry } = this.figure.body, { index } = geometry, flags = geometry.attributes._co, kept = [];
    for (let i = 0; i < index.count; i += 3) {
      const corners = [index.getX(i), index.getX(i + 1), index.getX(i + 2)];
      if (corners.every(corner => flags.getX(corner) > 127)) kept.push(...corners);
    }
    geometry.setIndex(new BufferAttribute(new index.array.constructor(kept), 1));
  }

  /** Figure.show gọi vào đây. Lớp cơ và lớp xương chỉ dùng phần đầu. */
  show(isSkin, hasHead = true) {
    this.mesh.visible = isSkin || hasHead; // xem riêng bộ xương thì hộp sọ thay cho đầu
    this.mesh.geometry.setDrawRange(isSkin ? 0 : this.headStart, Infinity);
    this.material.color.set(isSkin ? STONE : BESIDE_MUSCLES);
  }
}
