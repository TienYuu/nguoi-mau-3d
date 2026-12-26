import { BufferAttribute, BufferGeometry, CylinderGeometry, DoubleSide, Group, Line, LineBasicMaterial, Mesh, MeshBasicMaterial, SphereGeometry } from 'three';

const GOOD = '#1f8a5b', BAD = '#d6342c';

/** Vẽ phần vật lý lên sân khấu: trọng tâm, đường rọi xuống sàn, vùng tì và lực đỡ. Thêm `object` vào scene, gọi update sau mỗi lần đổi tư thế. */
export class PhysicsOverlay {
  constructor() {
    this.object = new Group();
    const see = { depthTest: false, transparent: true };
    this.center = new Mesh(new SphereGeometry(.022, 24, 16), new MeshBasicMaterial({ ...see, opacity: .95 }));
    this.drop = new Line(new BufferGeometry().setAttribute('position', new BufferAttribute(new Float32Array(6), 3)), new LineBasicMaterial(see));
    this.base = new Mesh(new BufferGeometry(), new MeshBasicMaterial({ transparent: true, opacity: .35, side: DoubleSide, depthWrite: false }));
    this.spot = new Mesh(new CylinderGeometry(.018, .018, .002, 24), new MeshBasicMaterial(see));
    this.object.add(this.base, this.drop, this.center, this.spot);
    for (const mesh of this.object.children) { mesh.renderOrder = 5; mesh.frustumCulled = false; }
  }

  /** state: kết quả của hàm balance. */
  update({ center, ahead, polygon, margin, contacts }) {
    const floor = contacts.length ? Math.max(0, Math.min(...contacts.map(({ at }) => at.y))) + .003 : .003, color = margin >= 0 ? GOOD : BAD;
    for (const { material } of this.object.children) material.color.set(color);
    this.center.position.copy(center);
    this.spot.position.set(ahead.x, floor + .002, ahead.z);
    this.drop.geometry.attributes.position.array.set([center.x, center.y, center.z, ahead.x, floor, ahead.z]);
    this.drop.geometry.attributes.position.needsUpdate = true;
    const corners = [];
    for (let i = 1; i + 1 < polygon.length; i++) for (const [x, z] of [polygon[0], polygon[i], polygon[i + 1]]) corners.push(x, floor, z);
    this.base.visible = corners.length > 0;
    if (corners.length) this.base.geometry.setAttribute('position', new BufferAttribute(new Float32Array(corners), 3));
  }
}
