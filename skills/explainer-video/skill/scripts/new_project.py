"""Tạo thư mục dự án: python new_project.py <tên-không-dấu> --style <id> [--aspect 9:16|16:9] [--voice "..."] [--bgm none|...]"""
from common import *
import argparse, shutil
p = argparse.ArgumentParser(); p.add_argument('name'); p.add_argument('--style', required=True)
D = CONFIG['defaults']; p.add_argument('--aspect', default=D['aspect'], choices=['9:16', '16:9']); p.add_argument('--voice', default=D['voice']); p.add_argument('--bgm', default=D['bgm'])
a = p.parse_args()
if not re.fullmatch(r'[a-z0-9][a-z0-9-]*', a.name): sys.exit('Tên dự án chỉ gồm chữ thường không dấu, số và dấu gạch ngang.')
style = pathlib.Path(CONFIG['engine'])/'styles'/a.style
if not (style/'demo/index.html').exists(): sys.exit(f'Không có style "{a.style}". Xem {CONFIG["engine"]}/styles/INDEX.md')
dst = pathlib.Path(CONFIG['videos'])/a.name
if dst.exists(): sys.exit(f'{dst} đã có. Chọn tên khác, hoặc sửa tiếp dự án đó.')
shutil.copytree(SKILL/'assets/starter', dst)
shutil.copytree(style/'demo', dst/'style-goc'); shutil.copy(style/'STYLE.md', dst/'style-goc/STYLE.md')
(dst/'project.json').write_text(json.dumps(dict(name=a.name, style=a.style, aspect=a.aspect, fps=D['fps'], voice=a.voice, bgm=a.bgm, captions=D['captions']), ensure_ascii=False, indent=1), 'utf-8')
print(dst)
