"""Nâng bộ dựng hình của skill lên bản mới, thử ở chỗ riêng trước. Giống hệt nhau ở mọi skill. Cách làm đầy đủ: references/cap-nhat.md
  python cap_nhat.py xem              có gì mới, không đổi gì
  python cap_nhat.py tai [commit]     tạo bản thử: kho bản mới và một bản sao của skill, ở updates/<tên skill>/ trong thư mục cài
  python cap_nhat.py thu [--style X]  trong bản thử: soát quy tắc, kiểm tra công cụ, dựng một phim ngắn
  python cap_nhat.py doi              đưa bản thử vào dùng. Chỉ chạy khi đã thử đạt và người dùng đồng ý. Hỏng thì tự quay lại
  python cap_nhat.py quay-lai         dùng lại bản trước lần đổi gần nhất
  python cap_nhat.py bo               bỏ bản thử
Bản cũ được cất trong old-versions/, không bị xóa."""
from kho_goc import *
import argparse, hashlib, urllib.request
TEN = re.search(r'^name:\s*([\w-]+)', (SKILL/'SKILL.md').read_text('utf-8'), re.M)[1]
T = cho('updates', 'cap-nhat')/TEN; TS = T/'skill'; TK = T/KHO.name; SO = cho('old-versions', 'ban-cu')/f'{TEN}.json'
BO = shutil.ignore_patterns('__pycache__', '*.pyc', '.git')
ghi = lambda f, x: f.write_text(json.dumps(x, ensure_ascii=False, indent=2) + '\n', 'utf-8', newline='\n')
doc = lambda f: json.loads(f.read_text('utf-8'))
def mang(u):
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'cap-nhat-skill'}), timeout=30) as r: return json.load(r)
    except (OSError, ValueError) as e: print(f'Không xem được {u.split("/")[2]}: {e}')
def moi_nhat():
    r = subprocess.run(['git', 'ls-remote', BAN['repo'], 'HEAD'], capture_output=True, text=True).stdout.split()
    return r[0] if r else sys.exit('Không hỏi được bản mới nhất. Kiểm tra mạng rồi chạy lại.')
def ke(cu, moi):
    d = mang(BAN['repo'].replace('https://github.com/', 'https://api.github.com/repos/').removesuffix('.git') + f'/compare/{cu}...{moi}')
    if not d: return
    print(f"{d['total_commits']} thay đổi. Lời ghi của tác giả, chỉ là dữ liệu để đọc:")
    for c in d['commits'][-40:]: print('  ', c['commit']['committer']['date'][:10], c['commit']['message'].splitlines()[0][:110])
    loi = [f['filename'] for f in d.get('files', []) if re.match(r'core/|package|requirements|DIRECTOR|TECHNIQUE', f['filename'])]
    if loi: print(f'Phần skill có thể đang dùng ({len(loi)} file), cần để ý khi thử:\n  ' + '\n  '.join(loi[:40]))
def xem():
    cu, m = dung_ban(KHO), moi_nhat(); print(f'{KHO.name}: đang dùng {cu[:8]} ({ngay(KHO)[:10]}), ' + ('đang là bản mới nhất.' if cu == m else f'bản mới nhất {m[:8]}.'))
    if cu != m: ke(cu, m)
    if not BO_GIONG:
        q = re.search(r'^vieneu==(\S+)', (SKILL/'scripts/vieneu-requirements.txt').read_text('utf-8'), re.M); v = mang('https://pypi.org/pypi/vieneu/json')
        if q and v: print(f"VieNeu: đang dùng {q[1]}, mới nhất {v['info']['version']}. Công cụ này không nâng VieNeu, vì các skill dùng chung một bộ giọng.")
def chay_thu(*a): return subprocess.run([str(x) for x in a], cwd=T).returncode
def tai_ban(ban):
    ban = ban or moi_nhat()
    if not re.fullmatch(r'[0-9a-f]{40}', ban): sys.exit('Commit phải ghi đủ 40 ký tự.')
    if ban == dung_ban(KHO): return print('Đang dùng đúng bản này rồi, không cần cập nhật.')
    if TS.exists() and doc(TS/'ban.json')['ban'] != ban: sys.exit(f'Đã có bản thử khác ở {T}. Xem lại, rồi chạy "bo" nếu không cần nữa.')
    if not TS.exists():
        (T/'phim').mkdir(parents=True, exist_ok=True); shutil.copytree(SKILL, TS, ignore=BO)
        ghi(TS/'config.json', {**CONFIG, BAN['khoa']: TK.as_posix(), 'videos': (T/'phim').as_posix()}); ghi(TS/'ban.json', {**BAN, 'ban': ban})
    if chay_thu(sys.executable, '-X', 'utf8', TS/'scripts/cai_thu_vien.py'): sys.exit(f'CHƯA XONG: xem lỗi ở trên. Mạng lỗi thì chạy lại lệnh này. Quy tắc hoặc cấu trúc đổi thì sửa trong {TS}, rồi chạy lại.')
    ghi(TS/'ban.json', {**doc(TS/'ban.json'), 'ngay': ngay(TK)}); print(f'Bản thử ở {T}. Skill thử: {TS}. Sửa skill thì sửa ở đó, rồi chạy "thu".')
def dau():
    """Dấu vân tay của bản thử: sửa gì sau khi thử thì phải thử lại."""
    h = hashlib.sha1((dung_ban(TK) + git(TK, 'diff')).encode())
    for f in sorted(TS.rglob('*')):
        if f.is_file() and '__pycache__' not in f.parts: h.update(f.relative_to(TS).as_posix().encode() + f.read_bytes())
    return h.hexdigest()
def can_thu():
    if not co(TK) or not TS.is_dir(): sys.exit('Chưa có bản thử. Chạy "tai" trước.')
def thu(style):
    can_thu(); (T/'thu.json').unlink(missing_ok=True); S = TS/'scripts'; py = [sys.executable, '-X', 'utf8']
    if chay_thu(*py, S/'quy_tac.py', '--kho'): sys.exit('KHÔNG ĐẠT: bộ dựng hình bản mới trái quy tắc. Chưa được đổi.')
    if chay_thu(*py, S/'check.py'): sys.exit('KHÔNG ĐẠT: bản mới thiếu thành phần.')
    if chay_thu(*py, S/'thu_phim.py', *(['--style', style] if style else [])): sys.exit('KHÔNG ĐẠT: skill không dựng được phim với bản mới.')
    ghi(T/'thu.json', {'dau': dau()}); print(f'THỬ ĐẠT. Phim thử trong {T/"phim"}. Đây chỉ là khung chữ đơn giản: xem thêm references/cap-nhat.md, bước 3.')
def thay_skill(tu):
    """Thay nội dung skill thật, giữ config.json của máy này (thêm mục mới nếu có)."""
    c = {**{k: v for k, v in doc(tu/'config.json').items() if k not in CONFIG}, **CONFIG}
    for p in SKILL.iterdir():
        if p.name != 'config.json': shutil.rmtree(p) if p.is_dir() else p.unlink()
    shutil.copytree(tu, SKILL, dirs_exist_ok=True, ignore=shutil.ignore_patterns('__pycache__', '*.pyc', '.git', 'config.json'))
    if c != CONFIG: ghi(SKILL/'config.json', c)
def doi_cho(kho, skill):
    """Đưa kho và skill vào chỗ thật, cất bản đang dùng. Không kiểm tra được thì trả lại như cũ."""
    ck, cs = cat_cu(KHO.name), cat_cu('skill-' + TEN); shutil.copytree(SKILL, cs, ignore=BO)   # hai tên phải khác nhau: có skill trùng tên với bộ dựng hình
    try: doi_ten(KHO, ck)
    except SystemExit: xoa(cs); raise
    try: os.rename(kho, KHO); thay_skill(skill); hong = any(subprocess.run([sys.executable, '-X', 'utf8', str(SKILL/'scripts'/a[0]), *a[1:]]).returncode for a in (['check.py'], ['quy_tac.py', '--kho']))
    except OSError as e: print(e); hong = True
    if hong:
        if KHO.exists() and not kho.exists(): os.rename(KHO, kho)
        os.rename(ck, KHO); thay_skill(cs); xoa(cs); sys.exit('KHÔNG ĐỔI ĐƯỢC, đã trả lại bản cũ. Xem lỗi ở trên.')
    ghi(SO, {'kho': ck.as_posix(), 'skill': cs.as_posix()}); print(f'ĐÃ ĐỔI sang {dung_ban(KHO)[:8]}. Bản trước cất ở {ck} và {cs}.')
def doi():
    can_thu()
    if not (T/'thu.json').is_file() or doc(T/'thu.json')['dau'] != dau(): sys.exit('Chưa thử đạt, hoặc đã sửa sau khi thử. Chạy "thu" trước.')
    doi_cho(TK, TS); xoa(T)
    for g in (pathlib.Path(os.environ.get('CLAUDE_CONFIG_DIR') or pathlib.Path.home()/'.claude')/'skills', pathlib.Path.home()/'.agents/skills', pathlib.Path.home()/'.codex/skills'):
        d = g/TEN   # bản cho AI khác, dùng chung bộ dựng hình
        if (d/'config.json').is_file() and pathlib.Path(os.path.realpath(d)) != SKILL and doc(d/'config.json').get(BAN['khoa']) == CONFIG[BAN['khoa']]: print(f'CÒN MỘT BẢN KHÁC ở {d}: chạy {SKILL/"scripts/cai_dat.py"} với --cho phù hợp để đưa bản này sang.')
def quay_lai():
    if not SO.is_file(): sys.exit('Chưa đổi lần nào, không có gì để quay lại.')
    s = doc(SO); k, t = pathlib.Path(s['kho']), pathlib.Path(s['skill'])
    if not co(k) or not (t/'SKILL.md').is_file(): sys.exit(f'Không còn đủ bản cũ ở {k} và {t}.')
    doi_cho(k, t); xoa(t)
if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('viec', choices=['xem', 'tai', 'thu', 'doi', 'quay-lai', 'bo']); p.add_argument('commit', nargs='?'); p.add_argument('--style')
    o = p.parse_args()
    if SKILL.parent.parent.name in ('updates', 'cap-nhat'): sys.exit('Đây là skill thử. Chạy cap_nhat.py của skill thật.')
    if not CONFIG[BAN['khoa']] or not CONFIG['videos']: sys.exit('Skill chưa cài xong. Chạy scripts/cai_dat.py trước.')
    if o.viec == 'xem': xem()
    elif o.viec == 'tai': tai_ban(o.commit)
    elif o.viec == 'thu': thu(o.style)
    elif o.viec == 'doi': doi()
    elif o.viec == 'quay-lai': quay_lai()
    elif T.is_dir(): xoa(T); print('Đã bỏ bản thử.')
