"""Phần dùng chung: cấu hình, đọc/ghi SRT, ngắt phụ đề tiếng Việt theo cụm."""
import json, re, pathlib, sys, os
for s in (sys.stdout, sys.stderr): s.reconfigure(encoding='utf-8', errors='replace')
SKILL = pathlib.Path(__file__).resolve().parents[1]
CONFIG = json.loads((SKILL / 'config.json').read_text('utf-8'))
VIENEU_PY = pathlib.Path(CONFIG['vieneu']) / 'env/Scripts/python.exe'
DU_AN = pathlib.Path(CONFIG['videos'] or '.')/'video-projects'   # mỗi phim một thư mục ở đây; phim xuất xong nằm ở video-final cạnh đó (film.mjs)
BO_GIONG = CONFIG.get('bo_giong', '')   # trống: VieNeu. Khác: thư mục có ket_noi.py của bộ giọng người dùng chọn
# Có thể ngắt TRƯỚC các từ nối này mà không xé đôi từ ghép ("tiếng / Việt").
BEFORE = set('và nhưng mà thì là để vì nên nếu khi với của cho trong ngoài trên dưới từ đến bằng như hoặc hay rồi sẽ đã đang không chỉ còn cũng được bị do tại theo về lúc sau trước những các mỗi bao ngay này mình bạn'.split())

def du_an(x):
    """Thư mục phim đã có: nhận đường dẫn, hoặc chỉ tên phim trong video-projects."""
    p = pathlib.Path(x)
    if not (p/'project.json').is_file(): p = DU_AN/x
    if not (p/'project.json').is_file(): sys.exit(f'Không thấy dự án "{x}". Dự án nằm trong {DU_AN}: ' + (', '.join(sorted(d.parent.name for d in DU_AN.glob('*/project.json'))) or 'chưa có phim nào'))
    return p.resolve()

def clean(text): return re.sub(r'\s+', ' ', text.replace('|', ' ')).strip()

def split_caption(text, limit=38):
    """Chia thành các dòng <= limit ký tự. Dấu | trong lời là chỗ ngắt do người viết chỉ định."""
    out = []
    # Câu mới luôn sang dòng phụ đề mới.
    for part in re.split(r'\||(?<=[.!?…])(?<!TP\.)(?<![A-ZĐ]\.)\s+(?=["“‘(]?[^\W\d_])', text):
        w = part.split()
        if not w: continue
        n = len(w); best = [(0, None)] + [(1e9, None)] * n
        for j in range(1, n + 1):
            for i in range(j - 1, -1, -1):
                size = len(' '.join(w[i:j]))
                if size > limit and j - i > 1: break
                cost = best[i][0] + 6 + ((limit - size) / limit) ** 2 * 5
                if j < n:
                    if re.search(r'[.!?…]["”’]?$', w[j - 1]): cost -= 6
                    elif re.search(r'[,;:–—]$', w[j - 1]): cost -= 4
                    elif w[j].lower().strip('"“') not in BEFORE: cost += 9
                    if w[j - 1].lower() in BEFORE: cost += 5
                    if j - i == 1: cost += 10
                if cost < best[j][0]: best[j] = (cost, i)
        cuts, j = [], n
        while j: cuts.append(' '.join(w[best[j][1]:j])); j = best[j][1]
        out += cuts[::-1]
    return out

def doubtful_breaks(text, limit=38):
    """Chỗ ngắt không nằm ở dấu câu, từ nối hay dấu |: có thể xé đôi từ ghép, cần người viết nhìn lại."""
    out = []
    for part in text.split('|'):
        p = split_caption(part, limit)
        out += [f'{a} / {b}' for a, b in zip(p, p[1:]) if not re.search(r'[.!?…,;:–—]["”’]?$', a) and b.split()[0].lower() not in BEFORE]
    return out

def time_captions(text, start, end, limit=38):
    parts = split_caption(text, limit); total = sum(len(p.split()) + 0.5 for p in parts); t = start; out = []
    for p in parts:
        d = (end - start) * (len(p.split()) + 0.5) / total
        out.append({'start': round(t, 3), 'end': round(t + d, 3), 'text': p}); t += d
    return out

def stamp(s):
    ms = round(s * 1000); return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'

def write_srt(cues, path):
    pathlib.Path(path).write_text('\n'.join(f"{i}\n{stamp(c['start'])} --> {stamp(c['end'])}\n{c['text']}\n" for i, c in enumerate(cues, 1)), 'utf-8')

def read_srt(path):
    raw = pathlib.Path(path).read_bytes()
    for enc in ('utf-8-sig', 'utf-16', 'cp1258'):
        try: text = raw.decode(enc); break
        except UnicodeError: continue
    sec = lambda h, m, s, ms: int(h or 0) * 3600 + int(m) * 60 + int(s) + int(ms.ljust(3, '0')[:3]) / 1000
    ts = r'(?:(\d+):)?(\d+):(\d+)[,.](\d+)'; cues = []
    for block in re.split(r'\n\s*\n', text.replace('\r\n', '\n').strip()):
        m = re.search(ts + r'\s*-->\s*' + ts + r'[^\n]*\n?', block)
        if not m: continue
        body = re.sub(r'<[^>]+>|\{\\[^}]+\}', '', block[m.end():]); body = re.sub(r'\s+', ' ', body).strip()
        if body: cues.append({'start': sec(*m.groups()[:4]), 'end': sec(*m.groups()[4:]), 'text': body})
    return sorted(cues, key=lambda c: c['start'])

# Chỉnh giọng cho vai không có giọng sẵn. st: nâng/hạ cao độ (nửa cung), f: đổi cỡ khoang giọng, toc: tốc độ, rung: độ run (nửa cung).
KIEU_GIONG = {
    'tre-em': dict(st=5, f=1.16), 'tre-em-nhe': dict(st=3, f=1.08),
    'ong': dict(st=-3, f=0.96, toc=0.85, rung=0.35), 'ong-nhe': dict(st=-1.5, f=0.96, toc=0.85, rung=0.35),
    'ba': dict(st=-1.5, f=0.98, toc=0.86, rung=0.35),
}

def read_cast(project):
    """vai.json: {"Tên vai": {"giong": "...", "kieu": "tre-em" hoặc {st,f,toc,rung}, "mo_ta": "..."}}. Không có file thì phim một giọng."""
    f = pathlib.Path(project)/'vai.json'
    if not f.exists(): return {}
    cast = json.loads(f.read_text('utf-8'))
    for name, r in cast.items():
        if not r.get('giong'): sys.exit(f'vai.json: vai "{name}" chưa có "giong".')
        k = r.get('kieu') or {}
        if isinstance(k, str):
            if k not in KIEU_GIONG: sys.exit(f'vai.json: vai "{name}" có kiểu "{k}" không tồn tại. Có: {", ".join(KIEU_GIONG)}')
            k = KIEU_GIONG[k]
        if set(k) - {'st', 'f', 'toc', 'rung'}: sys.exit(f'vai.json: vai "{name}" có thông số lạ: {set(k)}')
        r['chinh'] = k
    return cast
MAY = pathlib.Path(CONFIG['videos'] or '.')/'hyperframes-video'   # HyperFrames, seek2mp4, GSAP, Three.js; cai_thu_vien.py cài
