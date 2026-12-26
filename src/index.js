import { TextureLoader } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { Figure } from './figure.js';

export { Figure };
export { Viewer } from './viewer.js';
export { createClip, readMotion } from './motion.js';
export { PhysicsOverlay } from './overlay.js';
export * from './standard/index.js';

/** Dựng người mẫu từ nội dung tệp model/nguoi-mau.glb. */
export async function parseFigure(buffer) {
  const loader = new GLTFLoader();
  // Đọc ảnh trong GLB bằng thẻ <img>. Cách mặc định dùng fetch(blob:), bị chặn ở trang có chính sách bảo mật chặt.
  loader.register(parser => { parser.textureLoader = new TextureLoader(parser.options.manager); return { name: 'image-tag' }; });
  return new Figure((await loader.parseAsync(buffer, '')).scene);
}

/** Tải và dựng người mẫu. */
export async function loadFigure(url) {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`Không tải được người mẫu: ${response.status}`);
  return parseFigure(await response.arrayBuffer());
}
