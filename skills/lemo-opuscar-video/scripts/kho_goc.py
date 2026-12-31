"""Tải, nâng cấp và đổi chỗ bộ dựng hình. Giống hệt nhau ở mọi skill. Bản đã thử nằm trong ban.json."""
from common import *
import datetime, shutil, stat, subprocess, time
BAN = json.loads((SKILL/'ban.json').read_text('utf-8')); KHO = pathlib.Path(CONFIG[BAN['khoa']]); GOC = pathlib.Path(CONFIG['videos'])
def chay(*a, cwd=None, loi=''):
    a = [str(x) for x in a]; r = subprocess.run([shutil.which(a[0]) or a[0], *a[1:]], cwd=cwd)
    if r.returncode: sys.exit(loi or f'Lỗi khi chạy: {" ".join(a[:4])}')
def git(d, *a): return subprocess.run(['git', *a], cwd=d, capture_output=True, text=True, encoding='utf-8', errors='replace').stdout.strip() if (d/'.git').exists() else ''
def dung_ban(d): return git(d, 'rev-parse', '-q', '--verify', 'HEAD')   # trống nếu chưa tải xong lần nào
def ngay(d): return git(d, 'show', '-s', '--format=%cI', 'HEAD')
def co(d): return (d/BAN['dau_hieu']).exists()
def do_dang(d): return (d/'.git').exists() and not dung_ban(d) and git(d, 'remote', 'get-url', 'origin') == BAN['repo']   # lần tải trước bị ngắt
def phong_cach(d):
    """(số phong cách đang có, số phong cách của bản này). Không phải kho git thì chỉ đếm số đang có."""
    c = len(list(d.glob('styles/*/STYLE.md'))); return c, sum(bool(re.fullmatch(r'styles/[^/]+/STYLE\.md', x)) for x in git(d, 'ls-tree', '-r', '--name-only', 'HEAD').splitlines()) or (0 if do_dang(d) else c)
def bu(d, bo_qua=()):
    """Lấy lại file bị thiếu do tải dở hoặc lỡ xóa. File người dùng đã sửa thì giữ nguyên. bo_qua: phần skill cố ý gỡ."""
    thieu = [x for x in git(d, '-c', 'core.quotepath=false', 'ls-files', '-d').splitlines() if x and not x.startswith(tuple(bo_qua))] if dung_ban(d) else []
    for i in range(0, len(thieu), 100):
        if not i: print(f'Thiếu {len(thieu)} file, đang lấy lại...', flush=True)
        chay('git', 'checkout', '-q', 'HEAD', '--', *thieu[i:i + 100], cwd=d, loi='DỪNG: chưa lấy lại được file thiếu. Kiểm tra mạng rồi chạy lại.')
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
    dang = do_dang(d)
    if co(d) and not dang: return
    if not dang and d.exists() and any(p.name != '.git' for p in d.iterdir()): sys.exit(f'DỪNG: {d} đã có nhưng không phải bộ dựng hình của skill. Chọn thư mục khác.')
    mang = 'DỪNG: không tải được từ GitHub. Kiểm tra mạng rồi chạy lại.'; print('Tải bộ dựng hình...', flush=True); d.mkdir(parents=True, exist_ok=True)
    if dang:
        print('Lần tải trước bị ngắt giữa chừng, tải tiếp...', flush=True)
        try: (d/'.git/index.lock').unlink(missing_ok=True)
        except OSError: sys.exit(f'DỪNG: một lệnh cài khác đang tải vào {d}. Đợi nó xong rồi chạy lại.')
    if not (d/'.git').exists(): chay('git', 'init', '-q', cwd=d)
    if not git(d, 'remote'): chay('git', 'remote', 'add', 'origin', BAN['repo'], cwd=d)
    if bo: chay('git', 'sparse-checkout', 'set', '--no-cone', '/*', *bo, cwd=d)
    chay('git', 'fetch', '-q', '--depth', '1', *(['--filter=blob:none'] if bo else []), 'origin', BAN['ban'], cwd=d, loi=mang)
    chay('git', '-c', 'advice.detachedHead=false', 'checkout', '-q', '-f', 'FETCH_HEAD', cwd=d, loi=mang)
def cai(chuan_bi, bo=(), bo_qua=()):
    """Cài, rồi đếm phong cách: thiếu thì không coi là xong."""
    _cai(lambda d: (bu(d, bo_qua), chuan_bi(d)), bo); c, t = phong_cach(KHO)
    if c < t: sys.exit(f'DỪNG: mới có {c}/{t} phong cách. Chạy lại lệnh này để tải tiếp.')
    print(f'Phong cách: đủ {c}/{t}, nằm trong {KHO/"styles"}')
def _cai(chuan_bi, bo):
    """Cài mới, sửa bản đang có, hoặc nâng lên bản ghi trong ban.json. Không bao giờ hạ bản. chuan_bi(d): cài gói, áp quy tắc."""
    if do_dang(KHO) or not (co(KHO) and dung_ban(KHO) != BAN['ban']): tai(KHO, bo); chuan_bi(KHO); return
    luc = lambda s: datetime.datetime.fromisoformat(s)
    if not ngay(KHO) or luc(ngay(KHO)) >= luc(BAN['ngay']):
        print(f"CHÚ Ý: bộ dựng hình đang ở bản {dung_ban(KHO)[:8] or 'không rõ'}, skill được thử với {BAN['ban'][:8]}. Giữ nguyên."); chuan_bi(KHO); return
    print(f"Nâng bộ dựng hình từ {dung_ban(KHO)[:8]} lên {BAN['ban'][:8]}..."); moi = KHO.with_name(KHO.name + '-moi')
    if co(moi) and dung_ban(moi) != BAN['ban']: xoa(moi)
    tai(moi, bo); chuan_bi(moi); cu = cat_cu(KHO.name); doi_ten(KHO, cu)
    try: os.rename(moi, KHO)
    except OSError: os.rename(cu, KHO); raise
    print('Bản cũ cất ở', cu)
