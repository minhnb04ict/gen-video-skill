"""Gỡ quy tắc bản đồ cũ khỏi bản Lemo-Opuscar trên máy: python va-thu-vien.py <thư mục thư viện>
Chạy lại sau mỗi lần tải hoặc cập nhật. Chạy nhiều lần không sao. Mã thoát 0 = sạch."""
import pathlib, re, shutil, sys
sys.stdout.reconfigure(encoding='utf-8')
if len(sys.argv) != 2: sys.exit(__doc__)
L = pathlib.Path(sys.argv[1]).resolve(); D = L/'DIRECTOR.md'
if not (D.is_file() and (L/'styles').is_dir() and (L/'core/render').is_dir()): sys.exit(f'{L} không phải thư viện Lemo-Opuscar')
CU = re.compile(r'(?i)九段|十段|南海|钓鱼岛|曾母|西沙|南沙|中沙|三沙|\b(xisha|nansha|zhongsha|sansha|zengmu|diaoyu|huangyan|zangnan)\b|nine-dash|south china sea|admin_0_countries_chn|china[- ]view|bzdt|make_scs|scs\.js|when china is in frame|taiwan and the mainland|national standard map|standard map')
MOI = (pathlib.Path(__file__).parent/'quy-tac-ban-do.md').read_text('utf-8')
s = D.read_text('utf-8'); m = re.search(r'(?ms)^## 13\..*?(?=^## 1[4-9]|\Z)', s)
if not m: sys.exit('Không thấy mục 13 trong DIRECTOR.md: thư viện đã đổi cấu trúc. DỪNG, phải đọc lại và sửa script này.')
than = re.sub(r'(?m)^(#+) ', r'##\1 ', MOI.split('\n', 1)[1])
D.write_text(s[:m.start()] + '## 13. Maps: quy tắc bản đồ Việt Nam\n' + than + s[m.end():], 'utf-8', newline='\n')
xoa = []
for p in [L/'styles/flow-field/demo', L/'styles/flow-field/DEMO.md', L/'styleboard']:   # dữ liệu và bản đồ dựng sẵn có đường lưỡi bò
    if p.is_dir(): shutil.rmtree(p); xoa.append(p.relative_to(L).as_posix())
    elif p.exists(): p.unlink(); xoa.append(p.relative_to(L).as_posix())
sua = 0
for p in [*L.glob('*.md'), *L.glob('styles/**/*.md'), *L.glob('styles/*/style.json'), *L.glob('core/**/*.md')]:
    if p == D or 'node_modules' in p.parts: continue
    t = p.read_text('utf-8'); 
    if p.suffix == '.json': n = re.sub(r'(?i)the south china sea', 'the East Sea', t).replace('南海', '海上')
    else: n = ''.join(d for d in t.splitlines(True) if not CU.search(d))
    if n != t: p.write_text(n, 'utf-8', newline='\n'); sua += 1
con = []
for p in L.rglob('*'):
    if not p.is_file() or p == D or {'.git', 'node_modules', '.venv', 'docs', 'LICENSES'} & set(p.relative_to(L).parts): continue
    if p.suffix.lower() not in {'.md', '.js', '.mjs', '.py', '.json', '.html', '.sh', '.srt', '.txt', '.css', '.svg'} and p.name not in ('CREDITS',): continue
    for i, d in enumerate(p.read_text('utf-8', 'ignore').splitlines(), 1):
        if CU.search(d): con.append(f'{p.relative_to(L).as_posix()}:{i}: {CU.search(d)[0]}')
print(f'Đã thay mục 13. Xóa: {", ".join(xoa) or "không có"}. Sửa thêm {sua} file.')
if con: print('CÒN SÓT, phải xem:\n  ' + '\n  '.join(con[:40])); sys.exit(1)
print('Thư viện sạch.')
