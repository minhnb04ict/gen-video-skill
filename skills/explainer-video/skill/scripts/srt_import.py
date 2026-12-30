"""SRT -> lines.json: python srt_import.py <dự-án> <file.srt>
Mốc phụ đề giữ nguyên. Các dòng của cùng một câu được gộp để VieNeu đọc liền hơi, đúng ngữ điệu."""
from common import *
proj, src = pathlib.Path(sys.argv[1]), sys.argv[2]; cues = read_srt(src)
if not cues: sys.exit('Không đọc được dòng phụ đề nào trong file SRT.')
for a, b in zip(cues, cues[1:]):
    if b['start'] < a['end'] - 0.01: print(f"CHÚ Ý: mốc chồng nhau ở {stamp(b['start'])}: {b['text'][:40]}")
lines, cur = [], []
for i, c in enumerate(cues):
    cur.append(c); nxt = cues[i+1] if i+1 < len(cues) else None
    if not nxt or re.search(r'[.!?…]["”’]?$', c['text']) or nxt['start'] - c['end'] > 0.6 or sum(len(x['text']) for x in cur) > 200:
        lines.append(dict(id=f'c{len(lines)+1:02}', text=' '.join(x['text'] for x in cur), at=cur[0]['start'], end=cur[-1]['end'], cues=cur)); cur = []
(proj/'lines.json').write_text(json.dumps({'mode': 'srt', 'lines': lines}, ensure_ascii=False, indent=1), 'utf-8')
print(f'{len(cues)} phụ đề -> {len(lines)} câu đọc, kết thúc ở {cues[-1]["end"]:.2f} giây')
