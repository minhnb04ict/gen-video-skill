"""Kiểm tra tài nguyên. Chỉ đọc, không cài gì. Thoát mã 1 nếu thiếu thứ bắt buộc."""
from common import *
import shutil, subprocess
if not CONFIG['python']: sys.exit('CHƯA CÀI: config.json chưa có đường dẫn. Hỏi người dùng rồi chạy scripts/cai_dat.py.')
E = pathlib.Path(CONFIG['engine']); V = pathlib.Path(CONFIG['vieneu']); bad = 0
def row(name, ok, info=''):
    global bad; bad += not ok; print(('CÓ    ' if ok else 'THIẾU ') + name + (f' · {info}' if info else ''))
row('Explainer Video', (E/'core/runtime/stage.js').exists(), str(E))
row('Thư viện three', (E/'node_modules/three/package.json').exists(), 'nếu thiếu: chạy npm install trong thư mục engine')
from kho_goc import phong_cach
c, t = phong_cach(E); row('Phong cách', c == t > 0, (f'{c}/{t}' if t else f'mới có {c}, tải dở') + ('' if c == t > 0 else ', chạy cai_thu_vien.py để tải tiếp'))
if BO_GIONG: row('Bộ giọng ' + pathlib.Path(BO_GIONG).name, pathlib.Path(CONFIG['python']).exists() and all((pathlib.Path(BO_GIONG)/f).is_file() for f in ('ket_noi.py', 'ket_noi.json')), BO_GIONG)
else: row('VieNeu', VIENEU_PY.exists() and (V/'models/hub').is_dir(), str(V))
for t in ('node', 'ffmpeg', 'ffprobe'): row(t, bool(shutil.which(t)), shutil.which(t) or 'mở lại ứng dụng nếu vừa cài xong')
pf = [os.environ.get(k, '') for k in ('PROGRAMFILES', 'PROGRAMFILES(X86)', 'LOCALAPPDATA')]
row('Chrome/Edge', any((pathlib.Path(p)/x).exists() for p in pf if p for x in ('Google/Chrome/Application/chrome.exe', 'Microsoft/Edge/Application/msedge.exe')))
for m in ('numpy', 'scipy', 'PIL'):
    try: __import__(m); row('Python ' + m, True)
    except ImportError: row('Python ' + m, False, 'dùng python ghi trong config.json, hoặc cài numpy scipy pillow')
if CONFIG.get('quy_tac'): row('Quy tắc chung', (pathlib.Path(CONFIG['quy_tac'])/'README.md').is_file(), CONFIG['quy_tac'] + ' (đọc README.md trước khi làm)')
print(f"Còn trống: {shutil.disk_usage(CONFIG['videos'] or '.').free/2**30:.0f} GB")
sys.exit(bool(bad))
