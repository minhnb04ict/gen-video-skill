"""Giọng đọc: VieNeu (offline), hoặc bộ giọng khác người dùng đã chọn (mục bo_giong trong config.json).

  python voice.py list
  python voice.py noi <thư mục bộ giọng>|vieneu   thử rồi chuyển skill sang bộ giọng đó, xem references/bo-giong-khac.md
  python voice.py sample <dự-án> --text "Một câu trong kịch bản" --voices "Adam bựa,Trúc Ly" [--takes 2]
  python voice.py vai <dự-án> [--vai "Cháu" --voices "Trúc Ly,Đoan Trang"]   nghe thử từng vai trong vai.json bằng câu thoại thật
  python voice.py read <dự-án> [--redo id1,id2] [--max-speed 1.15]

read: đọc lines.json, ghi voice/voice.wav, timeline.json, phu-de.srt. Câu không đổi được dùng lại, không đọc lại.
lines.json: {"mode":"flow","lines":[{"id":"c01","text":"...","speak":"cách đọc nếu khác chữ","gap":0.35,"vai":"Bà","phan":"p01"}]}"""
from common import *
import argparse, subprocess, hashlib, time, tempfile

PY = pathlib.Path(CONFIG['python'] or 'x') if BO_GIONG or 'noi' in sys.argv[1:2] else VIENEU_PY
if pathlib.Path(sys.prefix).resolve() != PY.parents[1].resolve() or not sys.flags.utf8_mode:
    if not PY.exists(): sys.exit(f'Không thấy {PY}. Bộ giọng đang dùng bị thiếu: dừng lại và hỏi người dùng, không tự đổi sang giọng khác.')
    sys.exit(subprocess.run([str(PY), '-X', 'utf8', __file__, *sys.argv[1:]], env={**os.environ, 'PYTHONUTF8': '1'}).returncode)

HOME = pathlib.Path(CONFIG['vieneu'])
os.environ.update(HF_HOME=str(HOME/'models'), HF_HUB_OFFLINE='1')
import numpy as np, soundfile as sf
SR = 48000; _tts = None

class BoKhac:
    """Bộ giọng ngoài VieNeu, nói chuyện qua chay_bo_giong.py và ket_noi.py."""
    def __init__(self, d):
        self.d = pathlib.Path(d); f = self.d/'ket_noi.json'
        if not f.is_file() or not (self.d/'ket_noi.py').is_file(): sys.exit(f'{d} thiếu ket_noi.json hoặc ket_noi.py. Xem references/bo-giong-khac.md.')
        self.c = json.loads(f.read_text('utf-8-sig')); self.ten = self.c['ten']; py = pathlib.Path(self.c.get('python') or sys.executable); env = {k: v for k, v in os.environ.items() if k not in ('HF_HOME', 'HF_HUB_OFFLINE')}
        if not py.is_absolute(): py = self.d/py
        if not py.exists(): sys.exit(f'Bộ giọng {self.ten}: không thấy {py}')
        thieu = []
        for k in self.c.get('bien_khoa', []):   # khóa vừa đặt trong Windows chưa có ở ứng dụng đang mở
            if not env.get(k):
                try:
                    import winreg
                    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, 'Environment') as h: env[k] = winreg.QueryValueEx(h, k)[0]
                except (ImportError, OSError): thieu.append(k)
        if thieu: sys.exit(f"Bộ giọng {self.ten} cần khóa API trong biến môi trường: {', '.join(thieu)}. Nhờ người dùng tự đặt, đừng xin khóa trong trò chuyện.")
        self.log = tempfile.TemporaryFile('w+', encoding='utf-8', errors='replace')
        self.p = subprocess.Popen([str(py), '-X', 'utf8', str(SKILL/'scripts/chay_bo_giong.py'), str(self.d.resolve())], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=self.log, text=True, encoding='utf-8', env={**env, 'PYTHONUTF8': '1'})
    def goi(self, **v):
        try: self.p.stdin.write(json.dumps(v) + '\n'); self.p.stdin.flush(); r = self.p.stdout.readline()
        except OSError: r = ''
        if not r: self.log.seek(0); sys.exit(f'Bộ giọng {self.ten} dừng đột ngột: ' + self.log.read()[-800:])
        r = json.loads(r)
        if 'loi' in r: sys.exit(f"Bộ giọng {self.ten} báo lỗi: {r['loi']}\n{r['cho']}")
        return r['ok']
    def voices(self): return [tuple(x) for x in self.goi(viec='danh_sach')]
    def infer(self, text, giong):
        with tempfile.TemporaryDirectory() as t:
            f = pathlib.Path(t)/'giong.wav'; self.goi(viec='doc', text=text, giong=giong, ra=str(f))
            r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True)
            if r.returncode: sys.exit(f'Bộ giọng {self.ten} trả file âm thanh hỏng: ' + r.stderr.decode('utf-8', 'replace')[-300:])
            return np.frombuffer(r.stdout, '<f4').copy()

_khac = None
def khac():
    global _khac
    if _khac is None and BO_GIONG: _khac = BoKhac(BO_GIONG)
    return _khac

def tts():
    global _tts
    if _tts is None:
        from vieneu import Vieneu
        _tts = Vieneu(backend='onnx', precision='fp32', threads=4)
        for d in (HOME/'clones').glob('wb_clone_*'):
            if (d/'voices_v3_turbo.json').is_file(): _tts._load_repo_voices(str(d))
    return _tts

def clones():
    out = {}
    for f in (HOME/'clones').glob('*/metadata.json'):
        d = json.loads(f.read_text('utf-8')); out[d['label']] = d['id']
    return out

def level(a):
    """Chỉnh to đều nhau, tính trên phần có tiếng."""
    win = SR // 100; e = np.sqrt(np.convolve(a * a, np.ones(win) / win, 'same'))
    a = a * (0.12 / np.sqrt((e[e > e.max() * 0.1] ** 2).mean())); return a * min(1, 0.89 / np.abs(a).max())

def reshape(a, k):
    """Đổi giọng người lớn thành trẻ em, người già. Run giọng làm bằng numpy vì filter vibrato của FFmpeg có lúc sinh mẫu hỏng."""
    st, f, toc, rung = k.get('st', 0), k.get('f', 1), k.get('toc', 1), k.get('rung', 0)
    fl = f'asetrate={int(SR * f)},aresample={SR},rubberband=pitch={2 ** (st / 12) / f:.5f}:tempo={toc / f:.5f}:formant=preserved:pitchq=quality'
    r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', fl, '-ar', str(SR), '-f', 'f32le', '-'], input=a.astype('<f4').tobytes(), capture_output=True, check=True)
    a = np.frombuffer(r.stdout, '<f4').copy()
    if rung:
        i = np.arange(len(a)); depth = (2 ** (rung / 12) - 1) * SR / (2 * np.pi * 5.5)
        a = np.interp(i + depth * np.sin(2 * np.pi * 5.5 * i / SR), i, a).astype(np.float32)
    if len(a) < SR // 5 or not np.isfinite(a).all(): raise RuntimeError('Chỉnh giọng cho ra âm thanh hỏng.')
    n = SR // 200; a[:n] *= np.linspace(0, 1, n); a[-n:] *= np.linspace(1, 0, n)
    return level(a).astype(np.float32)

def mouth(a, rate=20):
    """Độ mở miệng 0..1, 20 mốc mỗi giây, để nhân vật cử động theo tiếng."""
    n = SR // rate; v = np.array([np.sqrt((a[i:i+n] ** 2).mean()) for i in range(0, len(a), n)]); return [round(float(x), 2) for x in np.clip(v / 0.2, 0, 1)]

def known(voices):
    ok = {a for a, _ in khac().voices()} if BO_GIONG else {str(i) for _, i in tts().list_preset_voices()} | set(clones()); bad = sorted(set(voices) - ok)
    if bad: sys.exit(f"Không có giọng: {', '.join(bad)}. Xem voice.py list")

def say(text, voice, k=None):
    """Đọc một câu, cắt khoảng lặng hai đầu, chỉnh to đều nhau."""
    a = khac().infer(clean(text), voice) if BO_GIONG else np.asarray(tts().infer(clean(text), voice=clones().get(voice, voice), apply_watermark=False), np.float32).reshape(-1)
    if a.size < SR // 5 or not np.isfinite(a).all() or np.abs(a).max() < 1e-3: raise RuntimeError(f'Bộ giọng trả âm thanh không hợp lệ cho: {text[:50]}')
    win = SR // 100; e = np.sqrt(np.convolve(a * a, np.ones(win) / win, 'same')); on = np.flatnonzero(e > e.max() * 0.03)
    a = a[max(0, on[0] - SR // 50): on[-1] + SR // 12].copy()
    f = SR // 200; a[:f] *= np.linspace(0, 1, f); a[-f:] *= np.linspace(1, 0, f)
    voiced = e[e > e.max() * 0.1]; a *= 0.12 / np.sqrt((voiced ** 2).mean()); peak = np.abs(a).max()
    a = a * min(1, 0.89 / peak)
    return reshape(a, k) if k else a

def faster(a, k):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'atempo={k:.4f}', '-f', 'f32le', '-'], input=a.astype('<f4').tobytes(), capture_output=True, check=True)
    return np.frombuffer(r.stdout, '<f4').copy()

def sample(o):
    known([x.strip() for x in o.voices.split(',')])
    out = o.project/'voice/thu'; out.mkdir(parents=True, exist_ok=True); track, t = [], 0
    for v in [x.strip() for x in o.voices.split(',')]:
        for k in range(1, o.takes + 1):
            a = say(o.text, v); sf.write(out/f'{v} {k}.wav', a, SR); print(f'{t:5.1f}s  {v} · lượt {k} · {len(a)/SR:.1f}s')
            pad = np.zeros(int(SR * (1.2 if k == o.takes else 0.6)), np.float32); track += [a, pad]; t += (len(a) + len(pad)) / SR
    sf.write(out/'nghe-thu.wav', np.concatenate(track), SR); print('Nghe thử:', out/'nghe-thu.wav')

def vai(o):
    cast = read_cast(o.project)
    if not cast: sys.exit('Chưa có vai.json trong dự án.')
    if o.vai and o.vai not in cast: sys.exit(f'Không có vai "{o.vai}". Có: {", ".join(cast)}')
    f = o.project/'lines.json'; L = json.loads(f.read_text('utf-8'))['lines'] if f.exists() else []
    jobs = []
    for name, r in cast.items():
        if o.vai and name != o.vai: continue
        own = [l.get('speak', l['text']) for l in L if l.get('vai') == name]
        if not own: print(f'BỎ QUA {name}: chưa có câu thoại trong lines.json'); continue
        text = max((x for x in own if len(x) <= 110), key=len, default=own[0])
        for v in ([x.strip() for x in o.voices.split(',')] if o.voices else [r['giong']]): jobs.append((name, v, r, text))
    known(j[1] for j in jobs)
    out = o.project/'voice/thu'; out.mkdir(parents=True, exist_ok=True); track, t = [], 0
    for name, v, r, text in jobs:
        a = say(text, v, r['chinh']); print(f"{t:5.1f}s  {name} · {v}" + (f" · {r['kieu'] if isinstance(r['kieu'], str) else 'chỉnh riêng'}" if r['chinh'] else '') + f' · "{clean(text)[:50]}"')
        track += [a, np.zeros(SR, np.float32)]; t += len(a) / SR + 1
    if track: sf.write(out/'nghe-vai.wav', np.concatenate(track), SR); print('Nghe thử:', out/'nghe-vai.wav')

def split_parts(L, names):
    """Các phần của phim dài. Phần mới bắt đầu đúng lúc câu đầu của nó cất lên."""
    ids = [l.get('phan') for l in L]
    if not any(ids): return []
    if not all(ids): sys.exit('lines.json: có câu chưa gán "phan". Dùng phan.py gan.')
    order = [p for i, p in enumerate(ids) if not i or p != ids[i-1]]
    if len(order) != len(set(order)): sys.exit('lines.json: các câu của một phần phải nằm liền nhau.')
    return [dict(id=p, ten=names.get(p, p)) for p in order]

def read(o):
    pj = json.loads((o.project/'project.json').read_text('utf-8')); spec = json.loads((o.project/'lines.json').read_text('utf-8'))
    voice, L, srt = pj['voice'], spec['lines'], spec.get('mode') == 'srt'
    if len({l['id'] for l in L}) != len(L): sys.exit('lines.json có id trùng nhau.')
    cast = read_cast(o.project); lost = {l['vai'] for l in L if l.get('vai')} - set(cast)
    if lost: sys.exit(f"Vai chưa có trong vai.json: {', '.join(sorted(lost))}")
    parts = split_parts(L, spec.get('phan', {}))
    cache = o.project/'voice/cau'; cache.mkdir(parents=True, exist_ok=True); redo = set(filter(None, o.redo.split(',')))
    if redo - {l['id'] for l in L}: sys.exit(f"Không có câu: {', '.join(redo - {l['id'] for l in L})}")
    limit = 38 if pj['aspect'] != '16:9' else 52; clips, out, cues, bad, made, t = [], [], [], [], 0, spec.get('lead', 0.4)
    for i, l in enumerate(L):
        r = cast.get(l.get('vai'), {}); v = l.get('voice') or r.get('giong') or voice; k = r.get('chinh') or None
        key = (f'{khac().ten}|' if BO_GIONG else '') + v + ('|' + json.dumps(k, sort_keys=True) if k else '') + '|' + l.get('speak', l['text'])
        f = cache/f"{l['id']}-{hashlib.sha1(key.encode()).hexdigest()[:10]}.wav"
        if o.nhap: pass
        elif not f.exists() or l['id'] in redo:
            if not made: known([x.get('voice') or cast.get(x.get('vai'), {}).get('giong') or voice for x in L])
            a = say(l.get('speak', l['text']), v, k)
            for old in cache.glob(l['id'] + '-*.wav'): old.unlink()
            sf.write(f, a, SR); made += 1
            if made % 20 == 0: print(f'... đã đọc {made} câu mới, tới {l["id"]}/{L[-1]["id"]}', flush=True)
        a = np.zeros(int(SR * (.3 + len(l.get('speak', clean(l['text'])).split()) / 4.2)), np.float32) if o.nhap else sf.read(f, dtype='float32')[0]; start = l['at'] if srt else t
        if srt:
            room = (L[i+1]['at'] - 0.05 if i + 1 < len(L) else l['end'] + 0.6) - start; k = len(a) / SR / room
            if k > 1:
                if k > o.max_speed: bad.append(f"{l['id']} ({stamp(start)}): cần {len(a)/SR:.1f}s, chỉ có {room:.1f}s, phải đọc nhanh {k:.2f} lần · {l['text'][:60]}")
                a = faster(a, k)
        end = start + len(a) / SR; clips.append((start, a)); out.append(dict(id=l['id'], text=clean(l['text']), start=round(start, 3), end=round(end, 3), **({'phan': l['phan']} if parts else {}), **({'vai': l['vai'], 'mieng': mouth(a)} if l.get('vai') else {})))
        cues += l['cues'] if srt else time_captions(l['text'], start, end, limit)
        t = end + l.get('gap', 0.35)
    # Phụ đề không nhấp nháy tắt giữa hai dòng sát nhau (chỉ áp dụng khi ta tự đặt mốc).
    if not srt:
        for a, b in zip(cues, cues[1:]):
            if b['start'] - a['end'] < 0.6: a['end'] = b['start']
    dur = round(max(max(c['end'] for c in out), cues[-1]['end']) + spec.get('tail', 1.2), 2)
    for i, p in enumerate(parts): p['start'] = 0 if not i else next(l['start'] for l in out if l['phan'] == p['id'])
    for i, p in enumerate(parts): p['end'] = parts[i+1]['start'] if i + 1 < len(parts) else dur
    mix = np.zeros(int(dur * SR) + SR, np.float32)
    for s, a in clips: n = int(s * SR); mix[n:n+len(a)] += a[:len(mix) - n]
    sf.write(o.project/'voice/voice.wav', mix[:int(dur * SR)], SR)
    (o.project/'timeline.json').write_text(json.dumps(dict(duration=dur, voice=voice, **({'nhap': True} if o.nhap else {}), lines=out, captions=cues, **({'parts': parts} if parts else {})), ensure_ascii=False, indent=1), 'utf-8')
    write_srt(cues, o.project/'phu-de.srt')
    print(f'{len(L)} câu ({'ước lượng, chưa đọc' if o.nhap else f'{made} đọc mới'}), video dài {dur}s, giọng {voice if not cast else 'theo vai'}')
    for p in parts: print(f"PHẦN {p['id']} {p['ten']}: {p['start']:.2f}-{p['end']:.2f} ({p['end'] - p['start']:.0f}s)")
    for l in out: print(f"  {l['id']} {l['start']:6.2f}-{l['end']:6.2f}  {'[' + l['vai'] + '] ' if l.get('vai') else ''}{l['text'][:70]}")
    if not srt:
        for l in L:
            for d in doubtful_breaks(l['text'], limit): print(f"XEM LẠI CHỖ NGẮT PHỤ ĐỀ {l['id']}: {d}   (đặt | vào text nếu xé đôi từ)")
    if bad:
        print('\nCÂU QUÁ DÀI SO VỚI MỐC SRT, cần người dùng quyết định (rút lời, nới mốc, hay chấp nhận đọc nhanh):'); print('\n'.join('  ' + b for b in bad)); sys.exit(2)

def noi(o):
    """Đọc thử rồi mới ghi vào config.json; thử hỏng thì cấu hình cũ giữ nguyên."""
    global BO_GIONG, _khac
    f = SKILL/'config.json'; c = json.loads(f.read_text('utf-8'))
    if o.bo == 'vieneu':
        if not VIENEU_PY.exists() or not CONFIG['vieneu']: sys.exit('Máy chưa cài VieNeu. Chạy cai_dat.py --giong vieneu.')
        BO_GIONG = ''; c.update(bo_giong='', python=VIENEU_PY.as_posix()); ten = ['Adam bựa']; ten_bo = 'VieNeu'
    else:
        BO_GIONG = str(pathlib.Path(o.bo).resolve()); b = khac(); ds = b.voices(); ten = [a for a, _ in ds]; ten_bo = b.ten
        if not ten: sys.exit('danh_sach() không trả giọng nào.')
        mac = b.c.get('giong_mac_dinh') or ten[0]
        if mac not in ten: sys.exit(f'giong_mac_dinh "{mac}" không có trong danh_sach().')
        ten.insert(0, mac); a = say('Xin chào, đây là giọng đọc thử tiếng Việt.', mac)
        if not 1 < len(a) / SR < 12: sys.exit(f'Câu thử dài {len(a)/SR:.1f}s, không bình thường. Kiểm tra lại doc().')
        w = pathlib.Path(BO_GIONG)/'nghe-thu.wav'; sf.write(w, a, SR); print(f'Đọc thử được, {len(ds)} giọng. Gửi người dùng nghe: {w}'); c['bo_giong'] = pathlib.Path(BO_GIONG).as_posix()
    if c.get('bo_giong', '') != CONFIG.get('bo_giong', '') or BO_GIONG and c['defaults']['voice'] not in ten: c['defaults']['voice'] = ten[0]
    f.write_text(json.dumps(c, ensure_ascii=False, indent=2) + '\n', 'utf-8'); print(f"ĐÃ NỐI {ten_bo}. Giọng mặc định: {c['defaults']['voice']}")

p = argparse.ArgumentParser(); s = p.add_subparsers(dest='cmd', required=True); s.add_parser('list'); s.add_parser('noi').add_argument('bo')
q = s.add_parser('sample'); q.add_argument('project', type=pathlib.Path); q.add_argument('--text', required=True); q.add_argument('--voices', required=True); q.add_argument('--takes', type=int, default=2)
q = s.add_parser('vai'); q.add_argument('project', type=pathlib.Path); q.add_argument('--vai', default=''); q.add_argument('--voices', default='')
q = s.add_parser('read'); q.add_argument('project', type=pathlib.Path); q.add_argument('--nhap', action='store_true', help='chưa đọc, chỉ ước lượng mốc'); q.add_argument('--redo', default=''); q.add_argument('--max-speed', type=float, default=1.15)
o = p.parse_args()
if o.cmd == 'list' and BO_GIONG:
    for a, b in khac().voices(): print(a + (f' — {b}' if b else ''))
elif o.cmd == 'list':
    for label, id_ in tts().list_preset_voices():
        if not str(id_).startswith('wb_clone_'): print(label)
    for label in clones(): print(label, '(giọng clone của bạn)')
else: globals()[o.cmd](o)
