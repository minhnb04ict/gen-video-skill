"""Cài hoặc sửa bộ máy dựng phim (HyperFrames, seek2mp4, GSAP, Three.js) đúng bản đã thử, ghi trong assets/engine/: python cai_thu_vien.py
Chạy lại được nhiều lần, phần đã xong thì bỏ qua. Không cập nhật bằng lệnh của HyperFrames: bản mới chưa được thử với skill."""
from common import *
import hashlib, shutil, subprocess, time
G = SKILL/'assets/engine'; TEN = ('package.json', 'package-lock.json', 'three-gop.js'); DAU = MAY/'da-cai.txt'
def chay(*a, loi, lan=1, **k):
    a = [str(x) for x in a]
    for i in range(lan):   # Windows hay khóa file vài giây sau khi chương trình vừa đóng
        r = subprocess.run([shutil.which(a[0]) or a[0], *a[1:]], cwd=MAY, env={**os.environ, 'HYPERFRAMES_NO_TELEMETRY': '1', 'DO_NOT_TRACK': '1'}, **k)
        if not r.returncode or i + 1 == lan: break
        print('Chưa được, thử lại sau 10 giây...', flush=True); time.sleep(10)
    if r.returncode: print((r.stdout or '')[-1500:] if k.get('capture_output') else ''); sys.exit(loi)
for t in ('node', 'npm', 'ffmpeg'):
    if not shutil.which(t): sys.exit(f'Thiếu {t}. Cài rồi chạy lại.')
v = subprocess.run(['node', '-v'], capture_output=True, text=True).stdout.strip().lstrip('v').split('.')
if tuple(map(int, v[:2])) < (22, 19): sys.exit(f'Node.js đang là {".".join(v)}, bộ máy này cần 22.19 trở lên. Cập nhật: winget install -e --id OpenJS.NodeJS.LTS')
if MAY.exists() and any(MAY.iterdir()) and not (MAY/'package.json').is_file(): sys.exit(f'DỪNG: {MAY} đã có nhưng không phải bộ máy của skill. Chọn thư mục khác.')
ban = hashlib.sha1(b''.join((G/t).read_bytes().replace(b'\r\n', b'\n') for t in TEN)).hexdigest(); N = MAY/'node_modules'; MAY.mkdir(parents=True, exist_ok=True); (MAY/'lib').mkdir(exist_ok=True)
dau = DAU.read_text('utf-8').splitlines() if DAU.is_file() else []; xong = dau[:1] == [ban]
cho = str(MAY.resolve()); dung_cho = xong and dau[1:2] == [cho]   # seek2mp4 nhớ kết quả tự thử theo đường dẫn: đổi tên, đổi chỗ thì phải thử lại
if not xong or not all((N/m/'package.json').is_file() for m in ('hyperframes', 'seek2mp4', 'gsap', 'three', 'electron')):
    DAU.unlink(missing_ok=True); [shutil.copy(G/t, MAY/t) for t in TEN]; print('Tải bộ máy dựng phim, khoảng 170 MB...', flush=True)
    chay('npm', 'ci', '--ignore-scripts', '--no-audit', '--no-fund', '--loglevel=error', lan=3, loi='npm không cài được. Kiểm tra mạng; báo EBUSY thì đóng cửa sổ lệnh đang mở thư mục hyperframes-video, rồi chạy lại.')
# Công cụ nền vệ tinh của HyperFrames không có Hoàng Sa, Trường Sa theo quy tắc: gỡ hẳn.
for p in (N/'hyperframes').rglob('bake-basemap*'): p.unlink()
for f in sorted((SKILL/'rules').rglob('kho-*.py')):
    for m in ('hyperframes', 'seek2mp4'): chay(sys.executable, '-X', 'utf8', f, N/m, loi='DỪNG: bộ máy trái quy tắc trong rules/. Đừng dùng cho tới khi sạch.', capture_output=True, text=True, encoding='utf-8')
if not (MAY/'lib/three.js').is_file() or not xong:
    chay('node', N/'esbuild/bin/esbuild', 'three-gop.js', '--bundle', '--format=iife', '--global-name=THREE', '--minify', '--log-level=error', '--outfile=lib/three.js', loi='Không gộp được Three.js.')
    (MAY/'lib/gsap.js').write_text('\n;'.join(re.sub(r'//# sourceMappingURL.*', '', (N/f'gsap/dist/{p}.min.js').read_text('utf-8')) for p in ('gsap', 'SplitText', 'DrawSVGPlugin', 'MorphSVGPlugin', 'MotionPathPlugin', 'CustomEase')), 'utf-8')
if not (MAY/'phong/fonts.css').is_file():
    tam = MAY/'tam-phong'; tam.mkdir(exist_ok=True); chay(sys.executable, '-X', 'utf8', SKILL/'scripts/phong.py', 'tai', tam, 'Be Vietnam Pro:400,600,800', loi='Không tải được phông chữ. Kiểm tra mạng rồi chạy lại.')
    shutil.rmtree(MAY/'phong', ignore_errors=True); shutil.move(tam/'fonts', MAY/'phong'); shutil.rmtree(tam)
if not dung_cho:
    print('Thư mục đã đổi chỗ, cho seek2mp4 tự thử lại...' if xong else 'Tải trình dựng của seek2mp4 (khoảng 160 MB) và tự thử...', flush=True); chay('node', N/'seek2mp4/dist/cli.js', 'setup', '--json', loi='seek2mp4 không qua được bài tự thử trên máy này. Báo cho người dùng; vẫn dựng được bằng HyperFrames, chậm hơn.', capture_output=True, text=True, encoding='utf-8')
    DAU.write_text(ban + '\n' + cho, 'utf-8')
print('Bộ máy sẵn sàng:', MAY)
