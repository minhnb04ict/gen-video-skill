"""SRT -> lines.json: python srt_import.py <dự-án> <file.srt>
Mốc phụ đề giữ nguyên. Các dòng của cùng một câu được gộp để VieNeu đọc liền hơi, đúng ngữ điệu.
Có vai.json thì "Bà: Cháu ăn cơm chưa?" được gán cho vai Bà, tên vai không bị đọc và không hiện trên phụ đề."""
from common import *
if len(sys.argv) < 3: sys.exit(__doc__)
proj, src = du_an(sys.argv[1]), sys.argv[2]
if not pathlib.Path(src).is_file(): sys.exit(f'Không thấy file SRT: {src}')
cues = read_srt(src); cast = read_cast(proj)
if not cues: sys.exit('Không đọc được dòng phụ đề nào trong file SRT.')
for a, b in zip(cues, cues[1:]):
    if b['start'] < a['end'] - 0.01: print(f"CHÚ Ý: mốc chồng nhau ở {stamp(b['start'])}: {b['text'][:40]}")
unknown = {}
for c in cues:
    m = re.match(r'[-–—]?\s*([^\W\d_][^:.,!?]{0,24}):\s+\S', c['text'])
    if m and m[1].strip().lower() not in {n.lower() for n in cast}: unknown[m[1].strip()] = unknown.get(m[1].strip(), 0) + 1
if cast:
    names = {n.lower(): n for n in cast}; tag = re.compile(r'(?:^|(?<=\s))[-–—]?\s*(' + '|'.join(re.escape(n) for n in sorted(cast, key=len, reverse=True)) + r')\s*:\s*', re.I); out = []
    for c in cues:
        hits = list(tag.finditer(c['text']))
        if not hits: out.append(c); continue
        bits = ([(None, c['text'][:hits[0].start()])] if c['text'][:hits[0].start()].strip() else []) + [(names[h[1].lower()], c['text'][h.end():(hits[i+1].start() if i + 1 < len(hits) else None)]) for i, h in enumerate(hits)]
        bits = [(v, x.strip()) for v, x in bits if x.strip()]; total = sum(len(x.split()) for _, x in bits); t = c['start']
        if len(bits) > 1: print(f"CHÚ Ý: {stamp(c['start'])} có {len(bits)} người nói, mốc được chia theo số tiếng.")
        for v, x in bits:
            d = (c['end'] - c['start']) * len(x.split()) / total; out.append(dict(start=round(t, 3), end=round(t + d, 3), text=x, **({'vai': v} if v else {}))); t += d
    cues = out
lines, cur = [], []
for i, c in enumerate(cues):
    cur.append(c); nxt = cues[i+1] if i+1 < len(cues) else None
    if not nxt or nxt.get('vai') or re.search(r'[.!?…]["”’]?$', c['text']) or nxt['start'] - c['end'] > 0.6 or sum(len(x['text']) for x in cur) > 200:
        role = cur[0].get('vai')
        lines.append(dict(id=f'c{len(lines)+1:02}', text=' '.join(x['text'] for x in cur), at=cur[0]['start'], end=cur[-1]['end'], **({'vai': role} if role else {}), cues=[{k: x[k] for k in ('start', 'end', 'text')} for x in cur])); cur = []
(proj/'lines.json').write_text(json.dumps({'mode': 'srt', 'lines': lines}, ensure_ascii=False, indent=1), 'utf-8')
print(f'{len(cues)} phụ đề -> {len(lines)} câu đọc, kết thúc ở {cues[-1]["end"]:.2f} giây')
if cast:
    for l in lines: print(f"  {l['id']} [{l.get('vai', 'giọng mặc định')}] {l['text'][:60]}")
if unknown: print('CÓ THỂ LÀ TÊN NGƯỜI NÓI, chưa có trong vai.json (đang bị đọc thành lời): ' + ', '.join(f'{k} ({n} lần)' for k, n in unknown.items()) + '. Nếu đúng, thêm vào vai.json rồi chạy lại.')
