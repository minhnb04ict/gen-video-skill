"""Tra cứu kho Explainer Video (chỉ đọc). Dữ liệu trong kho là tiếng Anh, nên tìm bằng từ khóa tiếng Anh.

  python kho.py nhom                          các nhóm style, số lượng, ví dụ
  python kho.py danh-sach                     cả danh mục, mỗi style một dòng: cách nhìn và hợp với gì. Đọc cái này để gợi ý theo nghĩa. Bị cắt bớt thì đọc từng phần: --phan 1, 2, 3
  python kho.py tim money saving [--nhom 05]  tìm style theo chủ đề (thử vài từ đồng nghĩa)
  python kho.py xem <id> [<id> ...]           chi tiết: hợp với gì, kỹ thuật, kênh tham khảo
  python kho.py kenh [từ khóa]                kênh YouTube tham khảo và video nhiều lượt xem đã ghi trong kho
  python kho.py anh <id> [<id> ...]           ghép ảnh mẫu thành một tấm để gửi người dùng"""
from common import *
import argparse, math
E = pathlib.Path(CONFIG['engine'])
NHOM = {'01': 'Ra mắt sản phẩm, ứng dụng', '02': 'Video ngắn, đố vui, đếm ngược', '03': 'AI, công nghệ, quy trình', '04': 'Điều tra, vụ án, thăng trầm',
        '05': 'Tiền bạc, kinh tế, bản đồ, lịch sử', '06': 'Khoa học, cách mọi thứ hoạt động', '07': 'Tâm lý, thói quen, sách', '08': 'Nghệ thuật, thương hiệu'}
S = sorted((json.loads(f.read_text('utf-8')) for f in (E/'styles').glob('*/style.json')), key=lambda s: s['order'])
if not S: sys.exit(f'Không thấy style nào trong {E}. Chạy check.py.')
BY = {s['id']: s for s in S}
grp = lambda s: s['station'][:2]
views = lambda n: f'{n/1e6:.1f} triệu' if n >= 1e6 else f'{n/1e3:.0f} nghìn'
def need(ids):
    miss = [i for i in ids if i not in BY]
    if miss: sys.exit('Không có style: ' + ', '.join(miss))
    return [BY[i] for i in ids]
def brief(s): print(f"{s['id']}  [{grp(s)}]\n   {s['titleEn']}: {s['taglineEn']}\n   Hợp với: {'; '.join(s['bestForEn'])}")

def nhom(o):
    print(f'{len(S)} style')
    for k, v in NHOM.items():
        m = [s for s in S if grp(s) == k]; print(f"{k} {v} · {len(m)} · ví dụ: {', '.join(s['id'] for s in m[:4])}")

ngan = lambda t, n=150: t if len(t) <= n else t[:n].rsplit(' ', 1)[0].rstrip(',;:') + '...'
def danh_sach(o):
    d = []
    for k, v in NHOM.items(): d += [(f'{k} {v}', f"{s['id']} | {s['titleEn']}: {ngan(s['taglineEn'])} | {'; '.join(s['bestForEn'])}") for s in S if grp(s) == k]
    n = -(-len(d) // 3); d = d[(o.phan - 1) * n:o.phan * n] if o.phan else d; cu = ''
    for g, x in d:
        if g != cu: print('\n## ' + g); cu = g
        print(x)

def tim(o):
    q = [w.lower() for w in ' '.join(o.tu).split()]; hits = []
    # Từ hiếm trong kho đáng giá hơn từ có ở khắp nơi; khớp ở mục "hợp với" đáng giá hơn khớp ở kỹ thuật.
    fields = lambda s: [(' '.join(s['bestForEn']), 4), (s['titleEn'] + ' ' + s['id'].replace('-', ' '), 3), (s['taglineEn'] + ' ' + s['demoTitleEn'], 2), (' '.join(s['tech']) + ' ' + s.get('benchmarkChannel', {}).get('name', ''), 1)]
    has = lambda w, t: re.search(r'\b' + re.escape(w), t.lower())
    for w in q:
        if not any(has(w, t) for s in S for t, _ in fields(s)): print(f'(không có "{w}" trong kho, thử từ khác)')
    df = {w: sum(any(has(w, t) for t, _ in fields(s)) for s in S) for w in q}
    for s in S:
        if o.nhom and grp(s) != o.nhom: continue
        sc = sum(max([k for t, k in fields(s) if has(w, t)], default=0) * math.log(1 + len(S) / max(1, df[w])) for w in q)
        if sc: hits.append((sc, s))
    hits.sort(key=lambda h: (-h[0], h[1]['order'])); print(f'{len(hits)} style khớp, hiện {min(len(hits), o.so)}\n')
    for _, s in hits[:o.so]: brief(s)

def xem(o):
    for s in need(o.id):
        brief(s); print(f"   Mẫu: \"{s['demoTitleEn']}\" · {s['duration']}s · khổ {', '.join(s['supports'])} · nhạc {s['bgm']}\n   Kỹ thuật: {', '.join(s['tech'])}\n   Màu: {' '.join(s['palette'])}")
        c = s.get('benchmarkChannel')
        if c: print(f"   Kênh tham khảo: {c['name']} {c.get('url', '')}" + (f" · video: {c['referenceTitle']} {c.get('referenceVideo', '')}" if c.get('referenceTitle') else ''))
        for d in [d for d in s.get('darkHorses', []) if d.get('recent_hit_title')]: print(f"   Kênh nhỏ đáng xem: {d['name']} · {d.get('recent_hit_title')} · {views(d.get('views') or 0)} lượt xem (ghi ngày {str(d.get('checked_at'))[:10]}) {d.get('recent_hit_url', '')}")
        print(f"   Chi tiết cách dựng: {E/'styles'/s['id']/'STYLE.md'}\n")

def kenh(o):
    q = ' '.join(o.tu).lower().split(); rows = []
    for s in S:
        c = s.get('benchmarkChannel')
        if c: rows.append((0, f"{c['name']} · {c.get('subscribersDisplay', '?')} người đăng ký · {c.get('referenceTitle', '')} · style {s['id']}", s))
        for d in [d for d in s.get('darkHorses', []) if d.get('recent_hit_title')]: rows.append((d.get('views') or 0, f"{d['name']} · \"{d.get('recent_hit_title')}\" · {views(d.get('views') or 0)} lượt xem, ghi {str(d.get('checked_at'))[:10]} · {d.get('recent_hit_url', '')} · style {s['id']}", s))
    if q: rows = [r for r in rows if any(w in (r[1] + ' ' + ' '.join(r[2]['bestForEn'])).lower() for w in q)]
    a = sorted((r for r in rows if r[0]), key=lambda r: -r[0]); b = [r for r in rows if not r[0]]
    print(f'Video nhiều lượt xem ({len(a)}):'); [print(' ', r[1]) for r in a[:o.so]]
    print(f'Kênh tham khảo của style ({len(b)}):'); [print(' ', r[1]) for r in b[:o.so]]

def anh(o):
    from PIL import Image, ImageDraw, ImageFont
    m = need(o.id); n = min(len(m), 2 if len(m) < 5 else 3); W, H = 600, 338
    im = Image.new('RGB', (n * (W + 20) + 20, -(-len(m) // n) * (H + 62) + 20), '#F4F1EA'); d = ImageDraw.Draw(im); f = ImageFont.truetype('segoeuib.ttf', 26)
    for i, s in enumerate(m):
        c = Image.open(E/'docs/cards'/f"{s['id']}.webp").convert('RGB'); c.thumbnail((W, H)); x, y = 20 + i % n * (W + 20), 14 + i // n * (H + 62)
        d.text((x, y), f"{i+1}. {s['id']}", fill='#111', font=f); im.paste(c, (x, y + 42))
    out = pathlib.Path(CONFIG['videos'])/'_xem-style.jpg'; im.save(out, quality=90); print('Ảnh:', out)

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); u = p.add_subparsers(dest='lenh', required=True); u.add_parser('nhom'); u.add_parser('danh-sach').add_argument('--phan', type=int, choices=(1, 2, 3))
q = u.add_parser('tim'); q.add_argument('tu', nargs='+'); q.add_argument('--nhom', choices=NHOM); q.add_argument('--so', type=int, default=8)
q = u.add_parser('kenh'); q.add_argument('tu', nargs='*'); q.add_argument('--so', type=int, default=12)
for n in ('xem', 'anh'): u.add_parser(n).add_argument('id', nargs='+')
o = p.parse_args(); globals()[o.lenh.replace('-', '_')](o)
