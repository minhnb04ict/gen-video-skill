/**
 * Ảnh và clip của người dùng trong ExplainerStage, chính xác theo từng khung hình.
 * Clip đã được prep_media.py tách thành ảnh JPG. window.seekTo được bọc thành async: khung nào
 * chưa nạp xong thì chờ rồi vẽ lại, nên bản xuất không bao giờ dính khung cũ hay khung trống.
 */
const CACHE_LIMIT = 48;

export async function loadMedia(stage, url = './media/manifest.json') {
  const res = await fetch(url);
  const items = res.ok ? (await res.json()).items : {};
  const cache = new Map(), pending = new Map(), failed = new Set();
  let missing = new Set();
  const report = (window.__MEDIA_REPORT__ = { crop: {}, failed: [], used: [] });

  function load(src) {
    if (cache.has(src) || failed.has(src)) return Promise.resolve();
    if (!pending.has(src)) {
      pending.set(src, fetch(src)
        .then(r => { if (!r.ok) throw new Error(r.status); return r.blob(); })
        .then(b => createImageBitmap(b))
        .then(bmp => {
          cache.set(src, bmp);
          while (cache.size > CACHE_LIMIT) {
            const [old, victim] = cache.entries().next().value;
            cache.delete(old); victim.close();
          }
        })
        .catch(e => { failed.add(src); report.failed.push(`${src}: ${e.message}`); })
        .finally(() => pending.delete(src)));
    }
    return pending.get(src);
  }
  const hit = src => { const b = cache.get(src); if (b) { cache.delete(src); cache.set(src, b); } return b; };
  const framePath = (item, i) => `./media/${item.dir}/${String(i + 1).padStart(5, '0')}.jpg`;

  /** Bitmap của ảnh, hoặc của clip tại giây `time` (tính từ đầu đoạn clip). null khi còn đang nạp. */
  function frame(id, time = 0, { loop = false } = {}) {
    const item = items[id];
    if (!item) throw new Error(`Không có "${id}" trong media/manifest.json`);
    if (!report.used.includes(id)) report.used.push(id);
    if (item.type === 'image') {
      const src = `./media/${item.src}`, bmp = hit(src);
      if (!bmp) missing.add(src);
      return bmp || null;
    }
    let i = Math.floor(Math.max(0, time) * item.fps + 1e-4);
    i = loop ? i % item.count : Math.min(i, item.count - 1);          // hết clip thì giữ khung cuối
    const src = framePath(item, i), bmp = hit(src);
    for (let k = 1; k <= 3; k++) if (i + k < item.count) load(framePath(item, i + k));
    if (bmp) { item.last = src; return bmp; }
    missing.add(src);
    return stage.captureMode ? null : hit(item.last) || null;          // xem trực tiếp: tạm giữ khung trước
  }

  /**
   * Vẽ vào khung x,y,w,h. fit: 'blur' (thấy trọn hình, nền mờ lấp chỗ trống), 'contain', 'cover' (có cắt).
   * zoom/panX/panY (pan -1..1) tạo chuyển động nhẹ; focusX/focusY (0..1) chọn phần giữ lại khi cover.
   */
  function draw(id, o) {
    const { x, y, w, h, time = 0, loop = false, fit = 'blur', radius = 0, alpha = 1, zoom = 1,
      panX = 0, panY = 0, focusX = 0.5, focusY = 0.5, border = 0, borderColor = '#FFFFFF', shadow = 0 } = o;
    const bmp = frame(id, time, { loop }), g = stage.ctx;
    if (!bmp || alpha <= 0) return false;
    const place = scale => {
      const dw = bmp.width * scale, dh = bmp.height * scale;
      return [x + (w - dw) * focusX, y + (h - dh) * focusY, dw, dh];
    };
    const cover = Math.max(w / bmp.width, h / bmp.height), contain = Math.min(w / bmp.width, h / bmp.height);
    g.save();
    g.globalAlpha *= alpha;
    if (border || shadow) {
      g.save();
      if (shadow) { g.shadowColor = 'rgba(0,0,0,0.35)'; g.shadowBlur = shadow; g.shadowOffsetY = shadow * 0.35; }
      g.fillStyle = borderColor;
      g.beginPath(); g.roundRect(x - border, y - border, w + border * 2, h + border * 2, radius + border); g.fill();
      g.restore();
    }
    g.beginPath(); g.roundRect(x, y, w, h, radius); g.clip();
    if (fit === 'blur' && cover / contain > 1.01) {
      g.save(); g.filter = `blur(${Math.round(Math.max(w, h) * 0.03)}px) brightness(0.72)`;
      g.drawImage(bmp, ...place(cover * 1.12)); g.restore();
    }
    const s = fit === 'cover' ? cover : contain;
    g.translate(x + w / 2 + panX * (zoom - 1) * w / 2, y + h / 2 + panY * (zoom - 1) * h / 2);
    g.scale(zoom, zoom); g.translate(-x - w / 2, -y - h / 2);
    g.drawImage(bmp, ...place(s));
    g.restore();
    const lost = fit === 'cover' ? 1 - (w * h) / (bmp.width * cover * bmp.height * cover) : 0;
    report.crop[id] = Math.max(report.crop[id] || 0, Math.round(lost * 100));
    return true;
  }

  // Vẽ, nạp những khung còn thiếu, rồi vẽ lại. render-video và readcheck đều chờ promise này.
  async function seekReady(t) {
    for (let pass = 0; pass < 4; pass++) {
      missing = new Set();
      stage.seekTo(t);
      if (!missing.size) return;
      await Promise.all([...missing].map(load));
    }
  }
  const readcheck = window.__EXPLAINER_READCHECK__;
  window.seekTo = window.render = seekReady;
  window.__EXPLAINER_READCHECK__ = async t => {
    if (typeof t === 'number') await seekReady(t);
    return readcheck();
  };
  // Khi xem trực tiếp mà đang dừng, vẽ lại lúc khung vừa nạp xong.
  if (!stage.captureMode) setInterval(() => {
    if (!missing.size || !stage.renderCallback) return;
    const want = [...missing]; missing = new Set();
    Promise.all(want.map(load)).then(() => { if (!stage.playing) stage.seekTo(stage.currentTime); });
  }, 60);
  return { items, frame, draw, has: id => id in items };
}
