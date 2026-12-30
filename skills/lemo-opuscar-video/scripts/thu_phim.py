"""Dựng một phim ngắn từ đầu tới cuối để biết skill chạy được: python thu_phim.py [--style <id>]
cap_nhat.py và bài cài thử của người quản lý repo gọi file này. Mã thoát 0 là đạt."""
from common import *
import argparse, shutil, subprocess, time
p = argparse.ArgumentParser(); p.add_argument('--style'); o = p.parse_args()
S = SKILL/'scripts'; KHO = pathlib.Path(CONFIG[json.loads((SKILL/'ban.json').read_text('utf-8'))['khoa']]); ten = f"thu-{time.strftime('%H%M%S')}-{os.getpid()}"; P = DU_AN/ten
def chay(loi, *a):
    if subprocess.run([str(x) for x in a]).returncode: sys.exit('KHÔNG ĐẠT: ' + loi)
def duoc(d):   # style có phim mẫu hoặc thông tin, và không cần công cụ tạo ảnh AI
    return (d/'STYLE.md').is_file() and not d.name.startswith('_') and ((d/'demo/index.html').is_file() or (d/'style.json').is_file() and not json.loads((d/'style.json').read_text('utf-8')).get('needs'))
style = o.style or next(d.name for d in sorted((KHO/'styles').iterdir()) if duoc(d)); py = [sys.executable, '-X', 'utf8']
chay('không tạo được phim.', *py, S/'new_project.py', ten, '--style', style)
(P/'nguon-thu.txt').write_text(str(SKILL), 'utf-8')   # bài cài thử tìm lại đúng phim này
(P/'lines.json').write_text(json.dumps({'mode': 'flow', 'lines': [{'id': 'c01', 'text': 'Phim thử cập nhật.', 'gap': 1.5}, {'id': 'c02', 'text': 'Đủ chữ.', 'speak': 'Chữ, giọng và hình đều phải còn đúng.'}]}, ensure_ascii=False), 'utf-8')
chay('không đọc được lời.', *py, S/'voice.py', 'read', P)
chay('không dựng được phim.', shutil.which('node') or 'node', S/'film.mjs', 'preview', P)
if not list((P/'xem-truoc').glob('*.mp4')): sys.exit('KHÔNG ĐẠT: không thấy file phim.')
print('PHIM THỬ ĐẠT:', P/'xem-truoc')
