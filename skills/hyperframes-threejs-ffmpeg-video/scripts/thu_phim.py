"""Dựng một phim ngắn từ đầu tới cuối để biết skill chạy được: python thu_phim.py [--may hyperframes]
Bài cài thử của người quản lý repo gọi file này. Mã thoát 0 là đạt."""
from common import *
import shutil, subprocess, time
S = SKILL/'scripts'; ten = f"thu-{time.strftime('%H%M%S')}-{os.getpid()}"; P = DU_AN/ten; py = [sys.executable, '-X', 'utf8']
def chay(loi, *a):
    if subprocess.run([str(x) for x in a]).returncode: sys.exit('KHÔNG ĐẠT: ' + loi)
chay('không tạo được phim.', *py, S/'new_project.py', ten)
(P/'nguon-thu.txt').write_text(str(SKILL), 'utf-8')   # bài cài thử tìm lại đúng phim này
(P/'lines.json').write_text(json.dumps({'mode': 'flow', 'lines': [{'id': 'c01', 'text': 'Phim thử cập nhật.', 'gap': 1.5}, {'id': 'c02', 'text': 'Đủ chữ.', 'speak': 'Chữ, giọng và hình đều phải còn đúng.'}]}, ensure_ascii=False), 'utf-8')
chay('không đọc được lời.', *py, S/'voice.py', 'read', P)
chay('không dựng được phim.', shutil.which('node') or 'node', S/'film.mjs', 'preview', P, *sys.argv[1:])
if not list((P/'xem-truoc').glob('*.mp4')): sys.exit('KHÔNG ĐẠT: không thấy file phim.')
print('PHIM THỬ ĐẠT:', P/'xem-truoc')
