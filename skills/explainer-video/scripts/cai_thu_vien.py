"""Cài, sửa hoặc nâng bộ dựng hình Explainer Video lên bản đã thử (ban.json): python cai_thu_vien.py
Chạy lại được nhiều lần, phần đã xong thì bỏ qua."""
from kho_goc import *
def chuan_bi(d):
    if not (d/'node_modules/three/package.json').exists(): print('Cài gói Node...', flush=True); chay('npm', 'ci', '--no-audit', '--no-fund', '--loglevel=error', cwd=d, loi='npm không cài được thư viện.')
if __name__ == '__main__': cai(chuan_bi); print('Bộ dựng hình sẵn sàng:', KHO)
