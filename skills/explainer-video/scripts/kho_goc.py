"""Tải, nâng cấp và đổi chỗ bộ dựng hình. Giống hệt nhau ở mọi skill. Bản đã thử nằm trong ban.json."""
from common import *
import datetime, shutil, stat, subprocess, time
BAN = json.loads((SKILL/'ban.json').read_text('utf-8')); KHO = pathlib.Path(CONFIG[BAN['khoa']]); GOC = pathlib.Path(CONFIG['videos'])
def chay(*a, cwd=None, loi=''):
    a = [str(x) for x in a]; r = subprocess.run([shutil.which(a[0]) or a[0], *a[1:]], cwd=cwd)
    if r.returncode: sys.exit(loi or f'Lỗi khi chạy: {" ".join(a[:4])}')
def git(d, *a): return subprocess.run(['git', *a], cwd=d, capture_output=True, text=True, encoding='utf-8', errors='replace').stdout.strip() if (d/'.git').exists() else ''
def dung_ban(d): return git(d, 'rev-parse', 'HEAD')
def ngay(d): return git(d, 'show', '-s', '--format=%cI', 'HEAD')
def co(d): return (d/BAN['dau_hieu']).exists()
def xoa(d):
    """Xóa thư mục do skill này tạo; file trong .git là chỉ đọc nên phải mở quyền trước."""
    def mo(f, p, _): os.chmod(p, stat.S_IWRITE); f(p)
    shutil.rmtree(d, onerror=mo)
def cho(moi, cu): return GOC/cu if (GOC/cu).is_dir() else GOC/moi   # máy cài từ bản cũ đã có thư mục tên tiếng Việt thì dùng tiếp
def cat_cu(ten): d = cho('old-versions', 'ban-cu')/f"{ten}-{time.strftime('%Y%m%d%H%M%S')}"; d.parent.mkdir(exist_ok=True); return d
def doi_ten(a, b):
    try: os.rename(a, b)
    except OSError as e: sys.exit(f'DỪNG: không chuyển được {a} ({e.strerror}). Đóng chương trình đang mở thư mục này rồi chạy lại.')
def tai(d, bo=()):
    """Tải đúng bản ghi trong ban.json vào d, nếu d chưa có."""
    if co(d): return
    if d.exists() and any(p.name != '.git' for p in d.iterdir()): sys.exit(f'DỪNG: {d} đã có nhưng không phải bộ dựng hình của skill. Chọn thư mục khác.')
    mang = 'DỪNG: không tải được từ GitHub. Kiểm tra mạng rồi chạy lại.'; print('Tải bộ dựng hình...', flush=True); d.mkdir(parents=True, exist_ok=True)
    if not (d/'.git').exists(): chay('git', 'init', '-q', cwd=d)
    if not git(d, 'remote'): chay('git', 'remote', 'add', 'origin', BAN['repo'], cwd=d)
    if bo: chay('git', 'sparse-checkout', 'set', '--no-cone', '/*', *bo, cwd=d)
    chay('git', 'fetch', '-q', '--depth', '1', *(['--filter=blob:none'] if bo else []), 'origin', BAN['ban'], cwd=d, loi=mang)
    chay('git', '-c', 'advice.detachedHead=false', 'checkout', '-q', 'FETCH_HEAD', cwd=d, loi=mang)
def cai(chuan_bi, bo=()):
    """Cài mới, sửa bản đang có, hoặc nâng lên bản ghi trong ban.json. Không bao giờ hạ bản. chuan_bi(d): cài gói, áp quy tắc."""
    if not (co(KHO) and dung_ban(KHO) != BAN['ban']): tai(KHO, bo); chuan_bi(KHO); return
    luc = lambda s: datetime.datetime.fromisoformat(s)
    if not ngay(KHO) or luc(ngay(KHO)) >= luc(BAN['ngay']):
        print(f"CHÚ Ý: bộ dựng hình đang ở bản {dung_ban(KHO)[:8] or 'không rõ'}, skill được thử với {BAN['ban'][:8]}. Giữ nguyên."); chuan_bi(KHO); return
    print(f"Nâng bộ dựng hình từ {dung_ban(KHO)[:8]} lên {BAN['ban'][:8]}..."); moi = KHO.with_name(KHO.name + '-moi')
    if co(moi) and dung_ban(moi) != BAN['ban']: xoa(moi)
    tai(moi, bo); chuan_bi(moi); cu = cat_cu(KHO.name); doi_ten(KHO, cu)
    try: os.rename(moi, KHO)
    except OSError: os.rename(cu, KHO); raise
    print('Bản cũ cất ở', cu)
