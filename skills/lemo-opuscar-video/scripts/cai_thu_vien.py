"""Cài, sửa hoặc nâng thư viện Lemo-Opuscar lên bản đã thử (ban.json): python cai_thu_vien.py
Luôn gỡ quy tắc bản đồ cũ, dùng Chrome có sẵn. Chạy lại được nhiều lần, phần đã xong thì bỏ qua.
Không dùng setup.sh của thư viện để cập nhật: nó đưa quy tắc bản đồ cũ và đường lưỡi bò trở lại."""
from kho_goc import *
BO = ('!/styles/*/demo/', '!/styleboard/', '!/docs/readme/', '!/docs/cover.jpg', '!/styles/*/poster.jpg')
def chuan_bi(d):
    py = d/'.venv/Scripts/python.exe'; chay('git', 'config', 'lemo.managed', 'false', cwd=d)   # để setup.sh của thư viện không tự cập nhật
    chay(sys.executable, '-X', 'utf8', SKILL/'rules/vietnam-map/va-thu-vien.py', d, loi='Chưa gỡ sạch quy tắc bản đồ cũ. Không dùng thư viện cho tới khi sạch.')
    if not all((d/'node_modules'/m/'package.json').exists() for m in ('three', 'playwright-core')):
        print('Cài gói Node...', flush=True); chay('npm', 'ci', '--no-audit', '--no-fund', '--loglevel=error', cwd=d, loi='npm không cài được.')
    if not py.exists():
        print('Tạo môi trường Python...', flush=True)
        if shutil.which('uv'): chay('uv', 'venv', '--quiet', '--python', '3.12', d/'.venv')
        else: chay(sys.executable, '-m', 'venv', d/'.venv')
    if subprocess.run([str(py), '-c', 'import numpy,scipy,soundfile,soxr,PIL,fontTools,numba,brotli'], capture_output=True).returncode:
        print('Cài gói Python...', flush=True); goi = ['-r', d/'requirements.txt', '-r', d/'requirements-music.txt', 'brotli']
        if shutil.which('uv'): chay('uv', 'pip', 'install', '--quiet', '--python', py, *goi)
        else: chay(py, '-m', 'pip', 'install', '-q', '--disable-pip-version-check', *goi)
if __name__ == '__main__':
    for t in ('git', 'npm', 'node'):
        if not shutil.which(t): sys.exit(f'Thiếu {t}. Cài rồi chạy lại.')
    cai(chuan_bi, BO, ('styles/flow-field/', 'styleboard/')); print('Thư viện sẵn sàng:', KHO)
