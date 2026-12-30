/** Ai đang nói ở giây t và miệng mở bao nhiêu (0..1), lấy từ chính tiếng nói. Chỉ phụ thuộc t. */
export function dangNoi(tl, t) {
  const l = tl.lines.find(l => l.vai && t >= l.start && t < l.end);
  if (!l) return { vai: null, id: null, mo: 0 };
  const x = (t - l.start) * 20, i = Math.floor(x), m = l.mieng || [], a = m[i] ?? 0, b = m[i + 1] ?? 0;
  return { vai: l.vai, id: l.id, mo: a + (b - a) * (x - i) };
}
