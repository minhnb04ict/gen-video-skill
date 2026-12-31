"""Kiểm tra tài nguyên. Chỉ đọc, không cài gì. Thoát mã 1 nếu thiếu thứ bắt buộc."""
from common import *
import shutil, subprocess
if not CONFIG['python']: sys.exit('CHƯA CÀI: config.json chưa có đường dẫn. Hỏi người dùng rồi chạy scripts/cai_dat.py.')
V = pathlib.Path(CONFIG['vieneu']); bad = 0
def row(name, ok, info=''):
    global bad; bad += not ok; print(('CÓ    ' if ok else 'THIẾU ') + name + (f' · {info}' if info else ''))
sua = 'chạy cai_thu_vien.py'
row('Thư viện Lemo-Opuscar', (LEMO/'core/render/video.mjs').exists(), str(LEMO) if (LEMO/'core/render/video.mjs').exists() else sua)
from kho_goc import phong_cach
c, t = phong_cach(LEMO); row('Phong cách', c == t > 0, (f'{c}/{t}' if t else f'mới có {c}, tải dở') + ('' if c == t > 0 else f', {sua} để tải tiếp'))
d = LEMO/'DIRECTOR.md'; row('Quy tắc bản đồ Việt Nam trong thư viện', d.exists() and 'quy tắc bản đồ Việt Nam' in d.read_text('utf-8') and not (LEMO/'styles/flow-field/demo').exists(), sua + ' nếu thiếu')
row('Gói Node của thư viện', all((LEMO/'node_modules'/m/'package.json').exists() for m in ('three', 'playwright-core')), sua + ' nếu thiếu')
row('Python của thư viện', LEMO_PY.exists() and not subprocess.run([str(LEMO_PY), '-c', 'import scipy,soundfile,soxr,numba,fontTools,brotli'], capture_output=True).returncode, sua + ' nếu thiếu')
if BO_GIONG: row('Bộ giọng ' + pathlib.Path(BO_GIONG).name, pathlib.Path(CONFIG['python']).exists() and all((pathlib.Path(BO_GIONG)/f).is_file() for f in ('ket_noi.py', 'ket_noi.json')), BO_GIONG)
else: row('VieNeu', VIENEU_PY.exists() and (V/'models/hub').is_dir(), str(V))
for t in ('git', 'node', 'ffmpeg', 'ffprobe'): row(t, bool(shutil.which(t)), shutil.which(t) or 'mở lại ứng dụng nếu vừa cài xong')
pf = [os.environ.get(k, '') for k in ('PROGRAMFILES', 'PROGRAMFILES(X86)', 'LOCALAPPDATA')]
row('Chrome/Edge', any((pathlib.Path(p)/x).exists() for p in pf if p for x in ('Google/Chrome/Application/chrome.exe', 'Microsoft/Edge/Application/msedge.exe')))
if CONFIG.get('quy_tac'): row('Quy tắc chung', (pathlib.Path(CONFIG['quy_tac'])/'README.md').is_file(), CONFIG['quy_tac'] + ' (đọc README.md trước khi làm)')
print(f"Còn trống: {shutil.disk_usage(CONFIG['videos'] or '.').free/2**30:.0f} GB"); sys.exit(bool(bad))
