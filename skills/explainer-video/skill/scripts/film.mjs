#!/usr/bin/env node
// Kiểm tra, xem trước và xuất phim.
//   node film.mjs stills  <dự-án> [giây ...]   ảnh nhanh + kiểm tra (mặc định: giữa mỗi câu đọc)
//   node film.mjs preview <dự-án>              540p kèm 3 ảnh đầu/giữa/cuối, vào thư mục xem-truoc/
//   node film.mjs final   <dự-án>              1080p kèm SRT, vào thư mục xuat/  (chỉ sau khi người dùng duyệt)
import fs from 'node:fs'; import path from 'node:path'; import { spawn } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const cfg = JSON.parse(fs.readFileSync(path.join(here, '../config.json'), 'utf8'));
if (cfg.python) process.env.EXPLAINER_PYTHON = cfg.python;   // bước soát hình của engine cũng cần numpy, Pillow
const engine = f => import(pathToFileURL(path.join(cfg.engine, 'core/render', f)).href);
const [mode, projArg, ...times] = process.argv.slice(2);
if (!['stills', 'preview', 'final'].includes(mode) || !projArg) { console.error('Dùng: node film.mjs stills|preview|final <dự-án>'); process.exit(1); }
const proj = path.resolve(projArg), at = (...p) => path.join(proj, ...p);
const pj = JSON.parse(fs.readFileSync(at('project.json'), 'utf8'));
const { startStaticServer, REPO_ROOT } = await engine('server.mjs');
const { launchHeadlessBrowser } = await engine('browser.mjs');
const { runReadcheck } = await engine('readcheck.mjs');
const { renderExplainer } = await engine('render-video.mjs');
const portrait = pj.aspect === '9:16', W = portrait ? 1080 : 1920, H = portrait ? 1920 : 1080, html = at('index.html');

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
    for (let t = 0; t < meta.duration; t += 0.5) await page.evaluate(t => window.seekTo(t), t);
    const media = await page.evaluate(() => window.__MEDIA_REPORT__ || null);
    return { meta, files, media, errors };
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

async function mixAudio(meta, out) {
  const voice = at('voice/voice.wav'), hasVoice = fs.existsSync(voice), bgm = meta.bgm || pj.bgm || 'none', ev = out + '.json';
  if (!hasVoice && bgm === 'none' && !meta.events?.length) return null;
  fs.writeFileSync(ev, JSON.stringify(meta.events || []));
  await run(cfg.python || 'python', [path.join(cfg.engine, 'core/audio/mix_master.py'), '--duration', String(meta.duration), '--bgm', bgm, '--events-json', ev, '--out', out, ...(hasVoice ? ['--voice', voice, '--voice-offset', '0'] : [])]);
  fs.rmSync(ev); return out;
}

const problems = [], note = [];
const lines = fs.existsSync(at('timeline.json')) ? JSON.parse(fs.readFileSync(at('timeline.json'), 'utf8')).lines : [];
const spread = d => lines.length ? lines.map(l => (l.start + l.end) / 2) : Array.from({ length: 8 }, (_, i) => (i + 0.5) / 8 * d);
const dir = at(mode === 'final' ? 'xuat' : 'xem-truoc');

const pick = mode === 'stills' ? d => (times.length ? times.map(Number) : spread(d)).map(t => [`t${t.toFixed(2)}.png`, t])
  : mode === 'preview' ? d => [['1-dau.png', 0], ['2-giua.png', d / 2], ['3-cuoi.png', d - 0.1]] : () => [];
const started = Date.now();
const info = await inspect(mode === 'stills' ? at('xem-truoc/khung') : dir, pick);
const { meta, media } = info;
problems.push(...info.errors.map(e => 'Lỗi trang: ' + e));
if (media?.failed.length) problems.push('Không nạp được: ' + media.failed.slice(0, 5).join(', '));
for (const [id, pc] of Object.entries(media?.crop || {})) if (pc > 2) note.push(`"${id}" đang bị cắt ${pc}% diện tích (fit: cover). Cần người dùng đồng ý.`);
if (media && fs.existsSync(at('media/manifest.json'))) for (const id of Object.keys(JSON.parse(fs.readFileSync(at('media/manifest.json'), 'utf8')).items)) if (!media.used.includes(id)) note.push(`"${id}" chưa được dùng trong phim.`);

const qa = await runReadcheck({ target: html, aspects: [pj.aspect], samples: Math.max(8, Math.min(60, Math.round(meta.duration / 1.2))) });
problems.push(...qa.aspects[pj.aspect].issues);

if (mode === 'stills') console.log('Ảnh:', info.files.join('\n     '));
else if (problems.length) console.log('Chưa dựng phim vì còn lỗi ở dưới.');
else {
  // Bản xuất mang ngày giờ viết liền (năm tháng ngày giờ phút giây, giờ máy) để không bao giờ trùng tên.
  const d = new Date(), when = [d.getFullYear(), d.getMonth() + 1, d.getDate(), d.getHours(), d.getMinutes(), d.getSeconds()].map(n => String(n).padStart(2, '0')).join('');
  const tmp = path.join(dir, '_tam'), base = path.join(dir, `${pj.name}-${mode === 'final' ? when : 'xem-truoc'}`);
  fs.mkdirSync(tmp, { recursive: true });
  const [, wav] = await Promise.all([renderSilent(meta.duration, mode === 'final' ? 1 : 0.5, path.join(tmp, 'hinh.mp4')), mixAudio(meta, path.join(tmp, 'tieng.wav'))]);
  await run('ffmpeg', ['-v', 'error', '-y', '-i', path.join(tmp, 'hinh.mp4'), ...(wav ? ['-i', wav, '-c:a', 'aac', '-b:a', '192k'] : []), '-c:v', 'copy', '-t', String(meta.duration), '-movflags', '+faststart', base + '.mp4']);
  fs.rmSync(tmp, { recursive: true });
  if (mode === 'final' && fs.existsSync(at('phu-de.srt'))) fs.copyFileSync(at('phu-de.srt'), base + '.srt');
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
