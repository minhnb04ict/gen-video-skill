"""Tra cứu 99 phong cách của Lemo-Opuscar. Dữ liệu là tiếng Anh, nên tìm bằng từ khóa tiếng Anh.

  python kho.py nhom                     15 nhóm, số lượng, tên từng phong cách
  python kho.py danh-sach                cả danh mục, mỗi phong cách một dòng: cách nhìn và hợp với gì. Đọc cái này để gợi ý theo nghĩa. Bị cắt bớt thì đọc từng phần: --phan 1, 2, 3
  python kho.py tim fairy tale night     tìm theo chủ đề, cảm xúc (thử vài từ đồng nghĩa)
  python kho.py xem <slug> [...]         hợp với gì, phim mẫu, lưu ý tiếng Việt, đường dẫn STYLE.md
  python kho.py anh <slug> [...]         ghép ảnh mẫu thành một tấm để gửi người dùng (cần mạng lần đầu)
  python kho.py mau <slug>               tải mã nguồn phim mẫu để học kỹ thuật, chỉ sau khi đã duyệt kịch bản"""
from common import *
import argparse, math, subprocess, io
NHOM = {'Edit & Documentary': 'Dựng phim, tài liệu', 'Painting & Illustration': 'Hội họa, minh họa', 'Sketch & Board': 'Vẽ tay, bảng', 'Traditional Crafts': 'Thủ công truyền thống', 'Print & Printmaking': 'In ấn, khắc', 'Graphic & Type': 'Đồ họa, chữ', 'Line Diagrams': 'Sơ đồ nét', 'Cartoons': 'Hoạt hình', 'Games': 'Trò chơi', 'Film & Tape': 'Phim cũ, băng hình', 'Screens & Interfaces': 'Màn hình, giao diện', 'Light & Lines': 'Ánh sáng, đường nét', '3D & Miniature': '3D, thu nhỏ', 'Instruments & Evidence': 'Thiết bị, hồ sơ', 'Data & Maps': 'Dữ liệu, bản đồ'}
NET = {'whiteboard', 'chalkboard', 'pen-plotter'}; TAILIEU = {'city-symphony', 'kino-montage', 'newsreel', 'news-package', 'telestrator', 'visual-investigation', 'countdown', 'caption-news'}
S = sorted((json.loads(f.read_text('utf-8')) for f in (LEMO/'styles').glob('*/style.json') if not f.parent.name.startswith('_')), key=lambda s: s['num'])
if not S: sys.exit(f'Không thấy phong cách nào trong {LEMO}. Chạy cai_thu_vien.py.')
BY = {s['slug']: s for s in S}
def need(ids):
    miss = [i for i in ids if i not in BY]
    if miss: sys.exit('Không có phong cách: ' + ', '.join(miss))
    return [BY[i] for i in ids]
def luuy(s):
    r = []
    if s.get('needs'): r.append('CHƯA DÙNG ĐƯỢC: cần công cụ tạo ảnh AI')
    if s['slug'] in NET: r.append('chữ viết từng nét chưa có dấu tiếng Việt; chỉ dùng khi chữ hiện nguyên khối hoặc phim không có chữ viết tay')
    if s['slug'] in TAILIEU: r.append('có thể cần ảnh, video tư liệu; đọc STYLE.md trước khi hứa')
    if s['slug'] in ('flow-field', 'map-explainer', 'satellite-briefing', 'transit-map'): r.append('hay có bản đồ: áp dụng quy tắc bản đồ Việt Nam')
    return r
def brief(s):
    print(f"{s['slug']}  [{NHOM.get(s['category_en'], s['category_en'])}]\n   {s['en']} · hợp với: {'; '.join(s['uses'])}\n   Phim mẫu: {s['film']} ({s['dur']:.0f}s)")
    for x in luuy(s): print('   LƯU Ý:', x)
def nhom(o):
    print(f'{len(S)} phong cách')
    for k, v in NHOM.items(): m = [s for s in S if s['category_en'] == k]; print(f"{v} · {len(m)}: " + ', '.join(s['slug'] + ('*' if luuy(s) and (s.get('needs') or s['slug'] in NET) else '') for s in m))
    print('* chưa dùng được hoặc hạn chế với tiếng Việt, xem bằng kho.py xem')
ngan = lambda t, n=150: t if len(t) <= n else t[:n].rsplit(' ', 1)[0].rstrip(',;:') + '...'
def nhin(s):   # câu đầu của STYLE.md tả phong cách trông ra sao
    m = re.search(r'^> (.+)', (LEMO/'styles'/s['slug']/'STYLE.md').read_text('utf-8'), re.M); t = re.sub(r'\s*[(\uff08][^()]*[\u4e00-\u9fff][^()]*[)\uff09]', '', m[1]) if m else s['line']
    return ngan(t)
def danh_sach(o):
    d = []
    for k, v in NHOM.items(): d += [(v, f"{s['slug']} | {s['en']}: {nhin(s)} | {'; '.join(s['uses'])}" + ''.join(f' | LƯU Ý: {x}' for x in luuy(s))) for s in S if s['category_en'] == k]
    n = -(-len(d) // 3); d = d[(o.phan - 1) * n:o.phan * n] if o.phan else d; cu = ''
    for g, x in d:
        if g != cu: print('\n## ' + g); cu = g
        print(x)

def tim(o):
    q = [w.lower() for w in ' '.join(o.tu).split()]; hits = []; ess = {s['slug']: ' '.join((LEMO/'styles'/s['slug']/'STYLE.md').read_text('utf-8').split('\n')[:14]) for s in S}
    truong = lambda s: [(' '.join(s['uses']), 4), (s['en'] + ' ' + s['slug'].replace('-', ' ') + ' ' + s['category_en'], 3), (s['line'], 1.5), (ess[s['slug']], 1)]
    co = lambda w, t: re.search(r'\b' + re.escape(w), t.lower()); df = {w: sum(any(co(w, t) for t, _ in truong(s)) for s in S) for w in q}
    for w in q:
        if not df[w]: print(f'(không có "{w}" trong kho, thử từ khác)')
    for s in S:
        sc = sum(max([k for t, k in truong(s) if co(w, t)], default=0) * math.log(1 + len(S) / max(1, df[w])) for w in q)
        if sc: hits.append((sc, s))
    hits.sort(key=lambda h: (-h[0], h[1]['num'])); print(f'{len(hits)} phong cách khớp, hiện {min(len(hits), o.so)}\n')
    for _, s in hits[:o.so]: brief(s)
def xem(o):
    for s in need(o.slug): brief(s); print(f"   {s['line']}\n   Cách dựng: {LEMO/'styles'/s['slug']/'STYLE.md'}\n   Xem phim mẫu: https://lemomo-ai.github.io/lemo-opuscar/styles/{s['slug']}/\n")
def anh(o):
    from PIL import Image, ImageDraw, ImageFont
    m = need(o.slug); n = min(len(m), 2 if len(m) < 5 else 3); W, H = 600, 338; kho = LEMO/'.anh-mau'; kho.mkdir(exist_ok=True)
    im = Image.new('RGB', (n * (W + 20) + 20, -(-len(m) // n) * (H + 62) + 20), '#F4F1EA'); d = ImageDraw.Draw(im); f = ImageFont.truetype('segoeuib.ttf', 26)
    for i, s in enumerate(m):
        x, y = 20 + i % n * (W + 20), 14 + i // n * (H + 62); d.text((x, y), f"{i+1}. {s['en']}", fill='#111', font=f); g = kho/f"{s['slug']}.webp"
        if s['slug'] == 'flow-field': d.text((x + 20, y + 180), 'Không dùng ảnh mẫu: có bản đồ sai chủ quyền', fill='#a00', font=f); continue
        if not g.exists():
            r = subprocess.run(['git', 'show', f"HEAD:docs/readme/cards/{s['slug']}-poster.webp"], cwd=LEMO, capture_output=True)
            if r.returncode or not r.stdout: sys.exit('Không tải được ảnh mẫu. Kiểm tra mạng.')
            g.write_bytes(r.stdout)
        c = Image.open(g).convert('RGB'); c = c.resize((W, round(c.height * W / c.width))).crop((0, 0, W, H)); im.paste(c, (x, y + 42))
    out = pathlib.Path(CONFIG['videos'])/'_xem-phong-cach.jpg'; im.save(out, quality=90); print('Ảnh:', out)
def mau(o):
    s = need([o.slug[0]])[0]; g = s['slug']
    if g == 'flow-field': sys.exit('Mã mẫu của flow-field có đường lưỡi bò, không tải.')
    r = subprocess.run(['git', 'sparse-checkout', 'add', f'/styles/{g}/demo/'], cwd=LEMO, env={**os.environ, 'MSYS_NO_PATHCONV': '1'}, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if not (LEMO/'styles'/g/'demo').is_dir(): sys.exit('Không tải được: ' + r.stderr[-400:])
    if subprocess.run([sys.executable, '-X', 'utf8', str(SKILL/'rules/vietnam-map/va-thu-vien.py'), str(LEMO)]).returncode: sys.exit('Mã mẫu chứa bản đồ sai quy tắc. Xem các dòng ở trên, không dùng những file đó.')
    print('Mã mẫu:', LEMO/'styles'/g/'demo', '\nChỉ học kỹ thuật (nét vẽ, vật liệu, ánh sáng), không lấy lại truyện, cảnh, đạo cụ.')
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); u = p.add_subparsers(dest='lenh', required=True); u.add_parser('nhom'); u.add_parser('danh-sach').add_argument('--phan', type=int, choices=(1, 2, 3))
q = u.add_parser('tim'); q.add_argument('tu', nargs='+'); q.add_argument('--so', type=int, default=8)
for n in ('xem', 'anh', 'mau'): u.add_parser(n).add_argument('slug', nargs='+')
o = p.parse_args(); globals()[o.lenh.replace('-', '_')](o)
