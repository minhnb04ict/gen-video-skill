// Biển Đông: dữ liệu và hàm vẽ quần đảo Hoàng Sa, Trường Sa của Việt Nam. Xem quy-tac-ban-do.md.
// Tọa độ [kinh độ, vĩ độ] từ Wikidata / Wikipedia tiếng Việt; gần đúng, để minh họa. loai: 'dao' | 'da'
export const HOANG_SA = {
  ten: 'Quần đảo Hoàng Sa', hanhChinh: 'đặc khu Hoàng Sa, TP. Đà Nẵng', en: 'Hoàng Sa Islands', tam: [112.0, 16.5], hop: [111.0, 15.6, 113.0, 17.3],
  dao: [['Đảo Hoàng Sa', 111.6083, 16.5347, 'dao'], ['Đảo Hữu Nhật', 111.5861, 16.5056, 'dao'], ['Đảo Quang Ảnh', 111.5056, 16.4472, 'dao'],
    ['Đảo Quang Hòa', 111.7125, 16.4514, 'dao'], ['Đảo Duy Mộng', 111.7417, 16.4639, 'dao'], ['Đảo Tri Tôn', 111.2, 15.7833, 'dao'],
    ['Đảo Phú Lâm', 112.3381, 16.8353, 'dao'], ['Đảo Linh Côn', 112.7333, 16.6667, 'dao'], ['Đảo Cây', 112.2711, 16.9797, 'dao'],
    ['Đảo Trung', 112.3242, 16.9553, 'dao'], ['Đá Bắc', 111.5498, 17.0823, 'da']] };
export const TRUONG_SA = {
  ten: 'Quần đảo Trường Sa', hanhChinh: 'đặc khu Trường Sa, tỉnh Khánh Hòa', en: 'Trường Sa Islands', tam: [114.0, 9.7], hop: [111.7, 7.7, 116.0, 11.7],
  dao: [['Đảo Trường Sa', 111.92, 8.6447, 'dao'], ['Đảo Song Tử Tây', 114.3314, 11.4294, 'dao'], ['Đảo Song Tử Đông', 114.35, 11.45, 'dao'],
    ['Đảo Thị Tứ', 114.2833, 11.0522, 'dao'], ['Đảo Bến Lạc', 115.0, 11.0833, 'dao'], ['Đảo Loại Ta', 114.4239, 10.6683, 'dao'],
    ['Đảo Vĩnh Viễn', 115.8028, 10.7331, 'dao'], ['Đảo Ba Bình', 114.3656, 10.3769, 'dao'], ['Đảo Sơn Ca', 114.48, 10.375, 'dao'],
    ['Đảo Nam Yết', 114.3667, 10.1794, 'dao'], ['Đảo Sinh Tồn', 114.3297, 9.8853, 'dao'], ['Đảo Sinh Tồn Đông', 114.5642, 9.9025, 'dao'],
    ['Đảo Phan Vinh', 113.7086, 8.9753, 'dao'], ['Đảo An Bang', 112.9214, 7.8919, 'dao'], ['Đá Gạc Ma', 114.286, 9.7139, 'da'],
    ['Đá Chữ Thập', 112.9667, 9.6167, 'da'], ['Đá Châu Viên', 112.8514, 8.8833, 'da'], ['Đá Vành Khăn', 115.5364, 9.9028, 'da'],
    ['Đá Xu Bi', 114.0847, 10.9236, 'da'], ['Đá Lớn', 113.8517, 10.0617, 'da']] };
export const QUAN_DAO = [HOANG_SA, TRUONG_SA];
const VUNG_VN = [102, 8, 109.6, 23.5];
const cat = (a, b) => a[0] < b[2] && a[2] > b[0] && a[1] < b[3] && a[3] > b[1];
const chua = (a, b) => a[0] <= b[0] && a[1] <= b[1] && a[2] >= b[2] && a[3] >= b[3];

/** Khung nhìn [Tây, Nam, Đông, Bắc] cần gì: 've' | 'khung-phu' | 'khong' */
export function canVe(khung) {
  if (QUAN_DAO.every(q => chua(khung, q.hop))) return 've';
  return cat(khung, VUNG_VN) || QUAN_DAO.some(q => cat(khung, q.hop)) ? 'khung-phu' : 'khong';
}

/** Tên quần đảo luôn kèm Việt Nam. kieu: 'day-du' | 'thuong' | 'chat' | 'en' */
export function nhan(q, kieu = 'thuong') {
  if (kieu === 'day-du') return [q.ten, `(${q.hanhChinh}, Việt Nam)`];
  if (kieu === 'chat') return [q.ten.replace('Quần đảo', 'QĐ.'), '(Việt Nam)'];
  return [kieu === 'en' ? q.en : q.ten, '(Việt Nam)'];
}

/** Vẽ cả hai quần đảo. chieu(kinh, vi) → [x, y] px. mau: đúng màu đang tô đất liền Việt Nam.
 *  khung: [Tây, Nam, Đông, Bắc] khi cảnh nhìn gần: chỉ vẽ quần đảo có trong khung (gọi kèm veKhungPhu). chu/vien: màu chữ và viền chữ; hien: 0→1 để hiện dần. */
export function veQuanDao(ctx, chieu, { mau, chu = '#1d2733', vien = null, co = 26, font = 'Arial', cham = 3, kieu = 'thuong', hien = 1, tenDao = [], khung = null } = {}) {
  if (!mau) throw new Error('veQuanDao: cần "mau" là màu đang dùng cho đất liền Việt Nam');
  ctx.save(); ctx.globalAlpha *= hien; ctx.textAlign = 'center'; ctx.textBaseline = 'top'; ctx.lineJoin = 'round';
  const viet = (s, x, y) => { if (vien) { ctx.strokeStyle = vien; ctx.lineWidth = co * 0.22; ctx.strokeText(s, x, y); } ctx.fillStyle = chu; ctx.fillText(s, x, y); };
  const hop = [];
  for (const q of QUAN_DAO) {
    if (khung && !cat(khung, q.hop)) continue;
    let day = -1e9, dinh = 1e9; const xs = [];
    for (const [ten, lon, lat, loai] of q.dao) {
      const [x, y] = chieu(lon, lat); day = Math.max(day, y); dinh = Math.min(dinh, y); xs.push(x);
      ctx.beginPath(); ctx.arc(x, y, loai === 'dao' ? cham : cham * 0.65, 0, 7); ctx.fillStyle = mau; ctx.fill();
      if (tenDao.includes(ten)) { ctx.font = `${co * 0.7}px ${font}`; ctx.textAlign = 'left'; viet(ten, x + cham * 2, y - co * 0.4); ctx.textAlign = 'center'; }
    }
    const [a, b] = nhan(q, kieu), W = ctx.canvas.width / (ctx.getTransform().a || 1);
    ctx.font = `600 ${co}px ${font}`; const nua = Math.max(ctx.measureText(a).width, ctx.measureText(b).width) / 2, giua = (Math.min(...xs) + Math.max(...xs)) / 2;
    // cảnh nhìn gần: tên đặt phía trên các đảo và kéo vào trong mép, để không bị cắt
    const cx = khung ? Math.max(nua + co, Math.min(W - nua - co, giua)) : giua, y0 = khung ? Math.max(co * 0.5, dinh - cham - co * 2.5) : day + cham + co * 0.35;
    ctx.font = `600 ${co}px ${font}`; const w1 = ctx.measureText(a).width; viet(a, cx, y0);
    ctx.font = `${co * 0.82}px ${font}`; const w2 = ctx.measureText(b).width; viet(b, cx, y0 + co * 1.15);
    const w = Math.max(w1, w2); hop.push({ id: q.ten, text: `${a} ${b}`, x0: cx - w / 2, y0, x1: cx + w / 2, y1: y0 + co * 2.1 });
  }
  ctx.restore(); return hop;   // khung chữ, để báo cho công cụ kiểm tra chữ của thư viện
}

/** Khung phụ có đủ hai quần đảo, dùng khi cảnh chính nhìn gần. bo: mảng vòng [[kinh, vĩ]…] của đất liền (không bắt buộc) */
export function veKhungPhu(ctx, x, y, w, { mau, nen = '#e8eef2', khung = '#1d2733', dat = '#cfd6da', chu = '#1d2733', font = 'Arial', bo = [], hien = 1 } = {}) {
  const V = [107.5, 6, 118.5, 18.2], k = w / (V[2] - V[0]), my = l => Math.log(Math.tan(Math.PI / 4 + l * Math.PI / 360)) * 180 / Math.PI;
  const h = (my(V[3]) - my(V[1])) * k, ch = (lo, la) => [x + (lo - V[0]) * k, y + (my(V[3]) - my(la)) * k];
  ctx.save(); ctx.globalAlpha *= hien; ctx.beginPath(); ctx.rect(x, y, w, h); ctx.fillStyle = nen; ctx.fill(); ctx.save(); ctx.clip();
  for (const { vong, vn } of bo) { ctx.beginPath(); vong.forEach((p, i) => ctx[i ? 'lineTo' : 'moveTo'](...ch(...p))); ctx.closePath(); ctx.fillStyle = vn ? mau : dat; ctx.fill(); }
  const co = w * 0.052, r = veQuanDao(ctx, ch, { mau, chu, co, font, cham: Math.max(1.6, w * 0.0075) });
  ctx.restore(); ctx.strokeStyle = khung; ctx.lineWidth = Math.max(1.5, w * 0.006); ctx.strokeRect(x, y, w, h); ctx.restore();
  return { x0: x, y0: y, x1: x + w, y1: y + h, chu: r };
}

/** Sửa GeoJSON các nước (Natural Earth...): mảnh đất nằm ở Hoàng Sa, Trường Sa luôn thuộc Việt Nam. Trả về bản mới. */
export function suaDuLieuNuoc(geo, laVietNam = p => [p.ISO_A3, p.ADM0_A3, p.iso_a3].includes('VNM') || /^vi[eệ]t ?nam$/i.test(p.ADMIN || p.name || p.NAME || '')) {
  const manh = g => g.type === 'Polygon' ? [g.coordinates] : g.type === 'MultiPolygon' ? g.coordinates : null;
  const thuoc = m => { const n = m[0].length, x = m[0].reduce((s, p) => s + p[0], 0) / n, y = m[0].reduce((s, p) => s + p[1], 0) / n; return QUAN_DAO.some(q => x > q.hop[0] - .3 && x < q.hop[2] + .3 && y > q.hop[1] - .9 && y < q.hop[3] + .3); };
  const vn = geo.features.find(f => laVietNam(f.properties)); if (!vn) throw new Error('suaDuLieuNuoc: dữ liệu không có Việt Nam');
  const them = [], kq = [];
  for (const f of geo.features) {
    const m = f.geometry && manh(f.geometry); if (!m || f === vn) continue;
    const giu = m.filter(a => !thuoc(a)); them.push(...m.filter(thuoc));
    if (giu.length) kq.push({ ...f, geometry: { type: 'MultiPolygon', coordinates: giu } });
  }
  kq.push({ ...vn, geometry: { type: 'MultiPolygon', coordinates: [...manh(vn.geometry), ...them] } });
  return { ...geo, features: kq };
}
