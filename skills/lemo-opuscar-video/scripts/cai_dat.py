"""Cài skill này và công cụ nó cần. Viết cho AI (Claude Code, Codex) chạy thay người dùng: không hỏi đáp, chạy lại được, phần đã xong thì bỏ qua.

  python cai_dat.py --kiem-tra                          chỉ xem máy còn thiếu gì, không cài
  python cai_dat.py --cho claude [--thu-muc D:/GenVideo]  cài cho Claude Code
  python cai_dat.py --cho codex  [--thu-muc D:/GenVideo]  cài cho Codex   (--cho ca-hai: cả hai)

Thêm --giong vieneu (gợi ý) hoặc --giong <tên-ngắn> cho bộ giọng khác, xem references/bo-giong-khac.md. Máy chưa có giọng đọc mà không ghi --giong thì script dừng để bạn hỏi người dùng.
Không ghi --thu-muc thì dùng lại nơi đã cài trước đó, hoặc thư mục GenVideo trong thư mục người dùng.
Mã thoát: 0 xong, 1 thiếu công cụ hoặc lỗi, 2 còn phải viết đầu nối cho bộ giọng khác, 3 cần hỏi người dùng chọn giọng đọc. Chạy bằng Python 3.9 trở lên. File này giống hệt nhau ở mọi skill."""
import argparse, json, os, pathlib, re, shutil, subprocess, sys, time
for s in (sys.stdout, sys.stderr): s.reconfigure(encoding='utf-8', errors='replace', line_buffering=True)
SRC = pathlib.Path(__file__).resolve().parents[1]; NHA = pathlib.Path.home()
TEN = re.search(r'^name:\s*([\w-]+)', (SRC/'SKILL.md').read_text('utf-8'), re.M)[1]
NOI = {'claude': pathlib.Path(os.environ.get('CLAUDE_CONFIG_DIR') or NHA/'.claude')/'skills', 'codex': NHA/'.agents/skills'}
CODEX_CU = pathlib.Path(os.environ.get('CODEX_HOME') or NHA/'.codex')/'skills'   # nơi $skill-installer của Codex đặt skill
MAY = {'engine': ('https://github.com/doorlessai/explainer-video.git', 'be559f988bb6f46134d199ba865d2df65f42a708')}
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument('--kiem-tra', action='store_true'); p.add_argument('--cho', choices=['claude', 'codex', 'ca-hai']); p.add_argument('--thu-muc'); p.add_argument('--giong')
o = p.parse_args(); os.environ.update(PYTHONUTF8='1', PYTHONDONTWRITEBYTECODE='1')
def dung(m): sys.exit('DỪNG: ' + m)
def buoc(m): print('\n== ' + m)
def chay(a, loi, **k):
    a = [str(x) for x in a]
    if subprocess.run([shutil.which(a[0]) or a[0], *a[1:]], **k).returncode: dung(loi)
def doc(f):
    try: return json.loads(f.read_text('utf-8-sig'))
    except (OSError, ValueError): return {}
if os.name != 'nt': dung('Bộ cài mới hỗ trợ Windows 10/11.')

# Công cụ vừa cài bằng winget chưa có trong PATH của phiên đang mở: đọc thêm PATH từ registry.
import winreg
for goc, khoa in ((winreg.HKEY_LOCAL_MACHINE, r'SYSTEM\CurrentControlSet\Control\Session Manager\Environment'), (winreg.HKEY_CURRENT_USER, 'Environment')):
    try:
        with winreg.OpenKey(goc, khoa) as k: os.environ['PATH'] += os.pathsep + os.path.expandvars(winreg.QueryValueEx(k, 'Path')[0])
    except OSError: pass

def tim_py():
    """Python 3.12 64-bit để tạo môi trường cho giọng đọc; không có thì uv tự lo."""
    for a in (['py', '-3.12'], [sys.executable], ['python3.12'], ['python'], [os.path.expandvars(r'%LOCALAPPDATA%\Programs\Python\Python312\python.exe')]):
        if not shutil.which(a[0]): continue
        r = subprocess.run([*a, '-c', "import sys,struct;print(sys.executable if sys.version_info[:2]==(3,12) and struct.calcsize('P')==8 else '')"], capture_output=True, text=True, encoding='utf-8', errors='replace')
        if not r.returncode and r.stdout.strip(): return r.stdout.strip()
def kiem():
    thieu = []; co = shutil.which
    if not co('git'): thieu.append('Git.Git')
    ver = subprocess.run([co('node'), '-p', 'process.versions.node'], capture_output=True, text=True).stdout if co('node') else ''
    if not co('npm') or int(ver.split('.')[0] or 0) < 20: thieu.append('OpenJS.NodeJS.LTS')
    if not co('ffmpeg') or not co('ffprobe'): thieu.append('Gyan.FFmpeg')
    pf = [os.environ.get(k) for k in ('PROGRAMFILES', 'PROGRAMFILES(X86)', 'LOCALAPPDATA')]
    if not any((pathlib.Path(g)/x).exists() for g in pf if g for x in ('Google/Chrome/Application/chrome.exe', 'Microsoft/Edge/Application/msedge.exe')): thieu.append('Google.Chrome')
    if not tim_py() and not co('uv'): thieu.append('Python.Python.3.12')
    return thieu

buoc(f'{TEN}: kiểm tra máy'); thieu = kiem()
for t in thieu: print(f'THIẾU  winget install -e --id {t} --accept-source-agreements --accept-package-agreements')
if thieu: dung('Cần cài các công cụ trên. Hỏi người dùng đồng ý, chạy từng lệnh winget, rồi chạy lại lệnh này.')
print('Đủ công cụ.')
if o.giong and o.giong != 'vieneu' and not re.fullmatch(r'[a-z0-9][a-z0-9-]*', o.giong): dung('--giong nhận vieneu hoặc một tên ngắn: chữ thường không dấu, số, gạch ngang.')
if not o.cho and not o.kiem_tra:
    o.cho = 'claude' if os.environ.get('CLAUDECODE') else 'codex' if any(k.startswith('CODEX_') for k in os.environ) else dung('Ghi rõ --cho claude, --cho codex hoặc --cho ca-hai.')
dich = {t: NOI[t]/TEN for t in (['claude', 'codex'] if o.cho in ('ca-hai', None) else [o.cho])}
if 'codex' in dich and (CODEX_CU/TEN).exists() and not (NOI['codex']/TEN).exists(): dich['codex'] = CODEX_CU/TEN   # tránh hai bản cùng tên

# Nơi cài: người dùng chọn, hoặc nơi skill này hay skill khác trong bộ đã dùng.
if o.thu_muc: goc = pathlib.Path(os.path.expandvars(o.thu_muc)).expanduser().resolve()
else:
    cu = [doc(f) for d in [*dich.values(), SRC] for f in [d/'config.json']] + [doc(f) for r in (*NOI.values(), CODEX_CU) if r.is_dir() for f in r.glob('*/config.json')]
    goc = next((pathlib.Path(c['videos']) for c in cu if c.get('videos') and c.get('vieneu') and pathlib.Path(c['videos']).is_dir()), NHA/'GenVideo')
print('Thư mục cài:', goc)
V = goc/'vieneu'; vpy = V/'env/Scripts/python.exe'; co_giong = vpy.exists() and not subprocess.run([str(vpy), '-c', "import importlib.metadata as m,sys;sys.exit(m.version('vieneu')!='3.8.3')"], capture_output=True).returncode

# Giọng đọc: giữ bộ đang dùng; chưa có bộ nào thì để người dùng chọn.
dang = next((c['bo_giong'] for d in dich.values() for c in [doc(d/'config.json')] if c.get('bo_giong') and pathlib.Path(c['bo_giong']).is_dir()), '')
if not dang and not co_giong: dang = next((f.parent.as_posix() for f in goc.glob('bo-giong/*/nghe-thu.wav')), '')   # skill khác trong bộ đã nối
if not o.giong: o.giong = pathlib.Path(dang).name if dang else 'vieneu' if co_giong else None
KHAC = None if o.giong in (None, 'vieneu') else pathlib.Path(dang) if dang and pathlib.Path(dang).name == o.giong else goc/'bo-giong'/o.giong
print('Giọng đọc:', 'chưa có' if not o.giong else f'{o.giong} ({KHAC})' if KHAC else 'VieNeu, ' + ('đã có' if co_giong else 'sẽ cài'))
if not o.giong:
    print("""CẦN HỎI NGƯỜI DÙNG: máy chưa có bộ giọng đọc tiếng Việt.
  - Gợi ý VieNeu: miễn phí, chạy trên máy không cần mạng, 25 giọng Bắc Trung Nam, tải khoảng 1 GB. Đồng ý thì thêm --giong vieneu
  - Muốn bộ khác: hỏi tên, làm theo references/bo-giong-khac.md rồi thêm --giong <tên-ngắn>""")
    sys.exit(0 if o.kiem_tra else 3)
if o.kiem_tra: sys.exit()
goc.mkdir(parents=True, exist_ok=True); trong = shutil.disk_usage(goc).free / 2**30; can = 1 if co_giong else 2 if KHAC else 4
if trong < can: dung(f'Ổ đĩa còn {trong:.1f} GB, cần ít nhất {can} GB.')

buoc('Môi trường Python của skill' if KHAC else 'Giọng đọc VieNeu')
def cai_env(E, req, loi):
    vpy = E/'Scripts/python.exe'; py = tim_py()
    if py: chay([py, '-m', 'venv', E], 'Không tạo được môi trường Python.'); chay([vpy, '-m', 'pip', 'install', '-q', '--disable-pip-version-check', '--only-binary', ':all:', *req], loi)
    else: chay(['uv', 'venv', '-q', '--allow-existing', '--python', '3.12', E], 'Không tạo được môi trường Python.'); chay(['uv', 'pip', 'install', '-q', '--only-binary', ':all:', '--python', vpy, *req], loi)
REQ = SRC/'scripts/vieneu-requirements.txt'
if co_giong: print('Đã có, dùng chung.')
elif KHAC:   # không có VieNeu thì vẫn cần các thư viện xử lý âm thanh và ảnh
    vpy = goc/'cong-cu/env/Scripts/python.exe'
    if vpy.exists() and not subprocess.run([str(vpy), '-c', 'import numpy,scipy,soundfile,PIL'], capture_output=True).returncode: print('Đã có.')
    else: cai_env(goc/'cong-cu/env', re.findall(r'^(?:numpy|scipy|soundfile|pillow)==\S+', REQ.read_text('utf-8'), re.M), 'Không cài được thư viện Python. Kiểm tra mạng rồi chạy lại.')
else: cai_env(V/'env', ['-r', REQ], 'Không cài được VieNeu. Kiểm tra mạng rồi chạy lại.')
if not KHAC: buoc('Mô hình giọng (khoảng 600 MB nếu chưa có)'); chay([vpy, SRC/'scripts/tai_mo_hinh.py'], 'Không tải được mô hình giọng. Kiểm tra mạng rồi chạy lại.', env={**os.environ, 'HF_HOME': str(V/'models'), 'HF_HUB_DISABLE_SYMLINKS_WARNING': '1', 'HF_HUB_DISABLE_TELEMETRY': '1'})

if KHAC and not (KHAC/'ket_noi.py').exists():
    KHAC.mkdir(parents=True, exist_ok=True)
    for f in (SRC/'assets/bo-giong-mau').iterdir(): (KHAC/f.name).write_text(f.read_text('utf-8').replace('__TEN__', o.giong), 'utf-8')
goi = doc(SRC/'config.json'); con = False
if 'engine' in goi:
    buoc('Bộ dựng hình Explainer Video'); E = goc/'explainer-video'; mang = 'Không tải được từ GitHub. Kiểm tra mạng rồi chạy lại.'
    if not (E/'core/runtime/stage.js').exists():
        if E.exists() and any(x.name != '.git' for x in E.iterdir()): dung(f'{E} đã có nhưng không phải bộ dựng hình. Chọn --thu-muc khác.')
        E.mkdir(exist_ok=True); chay(['git', 'init', '-q'], mang, cwd=E); chay(['git', 'fetch', '-q', '--depth', '1', *MAY['engine']], mang, cwd=E); chay(['git', '-c', 'advice.detachedHead=false', 'checkout', '-q', 'FETCH_HEAD'], mang, cwd=E)
    if not (E/'node_modules/three/package.json').exists(): chay(['npm', 'ci', '--no-audit', '--no-fund', '--loglevel=error'], 'npm không cài được thư viện.', cwd=E)
    print('Xong.')

for ai, d in dich.items():
    buoc(f'Đặt skill cho {ai}'); that = pathlib.Path(os.path.realpath(d)); lien_ket = d.exists() and that != pathlib.Path(os.path.realpath(d.parent))/d.name; cu = doc(d/'config.json')
    if that == SRC: print('Skill đang nằm đúng chỗ.')
    elif lien_ket: print(f'{d} là liên kết tới {that}: giữ nguyên bản đó, không chép đè.')
    else:
        if d.exists(): luu = goc/'skill-cu'/f"{TEN}-{ai}-{time.strftime('%Y%m%d%H%M%S')}"; luu.parent.mkdir(exist_ok=True); shutil.move(str(d), str(luu)); print('Bản cũ cất ở', luu)
        d.parent.mkdir(parents=True, exist_ok=True); shutil.copytree(SRC, d, ignore=shutil.ignore_patterns('__pycache__', '*.pyc', '.git'))
    if not lien_ket:   # giữ các mặc định người dùng đã đổi
        c = doc(d/'config.json'); c['defaults'].update({k: v for k, v in cu.get('defaults', {}).items() if k in c['defaults']}); c['bo_giong'] = cu.get('bo_giong', '')
        duong = dict(engine=goc/'explainer-video', lemo=goc/'lemo-opuscar', vieneu=V, python=vpy, videos=goc, ideas=goc/'y-tuong.md'); c.update({k: v.as_posix() for k, v in duong.items() if k in c})
        (d/'config.json').write_text(json.dumps(c, ensure_ascii=False, indent=2) + '\n', 'utf-8')
    if (d/'scripts/cai_thu_vien.py').exists(): buoc('Thư viện phong cách (khoảng 400 MB nếu chưa có)'); chay([vpy, d/'scripts/cai_thu_vien.py'], 'Chưa cài xong thư viện, xem dòng báo ở trên.')
    if KHAC or doc(d/'config.json').get('bo_giong'):
        buoc('Nối giọng đọc')
        if KHAC and 'raise NotImplementedError' in (KHAC/'ket_noi.py').read_text('utf-8'): con = True; continue
        chay([vpy, d/'scripts/voice.py', 'noi', KHAC or 'vieneu'], 'Chưa nối được bộ giọng, xem dòng báo ở trên.')
    buoc(f'Kiểm tra {ai}'); chay([vpy, d/'scripts/check.py'], 'Còn thiếu thành phần, xem các dòng THIẾU ở trên.')
    r = subprocess.run([str(vpy), str(d/'scripts/voice.py'), 'list'], capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode: dung('Bộ giọng chưa đọc được: ' + (r.stderr or r.stdout)[-400:])
    print(f'Có {len(r.stdout.strip().splitlines())} giọng.')
if con:
    print(f"""CÒN MỘT BƯỚC: chưa nối giọng {o.giong}. Cài bộ giọng vào {KHAC}, viết ket_noi.py và ket_noi.json theo references/bo-giong-khac.md, rồi chạy lại đúng lệnh này.""")
    sys.exit(2)
goi_ten = {'claude': f'Claude Code: gõ /{TEN}', 'codex': f'Codex: gõ ${TEN}'}
print('\nCÀI XONG. Mở cuộc trò chuyện mới. ' + ' · '.join(goi_ten[a] for a in dich) + f'\nVideo sẽ nằm trong {goc}. Đừng đổi tên hay di chuyển thư mục này.')
