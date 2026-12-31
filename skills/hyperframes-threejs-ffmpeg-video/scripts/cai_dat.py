"""Cài skill này và công cụ nó cần. Viết cho AI (Claude Code, Codex, Google Antigravity, Gemini CLI) chạy thay người dùng: không hỏi đáp, chạy lại được, phần đã xong thì bỏ qua.

  python cai_dat.py --kiem-tra                          chỉ xem máy còn thiếu gì, không cài
  python cai_dat.py --cho claude [--thu-muc D:/GenVideo]  cài cho Claude Code
  python cai_dat.py --cho codex  [--thu-muc D:/GenVideo]  cài cho Codex
  python cai_dat.py --cho gemini [--thu-muc D:/GenVideo]  cài cho Google Antigravity và Gemini CLI
  (--cho tat-ca: cả ba. --cho ca-hai: Claude Code và Codex)

Skill này đã có sẵn cho AI khác trên máy thì bản đó cũng được cập nhật cùng lúc, để các AI không dùng hai bản khác nhau.

Thêm --giong vieneu (gợi ý) hoặc --giong <tên-ngắn> cho bộ giọng khác, xem references/bo-giong-khac.md. Máy chưa có giọng đọc mà không ghi --giong thì script dừng để bạn hỏi người dùng.
Không ghi --thu-muc thì dùng lại nơi đã cài trước đó, hoặc thư mục GenVideo trong thư mục người dùng.
Mã thoát: 0 xong, 1 thiếu công cụ hoặc lỗi, 2 còn phải viết đầu nối cho bộ giọng khác, 3 cần hỏi người dùng chọn giọng đọc. Chạy bằng Python 3.9 trở lên. File này giống hệt nhau ở mọi skill."""
import argparse, json, os, pathlib, re, shutil, subprocess, sys, time
sys.dont_write_bytecode = True
from noi_cai import MOI_NOI, NHA, NOI
for s in (sys.stdout, sys.stderr): s.reconfigure(encoding='utf-8', errors='replace', line_buffering=True)
SRC = pathlib.Path(__file__).resolve().parents[1]
TEN = re.search(r'^name:\s*([\w-]+)', (SRC/'SKILL.md').read_text('utf-8'), re.M)[1]
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument('--kiem-tra', action='store_true'); p.add_argument('--cho', choices=['claude', 'codex', 'gemini', 'ca-hai', 'tat-ca']); p.add_argument('--thu-muc'); p.add_argument('--giong')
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
    can = str(doc(SRC/'goi.json').get('node', '20'))   # bản Node.js thấp nhất skill này chạy được
    if not co('npm') or [int(x) for x in re.findall(r'\d+', ver)[:2]] < [int(x) for x in can.split('.')]: thieu.append('OpenJS.NodeJS.LTS')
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
    o.cho = 'claude' if os.environ.get('CLAUDECODE') else 'gemini' if any(k.startswith(('GEMINI_CLI', 'ANTIGRAVITY')) for k in os.environ) else 'codex' if any(k.startswith('CODEX_') for k in os.environ) else dung('Ghi rõ --cho claude, --cho codex, --cho gemini hoặc --cho tat-ca.')
dich = {t: NOI[t]/TEN for t in {'ca-hai': ['claude', 'codex'], 'tat-ca': [*NOI], None: [*NOI]}.get(o.cho, [o.cho])}
if o.cho == 'gemini' and shutil.which('gemini'): dich['gemini-cli'] = NOI['codex']/TEN   # Gemini CLI không đọc thư mục của Antigravity, chỉ đọc nơi dùng chung với Codex
cu_codex = MOI_NOI[len(NOI)]/TEN   # nơi $skill-installer của Codex đặt skill
if 'codex' in dich and cu_codex.exists() and not dich['codex'].exists(): dich['codex'] = cu_codex   # tránh hai bản cùng tên
for r in MOI_NOI:   # bản đã có ở AI khác: cập nhật luôn
    if (r/TEN/'SKILL.md').is_file() and os.path.realpath(r/TEN) not in {os.path.realpath(d) for d in dich.values()}: dich[f'bản đã có ở {r}'] = r/TEN

# Nơi cài: người dùng chọn, hoặc nơi skill này hay skill khác trong bộ đã dùng.
if o.thu_muc: goc = pathlib.Path(os.path.expandvars(o.thu_muc)).expanduser().resolve()
else:
    cu = [doc(f) for d in [*dich.values(), SRC, *(r/TEN for r in MOI_NOI)] for f in [d/'config.json']] + [doc(f) for r in MOI_NOI if r.is_dir() for f in r.glob('*/config.json')]
    goc = next((pathlib.Path(c['videos']) for c in cu if c.get('videos') and c.get('vieneu') and pathlib.Path(c['videos']).is_dir()), NHA/'GenVideo')
print('Thư mục cài:', goc)
def cho(moi, cu): return goc/cu if (goc/cu).is_dir() else goc/moi   # máy cài từ bản cũ đã có thư mục tên tiếng Việt thì dùng tiếp
CAN = re.search(r'^vieneu==(\S+)', (SRC/'scripts/vieneu-requirements.txt').read_text('utf-8'), re.M)[1]   # bản giọng skill cần
V = goc/'vieneu'; vpy = V/'env/Scripts/python.exe'; co_giong = vpy.exists() and not subprocess.run([str(vpy), '-c', "import importlib.metadata as m,sys;sys.exit(m.version('vieneu')!=sys.argv[1])", CAN], capture_output=True).returncode

# Giọng đọc: giữ bộ đang dùng; chưa có bộ nào thì để người dùng chọn.
dang = next((c['bo_giong'] for d in dich.values() for c in [doc(d/'config.json')] if c.get('bo_giong') and pathlib.Path(c['bo_giong']).is_dir()), '')
if not dang and not co_giong: dang = next((f.parent.as_posix() for f in cho('voices', 'bo-giong').glob('*/nghe-thu.wav')), '')   # skill khác trong bộ đã nối
if not o.giong: o.giong = pathlib.Path(dang).name if dang else 'vieneu' if co_giong else None
KHAC = None if o.giong in (None, 'vieneu') else pathlib.Path(dang) if dang and pathlib.Path(dang).name == o.giong else cho('voices', 'bo-giong')/o.giong
print('Giọng đọc:', 'chưa có' if not o.giong else f'{o.giong} ({KHAC})' if KHAC else 'VieNeu, ' + ('đã có' if co_giong else 'sẽ cài'))
if not o.giong:
    print("""CẦN HỎI NGƯỜI DÙNG: máy chưa có bộ giọng đọc tiếng Việt.
  Người dùng đã nêu bộ giọng nào thì dùng bộ đó. Chưa nêu thì hỏi, đừng tự chọn VieNeu.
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
    vpy = cho('tools', 'cong-cu')/'env/Scripts/python.exe'
    if vpy.exists() and not subprocess.run([str(vpy), '-c', 'import numpy,scipy,soundfile,PIL'], capture_output=True).returncode: print('Đã có.')
    else: cai_env(cho('tools', 'cong-cu')/'env', re.findall(r'^(?:numpy|scipy|soundfile|pillow)==\S+', REQ.read_text('utf-8'), re.M), 'Không cài được thư viện Python. Kiểm tra mạng rồi chạy lại.')
else: cai_env(V/'env', ['-r', REQ], 'Không cài được VieNeu. Kiểm tra mạng rồi chạy lại.')
if not KHAC: buoc('Mô hình giọng (khoảng 600 MB nếu chưa có)'); chay([vpy, SRC/'scripts/tai_mo_hinh.py'], 'Không tải được mô hình giọng. Kiểm tra mạng rồi chạy lại.', env={**os.environ, 'HF_HOME': str(V/'models'), 'HF_HUB_DISABLE_SYMLINKS_WARNING': '1', 'HF_HUB_DISABLE_TELEMETRY': '1'})

if KHAC and not (KHAC/'ket_noi.py').exists():
    KHAC.mkdir(parents=True, exist_ok=True)
    for f in (SRC/'assets/voice-template').iterdir(): (KHAC/f.name).write_text(f.read_text('utf-8').replace('__TEN__', o.giong), 'utf-8')
# Quy tắc riêng của người dùng nằm ở rules. Bản cũ đặt tên là quy-tac: đổi tên, rồi sửa đường dẫn ở mọi skill đang trỏ tới.
luat, luat_cu = goc/'rules', goc/'quy-tac'
if (luat_cu/'README.md').is_file() and not luat.exists():
    try: luat_cu.rename(luat); print(f'Đã đổi tên {luat_cu} thành {luat}, nội dung giữ nguyên.')
    except OSError: luat = luat_cu; print(f'LƯU Ý: {luat_cu} đang được mở nên chưa đổi tên được, vẫn dùng tên cũ.')
    else:
        for f in {pathlib.Path(os.path.realpath(f)) for r in MOI_NOI if r.is_dir() for f in r.glob('*/config.json')}:
            c = doc(f)
            if isinstance(c, dict) and c.get('quy_tac') and pathlib.Path(c['quy_tac']) == luat_cu: c['quy_tac'] = luat.as_posix(); f.write_text(json.dumps(c, ensure_ascii=False, indent=2) + '\n', 'utf-8')
con = False
for ai, d in dich.items():
    buoc(f'Đặt skill cho {ai}'); that = pathlib.Path(os.path.realpath(d)); lien_ket = d.exists() and that != pathlib.Path(os.path.realpath(d.parent))/d.name; cu = doc(d/'config.json')
    if that == SRC: print('Skill đang nằm đúng chỗ.')
    elif lien_ket: print(f'{d} là liên kết tới {that}: giữ nguyên bản đó, không chép đè.')
    else:
        if d.exists(): luu = cho('old-skills', 'skill-cu')/f"{TEN}-{d.parents[1].name.strip('.')}-{time.strftime('%Y%m%d%H%M%S')}"; luu.parent.mkdir(exist_ok=True); shutil.move(str(d), str(luu)); print('Bản cũ cất ở', luu)
        d.parent.mkdir(parents=True, exist_ok=True); shutil.copytree(SRC, d, ignore=shutil.ignore_patterns('__pycache__', '*.pyc', '.git'))
    if not cu.get('videos'): cu = next((x for r in MOI_NOI for x in [doc(r/TEN/'config.json')] if x.get('videos')), cu)   # AI mới: theo mặc định đã chọn ở AI kia
    if not lien_ket:   # giữ các mặc định người dùng đã đổi
        c = doc(d/'config.json'); c.setdefault('defaults', {}).update({k: v for k, v in cu.get('defaults', {}).items() if k in c['defaults']}); c['bo_giong'] = cu.get('bo_giong', ''); b = doc(d/'ban.json')
        duong = dict(vieneu=V, python=vpy, videos=goc, ideas=goc/'y-tuong.md'); c.update({k: v.as_posix() for k, v in duong.items() if k in c})
        if b: c[b['khoa']] = (goc/b['repo'].rsplit('/', 1)[-1].removesuffix('.git')).as_posix()   # bộ dựng hình nằm trong thư mục mang tên repo của nó
        if 'quy_tac' in c: c['quy_tac'] = luat.as_posix() if (luat/'README.md').is_file() else cu.get('quy_tac', '')   # quy tắc riêng của người dùng, không có thì để trống
        (d/'config.json').write_text(json.dumps(c, ensure_ascii=False, indent=2) + '\n', 'utf-8')
    if (d/'scripts/cai_thu_vien.py').exists(): buoc('Bộ dựng hình (khoảng 400 MB nếu chưa có)'); chay([vpy, '-X', 'utf8', d/'scripts/cai_thu_vien.py'], 'Chưa cài xong bộ dựng hình, xem dòng báo ở trên.')
    if (d/'scripts/quy_tac.py').exists(): buoc('Soát quy tắc'); chay([vpy, '-X', 'utf8', d/'scripts/quy_tac.py', '--kho'], 'Bộ dựng hình chưa theo đúng quy tắc, xem dòng báo ở trên. Đừng dùng cho tới khi sửa xong.')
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
goi_ten = {'claude': f'Claude Code: gõ /{TEN}', 'codex': f'Codex: gõ ${TEN}', 'gemini': f'Google Antigravity: gõ /{TEN}. Gemini CLI: nói "dùng skill {TEN}"'}
cu_goc = [p.parent.name for p in goc.glob('*/project.json')]   # bản skill cũ để phim ngay trong thư mục cài
if cu_goc: print(f'\nLƯU Ý: dự án làm từ bản cũ còn nằm ngoài video-projects: {", ".join(cu_goc)}. Vẫn sửa và xuất được. Hỏi người dùng có muốn chuyển vào {goc/"video-projects"} không; phim đã xuất trước đây nằm trong thư mục xuat của từng dự án.')
print('\nCÀI XONG. Mở cuộc trò chuyện mới. ' + ' · '.join(goi_ten[a] for a in dich if a in goi_ten) + f'\nDự án nằm trong {goc/"video-projects"}, phim xuất xong nằm trong {goc/"video-final"}. Đừng đổi tên hay di chuyển {goc}.')
