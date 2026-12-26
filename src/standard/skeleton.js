import { Quaternion, Vector3 } from 'three';
import { SIDES } from './data.js';

export const axis = (x, y, z) => new Vector3(x, y, z);
export const spin = (around, degrees) => new Quaternion().setFromAxisAngle(around, degrees * Math.PI / 180);
export const between = (from, to) => new Quaternion().setFromUnitVectors(from, to);
/** Hướng v trong hệ của xương có góc xoay turn. */
export const inside = (turn, v) => v.clone().applyQuaternion(turn.clone().invert());

/**
 * Bộ xương ở tư thế nghỉ, không cần màn hình hay WebGL.
 * Một tư thế (pose) là { at: { xương: Vector3 }, turn: { xương: Quaternion } }, vị trí khớp và góc xoay trong thế giới.
 */
export class Skeleton {
  /** bones: [{ name, parent, head: [x, y, z] }], cha đứng trước con. */
  constructor(bones) {
    this.names = bones.map(({ name }) => name);
    this.parent = Object.fromEntries(bones.map(({ name, parent }) => [name, parent]));
    this.rest = Object.fromEntries(bones.map(({ name, head }) => [name, axis(...head)]));
    this.offset = Object.fromEntries(bones.map(({ name, parent }) => [name, this.rest[name].clone().sub(parent ? this.rest[parent] : axis(0, 0, 0))]));
    this.sides = Object.fromEntries(SIDES.map(([side, sign]) => [side, this.measureSide(side, sign)]));
  }

  /** Đọc từ phần JSON của tệp model/nguoi-mau.glb. */
  static fromGltf({ nodes, skins: [{ joints }] }) {
    const bones = [], walk = (i, parent, from) => {
      const { name, translation = [0, 0, 0], children = [] } = nodes[i], head = from.map((value, k) => value + translation[k]);
      bones.push({ name, parent, head });
      for (const child of children) if (joints.includes(child)) walk(child, name, head);
    };
    walk(joints[0], null, [0, 0, 0]);
    return new Skeleton(bones);
  }

  measureSide(side, sign) {
    const at = name => this.rest[`${name}.${side}`], to = (a, b) => at(b).clone().sub(at(a)).normalize();
    const upper = to('upperarm01', 'lowerarm01'), lower = to('lowerarm01', 'wrist'), hinge = upper.clone().cross(lower).normalize();
    const finger = to('wrist', 'finger3-1'), palm = finger.clone().cross(to('finger5-1', 'finger2-1')).normalize();
    if (palm.dot(at('finger3-3').clone().sub(at('finger3-1'))) < 0) palm.negate();
    const thumb = to('finger5-1', 'finger2-1');
    thumb.addScaledVector(finger, -thumb.dot(finger)).normalize();
    const toe = at('toes').clone().sub(at('foot')).setY(0).normalize();
    return { side, sign, upper, lower, hinge, bend: hinge.clone().cross(upper).normalize(), finger, palm, thumb, thigh: to('upperleg01', 'lowerleg01'), shank: to('lowerleg01', 'foot'), toe };
  }

  /** Từ góc xoay của từng xương so với xương cha (xương thiếu coi như không xoay) và vị trí khớp gốc ra tư thế. */
  place(turns = {}, root = this.rest.root) {
    const at = {}, turn = {};
    for (const name of this.names) {
      const parent = this.parent[name], own = turns[name] ?? new Quaternion();
      turn[name] = parent ? turn[parent].clone().multiply(own) : own.clone();
      at[name] = parent ? this.offset[name].clone().applyQuaternion(turn[parent]).add(at[parent]) : root.clone();
    }
    return { at, turn };
  }

  /** Vị trí trong thế giới của một điểm gắn cứng vào xương, cho theo toạ độ ở tư thế nghỉ. */
  carry(pose, bone, point) { return point.clone().sub(this.rest[bone]).applyQuaternion(pose.turn[bone]).add(pose.at[bone]); }

  /** Xương này có nằm phía ngoài (xa thân hơn) xương kia không, tính cả chính nó. */
  isBeyond(bone, start) {
    for (let name = bone; name; name = this.parent[name]) if (name === start) return true;
    return false;
  }
}
