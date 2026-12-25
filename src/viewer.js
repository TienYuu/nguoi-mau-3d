import {
  ACESFilmicToneMapping, AnimationMixer, CircleGeometry, DirectionalLight, Mesh, PCFShadowMap, PerspectiveCamera, PMREMGenerator, Scene, ShadowMaterial, WebGLRenderer,
} from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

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
    this.scene.environmentIntensity = 0.5;
    const sun = new DirectionalLight('#ffffff', 1.75);
    sun.position.set(1.7, 3.6, 2.7);
    sun.castShadow = true;
    sun.shadow.mapSize.set(2048, 2048);
    Object.assign(sun.shadow, { radius: 6, bias: -0.0004, normalBias: 0.02 });
    Object.assign(sun.shadow.camera, { left: -1.8, right: 1.8, top: 2.6, bottom: -1.2 });
    const rim = new DirectionalLight('#eef3ff', 1.6);
    rim.position.set(-2.5, 2.4, -2.6);
    this.fill = new DirectionalLight('#ffffff', 0.6); // đi theo máy quay
    const floor = new Mesh(new CircleGeometry(7, 64), new ShadowMaterial({ opacity: 0.2, color: '#1c222b' }));
    floor.rotation.x = -Math.PI / 2;
    floor.receiveShadow = true;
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

  render() {
    this.figure.object.updateMatrixWorld(true);
    this.figure.update();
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
    this.render();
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
