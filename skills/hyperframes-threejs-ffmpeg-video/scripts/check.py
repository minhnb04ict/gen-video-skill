"""Kiểm tra tài nguyên. Chỉ đọc, không cài gì. Thoát mã 1 nếu thiếu thứ bắt buộc."""
from common import *
import shutil, subprocess
if not CONFIG['python']: sys.exit('CHƯA CÀI: config.json chưa có đường dẫn. Hỏi người dùng rồi chạy scripts/cai_dat.py.')
V = pathlib.Path(CONFIG['vieneu']); bad = 0
def row(name, ok, info=''):
    global bad; bad += not ok; print(('CÓ    ' if ok else 'THIẾU ') + name + (f' · {info}' if info else ''))
sua = 'chạy cai_thu_vien.py'
N = MAY/'node_modules'; D = MAY/'da-cai.txt'; ok = D.is_file() and str(MAY.resolve()) in D.read_text('utf-8').splitlines() and all((N/m/'package.json').is_file() for m in ('hyperframes', 'seek2mp4', 'gsap', 'three'))   # có đường dẫn: đổi chỗ thì phải chạy lại bộ cài
row('Bộ máy HyperFrames, seek2mp4', ok, str(MAY) + ('' if ok else ' ' + sua))
row('Three.js, GSAP, phông chữ cho phim', all((MAY/f).is_file() for f in ('lib/three.js', 'lib/gsap.js', 'phong/fonts.css')), sua + ' nếu thiếu')
row('Không có công cụ bản đồ bị cấm', not list((N/'hyperframes').rglob('bake-basemap*')), sua + ' nếu thiếu')
if BO_GIONG: row('Bộ giọng ' + pathlib.Path(BO_GIONG).name, pathlib.Path(CONFIG['python']).exists() and all((pathlib.Path(BO_GIONG)/f).is_file() for f in ('ket_noi.py', 'ket_noi.json')), BO_GIONG)
else: row('VieNeu', VIENEU_PY.exists() and (V/'models/hub').is_dir(), str(V))
for t in ('git', 'node', 'ffmpeg', 'ffprobe'): row(t, bool(shutil.which(t)), shutil.which(t) or 'mở lại ứng dụng nếu vừa cài xong')
pf = [os.environ.get(k, '') for k in ('PROGRAMFILES', 'PROGRAMFILES(X86)', 'LOCALAPPDATA')]
row('Chrome/Edge', any((pathlib.Path(p)/x).exists() for p in pf if p for x in ('Google/Chrome/Application/chrome.exe', 'Microsoft/Edge/Application/msedge.exe')))
if CONFIG.get('quy_tac'): row('Quy tắc chung', (pathlib.Path(CONFIG['quy_tac'])/'README.md').is_file(), CONFIG['quy_tac'] + ' (đọc README.md trước khi làm)')
print(f"Còn trống: {shutil.disk_usage(CONFIG['videos'] or '.').free/2**30:.0f} GB"); sys.exit(bool(bad))
