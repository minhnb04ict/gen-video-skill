"""Giọng đọc VieNeu (offline). Chạy bằng Python thường, script tự gọi môi trường VieNeu.

  python voice.py list
  python voice.py sample <dự-án> --text "Một câu trong kịch bản" --voices "Adam bựa,Trúc Ly" [--takes 2]
  python voice.py read <dự-án> [--redo id1,id2] [--max-speed 1.15]

read: đọc lines.json, ghi voice/voice.wav, timeline.json, phu-de.srt. Câu không đổi được dùng lại, không đọc lại.
lines.json: {"mode":"flow","lines":[{"id":"c01","text":"...","speak":"cách đọc nếu khác chữ","gap":0.35}]}"""
from common import *
import argparse, subprocess, hashlib, time

if pathlib.Path(sys.prefix).resolve() != VIENEU_PY.parents[1].resolve() or not sys.flags.utf8_mode:
    if not VIENEU_PY.exists(): sys.exit(f'Không thấy VieNeu tại {CONFIG["vieneu"]}. Dừng lại và hỏi người dùng, không tự đổi sang giọng khác.')
    sys.exit(subprocess.run([str(VIENEU_PY), '-X', 'utf8', __file__, *sys.argv[1:]], env={**os.environ, 'PYTHONUTF8': '1'}).returncode)

HOME = pathlib.Path(CONFIG['vieneu'])
os.environ.update(HF_HOME=str(HOME/'models'), HF_HUB_OFFLINE='1')
import numpy as np, soundfile as sf
SR = 48000; _tts = None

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

def say(text, voice):
    """Đọc một câu, cắt khoảng lặng hai đầu, chỉnh to đều nhau."""
    a = np.asarray(tts().infer(clean(text), voice=clones().get(voice, voice), apply_watermark=False), np.float32).reshape(-1)
    if a.size < SR // 5 or not np.isfinite(a).all(): raise RuntimeError(f'VieNeu trả âm thanh không hợp lệ cho: {text[:50]}')
    win = SR // 100; e = np.sqrt(np.convolve(a * a, np.ones(win) / win, 'same')); on = np.flatnonzero(e > e.max() * 0.03)
    a = a[max(0, on[0] - SR // 50): on[-1] + SR // 12].copy()
    f = SR // 200; a[:f] *= np.linspace(0, 1, f); a[-f:] *= np.linspace(1, 0, f)
    voiced = e[e > e.max() * 0.1]; a *= 0.12 / np.sqrt((voiced ** 2).mean()); peak = np.abs(a).max()
    return a * min(1, 0.89 / peak)

def faster(a, k):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'atempo={k:.4f}', '-f', 'f32le', '-'], input=a.astype('<f4').tobytes(), capture_output=True, check=True)
    return np.frombuffer(r.stdout, '<f4').copy()

def sample(o):
    out = o.project/'voice/thu'; out.mkdir(parents=True, exist_ok=True); track, t = [], 0
    for v in [x.strip() for x in o.voices.split(',')]:
        for k in range(1, o.takes + 1):
            a = say(o.text, v); sf.write(out/f'{v} {k}.wav', a, SR); print(f'{t:5.1f}s  {v} · lượt {k} · {len(a)/SR:.1f}s')
            pad = np.zeros(int(SR * (1.2 if k == o.takes else 0.6)), np.float32); track += [a, pad]; t += (len(a) + len(pad)) / SR
    sf.write(out/'nghe-thu.wav', np.concatenate(track), SR); print('Nghe thử:', out/'nghe-thu.wav')

def read(o):
    pj = json.loads((o.project/'project.json').read_text('utf-8')); spec = json.loads((o.project/'lines.json').read_text('utf-8'))
    voice, L, srt = pj['voice'], spec['lines'], spec.get('mode') == 'srt'
    if len({l['id'] for l in L}) != len(L): sys.exit('lines.json có id trùng nhau.')
    cache = o.project/'voice/cau'; cache.mkdir(parents=True, exist_ok=True); redo = set(filter(None, o.redo.split(',')))
    if redo - {l['id'] for l in L}: sys.exit(f"Không có câu: {', '.join(redo - {l['id'] for l in L})}")
    limit = 38 if pj['aspect'] == '9:16' else 52; clips, out, cues, bad, made, t = [], [], [], [], 0, spec.get('lead', 0.4)
    for i, l in enumerate(L):
        v = l.get('voice', voice); f = cache/f"{l['id']}-{hashlib.sha1((v + '|' + l.get('speak', l['text'])).encode()).hexdigest()[:10]}.wav"
        if not f.exists() or l['id'] in redo:
            for old in cache.glob(l['id'] + '-*.wav'): old.unlink()
            sf.write(f, say(l.get('speak', l['text']), v), SR); made += 1
        a, _ = sf.read(f, dtype='float32'); start = l['at'] if srt else t
        if srt:
            room = (L[i+1]['at'] - 0.05 if i + 1 < len(L) else l['end'] + 0.6) - start; k = len(a) / SR / room
            if k > 1:
                if k > o.max_speed: bad.append(f"{l['id']} ({stamp(start)}): cần {len(a)/SR:.1f}s, chỉ có {room:.1f}s, phải đọc nhanh {k:.2f} lần · {l['text'][:60]}")
                a = faster(a, k)
        end = start + len(a) / SR; clips.append((start, a)); out.append(dict(id=l['id'], text=clean(l['text']), start=round(start, 3), end=round(end, 3)))
        cues += l['cues'] if srt else time_captions(l['text'], start, end, limit)
        t = end + l.get('gap', 0.35)
    # Phụ đề không nhấp nháy tắt giữa hai dòng sát nhau (chỉ áp dụng khi ta tự đặt mốc).
    if not srt:
        for a, b in zip(cues, cues[1:]):
            if b['start'] - a['end'] < 0.6: a['end'] = b['start']
    dur = round(max(max(c['end'] for c in out), cues[-1]['end']) + spec.get('tail', 1.2), 2)
    mix = np.zeros(int(dur * SR) + SR, np.float32)
    for s, a in clips: n = int(s * SR); mix[n:n+len(a)] += a[:len(mix) - n]
    sf.write(o.project/'voice/voice.wav', mix[:int(dur * SR)], SR)
    (o.project/'timeline.json').write_text(json.dumps(dict(duration=dur, voice=voice, lines=out, captions=cues), ensure_ascii=False, indent=1), 'utf-8')
    write_srt(cues, o.project/'phu-de.srt')
    print(f'{len(L)} câu ({made} đọc mới), video dài {dur}s, giọng {voice}')
    for l in out: print(f"  {l['id']} {l['start']:6.2f}-{l['end']:6.2f}  {l['text'][:70]}")
    if not srt:
        for l in L:
            for d in doubtful_breaks(l['text'], limit): print(f"XEM LẠI CHỖ NGẮT PHỤ ĐỀ {l['id']}: {d}   (đặt | vào text nếu xé đôi từ)")
    if bad:
        print('\nCÂU QUÁ DÀI SO VỚI MỐC SRT, cần người dùng quyết định (rút lời, nới mốc, hay chấp nhận đọc nhanh):'); print('\n'.join('  ' + b for b in bad)); sys.exit(2)

p = argparse.ArgumentParser(); s = p.add_subparsers(dest='cmd', required=True); s.add_parser('list')
q = s.add_parser('sample'); q.add_argument('project', type=pathlib.Path); q.add_argument('--text', required=True); q.add_argument('--voices', required=True); q.add_argument('--takes', type=int, default=2)
q = s.add_parser('read'); q.add_argument('project', type=pathlib.Path); q.add_argument('--redo', default=''); q.add_argument('--max-speed', type=float, default=1.15)
o = p.parse_args()
if o.cmd == 'list':
    for label, id_ in tts().list_preset_voices():
        if not str(id_).startswith('wb_clone_'): print(label)
    for label in clones(): print(label, '(giọng clone của bạn)')
else: globals()[o.cmd](o)
