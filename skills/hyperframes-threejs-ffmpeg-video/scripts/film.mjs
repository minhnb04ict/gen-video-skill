#!/usr/bin/env node
// Kiểm tra, xem trước và xuất phim. Dựng bằng seek2mp4, soát bằng HyperFrames, tiếng bằng FFmpeg.
//   node film.mjs dong-bo <dự-án>              điền mốc giọng vào index.html và lib/du-lieu.js (các lệnh dưới tự làm)
//   node film.mjs stills  <dự-án> [giây ...]   ảnh + kiểm tra (mặc định: giữa mỗi câu đọc)
//   node film.mjs preview <dự-án>              540p kèm ảnh, vào xem-truoc/
//   node film.mjs final   <dự-án>              1080p kèm SRT, vào video-final/  (chỉ sau khi người dùng duyệt)
//   node film.mjs noi     <dự-án>              phim nhiều phần: soát chỗ nối
//   stills|preview ... --phan p02              chỉ một phần
//   preview|final  ... --nhoe 8                nhòe chuyển động (2 đến 16 lát mỗi khung; mặc định theo "nhoe" trong project.json, 1 là tắt)
//   preview|final  ... --may hyperframes       dựng bằng HyperFrames, chậm hơn; chỉ dùng khi seek2mp4 lỗi và người dùng đã biết
//   preview|final  ... --lam-lai               dựng lại dù không thấy đổi. Hình không đổi được dùng lại
import crypto from 'node:crypto'; import fs from 'node:fs'; import path from 'node:path'; import vm from 'node:vm'; import { spawn } from 'node:child_process'; import { fileURLToPath, pathToFileURL } from 'node:url'; import { createRequire } from 'node:module';
const here = path.dirname(fileURLToPath(import.meta.url)), cfg = JSON.parse(fs.readFileSync(path.join(here, '../config.json'), 'utf8')), MAY = path.join(cfg.videos, 'hyperframes-video'), started = Date.now();
const stop = m => { console.error(m); process.exit(1); }, HF = path.join(MAY, 'node_modules/hyperframes/bin/hyperframes.mjs'), S2M = path.join(MAY, 'node_modules/seek2mp4/dist/cli.js');
process.on('uncaughtException', e => stop('LỖI: ' + String(e.message || e).slice(0, 1500)));
if (!fs.existsSync(HF) || !fs.existsSync(S2M)) stop('Chưa có bộ máy dựng phim. Chạy cai_thu_vien.py.');
const argv = process.argv.slice(2), opt = k => { const i = argv.indexOf(k); return i < 0 ? null : argv.splice(i, 2)[1] || ''; }, co = k => { const i = argv.indexOf(k); return i >= 0 && !!argv.splice(i, 1); };
const only = opt('--phan'), may = opt('--may') || 'seek2mp4', nhoeArg = opt('--nhoe'), again = co('--lam-lai'), [mode, projArg, ...times] = argv;
if (!['dong-bo', 'stills', 'preview', 'final', 'noi'].includes(mode) || !projArg) stop('Dùng: node film.mjs dong-bo|stills|preview|final|noi <dự-án> [--phan p02]');
if (!['seek2mp4', 'hyperframes'].includes(may)) stop('--may nhận seek2mp4 hoặc hyperframes');
const thayDuAn = x => { const o = [path.resolve(x), path.join(cfg.videos, 'video-projects', x)].find(p => fs.existsSync(path.join(p, 'project.json'))); return o || stop(`Không thấy dự án "${x}". Dự án nằm trong ${path.join(cfg.videos, 'video-projects')}`); };   // nhận đường dẫn, hoặc chỉ tên phim
const proj = thayDuAn(projArg), at = (...p) => path.join(proj, ...p), rd = f => JSON.parse(fs.readFileSync(at(f), 'utf8'));
if (!fs.existsSync(at('timeline.json'))) stop('Chưa có timeline.json. Chạy voice.py read trước: độ dài giọng quyết định thời gian cảnh.');
const pj = rd('project.json'), tl = rd('timeline.json'), FPS = pj.fps, KHO = { '9:16': [1080, 1920], '16:9': [1920, 1080], '1:1': [1080, 1080], '4:5': [1080, 1350] }, [W, H] = KHO[pj.aspect] || stop(`Tỷ lệ "${pj.aspect}" không có. Có: ${Object.keys(KHO).join(', ')}`);
const DAI = Math.round(tl.duration * FPS) / FPS, nhoe = Number(nhoeArg ?? pj.nhoe ?? 1); if (!(Number.isInteger(nhoe) && nhoe >= 1 && nhoe <= 16)) stop('--nhoe nhận số nguyên 1 đến 16');
if (tl.nhap && ['preview', 'final'].includes(mode)) stop('Mốc thời gian đang là ước lượng, chưa có giọng. Chạy voice.py read trước.');
const chia = !!tl.parts?.length, parts = (tl.parts || []).map((p, i) => ({ ...p, to: tl.parts[i + 1]?.start ?? DAI })), part = only && parts.find(p => p.id === only);
if (only !== null && !part) stop(`Không có phần "${only}". Có: ${chia ? parts.map(p => p.id).join(', ') : 'phim này không chia phần'}`);
if (only && mode === 'final') stop('Bản xuất luôn là cả phim. Bỏ --phan.'); if (mode === 'noi' && !chia) stop('Phim này không chia phần.');
const [A, B] = part ? [part.start, part.to] : [0, DAI], problems = [], note = [], s2 = n => +n.toFixed(3), giay = () => ((Date.now() - started) / 1000).toFixed(0) + 's';
const CHROME = [process.env.PROGRAMFILES, process.env['PROGRAMFILES(X86)'], process.env.LOCALAPPDATA].filter(Boolean).flatMap(r => ['Google/Chrome/Application/chrome.exe', 'Microsoft/Edge/Application/msedge.exe'].map(x => path.join(r, x))).find(f => fs.existsSync(f)); if (!CHROME) stop('Không thấy Chrome hoặc Edge.');
const env = { ...process.env, PYTHONUTF8: '1', HYPERFRAMES_NO_TELEMETRY: '1', DO_NOT_TRACK: '1', HYPERFRAMES_BROWSER_PATH: CHROME, HYPERFRAMES_NO_UPDATE_CHECK: '1', HYPERFRAMES_SKIP_SKILLS: '1', HYPERFRAMES_NO_WARM_CHECK: '1' };
const run = (cmd, args, o = {}) => new Promise((ok, no) => { const p = spawn(cmd, args.map(String), { cwd: proj, env, windowsHide: true }); let out = '', err = ''; p.stdout.on('data', d => out += d); p.stderr.on('data', d => err += d); p.on('error', no); p.on('close', c => c && !o.cho ? no(new Error(`${path.basename(String(args[0]))}: ${(err + out).slice(-1400)}`)) : ok(o.cho ? { c, out, err } : out)); });
const hf = (lenh, ...a) => run(process.execPath, [HF, lenh, proj, ...a], { cho: true });

// 1. Đồng bộ mốc giọng, kích thước, các phần vào trang phim.
const ghi = (f, s) => { if (!fs.existsSync(f) || fs.readFileSync(f, 'utf8') !== s) fs.writeFileSync(f, s); }, gan = (the, k, v) => new RegExp(`\\s${k}="[^"]*"`).test(the) ? the.replace(new RegExp(`(\\s${k}=")[^"]*"`), `$1${v}"`) : the.replace(/\s*(\/?)>$/, ` ${k}="${v}"$1>`);
{ ghi(at('lib/du-lieu.js'), `/* film.mjs tạo từ project.json và timeline.json, đừng sửa tay */\nwindow.PHIM_DL = ${JSON.stringify({ pj: { name: pj.name, aspect: pj.aspect, captions: pj.captions }, tl: { ...tl, duration: DAI } })};\n`);
  let h = fs.readFileSync(at('index.html'), 'utf8').replace(/\r\n/g, '\n');
  if (chia) { const cu = parts.filter(p => fs.existsSync(at('phan', p.id + '.js'))); h = h.replace(/<!-- PHAN:DAU -->[\s\S]*?<!-- PHAN:HET -->/, () => '<!-- PHAN:DAU -->\n' + cu.map(p => `<!-- ${p.id} -->\n` + (fs.existsSync(at('phan', p.id + '.html')) ? fs.readFileSync(at('phan', p.id + '.html'), 'utf8').trim() : '')).join('\n') + '\n<!-- PHAN:HET -->');
    const js = ['chung', 'phan'].flatMap(d => fs.existsSync(at(d)) ? fs.readdirSync(at(d)).filter(f => f.endsWith('.js') && (d === 'chung' || cu.some(p => p.id + '.js' === f))).sort().map(f => `<script src="./${d}/${f}"></script>`) : []).join('\n'); h = h.replace(/\n<!-- JS:DAU -->[\s\S]*?<!-- JS:HET -->/, '').replace('</head>', `<!-- JS:DAU -->\n${js}\n<!-- JS:HET -->\n</head>`).replace(/([^\n])<!-- JS:DAU -->/, '$1\n<!-- JS:DAU -->'); }
  if (fs.existsSync(at('media/kho.js')) && !h.includes('media/kho.js')) h = h.replace('</head>', '<script src="./media/kho.js"></script>\n</head>');
  if (h.includes('<!-- CANH -->') && !/data-tu="/.test(h)) h = h.replace('<!-- CANH -->', tl.lines.map(l => `<section class="canh" data-tu="${l.id}"><h1>${l.text.replace(/\|/g, ' ').replace(/&/g, '&amp;').replace(/</g, '&lt;')}</h1></section>`).join('\n  '));
  const the = [...h.matchAll(/<(section|div|video|img|audio|figure|canvas)\b[^>]*\bdata-tu="([^"]*)"[^>]*>/g)], vt = id => { const i = tl.lines.findIndex(l => l.id === id); if (i < 0) stop(`index.html nhắc câu "${id}" nhưng lines.json không có.`); return i; };
  const mo = [...new Set(the.filter(m => m[1] === 'section').map(m => vt(m[2])))].sort((a, b) => a - b);
  let k = 0; h = h.replace(/<(section|div|video|img|audio|figure|canvas)\b[^>]*\bdata-tu="([^"]*)"[^>]*>/g, (tag, ten, tu) => {   // mốc của thẻ: từ câu data-tu tới hết câu data-den, hoặc tới lúc cảnh sau mở
    const g = n => { const m = tag.match(new RegExp(`\\s${n}="([^"]*)"`)); return m && m[1]; }, i = vt(tu), den = g('data-den'), j = den ? vt(den) + 1 : ten === 'section' ? (mo.find(x => x > i) ?? tl.lines.length) : i + 1; if (j <= i) stop(`Cảnh mở ở ${tu} nhưng data-den="${den}" đứng trước nó.`);
    const a = Math.max(0, (i ? tl.lines[i].start : 0) - Number(g('data-som') || 0) + Number(g('data-tre') || 0)), b = Math.min(DAI, (tl.lines[j]?.start ?? DAI) + Number(g('data-giu') || 0)); k++;
    const phim = ten === 'video' || ten === 'audio';   // clip theo giờ của HyperFrames; còn lại lib/phim.js bật tắt, nhờ vậy clip nằm trong cảnh được
    let t = phim ? gan(gan(tag, 'data-start', s2(a)), 'data-duration', s2(b - a)) : gan(gan(tag.replace(/\s+data-(start|duration)="[^"]*"/g, ''), 'data-bat', s2(a)), 'data-het', s2(b)); if (phim && !/\sdata-track-index=/.test(t)) t = gan(t, 'data-track-index', 1 + k % 5); if (!/\sid=/.test(t)) t = gan(t, 'id', `${ten === 'section' ? 'canh' : ten}-${tu}${ten === 'section' ? '' : '-' + k}`); return t; });
  h = h.replace(/<div id="root"[^>]*>/, t => gan(gan(gan(t, 'data-width', W), 'data-height', H), 'data-duration', s2(DAI))); if (!h.includes('id="root"')) stop('index.html phải có <div id="root" data-composition-id="main">.'); ghi(at('index.html'), h);
  const thieu = tl.lines.filter((l, i) => !the.length || !mo.some(x => x <= i)).map(l => l.id); if (thieu.length && the.length) note.push(`Chưa có cảnh cho câu: ${thieu.join(', ')}`);
}
if (mode === 'dong-bo') { console.log('Đã đồng bộ mốc giọng.'); process.exit(0); }

// 2. Luật cứng, không cần mở trình duyệt.
const maNguon = [at('index.html'), ...['phan', 'chung', 'canh', 'compositions', 'lib'].flatMap(d => fs.existsSync(at(d)) ? fs.readdirSync(at(d)).filter(f => /\.(html|js|css)$/.test(f) && !(d === 'lib' && /^(gsap|three|du-lieu)\.js$/.test(f))).map(f => at(d, f)) : [])];
for (const f of maNguon) { const s = fs.readFileSync(f, 'utf8').replace(/<!--[\s\S]*?-->/g, ''), ten = path.relative(proj, f);
  const m = s.match(/(?:src|href)\s*=\s*["'](?:https?:)?\/\/[^"']+|url\(\s*["']?(?:https?:)?\/\/[^)"']+|(?:fetch|import|importScripts)\s*\(\s*["'`](?:https?:)?\/\/[^"'`]+|from\s+["']https?:[^"']+|@import\s+[^;]+/); if (m) problems.push(`${ten}: gọi ra mạng "${m[0].slice(0, 80)}". Tải file về dự án trước.`);
  if (/maplibre|bake-basemap|world-atlas|\bworld-map\b/i.test(s)) problems.push(`${ten}: dùng bản đồ của HyperFrames, đã bị cấm vì thiếu Hoàng Sa, Trường Sa. Dùng rules/vietnam-map/bien-dong.js theo rules/vietnam-map/quy-tac-ban-do.md.`);
  if (/Math\.random\(|Date\.now\(|performance\.now\(|requestAnimationFrame\(|setInterval\(/.test(s)) problems.push(`${ten}: có Math.random, Date.now, requestAnimationFrame hoặc setInterval, hình sẽ không khớp từng khung. Dùng P.ngauNhien(số) và giây t.`); }
const luat = Promise.all([run(cfg.python, [path.join(here, 'phong.py'), 'soat', proj], { cho: true }), run(cfg.python, ['-X', 'utf8', path.join(here, 'quy_tac.py'), proj], { cho: true })]).then(([f, b]) => { if (f.c) problems.push(...(f.out + f.err).split(/\r?\n/).filter(l => /LỖI/.test(l)).map(l => l.replace(/^LỖI:\s*/, ''))); if (f.c && !/LỖI/.test(f.out)) problems.push((f.out + f.err).slice(-400)); if (b.c) problems.push((b.out + b.err).trim()); else note.push(...b.out.split(/\r?\n/).filter(l => /MẮT|TỰ SOÁT/.test(l))); });
await luat; const cung = problems.length;
for (const p of parts) if (!part || p.id === part.id) { if (!fs.existsSync(at('phan', p.id + '.js'))) (mode === 'final' ? problems : note).push(`${p.id} chưa dựng: thiếu phan/${p.id}.js`); }
if (chia) { const ds = {}; for (const p of parts) if (fs.existsSync(at('phan', p.id + '.js'))) { const w = { PHIM_PHAN: [] }; w.window = w; try { for (const f of fs.existsSync(at('chung')) ? fs.readdirSync(at('chung')).filter(f => f.endsWith('.js')).sort() : []) vm.runInNewContext(fs.readFileSync(at('chung', f), 'utf8'), w, { timeout: 3000 }); vm.runInNewContext(fs.readFileSync(at('phan', p.id + '.js'), 'utf8'), w, { timeout: 3000 }); ds[p.id] = w.PHIM_PHAN.at(-1) || {}; } catch (e) { problems.push(`phan/${p.id}.js: ${e.message}`); } }
  for (let i = 1; i < parts.length; i++) { const a = ds[parts[i - 1].id], b = ds[parts[i].id]; if (!a || !b) continue; const c = a.CUOI || {}, d = b.DAU || {}, doi = b.DOI || {}; if (!Object.keys(c).length || !Object.keys(d).length) note.push(`${parts[i - 1].id} → ${parts[i].id}: chưa khai CUOI hoặc DAU, máy không so được.`);
    for (const k of new Set([...Object.keys(c), ...Object.keys(d)])) if (!(k in doi) && JSON.stringify(c[k]) !== JSON.stringify(d[k])) problems.push(`Lệch mạch ${parts[i - 1].id} → ${parts[i].id}: "${k}" cuối phần trước là ${JSON.stringify(c[k])}, đầu phần sau là ${JSON.stringify(d[k])}`); } }

// 3. Mở phim trong trình duyệt: ảnh, chữ tràn hay đè, tương phản, chỗ trống, chữ không kịp đọc, tiếng động.
/** Bản xuất dựng trong dự án, xong mới đưa sang video-final, nên ở đó chỉ có phim hoàn chỉnh. */
const raFinal = f => { const o = path.join(cfg.videos, 'video-final', path.basename(f)); fs.mkdirSync(path.dirname(o), { recursive: true }); fs.copyFileSync(f, o); fs.rmSync(f); return o; };
const dir = at(mode === 'final' ? 'dung/ban-xuat' : 'xem-truoc'), lines = part ? tl.lines.filter(l => l.phan === part.id) : tl.lines; fs.mkdirSync(dir, { recursive: true });
const moc = (mode === 'stills' ? (times.length ? times.map(Number) : lines.map(l => (l.start + l.end) / 2)) : mode === 'preview' ? [A + .05, (A + B) / 2, B - .1] : mode === 'noi' ? parts.slice(1).flatMap(p => [p.start - 1 / FPS, p.start + 1 / FPS]) : []).map(t => s2(Math.min(DAI - 1 / FPS, Math.max(0, t))));
if (moc.some(Number.isNaN)) stop('Giây chụp ảnh phải là số.');
const BO_LINT = new Set(['missing_timeline_registry']);   // timeline đăng ký trong lib/phim.js nên bài soát chữ không thấy
const khung = path.join(dir, mode === 'noi' ? 'noi' : 'khung');
async function chup() { if (!moc.length) return []; fs.rmSync(khung, { recursive: true, force: true });
  const r = await hf('snapshot', '--at', [...new Set(moc)].join(','), '--output', khung, '--no-end', '--json'); if (r.c) { problems.push('Không chụp được ảnh: ' + (r.err + r.out).slice(-900)); return []; } return fs.readdirSync(khung).filter(f => /^frame.*\.png$/.test(f)).sort().map(f => path.join(khung, f)); }
/** HyperFrames soát lỗi trang, chữ tràn, đè, khó đọc, chỗ trống. */
async function soat() { const r = await hf('check', '--json', ...(part ? ['--range', `${A},${s2(B)}`] : []), '--samples', String(Math.min(60, Math.max(9, Math.round((B - A) / 1.5)))), '--safe-zone', pj.aspect === '9:16' ? 'reels' : 'off'); let j;
  try { j = JSON.parse(r.out.slice(r.out.indexOf('{'))); } catch { return void problems.push('Không soát được phim: ' + (r.err + r.out).slice(-900)); }
  const da = new Set(); for (const muc of ['lint', 'runtime', 'layout', 'motion', 'contrast', 'craft']) for (const f of j[muc]?.findings || []) { const pd = /#phu-de/.test(f.selector || ''), nang = f.severity === 'error' && muc !== 'contrast';
    if (BO_LINT.has(f.code) || !nang && (muc === 'lint' || f.severity === 'info' || pd && muc === 'craft') || f.code === 'film_silent') continue; if (pd && muc === 'contrast') continue; const k = f.code + (muc === 'contrast' ? (f.selector || '').split(' ')[0] : f.selector); if (da.has(k)) continue; da.add(k);
    (nang ? problems : note).push(`[${s2(f.time || 0)}s] ${f.code} ${f.selector || ''}: ${String(f.message || '').slice(0, 260)}`); }
  if (j.browserSkipped) problems.push('Trình duyệt không mở được phim để soát.'); fs.mkdirSync(at('dung'), { recursive: true }); fs.writeFileSync(at('dung/soat.json'), JSON.stringify(j, null, 1)); }
/** Mở thẳng trang để lấy danh sách tiếng động, bắt lỗi JS, ảnh và clip hỏng hay bị cắt. */
async function moTrang() { const pp = createRequire(path.join(MAY, 'package.json'))('puppeteer-core'), b = await (pp.default || pp).launch({ executablePath: CHROME, headless: true, args: ['--hide-scrollbars', '--use-angle=d3d11', '--allow-file-access-from-files'] });
  try { const t = await b.newPage(), loi = []; t.on('pageerror', e => loi.push('Lỗi trang: ' + e.message.slice(0, 400))); t.on('requestfailed', q => loi.push('Không nạp được: ' + decodeURI(q.url()).split('/').slice(-3).join('/'))); await t.setViewport({ width: W, height: H }); await t.goto(pathToFileURL(at('index.html')).href, { waitUntil: 'load', timeout: 60000 });
    const d = await t.evaluate(async () => { try { await (window.ready || 0); } catch (e) { return { loi: String(e.message || e) }; } const m = [...document.querySelectorAll('img, video')]; await Promise.all(m.map(x => x.tagName === 'IMG' ? x.decode().catch(() => 0) : x.readyState ? 0 : new Promise(r => { x.onloadedmetadata = x.onerror = r; setTimeout(r, 5000); })));
      return { ev: window.PHIM_EV, co: !!window.__timelines?.main, dai: window.__timelines?.main?.duration(), m: m.map(x => ({ src: x.getAttribute('src') || '', video: x.tagName === 'VIDEO', w: x.naturalWidth || x.videoWidth || 0, h: x.naturalHeight || x.videoHeight || 0, W: x.offsetWidth, H: x.offsetHeight, fit: getComputedStyle(x).objectFit, dai: x.duration || 0, giu: +(x.dataset.duration || 0), dau: +(x.dataset.mediaStart || 0), toc: +(x.dataset.playbackRate || 1), cho: x.hasAttribute('data-cat') })) }; });
    if (d.loi) loi.push('Không nạp được ảnh hoặc mô hình 3D: ' + d.loi); else if (!d.co) loi.push('Trang không dựng được timeline. Xem lỗi trang ở trên; index.html phải gọi moPhim(P => {...}).');
    problems.push(...new Set(loi)); const media = fs.existsSync(at('media/manifest.json')) ? rd('media/manifest.json').items : {}, chu = maNguon.map(f => fs.readFileSync(f, 'utf8')).join('\n');
    for (const x of d.m || []) { if (!x.w) problems.push(`${x.src}: ảnh hoặc clip không nạp được`); else if (x.fit === 'cover' && !x.cho && x.W && x.H) { const k = Math.max(x.W / x.w, x.H / x.h), mat = 1 - x.W * x.H / (x.w * k * x.h * k); if (mat > .02) note.push(`${x.src} đang bị cắt ${Math.round(mat * 100)}% diện tích. Cần người dùng đồng ý, rồi thêm data-cat vào thẻ.`); }
      if (x.video && x.dai && x.giu > (x.dai - x.dau) / x.toc + .1) note.push(`${x.src} chỉ còn ${s2((x.dai - x.dau) / x.toc)}s nhưng cảnh dài ${x.giu}s: hết clip hình sẽ đứng hoặc trống.`); }
    if (!part) for (const [id, i] of Object.entries(media)) if (!chu.includes(i.src) && !new RegExp(`['"]${id}['"]`).test(chu)) note.push(`"${id}" chưa được dùng trong phim.`);
    for (const e of d.ev || []) if (!(e.t >= 0 && e.t < DAI)) problems.push(`Tiếng động "${e.type}" nằm ngoài phim (${e.t}s)`); return d.ev || []; } finally { await b.close(); } }

const [anh, , ev] = cung ? [[], null, []] : await Promise.all([chup(), mode === 'noi' ? null : soat(), moTrang()]);

/** Dấu vân tay của mọi thứ làm nên hình. Đổi một byte là dựng lại. Xem trước và bản xuất dùng chung một hình 1080p. */
function vanTay(den) { const h = crypto.createHash('sha1'), di = d => fs.existsSync(d) ? fs.readdirSync(d, { withFileTypes: true }).sort((a, b) => a.name < b.name ? -1 : 1).flatMap(e => e.isDirectory() ? di(path.join(d, e.name)) : [path.join(d, e.name)]) : [];
  for (const f of [at('index.html'), ...['lib', 'chung', 'phan', 'canh', 'compositions', 'fonts', 'anh', 'src'].flatMap(d => di(at(d))), ...di(at('media')).filter(f => !/_xem\.jpg$/.test(f))]) h.update(path.relative(proj, f)).update(fs.readFileSync(f)); h.update(JSON.stringify([W, H, FPS, den, nhoe, may, VERSION])); return h.digest('hex').slice(0, 14); }
const VERSION = JSON.parse(fs.readFileSync(path.join(MAY, 'package.json'), 'utf8')).dependencies;
const soKhung = async f => +(await run('ffprobe', ['-v', 'error', '-select_streams', 'v', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', f])).replace(/\D/g, '');
async function dungHinh() { const kho = at('dung'), full = path.join(kho, `phim-${vanTay(DAI)}.mp4`), f = part && !fs.existsSync(full) ? path.join(kho, `${part.id}-${vanTay(s2(B))}.mp4`) : full, den = f === full ? DAI : B; fs.mkdirSync(kho, { recursive: true }); if (again) fs.rmSync(f, { force: true });
  if (fs.existsSync(f)) { console.log('Hình: dùng lại, không đổi'); return f; } const t = Date.now(), tam = path.join(kho, `dang-dung-${process.pid}.mp4`);
  try { if (may === 'seek2mp4') await run(process.execPath, [S2M, 'render', at('index.html'), '-o', tam, '--width', W, '--height', H, '--fps', FPS, '--duration', s2(den), '--seek', 'hyperframes', ...(nhoe > 1 ? ['--subframes', nhoe] : [])]);
    else { if (nhoe > 1) note.push('HyperFrames không làm nhòe chuyển động kiểu này, bản này không có.'); await run(process.execPath, [HF, 'render', proj, '-o', tam, '--fps', FPS, '--end', s2(den), '--gpu', '--quiet']); } }
  catch (e) { fs.rmSync(tam, { force: true }); stop(`LỖI: ${may} không dựng được phim.\n${e.message}\n${may === 'seek2mp4' ? 'Báo cho người dùng biết, rồi có thể chạy lại với --may hyperframes (chậm hơn khoảng 4 lần).' : ''}`); }
  const n = await soKhung(tam), can = Math.round(den * FPS); if (Math.abs(n - can) > 1) stop(`LỖI: hình có ${n} khung, cần ${can}. Chạy lại với --lam-lai.`);
  for (const x of fs.readdirSync(kho)) if (x.startsWith(path.basename(f).split('-')[0] + '-') && x.endsWith('.mp4')) fs.rmSync(path.join(kho, x)); fs.renameSync(tam, f); console.log(`Hình: ${n} khung trong ${((Date.now() - t) / 1000).toFixed(1)}s (${may}${nhoe > 1 ? `, nhòe ${nhoe}` : ''})`); return f; }
/** Trộn, rồi đưa về -14 LUFS, đỉnh -1.5 dB như các nền tảng khuyên. */
async function dungTieng(tam) { fs.writeFileSync(path.join(tam, 'ev.json'), JSON.stringify(ev)); const w = path.join(tam, 'tron.wav'), o = path.join(tam, 'tieng.wav'), L = 'loudnorm=I=-14:TP=-1.5:LRA=11'; console.log((await run(cfg.python, [path.join(here, 'am.py'), proj, path.join(tam, 'ev.json'), w])).trim());
  const m = JSON.parse((await run('ffmpeg', ['-hide_banner', '-i', w, '-af', L + ':print_format=json', '-f', 'null', '-'], { cho: true })).err.match(/\{[^{}]*"input_i"[^{}]*\}/)[0]); if (!isFinite(+m.input_i)) return w;
  await run('ffmpeg', ['-v', 'error', '-y', '-i', w, '-af', `${L}:measured_I=${m.input_i}:measured_TP=${m.input_tp}:measured_LRA=${m.input_lra}:measured_thresh=${m.input_thresh}:offset=${m.target_offset}:linear=true`, '-ar', '48000', o]); return o; }

if (mode === 'noi') { if (anh.length) { const ra = []; for (let i = 0; i + 1 < anh.length; i += 2) { const o = path.join(khung, `${parts[i / 2].id}-${parts[i / 2 + 1].id}.jpg`); await run('ffmpeg', ['-v', 'error', '-y', '-i', anh[i], '-i', anh[i + 1], '-filter_complex', '[0]scale=-2:900[a];[1]scale=-2:900,pad=iw+12:ih:12:0:red[b];[a][b]hstack', '-frames:v', '1', o]); ra.push(o); } console.log('Chỗ nối (trái: cuối phần trước, phải: đầu phần sau):', ra.join('\n     ')); } }
else if (mode === 'stills') { if (anh.length) console.log('Ảnh:', anh.join('\n     ') + '\nẢnh ghép:', path.join(khung, 'contact-sheet.jpg')); }
else if (problems.length) console.log('Chưa dựng phim vì còn lỗi ở dưới.');
else { const d = new Date(), khi = [d.getFullYear(), d.getMonth() + 1, d.getDate(), d.getHours(), d.getMinutes(), d.getSeconds()].map(n => String(n).padStart(2, '0')).join(''), xuat = mode === 'final', tam = path.join(dir, `_tam-${process.pid}`); let ra = path.join(dir, `${pj.name}-${xuat ? '' : (part ? part.id + '-' : '') + 'xem-truoc-'}${khi}-${cfg.hau_to}.mp4`); fs.mkdirSync(tam, { recursive: true });
  const [hinh, tieng] = await Promise.all([dungHinh(), dungTieng(tam)]), hinhRa = xuat ? ['-c:v', 'copy'] : ['-vf', `scale=${W / 2}:-2`, '-c:v', 'libx264', '-crf', '21', '-preset', 'veryfast', '-pix_fmt', 'yuv420p'];
  await run('ffmpeg', ['-v', 'error', '-y', ...(part ? ['-ss', A] : []), '-i', hinh, ...(part ? ['-ss', A] : []), '-i', tieng, '-map', '0:v', '-map', '1:a', ...hinhRa, '-c:a', 'aac', '-b:a', '192k', '-t', s2(B - A), '-movflags', '+faststart', ra]); fs.rmSync(tam, { recursive: true });
  const n = await soKhung(ra), can = Math.round((B - A) * FPS); if (Math.abs(n - can) > 1) problems.push(`Phim có ${n} khung, cần ${can}`); else if (xuat) { fs.copyFileSync(at('phu-de.srt'), ra.replace(/\.mp4$/, '.srt')); raFinal(ra.replace(/\.mp4$/, '.srt')); ra = raFinal(ra); }
  console.log('Phim:', ra + '\n' + (await run('ffprobe', ['-v', 'error', '-show_entries', 'stream=codec_name,width,height,nb_frames,duration', '-of', 'compact=p=0', ra])).trim()); if (xuat && !problems.length) console.log('Phụ đề:', ra.replace(/\.mp4$/, '.srt')); if (anh.length) console.log('Ảnh:', anh.join('\n     ')); }
for (const n of note) console.log('LƯU Ý:', n); for (const p of problems) console.log('LỖI:', p);
console.log(problems.length ? `${problems.length} lỗi cần sửa` : 'Kiểm tra đạt', `· ${giay()}`); process.exit(problems.length ? 1 : 0);
