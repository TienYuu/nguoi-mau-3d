import {
  ACESFilmicToneMapping, AnimationMixer, CircleGeometry, DirectionalLight, Mesh, PCFShadowMap, PerspectiveCamera, PMREMGenerator, Scene, ShadowMaterial, WebGLRenderer,
} from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

/** Chỉnh đèn theo lớp đang xem. Lớp da và vỏ cơ: ánh sáng phòng chụp tượng, một bên tối dần để khối nổi lên. Lớp cơ: sáng đều để thấy rõ thớ. */
export function lightStage({ scene, sun, rim, fill }, view) {
  const isSkin = ['skin', 'shell', 'blocks'].includes(view), isShell = isSkin && view !== 'skin'; // vỏ cơ có nhiều rãnh nên thêm chút sáng cho bên khuất
  scene.environmentIntensity = isShell ? 0.36 : isSkin ? 0.26 : 0.5;
  sun.position.set(...(isSkin ? [1.5, 3.4, 2.1] : [1.7, 3.6, 2.7]));
  rim.position.set(...(isSkin ? [-3, 1.9, -1.6] : [-2.5, 2.4, -2.6]));
  rim.color.set(isSkin ? '#ffffff' : '#eef3ff');
  sun.intensity = isSkin ? 2.1 : 1.75;
  rim.intensity = isSkin ? 3.2 : 1.6;
  fill.intensity = isShell ? 0.5 : isSkin ? 0.28 : 0.6;
  Object.assign(sun.shadow, { bias: isSkin ? -0.0008 : -0.0004, normalBias: 0.035 });
}

/** Sân khấu đơn giản để xem người mẫu. App có sân khấu riêng thì chỉ cần Figure. */
export class Viewer {
  constructor(host, figure) {
    this.figure = figure;
    this.host = host;
    this.renderer = new WebGLRenderer({ antialias: true, alpha: true });
    Object.assign(this.renderer, { toneMapping: ACESFilmicToneMapping, toneMappingExposure: 1.02 });
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = PCFShadowMap;
    host.append(this.renderer.domElement);
    this.scene = new Scene();
    this.scene.environment = new PMREMGenerator(this.renderer).fromScene(new RoomEnvironment(), 0.04).texture;
    const sun = new DirectionalLight();
    sun.castShadow = true;
    sun.shadow.mapSize.set(2048, 2048);
    sun.shadow.radius = 6;
    Object.assign(sun.shadow.camera, { left: -1.8, right: 1.8, top: 2.6, bottom: -1.2 });
    const rim = new DirectionalLight();
    this.fill = new DirectionalLight(); // đi theo máy quay
    const floor = new Mesh(new CircleGeometry(7, 64), new ShadowMaterial({ opacity: 0.2, color: '#1c222b' }));
    floor.rotation.x = -Math.PI / 2;
    floor.receiveShadow = true;
    Object.assign(this, { sun, rim });
    this.show(figure.skin ? 'skin' : 'muscles');
    this.scene.add(sun, rim, this.fill, floor, figure.object);
    this.camera = new PerspectiveCamera(28, 1, 0.05, 40);
    this.camera.position.set(1.3, 1.3, 4.3);
    this.controls = new OrbitControls(this.camera, this.renderer.domElement);
    Object.assign(this.controls, { enableDamping: true, minDistance: 0.5, maxDistance: 7 });
    this.controls.target.set(0, 0.85, 0);
    this.mixer = new AnimationMixer(figure.object);
    this.action = null;
    this.speed = 1;
    this.onFrame = () => {};
    this.resizer = new ResizeObserver(() => this.resize());
    this.resizer.observe(host);
    this.resize();
    this.frame = this.frame.bind(this);
    this.last = performance.now();
    this.ticket = requestAnimationFrame(this.frame);
  }

  /** Đổi lớp nhìn thấy như Figure.show, kèm đèn hợp với lớp đó. */
  show(view) {
    this.figure.show(view);
    lightStage(this, view);
  }

  /** Chiếu một AnimationClip, lặp lại. null: dừng và về tư thế nghỉ. */
  play(clip) {
    this.mixer.stopAllAction();
    this.action = clip ? this.mixer.clipAction(clip).play() : null;
  }

  resize() {
    const { clientWidth: width, clientHeight: height } = this.host;
    if (!width || !height) return;
    this.renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    this.renderer.setSize(width, height);
    this.camera.aspect = width / height;
    this.camera.updateProjectionMatrix();
  }

  render(delta) {
    this.figure.object.updateMatrixWorld(true);
    this.figure.update(delta);
    this.fill.position.copy(this.camera.position);
    this.renderer.render(this.scene, this.camera);
  }

  frame(now) {
    this.ticket = requestAnimationFrame(this.frame);
    const delta = Math.min(0.05, (now - this.last) / 1000);
    this.last = now;
    if (document.hidden) return;
    this.mixer.update(delta * this.speed);
    this.controls.update();
    this.onFrame();
    this.render(delta);
  }

  dispose() {
    cancelAnimationFrame(this.ticket);
    this.resizer.disconnect();
    this.controls.dispose();
    this.mixer.stopAllAction();
    this.scene.remove(this.figure.object);
    this.renderer.dispose();
    this.renderer.domElement.remove();
  }
}
