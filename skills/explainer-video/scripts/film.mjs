#!/usr/bin/env node
// Kiểm tra, xem trước và xuất phim.
//   node film.mjs stills  <dự-án> [giây ...]   ảnh nhanh + kiểm tra (mặc định: giữa mỗi câu đọc)
//   node film.mjs preview <dự-án>              540p kèm 3 ảnh đầu/giữa/cuối, vào thư mục xem-truoc/
//   node film.mjs final   <dự-án>              1080p kèm SRT, vào video-final/  (chỉ sau khi người dùng duyệt)
// Phim dài có chia phần (timeline.json có "parts"):
//   node film.mjs noi     <dự-án>              soát chỗ nối: ảnh cuối phần trước cạnh ảnh đầu phần sau, so CUOI với DAU
//   stills|preview ... --phan p02              chỉ làm một phần
//   preview|final  ... --lam-lai p01,p03|het   dựng lại dù không thấy đổi. Bình thường phần không đổi được dùng lại, bị ngắt thì chạy lại lệnh là làm tiếp
import crypto from 'node:crypto'; import os from 'node:os'; import fs from 'node:fs'; import path from 'node:path'; import { spawn, spawnSync } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const cfg = JSON.parse(fs.readFileSync(path.join(here, '../config.json'), 'utf8'));
if (cfg.python) process.env.EXPLAINER_PYTHON = cfg.python;   // bước soát hình của engine cũng cần numpy, Pillow
const engine = f => import(pathToFileURL(path.join(cfg.engine, 'core/render', f)).href);
const argv = process.argv.slice(2), opt = k => { const i = argv.indexOf(k); return i < 0 ? null : argv.splice(i, 2)[1] || ''; };
const only = opt('--phan'), again = (opt('--lam-lai') || '').split(',').filter(Boolean);
const [mode, projArg, ...times] = argv, stop = m => { console.error(m); process.exit(1); };
process.on('uncaughtException', e => stop('LỖI: ' + String(e.message || e).slice(0, 1500)));
if (!['stills', 'preview', 'final', 'noi'].includes(mode) || !projArg) stop('Dùng: node film.mjs stills|preview|final|noi <dự-án> [--phan p02]');
const thayDuAn = x => { const o = [path.resolve(x), path.join(cfg.videos, 'video-projects', x)].find(p => fs.existsSync(path.join(p, 'project.json'))); return o || stop(`Không thấy dự án "${x}". Dự án nằm trong ${path.join(cfg.videos, 'video-projects')}`); };   // nhận đường dẫn, hoặc chỉ tên phim
const proj = thayDuAn(projArg), at = (...p) => path.join(proj, ...p);
if (!fs.existsSync(at('timeline.json'))) stop('Chưa có timeline.json. Chạy voice.py read trước: độ dài giọng quyết định thời gian cảnh.');
const pj = JSON.parse(fs.readFileSync(at('project.json'), 'utf8'));
const { startStaticServer, REPO_ROOT } = await engine('server.mjs');
const { launchHeadlessBrowser } = await engine('browser.mjs');
const { runReadcheck } = await engine('readcheck.mjs');
const { renderExplainer } = await engine('render-video.mjs');
const portrait = pj.aspect === '9:16', W = portrait ? 1080 : 1920, H = portrait ? 1920 : 1080, html = at('index.html');

const tl = fs.existsSync(at('timeline.json')) ? JSON.parse(fs.readFileSync(at('timeline.json'), 'utf8')) : { lines: [] };
// Mốc phần tính theo khung hình: phần mới bắt đầu ở khung đầu tiên mà câu của nó đã cất lên, nên nối lại không thừa thiếu khung nào.
const parts = (tl.parts || []).map(p => ({ ...p, from: Math.ceil(p.start * pj.fps - 1e-6) }));
parts.forEach((p, i) => { p.to = parts[i + 1]?.from ?? Math.round(tl.duration * pj.fps); });
const part = only && parts.find(p => p.id === only);
if (only !== null && !part) stop(`Không có phần "${only}". Có: ${parts.map(p => p.id).join(', ') || 'phim này không chia phần'}`);
if (times.some(x => !Number.isFinite(Number(x)))) stop('Giây chụp ảnh phải là số.');
if (only && mode === 'final') stop('Bản xuất luôn là cả phim. Bỏ --phan.');
if (mode === 'noi' && parts.length < 2) stop('Phim này không chia phần.');
for (const x of again) if (x !== 'het' && !parts.some(p => p.id === x)) stop(`--lam-lai: không có phần "${x}".`);
const range = part ? [part.from / pj.fps, part.to / pj.fps] : null;

const run = (cmd, args) => new Promise((ok, no) => {
  const p = spawn(cmd, args, { stdio: ['ignore', 'pipe', 'pipe'], env: { ...process.env, PYTHONUTF8: '1' } }); let out = '';
  p.stdout.on('data', d => out += d); p.stderr.on('data', d => out += d); p.on('error', no);
  p.on('close', c => c ? no(new Error(`${cmd}: ${out.slice(-800)}`)) : ok(out));
});

/** Mở phim một lần: lấy meta, chụp ảnh, và quét cả phim để tìm lỗi ảnh/clip. */
async function inspect(dir, pick) {
  fs.mkdirSync(dir, { recursive: true });
  const srv = await startStaticServer({ rootDir: REPO_ROOT, extraMount: proj }), b = await launchHeadlessBrowser(), errors = [];
  try {
    const page = await b.newPage({ viewport: { width: W, height: H } });
    page.on('pageerror', e => errors.push(e.message));
    await page.goto(`${srv.baseUrl}/external/index.html?aspect=${encodeURIComponent(pj.aspect)}&capture=1`, { waitUntil: 'load' });
    await Promise.race([page.waitForFunction(() => window.READY === true, null, { timeout: 60000 }), new Promise((_, no) => { const h = setInterval(() => { if (errors.length) { clearInterval(h); no(errors[0]); } }, 100); h.unref(); })]).catch(() => { throw new Error('Trang không sẵn sàng. ' + errors.join(' | ')); });
    const meta = await page.evaluate(() => ({ duration: STAGE.meta.duration, events: STAGE.meta.events, bgm: STAGE.meta.bgm }));
    const shots = pick(meta.duration), files = [];
    for (const [name, t] of shots) {
      await page.evaluate(t => window.seekTo(t), t);
      files.push(path.join(dir, name)); await page.screenshot({ path: files.at(-1) });
    }
    for (let t = range?.[0] ?? 0; t < (range?.[1] ?? meta.duration); t += 0.5) await page.evaluate(t => window.seekTo(t), t);
    const media = await page.evaluate(() => window.__MEDIA_REPORT__ || null);
    const seams = await page.evaluate(() => window.__NOI__ || null);
    return { meta, files, media, errors, seams };
  } finally { await b.close(); await srv.close(); }
}

/** Dựng hình thành nhiều đoạn song song rồi nối lại. */
async function renderSilent(duration, scale, out) {
  const total = Math.round(duration * pj.fps), n = Math.min(3, Math.max(1, Math.ceil(total / 150))), size = Math.ceil(total / n), parts = [];
  await Promise.all(Array.from({ length: n }, async (_, i) => {
    const from = i * size, count = Math.min(size, total - from); if (count <= 0) return;
    parts[i] = `${out}.${i}.mp4`;
    await renderExplainer({ target: html, aspect: pj.aspect, fps: pj.fps, scale, startTime: from / pj.fps, duration: count / pj.fps, outMp4: parts[i] });
  }));
  fs.writeFileSync(out + '.txt', parts.filter(Boolean).map(p => `file '${p.replaceAll('\\', '/').replaceAll("'", "'\\''")}'`).join('\n'));
  await run('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', out + '.txt', '-c', 'copy', out]);
  for (const p of [...parts.filter(Boolean), out + '.txt']) fs.rmSync(p, { force: true });
}

/** Dấu vân tay của mọi thứ làm nên hình một phần. Đổi một byte là dựng lại phần đó. */
function fingerprint(p, scale) {
  const h = crypto.createHash('sha1'), walk = (d, deep = true) => fs.existsSync(d) ? fs.readdirSync(d, { withFileTypes: true }).sort((a, b) => a.name < b.name ? -1 : 1).flatMap(e => e.isDirectory() ? (deep ? walk(path.join(d, e.name)) : []) : [path.join(d, e.name)]) : [];
  for (const f of [...walk(proj, false).filter(f => /\.(html|js|css)$/.test(f)), ...walk(at('lib')), ...walk(at('chung')), at('phan', p.id + '.js'), ...walk(path.join(cfg.engine, 'core/runtime'))]) h.update(f).update(fs.readFileSync(f));
  for (const f of walk(at('media'))) { const s = fs.statSync(f); h.update(f + s.size + s.mtimeMs); }
  const a = p.from / pj.fps, b = p.to / pj.fps, near = x => x.end >= a - 1 && x.start <= b + 1, { bgm, voice, ...look } = pj;
  h.update(JSON.stringify([look, scale, p.from, p.to, tl.lines.filter(near), tl.captions.filter(near)])); return h.digest('hex').slice(0, 12);
}

/** Phim chia phần: dựng từng đoạn 5 giây, giữ lại đoạn đã xong để dùng lại hoặc làm tiếp khi bị ngắt. */
const LUONG = Math.max(3, Math.min(5, Math.floor(os.cpus().length / 3)));
async function renderParts(list, scale, out) {
  const store = at('dung', scale === 1 ? 'xuat' : 'xem-truoc'), jobs = []; fs.mkdirSync(store, { recursive: true });
  for (const p of list) {
    const id = fingerprint(p, scale), redo = again.includes('het') || again.includes(p.id);
    for (let f = p.from, k = 0; f < p.to; f += 150, k++) {
      const file = path.join(store, `${p.id}-${String(k).padStart(3, '0')}-${id}.mp4`); if (redo) fs.rmSync(file, { force: true });
      jobs.push({ p, f, n: Math.min(150, p.to - f), file, had: fs.existsSync(file) });
    }
    console.log(`${p.id} ${p.ten}: ${jobs.some(j => j.p === p && !j.had) ? 'dựng' : 'dùng lại, không đổi'}`);
  }
  const todo = jobs.filter(j => !j.had); let done = 0, next = 0;
  await Promise.all(Array.from({ length: Math.min(LUONG, todo.length) }, async () => {
    const b = await launchHeadlessBrowser();
    try {
      while (next < todo.length) {
        const j = todo[next++], tmp = j.file.replace(/\.mp4$/, '.dang-dung.mp4');
        await renderExplainer({ target: html, aspect: pj.aspect, fps: pj.fps, scale, startTime: j.f / pj.fps, duration: j.n / pj.fps, outMp4: tmp, browserInstance: b });
        fs.renameSync(tmp, j.file); console.log(`  xong ${++done}/${todo.length} đoạn`);
      }
    } finally { await b.close(); }
  }));
  // Bỏ đoạn cũ của những phần vừa làm; phần khác giữ nguyên.
  const keep = new Set(jobs.map(j => path.basename(j.file)));
  for (const f of fs.readdirSync(store)) if (list.some(p => f.startsWith(p.id + '-')) && !keep.has(f)) fs.rmSync(path.join(store, f));
  fs.writeFileSync(out + '.txt', jobs.map(j => `file '${j.file.replaceAll('\\', '/').replaceAll("'", "'\\''")}'`).join('\n'));
  await run('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', out + '.txt', '-c', 'copy', out]);
  const want = jobs.reduce((a, j) => a + j.n, 0), got = +(await run('ffprobe', ['-v', 'error', '-select_streams', 'v', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', out])).trim().replace(',', '');
  if (got !== want) throw new Error(`Ghép thiếu khung hình: ${got}/${want}. Chạy lại với --lam-lai het`);
}

async function mixAudio(meta, out) {
  const voice = at('voice/voice.wav'), hasVoice = fs.existsSync(voice), bgm = meta.bgm || pj.bgm || 'none', ev = out + '.json';
  if (!hasVoice && bgm === 'none' && !meta.events?.length) return null;
  fs.writeFileSync(ev, JSON.stringify(meta.events || []));
  await run(cfg.python || 'python', [path.join(cfg.engine, 'core/audio/mix_master.py'), '--duration', String(meta.duration), '--bgm', bgm, '--events-json', ev, '--out', out, ...(hasVoice ? ['--voice', voice, '--voice-offset', '0'] : [])]);
  fs.rmSync(ev); return out;
}

const problems = [], note = [];
// Chốt quy tắc: bản đồ Việt Nam và quy tắc riêng của người dùng. Không đạt, hoặc không kiểm tra được, thì không dựng.
{ const q = spawnSync(cfg.python || 'python', ['-X', 'utf8', path.join(here, 'quy_tac.py'), proj], { encoding: 'utf8' }), out = (q.stdout || '') + (q.stderr || '') + (q.error?.message || '');
  if (q.status !== 0) problems.push(out.trim()); else note.push(...out.split(/\r?\n/).filter(l => /MẮT|TỰ SOÁT/.test(l))); }
const lines = part ? tl.lines.filter(l => l.phan === part.id) : tl.lines;
const spread = d => lines.length ? lines.map(l => (l.start + l.end) / 2) : Array.from({ length: 8 }, (_, i) => (i + 0.5) / 8 * d);
/** Bản xuất dựng trong dự án, xong mới đưa sang video-final, nên ở đó chỉ có phim hoàn chỉnh. */
const raFinal = f => { const o = path.join(cfg.videos, 'video-final', path.basename(f)); fs.mkdirSync(path.dirname(o), { recursive: true }); fs.copyFileSync(f, o); fs.rmSync(f); return o; };
const dir = at(mode === 'final' ? 'dung/ban-xuat' : 'xem-truoc');

const pick = mode === 'stills' ? d => (times.length ? times.map(Number) : spread(d)).map(t => [`t${t.toFixed(2)}.png`, t])
  : mode === 'preview' ? d => { const [a, b] = range || [0, d]; return [['1-dau.png', a], ['2-giua.png', (a + b) / 2], ['3-cuoi.png', b - 0.1]]; }
  : mode === 'noi' ? () => parts.slice(1).flatMap((p, i) => [[`${parts[i].id}-cuoi.png`, (p.from - 1) / pj.fps], [`${p.id}-dau.png`, p.from / pj.fps]]) : () => [];
const started = Date.now();
const info = await inspect(mode === 'stills' ? at('xem-truoc/khung') : mode === 'noi' ? at('xem-truoc/noi') : dir, pick);
const { meta, media } = info;
problems.push(...info.errors.map(e => 'Lỗi trang: ' + e));
if (media?.failed.length) problems.push('Không nạp được: ' + media.failed.slice(0, 5).join(', '));
for (const [id, pc] of Object.entries(media?.crop || {})) if (pc > 2) note.push(`"${id}" đang bị cắt ${pc}% diện tích (fit: cover). Cần người dùng đồng ý.`);
if (media && fs.existsSync(at('media/manifest.json'))) for (const id of Object.keys(JSON.parse(fs.readFileSync(at('media/manifest.json'), 'utf8')).items)) if (!media.used.includes(id)) note.push(`"${id}" chưa được dùng trong phim.`);

// Nối tiếp giữa các phần: mục nào có ở cả hai bên mà khác nhau thì phải được ghi trong DOI của phần sau.
if (info.seams?.length) {
  for (let i = 1; i < info.seams.length; i++) {
    const a = info.seams[i - 1], b = info.seams[i]; if (part && part.id !== a.id && part.id !== b.id) continue;
    if (!a.canh.length || !b.canh.length) { note.push(`Chưa soát được chỗ nối ${a.id} → ${b.id}: có phần chưa dựng.`); continue; }
    if (!Object.keys(a.cuoi).length || !Object.keys(b.dau).length) note.push(`${a.id} → ${b.id}: chưa khai CUOI hoặc DAU, máy không so được.`);
    for (const k of new Set([...Object.keys(a.cuoi), ...Object.keys(b.dau)])) if (!(k in b.doi) && JSON.stringify(a.cuoi[k]) !== JSON.stringify(b.dau[k])) problems.push(`Lệch mạch ${a.id} → ${b.id}: "${k}" cuối phần trước là ${JSON.stringify(a.cuoi[k])}, đầu phần sau là ${JSON.stringify(b.dau[k])}`);
  }
  for (const s of info.seams) if (!part || s.id === part.id) { const miss = tl.lines.filter(l => l.phan === s.id && !s.canh.includes(l.id)).map(l => l.id); if (miss.length) (mode === 'final' ? problems : note).push(`${s.id} chưa dựng cảnh: ${miss.join(', ')}`); }
}

if (mode === 'noi') {
  const pairs = [];
  for (let i = 0; i < info.files.length; i += 2) { const o = at('xem-truoc/noi', `${parts[i / 2].id}-${parts[i / 2 + 1].id}.png`); await run('ffmpeg', ['-v', 'error', '-y', '-i', info.files[i], '-i', info.files[i + 1], '-filter_complex', '[0]scale=-2:900[a];[1]scale=-2:900,pad=iw+12:ih:12:0:red[b];[a][b]hstack', '-frames:v', '1', o]); pairs.push(o); fs.rmSync(info.files[i]); fs.rmSync(info.files[i + 1]); }
  console.log('Chỗ nối (trái: cuối phần trước, phải: đầu phần sau):', pairs.join('\n     '));
} else {
  const span = range ? range[1] - range[0] : meta.duration, cap = parts.length ? 400 : 60;
  const qa = await runReadcheck({ target: html + (range ? `?tu=${range[0]}&den=${range[1]}` : ''), aspects: [pj.aspect], samples: Math.max(8, Math.min(cap, Math.round(span / 1.2))) });
  problems.push(...qa.aspects[pj.aspect].issues.map(m => range ? m.replace(/\[t=([\d.]+)s/, (_, t) => `[t=${(+t + range[0]).toFixed(2)}s`) : m));
}

if (mode === 'noi') { /* đã in ở trên */ }
else if (mode === 'stills') console.log('Ảnh:', info.files.join('\n     '));
else if (problems.length) console.log('Chưa dựng phim vì còn lỗi ở dưới.');
else {
  // Tên phim: ngày giờ viết liền (năm tháng ngày giờ phút giây, giờ máy) rồi hậu tố của skill.
  const d = new Date(), when = [d.getFullYear(), d.getMonth() + 1, d.getDate(), d.getHours(), d.getMinutes(), d.getSeconds()].map(n => String(n).padStart(2, '0')).join('');
  const tmp = path.join(dir, '_tam'); let base = path.join(dir, `${pj.name}-${mode === 'final' ? '' : (part ? part.id + '-' : '') + 'xem-truoc-'}${when}-${cfg.hau_to}`);
  fs.mkdirSync(tmp, { recursive: true });
  const [, wav] = await Promise.all([parts.length ? renderParts(part ? [part] : parts, mode === 'final' ? 1 : 0.5, path.join(tmp, 'hinh.mp4')) : renderSilent(meta.duration, mode === 'final' ? 1 : 0.5, path.join(tmp, 'hinh.mp4')), mixAudio(meta, path.join(tmp, 'tieng.wav'))]);
  await run('ffmpeg', ['-v', 'error', '-y', '-i', path.join(tmp, 'hinh.mp4'), ...(wav ? [...(range ? ['-ss', String(range[0])] : []), '-i', wav, '-c:a', 'aac', '-b:a', '192k'] : []), '-c:v', 'copy', '-t', String(range ? range[1] - range[0] : meta.duration), '-movflags', '+faststart', base + '.mp4']);
  fs.rmSync(tmp, { recursive: true });
  if (mode === 'final' && fs.existsSync(at('phu-de.srt'))) fs.copyFileSync(at('phu-de.srt'), base + '.srt');
  if (mode === 'final') { if (fs.existsSync(base + '.srt')) raFinal(base + '.srt'); base = raFinal(base + '.mp4').slice(0, -4); }
  const probe = await run('ffprobe', ['-v', 'error', '-show_entries', 'stream=codec_name,width,height,nb_frames,duration', '-of', 'compact=p=0', base + '.mp4']);
  const loud = wav ? (await run('ffmpeg', ['-hide_banner', '-i', base + '.mp4', '-vn', '-af', 'ebur128', '-f', 'null', '-'])).match(/I:\s+(-?[\d.]+) LUFS(?![\s\S]*I:)/)?.[1] : null;
  console.log('Phim:', base + '.mp4\n' + probe.trim(), loud ? `\nÂm lượng ${loud} LUFS` : '\nKhông có âm thanh');
  if (fs.existsSync(base + '.srt')) console.log('Phụ đề:', base + '.srt');
  if (info.files.length) console.log('Ảnh:', info.files.join('\n     '));
}
for (const n of note) console.log('LƯU Ý:', n);
for (const p of problems) console.log('LỖI:', p);
console.log(problems.length ? `${problems.length} lỗi cần sửa` : 'Kiểm tra đạt', `· ${((Date.now() - started) / 1000).toFixed(0)}s`);
process.exit(problems.length ? 1 : 0);
