#!/usr/bin/env node
// Kiểm tra, xem trước và xuất phim, dùng công cụ dựng của Lemo-Opuscar.
//   node film.mjs stills  <dự-án> [giây ...]   ảnh + kiểm tra (mặc định: giữa mỗi câu đọc)
//   node film.mjs preview <dự-án>              540p kèm 3 ảnh đầu/giữa/cuối, vào xem-truoc/
//   node film.mjs final   <dự-án>              1080p kèm SRT, vào video-final/  (chỉ sau khi người dùng duyệt)
//   node film.mjs noi     <dự-án>              phim nhiều phần: soát chỗ nối
//   stills|preview ... --phan p02              chỉ một phần
//   preview|final  ... --lam-lai p01|het       dựng lại dù không thấy đổi. Đoạn không đổi được dùng lại; bị ngắt thì chạy lại lệnh là làm tiếp
import crypto from 'node:crypto'; import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path'; import { spawn, execSync } from 'node:child_process'; import { fileURLToPath, pathToFileURL } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), cfg = JSON.parse(fs.readFileSync(path.join(here, '../config.json'), 'utf8')), LEMO = path.resolve(cfg.lemo);
const stop = m => { console.error(m); process.exit(1); };
if (!fs.existsSync(path.join(LEMO, 'core/render/video.mjs'))) stop('Chưa có thư viện Lemo-Opuscar. Chạy cai_thu_vien.py.');
if (!process.env.PLAYWRIGHT_CHROME) {   // dùng Chrome/Edge có sẵn, khỏi tải trình duyệt riêng
  const c = [process.env.PROGRAMFILES, process.env['PROGRAMFILES(X86)'], process.env.LOCALAPPDATA].filter(Boolean).flatMap(r => ['Google/Chrome/Application/chrome.exe', 'Microsoft/Edge/Application/msedge.exe'].map(x => path.join(r, x))).find(f => fs.existsSync(f));
  if (!c) stop('Không thấy Chrome hoặc Edge.'); process.env.PLAYWRIGHT_CHROME = c;
}
const argv = process.argv.slice(2), opt = k => { const i = argv.indexOf(k); return i < 0 ? null : argv.splice(i, 2)[1] || ''; };
const only = opt('--phan'), again = (opt('--lam-lai') || '').split(',').filter(Boolean), [mode, projArg, ...times] = argv;
if (!['stills', 'preview', 'final', 'noi'].includes(mode) || !projArg) stop('Dùng: node film.mjs stills|preview|final|noi <dự-án> [--phan p02]');
const thayDuAn = x => { const o = [path.resolve(x), path.join(cfg.videos, 'video-projects', x)].find(p => fs.existsSync(path.join(p, 'project.json'))); return o || stop(`Không thấy dự án "${x}". Dự án nằm trong ${path.join(cfg.videos, 'video-projects')}`); };   // nhận đường dẫn, hoặc chỉ tên phim
const proj = thayDuAn(projArg), at = (...p) => path.join(proj, ...p), rd = f => JSON.parse(fs.readFileSync(at(f), 'utf8'));
if (!fs.existsSync(at('timeline.json'))) stop('Chưa có timeline.json. Chạy voice.py read trước: độ dài giọng quyết định thời gian cảnh.');
const pj = rd('project.json'), tl = rd('timeline.json'), FPS = pj.fps, [W, H] = pj.aspect === '9:16' ? [1080, 1920] : [1920, 1080], TONG = Math.round(tl.duration * FPS), started = Date.now();
const chia = !!tl.parts?.length, parts = (chia ? tl.parts : [{ id: 'ca-phim', ten: 'Cả phim', start: 0 }]).map(p => ({ ...p, from: Math.ceil(p.start * FPS - 1e-6) }));
parts.forEach((p, i) => { p.to = parts[i + 1]?.from ?? TONG; });
const part = only && parts.find(p => p.id === only);
if (only !== null && !part) stop(`Không có phần "${only}". Có: ${chia ? parts.map(p => p.id).join(', ') : 'phim này không chia phần'}`);
if (tl.nhap && ['preview', 'final'].includes(mode)) stop('Mốc thời gian đang là ước lượng, chưa có giọng. Chạy voice.py read trước.');
if (times.some(x => !Number.isFinite(Number(x)))) stop('Giây chụp ảnh phải là số.');
if (only && mode === 'final') stop('Bản xuất luôn là cả phim. Bỏ --phan.');
if (mode === 'noi' && !chia) stop('Phim này không chia phần.');
for (const x of again) if (x !== 'het' && !parts.some(p => p.id === x)) stop(`--lam-lai: không có phần "${x}".`);
const [A, B] = part ? [part.from / FPS, part.to / FPS] : [0, TONG / FPS];
const run = (cmd, args, o = {}) => new Promise((ok, no) => { const p = spawn(cmd, args, { cwd: LEMO, env: { ...process.env, PYTHONUTF8: '1', LEMO, LEMO_COLOR: 'bt709' }, ...o }); let out = ''; p.stdout.on('data', d => out += d); p.stderr.on('data', d => out += d); p.on('error', no); p.on('close', c => c && !o.cho ? no(new Error(`${path.basename(cmd)} ${path.basename(String(args[0]))}: ${out.slice(-900)}`)) : ok(o.cho ? { c, out } : out)); });
const cong = f => path.join(LEMO, 'core/render', f), PY = path.join(LEMO, '.venv/Scripts/python.exe'), problems = [], note = [];
const loi = s => s.split(/\r?\n/).filter(l => /LỖI|^  \S/.test(l)).map(l => l.replace(/^\s*(LỖI:)?\s*/, '')).filter(Boolean);

// 1. Luật cứng: phông tiếng Việt, bản đồ và quy tắc riêng của người dùng. Không đạt thì không dựng.
{ const [f, b] = await Promise.all([run(cfg.python, [path.join(here, 'phong.py'), 'soat', proj], { cho: true }), run(cfg.python, ['-X', 'utf8', path.join(here, 'quy_tac.py'), proj], { cho: true })]);
  if (f.c) problems.push(...(loi(f.out).length ? loi(f.out) : [f.out.slice(-400)])); if (b.c) problems.push(b.out.trim()); else note.push(...b.out.split(/\r?\n/).filter(l => /MẮT|TỰ SOÁT/.test(l))); }

process.on('uncaughtException', e => stop('LỖI TRANG HOẶC CÔNG CỤ: ' + String(e.message || e).slice(0, 900)));   // await ở cấp ngoài cũng đi vào đây
// 2. Mở trang: ảnh, chữ đè, ảnh/clip hỏng, trạng thái các phần.
const { openDemo, closeServer } = await import(pathToFileURL(cong('page.mjs')).href);
const lines = part && chia ? tl.lines.filter(l => l.phan === part.id) : tl.lines, dir = at(mode === 'final' ? 'dung/ban-xuat' : 'xem-truoc');
/** Bản xuất dựng trong dự án, xong mới đưa sang video-final, nên ở đó chỉ có phim hoàn chỉnh. */
const raFinal = f => { const o = path.join(cfg.videos, 'video-final', path.basename(f)); fs.mkdirSync(path.dirname(o), { recursive: true }); fs.copyFileSync(f, o); fs.rmSync(f); return o; };
const shots = mode === 'stills' ? (times.length ? times.map(Number) : lines.map(l => (l.start + l.end) / 2)).map(t => [`khung/t${t.toFixed(2)}.jpg`, t])
  : mode === 'preview' ? [['1-dau.jpg', A], ['2-giua.jpg', (A + B) / 2], ['3-cuoi.jpg', B - .1]]
  : mode === 'noi' ? parts.slice(1).flatMap((p, i) => [[`noi/${parts[i].id}-cuoi.jpg`, (p.from - 1) / FPS], [`noi/${p.id}-dau.jpg`, p.from / FPS]]) : [];
fs.mkdirSync(dir, { recursive: true }); const files = [];
const { browser, page } = await openDemo(proj, { w: W, h: H });
for (const [n, t] of shots) { await page.evaluate(t => window.render(t), t); const f = path.join(dir, n); fs.mkdirSync(path.dirname(f), { recursive: true }); await page.screenshot({ path: f, type: 'jpeg', quality: 92 }); files.push(f); }
const soat = await page.evaluate(async ([a, b]) => {
  const de = {}, buoc = Math.max(.5, (b - a) / 240);
  for (let t = a; t < b; t += buoc) { await window.render(t); const x = window.TEXTS(t);
    for (let i = 0; i < x.length; i++) { const p = x[i]; if (p.x0 < 8 || p.y0 < 8 || p.x1 > innerWidth - 8 || p.y1 > innerHeight - 8) if (!p.pass || p.loai === 'phude') de[`chữ ra ngoài khung: "${p.text.slice(0, 40)}"`] ??= t;
      for (let j = i + 1; j < x.length; j++) { const q = x[j], w = Math.min(p.x1, q.x1) - Math.max(p.x0, q.x0), h = Math.min(p.y1, q.y1) - Math.max(p.y0, q.y0); if (w > 0 && h > 0 && w * h > .12 * Math.min((p.x1 - p.x0) * (p.y1 - p.y0), (q.x1 - q.x0) * (q.y1 - q.y0))) de[`chữ đè nhau: "${p.text.slice(0, 28)}" và "${q.text.slice(0, 28)}"`] ??= t; } } }
  return { de, ev: window.EV, noi: window.__NOI__, media: window.__MEDIA_REPORT__, coChu: true };
}, [A, B]);
await browser.close(); closeServer();
for (const [m, t] of Object.entries(soat.de)) problems.push(`[${t.toFixed(1)}s] ${m}`);
if (soat.media?.failed.length) problems.push('Không nạp được: ' + soat.media.failed.slice(0, 5).join(', '));
for (const [id, pc] of Object.entries(soat.media?.crop || {})) if (pc > 2) note.push(`"${id}" đang bị cắt ${pc}% diện tích (fit: cover). Cần người dùng đồng ý.`);
if (fs.existsSync(at('media/manifest.json')) && !part) for (const id of Object.keys(rd('media/manifest.json').items)) if (!soat.media.used.includes(id)) note.push(`"${id}" chưa được dùng trong phim.`);
for (const e of soat.ev) if (!(e.t >= 0 && e.t < tl.duration)) problems.push(`Tiếng động "${e.type}" nằm ngoài phim (${e.t}s)`);
if (chia) {
  const N = soat.noi;
  for (let i = 1; i < N.length; i++) { const a = N[i - 1], b = N[i]; if (part && part.id !== a.id && part.id !== b.id) continue;
    if (!a.canh.length || !b.canh.length) { note.push(`Chưa soát được chỗ nối ${a.id} → ${b.id}: có phần chưa dựng.`); continue; }
    if (!Object.keys(a.cuoi).length || !Object.keys(b.dau).length) note.push(`${a.id} → ${b.id}: chưa khai CUOI hoặc DAU, máy không so được.`);
    for (const k of new Set([...Object.keys(a.cuoi), ...Object.keys(b.dau)])) if (!(k in b.doi) && JSON.stringify(a.cuoi[k]) !== JSON.stringify(b.dau[k])) problems.push(`Lệch mạch ${a.id} → ${b.id}: "${k}" cuối phần trước là ${JSON.stringify(a.cuoi[k])}, đầu phần sau là ${JSON.stringify(b.dau[k])}`); }
  for (const s of N) if (!part || s.id === part.id) { const miss = tl.lines.filter(l => l.phan === s.id && !s.canh.includes(l.id)).map(l => l.id); if (miss.length) (mode === 'final' ? problems : note).push(`${s.id} chưa dựng cảnh: ${miss.join(', ')}`); }
}

// 3. Chữ trên hình có hiện đủ lâu để đọc không. Chỉ là lưu ý khi soát ảnh, là lỗi khi dựng phim.
if (mode !== 'noi') {
  const r = await run('node', [cong('readcheck.mjs'), proj, '--size', `${W / 2}x${H / 2}`, '--step', String(Math.max(.1, (B - A) / 900)), ...(part ? ['--q', `tu=${A}&den=${B}`] : [])], { cho: true });
  if (r.c === 1) { const bad = r.out.split('\n').filter(l => l.startsWith('BAD')).map(l => { const m = l.match(/at ([\d.]+)s.*need ([\d.]+)s\s+got ([\d.]+)s\s+(".*)/); return m ? `[${(+m[1] + A).toFixed(1)}s] chữ ${m[4].trim()} chỉ hiện ${m[3]}s, cần ${m[2]}s để đọc` : l; }); (mode === 'stills' ? note : problems).push(...(bad.length ? bad : [r.out.slice(-500)])); }
  else if (r.c && !/never returned any text/.test(r.out)) problems.push('Không soát được thời gian đọc: ' + r.out.slice(-300));
}

/** Dấu vân tay của mọi thứ làm nên hình một phần. Đổi một byte là dựng lại phần đó. */
function fingerprint(p, w) {
  const h = crypto.createHash('sha1'), walk = (d, deep = true) => fs.existsSync(d) ? fs.readdirSync(d, { withFileTypes: true }).sort((a, b) => a.name < b.name ? -1 : 1).flatMap(e => e.isDirectory() ? (deep ? walk(path.join(d, e.name)) : []) : [path.join(d, e.name)]) : [];
  const own = at('phan', p.id + '.js');
  for (const f of [...walk(proj, false).filter(f => /\.(html|js|css)$/.test(f) || /\.json$/.test(f) && !/(timeline|lines|project|vai)\.json$/.test(f)), ...['lib', 'chung', 'fonts', 'src', 'anh'].flatMap(d => walk(at(d))), ...(fs.existsSync(own) ? [own] : []), path.join(LEMO, 'core/lib.js')]) h.update(f).update(fs.readFileSync(f));
  for (const f of walk(at('media'))) { const s = fs.statSync(f); h.update(f + s.size + s.mtimeMs); }
  const a = p.from / FPS, b = p.to / FPS, near = x => x.end >= a - 1 && x.start <= b + 1, { voice, grain, ...look } = pj;
  h.update(JSON.stringify([look, w, p.from, p.to, chia ? 0 : tl.duration, tl.lines.filter(near), tl.captions.filter(near)])); return h.digest('hex').slice(0, 12);
}

/** Dựng từng đoạn 20 giây bằng video.mjs của thư viện, giữ lại đoạn đã xong. */
async function renderParts(list, w, h, out) {
  const kho = at('dung', w === W ? 'xuat' : 'xem-truoc'), jobs = [], D = 20 * FPS, luong = Math.max(3, Math.min(5, Math.floor(os.cpus().length / 3))); fs.mkdirSync(kho, { recursive: true });
  for (const p of list) { const id = fingerprint(p, w), redo = again.includes('het') || again.includes(p.id);
    for (let f = p.from, k = 0; f < p.to; f += D, k++) { const file = path.join(kho, `${p.id}-${String(k).padStart(3, '0')}-${id}.mp4`); if (redo) fs.rmSync(file, { force: true }); jobs.push({ p, f, n: Math.min(D, p.to - f), file, had: fs.existsSync(file) }); }
    console.log(`${p.id} ${p.ten}: ${jobs.some(j => j.p === p && !j.had) ? 'dựng' : 'dùng lại, không đổi'}`); }
  const todo = jobs.filter(j => !j.had); let xong = 0;
  for (const j of todo) { const tam = j.file.replace(/\.mp4$/, '.dang-dung.mp4');
    const lam = () => run('node', [cong('video.mjs'), proj, '--fps', String(FPS), '--workers', String(luong), '--size', `${w}x${h}`, '--q', `tu=${j.f / FPS}&den=${(j.f + j.n) / FPS}`, '--out', tam]); await lam().catch(e => { console.log('  trình dựng hỏng giữa chừng, thử lại một lần'); return lam(); }); fs.renameSync(tam, j.file); console.log(`  xong ${++xong}/${todo.length} đoạn · ${((Date.now() - started) / 1000).toFixed(0)}s`); }
  const keep = new Set(jobs.map(j => path.basename(j.file))); for (const f of fs.readdirSync(kho)) if (list.some(p => f.startsWith(p.id + '-')) && f.endsWith('.mp4') && !keep.has(f)) fs.rmSync(path.join(kho, f));
  fs.writeFileSync(out + '.txt', jobs.map(j => `file '${j.file.replaceAll('\\', '/').replaceAll("'", "'\\''")}'`).join('\n')); await run('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', out + '.txt', '-c', 'copy', out]);
  const want = jobs.reduce((a, j) => a + j.n, 0), got = +(await run('ffprobe', ['-v', 'error', '-select_streams', 'v', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', out])).trim().replace(',', '');
  if (got !== want) throw new Error(`Ghép thiếu khung hình: ${got}/${want}. Chạy lại với --lam-lai het`);
}
const timSh = () => { for (const c of ['C:/Program Files/Git/bin/sh.exe', 'C:/Program Files/Git/usr/bin/sh.exe']) if (fs.existsSync(c)) return c; try { return path.join(path.dirname(execSync('where git', { encoding: 'utf8' }).split(/\r?\n/)[0]), '../bin/sh.exe'); } catch { return 'sh'; } };

if (mode === 'noi') { const cap = [];
  for (let i = 0; i < files.length; i += 2) { const o = path.join(dir, 'noi', `${parts[i / 2].id}-${parts[i / 2 + 1].id}.jpg`); await run('ffmpeg', ['-v', 'error', '-y', '-i', files[i], '-i', files[i + 1], '-filter_complex', '[0]scale=-2:900[a];[1]scale=-2:900,pad=iw+12:ih:12:0:red[b];[a][b]hstack', '-frames:v', '1', o]); cap.push(o); fs.rmSync(files[i]); fs.rmSync(files[i + 1]); }
  console.log('Chỗ nối (trái: cuối phần trước, phải: đầu phần sau):', cap.join('\n     '));
} else if (mode === 'stills') {
  const n = Math.min(files.length, pj.aspect === '9:16' ? 5 : 3), g = path.join(dir, 'khung', '_ghep.jpg'); await run(PY, [path.join(LEMO, 'core/render/sheet.py'), g, ...files, '--cols', String(n), '--w', pj.aspect === '9:16' ? '320' : '560']); console.log('Ảnh:', files.join('\n     ') + '\nẢnh ghép:', g);
} else if (problems.length) console.log('Chưa dựng phim vì còn lỗi ở dưới.');
else {
  const d = new Date(), when = [d.getFullYear(), d.getMonth() + 1, d.getDate(), d.getHours(), d.getMinutes(), d.getSeconds()].map(n => String(n).padStart(2, '0')).join('');
  let base = path.join(dir, `${pj.name}-${mode === 'final' ? '' : (part ? part.id + '-' : '') + 'xem-truoc-'}${when}-${cfg.hau_to}`); const tmp = path.join(dir, '_tam'), t = mode === 'final' ? 1 : .5; fs.mkdirSync(tmp, { recursive: true });
  fs.writeFileSync(path.join(tmp, 'ev.json'), JSON.stringify(soat.ev)); const hinh = path.join(tmp, 'hinh.mp4'); let tieng = path.join(tmp, 'tieng.wav');
  const [, am] = await Promise.all([renderParts(part ? [part] : parts, W * t, H * t, hinh), run(PY, [path.join(here, 'am.py'), proj, path.join(tmp, 'ev.json'), tieng])]); console.log(am.trim());
  if (part) { const c = path.join(tmp, 'cat.wav'); await run('ffmpeg', ['-v', 'error', '-y', '-ss', String(A), '-t', String(B - A), '-i', tieng, c]); tieng = c; }
  const mux = await run(timSh(), ['core/render/mux.sh', ...[hinh, tieng, base + '.mp4'].map(p => p.replaceAll('\\', '/')), String(FPS), String(mode === 'final' ? pj.grain ?? 2 : 0)]);
  fs.rmSync(tmp, { recursive: true }); if (mode === 'final') { fs.copyFileSync(at('phu-de.srt'), base + '.srt'); raFinal(base + '.srt'); base = raFinal(base + '.mp4').slice(0, -4); }
  const probe = await run('ffprobe', ['-v', 'error', '-show_entries', 'stream=codec_name,width,height,nb_frames,duration', '-of', 'compact=p=0', base + '.mp4']);
  console.log('Phim:', base + '.mp4\n' + probe.trim() + '\n' + mux.trim().split('\n').slice(-3).join('\n')); if (mode === 'final') console.log('Phụ đề:', base + '.srt'); if (files.length) console.log('Ảnh:', files.join('\n     '));
}
for (const n of note) console.log('LƯU Ý:', n);
for (const p of problems) console.log('LỖI:', p);
console.log(problems.length ? `${problems.length} lỗi cần sửa` : 'Kiểm tra đạt', `· ${((Date.now() - started) / 1000).toFixed(0)}s`); process.exit(problems.length ? 1 : 0);
