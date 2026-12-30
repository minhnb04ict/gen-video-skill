"""Cài hoặc sửa thư viện Lemo-Opuscar: python cai_thu_vien.py
Ghim đúng bản đã thử, luôn gỡ quy tắc bản đồ cũ, dùng Chrome có sẵn. Chạy lại được nhiều lần, phần đã xong thì bỏ qua.
Không dùng setup.sh của thư viện để cập nhật: nó đưa quy tắc bản đồ cũ và đường lưỡi bò trở lại."""
from common import *
import shutil, subprocess
REPO, BAN = 'https://github.com/lemomo-ai/lemo-opuscar.git', '439b98af08b04400f8fd8a8dd19cd773c0c96532'
def chay(*a, cwd=None, loi=''):
    a = [str(x) for x in a]; r = subprocess.run([shutil.which(a[0]) or a[0], *a[1:]], cwd=cwd)
    if r.returncode: sys.exit(loi or f'Lỗi khi chạy: {" ".join(a[:4])}')
for t in ('git', 'npm', 'node'):
    if not shutil.which(t): sys.exit(f'Thiếu {t}. Cài rồi chạy lại.')
if not (LEMO/'core/render/video.mjs').exists():
    if LEMO.exists() and any(p.name != '.git' for p in LEMO.iterdir()): sys.exit(f'{LEMO} đã có nhưng không phải thư viện Lemo-Opuscar.')
    LEMO.mkdir(parents=True, exist_ok=True); print('Tải thư viện...', flush=True); mang = 'Không tải được từ GitHub. Kiểm tra mạng rồi chạy lại.'
    if not (LEMO/'.git').exists(): chay('git', 'init', '-q', cwd=LEMO)
    chay('git', 'sparse-checkout', 'set', '--no-cone', '/*', '!/styles/*/demo/', '!/styleboard/', '!/docs/readme/', '!/docs/cover.jpg', '!/styles/*/poster.jpg', cwd=LEMO)
    if subprocess.run(['git', 'remote', 'get-url', 'origin'], cwd=LEMO, capture_output=True).returncode: chay('git', 'remote', 'add', 'origin', REPO, cwd=LEMO)
    chay('git', 'fetch', '-q', '--depth', '1', '--filter=blob:none', 'origin', BAN, cwd=LEMO, loi=mang); chay('git', '-c', 'advice.detachedHead=false', 'checkout', '-q', 'FETCH_HEAD', cwd=LEMO, loi=mang)
chay('git', 'config', 'lemo.managed', 'false', cwd=LEMO)   # để setup.sh của thư viện không tự cập nhật
ban = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=LEMO, capture_output=True, text=True).stdout.strip()
if ban != BAN: print(f'CHÚ Ý: thư viện đang ở bản {ban[:8]}, skill được thử với {BAN[:8]}.')
chay(sys.executable, '-X', 'utf8', SKILL/'ban-do/va-thu-vien.py', LEMO, loi='Chưa gỡ sạch quy tắc bản đồ cũ. Không dùng thư viện cho tới khi sạch.')
if not all((LEMO/'node_modules'/m/'package.json').exists() for m in ('three', 'playwright-core')):
    print('Cài gói Node...', flush=True); chay('npm', 'ci', '--no-audit', '--no-fund', '--loglevel=error', cwd=LEMO, loi='npm không cài được.')
if not LEMO_PY.exists():
    print('Tạo môi trường Python...', flush=True)
    if shutil.which('uv'): chay('uv', 'venv', '--quiet', '--python', '3.12', LEMO/'.venv')
    else: chay(sys.executable, '-m', 'venv', LEMO/'.venv')
if subprocess.run([str(LEMO_PY), '-c', 'import numpy,scipy,soundfile,soxr,PIL,fontTools,numba,brotli'], capture_output=True).returncode:
    print('Cài gói Python...', flush=True); goi = ['-r', LEMO/'requirements.txt', '-r', LEMO/'requirements-music.txt', 'brotli']
    if shutil.which('uv'): chay('uv', 'pip', 'install', '--quiet', '--python', LEMO_PY, *goi)
    else: chay(LEMO_PY, '-m', 'pip', 'install', '-q', '--disable-pip-version-check', *goi)
print('Thư viện sẵn sàng:', LEMO)
