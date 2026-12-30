"""Chia phim dài thành nhiều phần: python phan.py <dự-án> p01=c01:"Tên phần" p02=c14:"Tên phần" ...
Mỗi mục: mã phần = câu bắt đầu : tên. Ghi vào lines.json và tạo các file còn thiếu (chung/, phan/, noi-tiep.md), không đè file đã có.
Chạy lại sau khi thêm bớt câu; sau đó chạy voice.py read."""
from common import *
import shutil
if len(sys.argv) < 3: sys.exit(__doc__)
proj = pathlib.Path(sys.argv[1]); f = proj/'lines.json'; spec = json.loads(f.read_text('utf-8')); L = spec['lines']; ids = [l['id'] for l in L]; starts = {}; names = {}
for a in sys.argv[2:]:
    m = re.fullmatch(r'(p\d{2,3})=([\w-]+)(?::(.+))?', a)
    if not m: sys.exit(f'Sai dạng: {a}. Ví dụ p01=c01:"Mở đầu"')
    if m[2] not in ids: sys.exit(f'Không có câu {m[2]}')
    if m[2] in starts or m[1] in names: sys.exit(f'Trùng phần hoặc câu: {a}')
    starts[m[2]] = m[1]; names[m[1]] = m[3] or m[1]
if ids[0] not in starts: sys.exit(f'Phần đầu phải bắt đầu từ câu {ids[0]}')
order = [starts[i] for i in ids if i in starts]
if order != sorted(order): sys.exit('Mã phần phải tăng dần theo thứ tự câu.')
cur = None
for l in L: cur = starts.get(l['id'], cur); l['phan'] = cur
spec['phan'] = names; f.write_text(json.dumps(spec, ensure_ascii=False, indent=1), 'utf-8')
tpl = SKILL/'assets/phim-dai'; made = []
for src in (tpl/'chung').iterdir():
    dst = proj/'chung'/src.name
    if not dst.exists(): dst.parent.mkdir(exist_ok=True); shutil.copy(src, dst); made.append(dst)
if not (proj/'noi-tiep.md').exists(): shutil.copy(tpl/'noi-tiep.md', proj/'noi-tiep.md'); made.append(proj/'noi-tiep.md')
for p in order:
    dst = proj/'phan'/f'{p}.js'
    if not dst.exists():
        dst.parent.mkdir(exist_ok=True); first = [l['id'] for l in L if l['phan'] == p]
        dst.write_text((tpl/'phan.js').read_text('utf-8').replace('__TEN__', f'{p} · {names[p]} · câu {first[0]} đến {first[-1]}'), 'utf-8'); made.append(dst)
    dst = proj/'phan'/f'{p}.html'
    if not dst.exists(): dst.write_text('\n'.join(f'<section class="canh" data-tu="{l["id"]}"></section>' for l in L if l['phan'] == p) + '\n', 'utf-8'); made.append(dst)
h = proj/'index.html'; s = h.read_text('utf-8')
if 'PHAN:DAU' not in s: print('CHÚ Ý: index.html thiếu dòng <!-- PHAN:DAU --><!-- PHAN:HET --> trong #root nên cảnh của các phần không được ghép vào.')
if re.search(r'<section[^>]*data-tu=', re.sub(r'<!-- PHAN:DAU -->.*?<!-- PHAN:HET -->', '', s, flags=re.S)): print('CHÚ Ý: index.html đã có cảnh riêng. Chuyển các <section> đó sang phan/*.html, nếu không cảnh sẽ chồng nhau.')
for p in order: print(f"{p} {names[p]}: {sum(l['phan'] == p for l in L)} câu")
for m in made: print('Tạo', m)
