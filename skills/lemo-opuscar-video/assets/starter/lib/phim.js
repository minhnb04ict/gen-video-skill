/** Khung phim cho Lemo-Opuscar: nối timeline.json (giọng VieNeu) với hợp đồng trang của thư viện (READY, DUR, render, EV, TEXTS).
 *  Tọa độ luôn là 1080x1920 hoặc 1920x1080; bản xem trước nhỏ hơn chỉ là thu nhỏ. */
import { loadMedia } from './media.js'; import { dangNoi } from './thoai.js';
const get = f => fetch(f).then(r => r.json());

export async function moPhim(dung) {
  const [pj, tl] = await Promise.all([get('./project.json'), get('./timeline.json')]);
  const doc = pj.aspect === '9:16', W = doc ? 1080 : 1920, H = doc ? 1920 : 1080;
  // Vùng an toàn: khổ dọc chừa chỗ cho tên, nút của TikTok/Reels/Shorts.
  const safe = doc ? { left: 80, right: 940, top: 190, bottom: 1540 } : { left: 110, right: 1810, top: 80, bottom: 1000 };
  Object.assign(safe, { w: safe.right - safe.left, h: safe.bottom - safe.top });
  document.body.style.cssText = 'margin:0;background:#000;overflow:hidden';
  const cv = document.createElement('canvas'), k = innerWidth / W; cv.width = innerWidth; cv.height = innerHeight; cv.style.display = 'block'; document.body.append(cv);
  const ctx = cv.getContext('2d'); let khoiChu = [];
  // Phông trong fonts/fonts.css phải nạp xong trước khung đầu tiên, nếu không chữ đầu phim bị sai phông.
  if (document.querySelector('link[href*="fonts.css"]')) { await Promise.all([...document.fonts].map(f => f.load().catch(() => { throw new Error(`Không nạp được phông ${f.family}`); }))); await document.fonts.ready; }
  const stage = { ctx, captureMode: true, seekTo: t => ve(t) }, media = await loadMedia(stage);
  const mods = await Promise.all((tl.parts || []).map(p => import(new URL(`../phan/${p.id}.js`, import.meta.url))));
  window.__NOI__ = mods.map((m, i) => ({ id: tl.parts[i].id, dau: m.DAU || {}, cuoi: m.CUOI || {}, doi: m.DOI || {}, canh: Object.keys(m.SCENES || {}) }));

  /** Vẽ chữ tiếng Việt, tự xuống dòng, và khai với công cụ kiểm tra. luot: chữ chỉ lướt qua, không cần đọc hết. */
  function chu(text, o) {
    let { y } = o; const { x, neo, size = 72, family = 'Georgia', weight = 400, color = '#fff', align = 'left', maxW = safe.w, lh = 1.25, alpha = 1, id = text, luot = false, vien = 0, mauVien = '#000', bong = 0, mauBong = 'rgba(0,0,0,.6)', loai = 'chu', kieu = '' } = o;
    text = text.normalize('NFC'); ctx.save(); ctx.font = `${kieu} ${weight} ${size}px ${family}`; ctx.textAlign = align; ctx.textBaseline = 'alphabetic';
    const rong = d => ctx.measureText(d).width, ngat = m => { const ra = []; for (const d of text.split('\n')) { let l = ''; for (const w of d.split(' ')) { const n = l ? l + ' ' + w : w; if (l && rong(n) > m) { ra.push(l); l = w; } else l = n; } ra.push(l); } return ra; };
    let dong = ngat(maxW); if (dong.length > text.split('\n').length) for (let m = maxW * .95; m > maxW * .45; m *= .95) { const thu = ngat(m); if (thu.length > dong.length || thu.some(d => rong(d) > m)) break; dong = thu; }   // cân độ dài các dòng, không để lẻ một chữ
    if (neo === 'duoi') y -= size * (1.2 + (dong.length - 1) * lh);
    ctx.globalAlpha *= alpha; ctx.lineJoin = 'round'; if (bong) { ctx.shadowColor = mauBong; ctx.shadowBlur = bong * k; }
    let r = 0; dong.forEach((d, i) => { const Y = y + size * (.95 + i * lh); if (vien) { ctx.lineWidth = vien; ctx.strokeStyle = mauVien; ctx.strokeText(d, x, Y); } ctx.fillStyle = color; ctx.fillText(d, x, Y); r = Math.max(r, ctx.measureText(d).width); });
    const l = align === 'center' ? x - r / 2 : align === 'right' ? x - r : x, m = ctx.getTransform(), y1 = y + size * (1.2 + (dong.length - 1) * lh), g = [[l, y], [l + r, y], [l, y1], [l + r, y1]].map(([a, b]) => [m.a * a + m.c * b + m.e, m.b * a + m.d * b + m.f]);
    if (alpha > .5) khoiChu.push({ id, text, loai, x0: Math.min(...g.map(p => p[0])), y0: Math.min(...g.map(p => p[1])), x1: Math.max(...g.map(p => p[0])), y1: Math.max(...g.map(p => p[1])), ...(luot || loai === 'phude' ? { pass: true } : {}) });
    ctx.restore(); return { w: r, h: y1 - y, dong: dong.length };
  }
  /** Phụ đề theo tl.captions. Mốc giữ nguyên như file SRT xuất ra. y: mép dưới của khối phụ đề. */
  function phuDe(t, o = {}) {
    const c = tl.captions.find(c => t >= c.start && t < c.end); if (!c || pj.captions === false) return;
    const size = o.size || (doc ? 50 : 42); chu(c.text, { x: W / 2, y: safe.bottom, neo: 'duoi', align: 'center', size, maxW: safe.w, weight: 600, bong: 14, ...o, alpha: Math.min(1, (t - c.start) / .12 + .4), id: 'phu-de', loai: 'phude' });
  }
  const p = { pj, tl, W, H, k, doc, safe, cv, ctx, media, chu, phuDe, line: id => tl.lines.find(l => l.id === id), SCENES: Object.assign({}, ...mods.map(m => m.SCENES)), ev: [] };
  /** Cảnh đang chiếu: câu nào, s giây trong cảnh, u 0..1, ai đang nói. Cảnh kéo dài tới lúc câu sau cất lên. */
  p.canh = t => { let i = tl.lines.findIndex((l, j) => t < (tl.lines[j + 1]?.start ?? Infinity)); const line = tl.lines[i], from = i ? line.start : 0, to = tl.lines[i + 1]?.start ?? tl.duration; return { t, i, line, from, to, s: t - from, u: (t - from) / (to - from), noi: dangNoi(tl, t) }; };
  const veKhung = await dung(p);
  function ve(t) { khoiChu = []; ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, cv.width, cv.height); ctx.setTransform(k, 0, 0, k, 0, 0); ctx.save(); veKhung(t); ctx.restore(); }
  const veDu = window.seekTo, q = new URLSearchParams(location.search), tu = +(q.get('tu') || 0), den = +(q.get('den') || tl.duration);
  // ?tu=&den=: chỉ một đoạn của phim, để dựng từng phần rồi nối lại.
  window.DUR = den - tu; window.render = t => veDu(t + tu); window.TEXTS = () => khoiChu; window.EV = p.ev; window.READY = true;
}
