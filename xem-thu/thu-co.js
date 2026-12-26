import { createClip, loadFigure, readMotion, unpack, Viewer } from '../dist/nguoi-mau-3d.min.js';

const $ = id => document.getElementById(id);
const MAIN = { color: '#f03e16', strength: 0.95, tension: 0.18 }, SUPPORT = { color: '#f89868', strength: 0.8, tension: 0.06 }; // như app Tập Đúng
const PAINTS = [['tay_sau', SUPPORT], ['bung', SUPPORT], ['nguc', MAIN], ['vai', MAIN]];
const MIDDLE = 0.42, HEIGHT = 1.15, WIDTH = 1.9; // khung hình vừa người đang chống đẩy (m)

const load = async url => {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`Không tải được ${url}: ${response.status}`);
  return response.arrayBuffer();
};

try {
  const [figure, shell, motion] = await Promise.all([loadFigure('model/nguoi-mau.glb'), load('model/vo-co.bin').then(unpack), load('xem-thu/chuyen-dong/chong-day.bin')]);
  figure.addShell(shell);
  $('status').remove();
  const viewer = new Viewer($('stage'), figure), { camera, controls } = viewer;
  viewer.speed = 0.8;
  viewer.play(createClip(readMotion(motion)));

  const frame = () => {
    const half = Math.tan(camera.fov * Math.PI / 360), distance = Math.max(HEIGHT / 2 / half, WIDTH / 2 / half / camera.aspect) + 0.35, turn = 0.95;
    controls.maxDistance = Math.max(7, distance);
    controls.target.set(0, MIDDLE, 0);
    camera.position.set(Math.sin(turn) * distance * 0.94, MIDDLE + distance * 0.3, Math.cos(turn) * distance * 0.94);
  };
  const show = () => viewer.show(document.querySelector('[name=view]:checked').value);
  const paint = () => {
    figure.unpaint();
    if ($('tinted').checked) for (const [group, look] of PAINTS) figure.paint(group, look);
  };
  $('views').onchange = show;
  $('tinted').onchange = paint;
  $('playing').onchange = () => { viewer.action.paused = !$('playing').checked; };
  $('moment').oninput = () => {
    $('playing').checked = false;
    viewer.action.paused = true;
    viewer.action.time = $('moment').value * viewer.action.getClip().duration;
  };

  let frames = 0, since = performance.now();
  viewer.onFrame = () => {
    if (!viewer.action.paused) $('moment').value = viewer.action.time / viewer.action.getClip().duration;
    frames++;
    const now = performance.now();
    if (now - since < 1000) return;
    $('readout').textContent = `Máy này đang vẽ ${Math.round(frames * 1000 / (now - since))} hình mỗi giây.`;
    frames = 0;
    since = now;
  };
  frame();
  show();
  paint();
  window.viewer = viewer;
} catch (error) {
  console.error(error);
  const note = $('status') ?? $('readout');
  note.textContent = 'Không mở được người mẫu. Hãy kiểm tra mạng rồi tải lại trang.';
}
