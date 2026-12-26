import { TextureLoader } from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { Figure } from './figure.js';

export { Figure };
export { Outfit } from './outfit.js';
export { Cloth } from './cloth.js';
export { lightStage, Viewer } from './viewer.js';
export { createClip, readMotion } from './motion.js';
export { PhysicsOverlay } from './overlay.js';
export * from './standard/index.js';

/** Tệp lớp da được nén gzip cho nhẹ, trình duyệt tự giải nén. */
export async function unpack(buffer) {
  const [first, second] = new Uint8Array(buffer, 0, 2);
  if (first !== 0x1f || second !== 0x8b) return buffer;
  return new Response(new Blob([buffer]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
}

/** Dựng người mẫu từ nội dung tệp model/nguoi-mau.glb. skin: nội dung tệp model/lop-da.bin, không có thì chỉ có lớp cơ và đầu trơn. */
export async function parseFigure(buffer, skin) {
  const loader = new GLTFLoader();
  // Đọc ảnh trong GLB bằng thẻ <img>. Cách mặc định dùng fetch(blob:), bị chặn ở trang có chính sách bảo mật chặt.
  loader.register(parser => { parser.textureLoader = new TextureLoader(parser.options.manager); return { name: 'image-tag' }; });
  const [{ scene }, mesh] = await Promise.all([loader.parseAsync(buffer, ''), skin && unpack(skin)]);
  const figure = new Figure(scene);
  if (mesh) figure.addSkin(mesh);
  return figure;
}

const fetchBuffer = async url => {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`Không tải được người mẫu: ${response.status}`);
  return response.arrayBuffer();
};

/** Tải và dựng người mẫu. skinUrl: đường dẫn tệp lớp da, nếu cần. */
export async function loadFigure(url, skinUrl) {
  return parseFigure(...await Promise.all([url, skinUrl].filter(Boolean).map(fetchBuffer)));
}
