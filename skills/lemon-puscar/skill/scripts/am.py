"""Trộn giọng, nhạc, tiếng động (film.mjs tự gọi, chạy bằng Python của thư viện): am.py <dự-án> <su-kien.json> <ra.wav>"""
import sys, json, pathlib, hashlib, importlib.util, os
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
from scipy.ndimage import maximum_filter1d, uniform_filter1d
[s.reconfigure(encoding='utf-8') for s in (sys.stdout, sys.stderr)]; sys.dont_write_bytecode = True
proj, evf, out = map(pathlib.Path, sys.argv[1:4]); LEMO = pathlib.Path(os.environ['LEMO']); sys.path.insert(0, str(LEMO))
from core.audio import sfx
SR = sfx.SR; tl = json.loads((proj/'timeline.json').read_text('utf-8')); D = tl['duration']; N = int(round(D * SR)); ev = json.loads(evf.read_text('utf-8'))
rms = lambda x: float(np.sqrt((x ** 2).mean() + 1e-12)); db = lambda x: 20 * np.log10(max(x, 1e-6))
v, r = sf.read(proj/'voice/voice.wav', dtype='float32')
if r != SR: v = resample_poly(v, SR, r)
v = np.pad(v, (0, max(0, N - len(v))))[:N]; v = sfx.hp(v, 75)
e = uniform_filter1d(maximum_filter1d(np.abs(v), int(.01 * SR)), int(.03 * SR)); v = v * np.where(e > .16, (.16 + (e - .16) / 2.5) / np.maximum(e, 1e-6), 1); noi = e > .02
v = v * (.125 / rms(v[noi])) if noi.any() else v
mix = np.repeat(v[:, None], 2, 1).astype(np.float32); spec = None; tieng = {}
if (proj/'nhac.py').exists():
    s = importlib.util.spec_from_file_location('nhac_phim', proj/'nhac.py'); mod = importlib.util.module_from_spec(s); s.loader.exec_module(mod); tieng = getattr(mod, 'TIENG', {})
    khoa = hashlib.sha1((proj/'nhac.py').read_bytes() + json.dumps([tl, ev]).encode()).hexdigest()[:12]; kho = proj/'dung'; kho.mkdir(exist_ok=True); f = kho/f'nhac-{khoa}.npy'
    if f.exists(): m = np.load(f)
    else:
        m = mod.nhac(D, tl, ev); m = np.zeros((0, 2), np.float32) if m is None else np.asarray(m, np.float32)
        for x in kho.glob('nhac-*.npy'): x.unlink()
        np.save(f, m)
    if len(m):
        if m.ndim != 2 or m.shape[1] != 2 or not np.isfinite(m).all(): sys.exit('nhac.py: phải trả mảng (số mẫu, 2) và không có mẫu hỏng')
        m = np.pad(m, ((0, max(0, N - len(m))), (0, 0)))[:N]; to = np.abs(m).max(1) > 1e-3
        # Nhạc thấp hơn giọng khoảng 8 dB, lúc có lời hạ thêm 5 dB, mờ dần ở cuối phim.
        m = m * (.048 / rms(m[to])) if to.any() else m; duck = 1 - .44 * np.clip(uniform_filter1d(maximum_filter1d(noi.astype(np.float32), int(.25 * SR)), int(.35 * SR)), 0, 1)
        m = m * duck[:, None]; k = min(N, int(1.6 * SR)); m[-k:] *= (np.linspace(1, 0, k) ** 1.5)[:, None]; mix += m
        if noi.any(): print(f'Giọng cao hơn nhạc {db(rms(v[noi])) - db(rms(m[noi])):.0f} dB lúc có lời')
dem = 0
for x in ev:
    ham = tieng.get(x['type']) or (getattr(sfx, x['type'], None) if x['type'] in 'click clack crash whoosh creak thump step ding pop quindar rumble ignite heartbeat'.split() else None)
    if not ham: sys.exit(f"Không có tiếng động \"{x['type']}\". Dùng tên trong core/audio/sfx.py hoặc thêm vào TIENG của nhac.py")
    sfx.add(mix, np.asarray(ham(), np.float32), max(0, x['t']), x.get('gain', .25), x.get('pan', 0)); dem += 1
for c in (0, 1): mix[:, c] = sfx.limit(mix[:, c], .9)
if not np.isfinite(mix).all(): sys.exit('Bản trộn có mẫu hỏng')
out.parent.mkdir(parents=True, exist_ok=True); sf.write(out, mix, SR, subtype='PCM_16'); print(f'{dem} tiếng động, dài {D}s')
