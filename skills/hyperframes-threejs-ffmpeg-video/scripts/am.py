"""Trộn giọng, nhạc, tiếng động bằng numpy (film.mjs tự gọi): am.py <dự-án> <su-kien.json> <ra.wav>
Tiếng động có sẵn: vut (lướt), bup (bật ra), tach (bấm), ting (chuông), dap (rơi nặng), dang (dâng lên trước lúc quan trọng), go (gõ phím), lap (lấp lánh), nhieu (nhiễu số), tram (trầm sâu).
Nhạc, theo thứ tự ưu tiên: nhac.py của phim có hàm nhac(dai, tl, ev, SR) trả mảng (n, 2); file nhac.mp3|wav|m4a|ogg trong dự án; nhạc tự sinh theo mục nhac trong project.json (nhe, vui, manh, khong)."""
import sys, json, pathlib, subprocess, importlib.util, zlib
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample_poly
from scipy.ndimage import maximum_filter1d, uniform_filter1d
[s.reconfigure(encoding='utf-8') for s in (sys.stdout, sys.stderr)]; sys.dont_write_bytecode = True
SR = 48000; R = np.random.default_rng(7); T = lambda s: np.arange(int(s * SR)) / SR
def loc(x, kieu, f): return sosfilt(butter(2, f, kieu, fs=SR, output='sos'), x)
def on(s): return R.standard_normal(int(s * SR))
def bao(n, a, r): e = np.ones(n); a = max(1, int(a * SR)); r = min(n, max(1, int(r * SR))); e[:a] = np.linspace(0, 1, a)[:n]; e[-r:] *= np.linspace(1, 0, r) ** 2; return e
sin = lambda f: np.sin(2 * np.pi * np.cumsum(np.broadcast_to(f, np.shape(f))) / SR)
def vut(): t = T(.45); x = on(.45); e = np.exp(-((t - .2) / .09) ** 2); return .5 * (loc(x, 'bandpass', [500, 2600]) * e + .5 * loc(x, 'highpass', 4000) * np.exp(-((t - .24) / .06) ** 2))
def bup(): t = T(.16); return sin(260 + 520 * np.exp(-t * 34)) * np.exp(-t * 26)
def tach(): t = T(.05); return loc(on(.05), 'highpass', 1800) * np.exp(-t * 160) + .5 * sin(np.full(len(t), 1900.)) * np.exp(-t * 190)
def ting(): t = T(1.4); return .4 * sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((1318, 1, 3.2), (2637, .5, 5), (3951, .22, 8), (1976, .3, 4)))
def dap(): t = T(.7); return sin(44 + 90 * np.exp(-t * 28)) * np.exp(-t * 7) + .25 * loc(on(.7), 'lowpass', 700) * np.exp(-t * 30)
def dang(): t = T(1.6); u = t / 1.6; return .35 * loc(on(1.6), 'bandpass', [600, 5200]) * u ** 3 + .2 * sin(180 + 620 * u ** 2) * u ** 2
def go():
    x = np.zeros(int(.5 * SR))
    for k in range(6): i = int((k * .078 + R.random() * .02) * SR); b = tach() * (.6 + .4 * R.random()); x[i:i + len(b)] += b[:len(x) - i]
    return x
def lap():
    x = np.zeros(int(1.2 * SR))
    for k, f in enumerate((1568, 2093, 2637, 3136, 4186)): i = int(k * .06 * SR); t = np.arange(len(x) - i) / SR; x[i:] += .2 * np.sin(2 * np.pi * f * t) * np.exp(-t * 6)
    return x
def nhieu(): t = T(.28); return .5 * np.sign(np.sin(2 * np.pi * np.repeat(R.uniform(80, 900, 14), int(np.ceil(len(t) / 14)))[:len(t)] * t)) * (np.repeat(R.random(28) > .4, int(np.ceil(len(t) / 28)))[:len(t)]) * .5
def tram(): t = T(1.6); return sin(70 * np.exp(-t * .7) + 26) * np.exp(-t * 2.2)
TIENG = dict(vut=vut, bup=bup, tach=tach, ting=ting, dap=dap, dang=dang, go=go, lap=lap, nhieu=nhieu, tram=tram)

HZ = lambda n: 440 * 2 ** ((n - 69) / 12)
def cong(x, a, t, g=1, pan=0):
    i = int(max(0, t) * SR); a = a[:max(0, len(x) - i)]
    if len(a): x[i:i + len(a), 0] += a * g * np.cos((pan + 1) * np.pi / 4) * 1.2; x[i:i + len(a), 1] += a * g * np.sin((pan + 1) * np.pi / 4) * 1.2
def gay(f, s=1.6): t = T(s); return sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (2.4 + 1.7 * k)) / k ** 1.4 for k in (1, 2, 3, 4)) * bao(len(t), .004, .2)
def nen(f, s): t = T(s); return sum(np.sin(2 * np.pi * f * (1 + d) * t + p) for d, p in ((0, 0), (.0021, 1), (-.0019, 2))) / 3 * bao(len(t), min(.9, s * .35), min(1.2, s * .4))
def tu_sinh(D, kieu, ten):
    """Nhạc nền đơn giản, mỗi phim một giọng và vòng hợp âm; lặp có đổi mật độ để không chán."""
    r = np.random.default_rng(zlib.crc32(ten.encode())); bpm = dict(nhe=76, vui=104, manh=112)[kieu]; b = 60 / bpm; x = np.zeros((int(D * SR), 2)); goc = 57 + int(r.integers(0, 6))
    vong = [[(0, 4, 7), (-3, 0, 4), (5, 9, 12), (7, 11, 14)], [(0, 4, 7), (7, 11, 14), (-3, 0, 4), (5, 9, 12)], [(-3, 0, 4), (5, 9, 12), (0, 4, 7), (7, 11, 14)]][int(r.integers(0, 3))]; mau = r.permutation([0, 1, 2, 1, 3, 2, 1, 0]); o = 0
    while o * 4 * b < D:
        t = o * 4 * b; h = vong[o % 4]; day = o % 8 >= 2
        for n in h: cong(x, nen(HZ(goc + n), 4 * b + .6), t, .10, (n % 5 - 2) * .2)
        cong(x, nen(HZ(goc + h[0] - 24), 4 * b + .2), t, .16)
        for k in range(8 if day or kieu != 'nhe' else 4):
            u = k if day or kieu != 'nhe' else k * 2; n = [*h, h[0] + 12][mau[u] % 4] + 12; cong(x, gay(HZ(goc + n)), t + u * b / 2, .10 + .04 * r.random(), .35 * np.sin(u))
        if kieu != 'nhe' and o >= 1:
            for k in range(4):
                if kieu == 'manh' or k % 2 == 0: cong(x, dap()[:int(.3 * SR)], t + k * b, .30)
                cong(x, loc(on(.05), 'highpass', 7000) * np.exp(-T(.05) * 90), t + (k + .5) * b, .09, .3)
                if kieu == 'vui' and k % 2: cong(x, loc(on(.12), 'bandpass', [900, 3200]) * np.exp(-T(.12) * 34), t + k * b, .12)
        o += 1
    return x
def lap_dai(m, N):
    """Lặp nhạc ngắn bằng chỗ nối chồng 1 giây."""
    k = min(SR, len(m) // 4); out = m.copy(); u = np.linspace(0, 1, k)[:, None]
    while len(out) < N: out = np.concatenate([out[:-k], out[-k:] * np.sqrt(1 - u) + m[:k] * np.sqrt(u), m[k:]])
    return out[:N]
rms = lambda x: float(np.sqrt((x ** 2).mean() + 1e-12)); db = lambda x: 20 * np.log10(max(x, 1e-6))

def main(proj, evf, out):
    tl = json.loads((proj/'timeline.json').read_text('utf-8')); pj = json.loads((proj/'project.json').read_text('utf-8')); ev = json.loads(evf.read_text('utf-8')); D = tl['duration']; N = round(D * SR); them = {}; m = None
    v, sr = sf.read(proj/'voice/voice.wav', dtype='float64')
    if sr != SR: v = resample_poly(v, SR, sr)
    v = loc(np.pad(v, (0, max(0, N - len(v))))[:N], 'highpass', 75); e = uniform_filter1d(maximum_filter1d(np.abs(v), int(.01 * SR)), int(.03 * SR)); v *= np.where(e > .16, (.16 + (e - .16) / 2.5) / np.maximum(e, 1e-6), 1); noi = e > .02
    if noi.any(): v *= .125 / rms(v[noi])
    mix = np.repeat(v[:, None], 2, 1); file = next((f for f in sorted(proj.glob('nhac.*')) if f.suffix.lower() in ('.mp3', '.wav', '.m4a', '.ogg', '.flac')), None)
    if (proj/'nhac.py').is_file():
        s = importlib.util.spec_from_file_location('nhac_phim', proj/'nhac.py'); mod = importlib.util.module_from_spec(s); s.loader.exec_module(mod); them = getattr(mod, 'TIENG', {}); m = mod.nhac(D, tl, ev, SR) if hasattr(mod, 'nhac') else None; nguon = 'nhac.py'
    if m is None and file:
        r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(file), '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True)
        if r.returncode or not r.stdout: sys.exit(f'Không đọc được {file.name}')
        m = lap_dai(np.frombuffer(r.stdout, '<f4').reshape(-1, 2).astype(float), N); nguon = file.name
    if m is None and pj.get('nhac', 'khong') != 'khong': m = tu_sinh(D, pj['nhac'], pj['name']); nguon = f"tự sinh, kiểu {pj['nhac']}"
    if m is not None and len(m):
        m = np.asarray(m, float)
        if m.ndim != 2 or m.shape[1] != 2 or not np.isfinite(m).all(): sys.exit('Nhạc phải là mảng (số mẫu, 2) và không có mẫu hỏng')
        m = np.pad(m, ((0, max(0, N - len(m))), (0, 0)))[:N]; to = np.abs(m).max(1) > 1e-3
        if to.any(): m *= .05 / rms(m[to])   # thấp hơn giọng khoảng 8 dB, lúc có lời hạ thêm 5 dB
        m *= (1 - .44 * np.clip(uniform_filter1d(maximum_filter1d(noi.astype(float), int(.25 * SR)), int(.35 * SR)), 0, 1))[:, None]; k = min(N, int(1.6 * SR)); m[-k:] *= (np.linspace(1, 0, k) ** 1.5)[:, None]; mix += m
        print(f'Nhạc: {nguon}' + (f', giọng cao hơn nhạc {db(rms(v[noi])) - db(rms(m[noi])):.0f} dB lúc có lời' if noi.any() else ''))
    for x in ev:
        f = them.get(x['type']) or TIENG.get(x['type'])
        if not f: sys.exit(f"Không có tiếng động \"{x['type']}\". Có: {', '.join(TIENG)}; hoặc thêm vào TIENG của nhac.py")
        a = np.asarray(f(), float); a = a / max(1e-6, np.abs(a).max()) * bao(len(a), .001, .02); cong(mix, a, x['t'], x.get('gain', .25), x.get('pan', 0))
    dinh = np.abs(mix).max()
    if not np.isfinite(mix).all(): sys.exit('Bản trộn có mẫu hỏng')
    if dinh > .9: mix = np.tanh(mix / .9 * .95) * .9
    sf.write(out, mix, SR, subtype='PCM_24'); print(f'{len(ev)} tiếng động')
if __name__ == '__main__':
    if len(sys.argv) != 4: sys.exit(__doc__)
    main(*map(pathlib.Path, sys.argv[1:]))
