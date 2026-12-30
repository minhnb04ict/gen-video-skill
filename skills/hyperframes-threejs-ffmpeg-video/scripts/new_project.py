"""Tạo thư mục phim: python new_project.py <tên-không-dấu> [--aspect 9:16|16:9|1:1|4:5] [--fps 30|60] [--voice "..."] [--nhac nhe|vui|manh|khong]"""
from common import *
import argparse, shutil
D = CONFIG['defaults']; p = argparse.ArgumentParser(); p.add_argument('name'); p.add_argument('--aspect', default=D['aspect'], choices=['9:16', '16:9', '1:1', '4:5'])
p.add_argument('--fps', type=int, default=D['fps'], choices=[24, 25, 30, 60]); p.add_argument('--voice', default=D['voice']); p.add_argument('--nhac', default=D['nhac'], choices=['nhe', 'vui', 'manh', 'khong'])
a = p.parse_args()
if not re.fullmatch(r'[a-z0-9][a-z0-9-]*', a.name): sys.exit('Tên phim chỉ gồm chữ thường không dấu, số và dấu gạch ngang.')
if not (MAY/'lib/three.js').is_file(): sys.exit('Chưa có bộ máy dựng phim. Chạy scripts/cai_thu_vien.py.')
dst = pathlib.Path(CONFIG['videos'])/a.name
if dst.exists(): sys.exit(f'{dst} đã có. Chọn tên khác, hoặc sửa tiếp phim đó.')
shutil.copytree(SKILL/'assets/starter', dst)
for f in ('gsap.js', 'three.js'): shutil.copy(MAY/'lib'/f, dst/'lib'/f)
if (MAY/'phong').is_dir(): shutil.copytree(MAY/'phong', dst/'fonts'); h = dst/'index.html'; h.write_text(h.read_text('utf-8').replace('<link rel="stylesheet" href="./lib/phim.css">', '<link rel="stylesheet" href="./fonts/fonts.css">\n<link rel="stylesheet" href="./lib/phim.css">'), 'utf-8', newline='\n')
(dst/'project.json').write_text(json.dumps(dict(name=a.name, aspect=a.aspect, fps=a.fps, voice=a.voice, nhac=a.nhac, captions=D['captions']), ensure_ascii=False, indent=1), 'utf-8')
print(dst)
