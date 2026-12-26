// Tư thế để cắt may quần áo: tay dang chéo, chân mở, cho tay áo và ống quần không dính vào thân. In ra vị trí và góc xoay từng xương.
import { readFileSync } from 'node:fs';
import { buildPose, Skeleton } from '../dist/nguoi-mau-3d.min.js';

const buffer = readFileSync(new URL('../model/nguoi-mau.glb', import.meta.url));
const skeleton = Skeleton.fromGltf(JSON.parse(buffer.subarray(20, 20 + buffer.readUInt32LE(12))));
const angles = Object.fromEntries(['L', 'R'].flatMap(side => [[`shoulder.raise.${side}`, 52], [`shoulder.plane.${side}`, 4], [`elbow.flex.${side}`, 8], [`hip.out.${side}`, 11], [`knee.flex.${side}`, 2]]));
const { pose } = buildPose(skeleton, angles);
console.log(JSON.stringify({
  names: skeleton.names, rest: skeleton.names.map(name => skeleton.rest[name].toArray()),
  at: skeleton.names.map(name => pose.at[name].toArray()), turn: skeleton.names.map(name => pose.turn[name].toArray()),
}));
