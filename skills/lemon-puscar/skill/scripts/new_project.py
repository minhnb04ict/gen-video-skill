"""Tạo thư mục phim: python new_project.py <tên-không-dấu> --style <slug> [--aspect 9:16|16:9] [--voice "..."] [--fps 24] [--grain 2]"""
from common import *
import argparse, shutil
D = CONFIG['defaults']; p = argparse.ArgumentParser(); p.add_argument('name'); p.add_argument('--style', required=True)
p.add_argument('--aspect', default=D['aspect'], choices=['9:16', '16:9']); p.add_argument('--voice', default=D['voice']); p.add_argument('--fps', type=int, default=D['fps']); p.add_argument('--grain', type=float, default=D['grain'])
a = p.parse_args()
if not re.fullmatch(r'[a-z0-9][a-z0-9-]*', a.name): sys.exit('Tên phim chỉ gồm chữ thường không dấu, số và dấu gạch ngang.')
st = LEMO/'styles'/a.style
if a.style.startswith('_') or not (st/'STYLE.md').exists(): sys.exit(f'Không có style "{a.style}". Tìm bằng kho.py.')
if json.loads((st/'style.json').read_text('utf-8')).get('needs'): sys.exit(f'"{a.style}" cần công cụ tạo ảnh AI, skill này chưa hỗ trợ. Chọn style khác.')
dst = pathlib.Path(CONFIG['videos'])/a.name
if dst.exists(): sys.exit(f'{dst} đã có. Chọn tên khác, hoặc sửa tiếp phim đó.')
shutil.copytree(SKILL/'assets/starter', dst); (dst/'style-goc').mkdir(); shutil.copy(st/'STYLE.md', dst/'style-goc/STYLE.md')
(dst/'project.json').write_text(json.dumps(dict(name=a.name, style=a.style, aspect=a.aspect, fps=a.fps, grain=a.grain, voice=a.voice, captions=D['captions']), ensure_ascii=False, indent=1), 'utf-8')
print(dst)
