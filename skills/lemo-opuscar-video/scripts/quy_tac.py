"""Chốt quy tắc: chạy mọi bài kiểm tra. Giống hệt nhau ở mọi skill.
  python quy_tac.py <thư mục phim>   kiểm tra một phim (film.mjs tự gọi trước khi dựng)
  python quy_tac.py --kho            kiểm tra, và sửa nếu biết cách, bộ dựng hình đang dùng
  python quy_tac.py --tao            tạo thư mục quy tắc riêng của người dùng, nối vào các skill cài cạnh nhau
Nguồn: ban-do/ đi kèm skill, và thư mục ghi ở mục quy_tac trong config.json (nếu có). Bài kiểm tra cùng tên thì dùng bản của người dùng.
kiem-*.py nhận thư mục phim, kho-*.py nhận thư mục bộ dựng hình; mã thoát 0 là đạt, khác 0 là không đạt.
Mã thoát 0 đạt, 1 không đạt. Không chạy được một bài cũng tính là không đạt."""
from common import *
import subprocess
RIENG = pathlib.Path(CONFIG['quy_tac']) if CONFIG.get('quy_tac') else None
MAU = '''# Quy tắc chung khi làm video

Đọc bảng này trước khi làm video bằng bất kỳ skill nào. Quy tắc ở đây đứng trên yêu cầu về phong cách. Quy tắc bản đồ Việt Nam đã có sẵn trong từng skill, không cần ghi lại.

| Quy tắc | Khi nào | Đọc |
|---|---|---|

## Thêm quy tắc mới
1. Quy tắc chỉ có chữ: tạo `ten-quy-tac.md` ngay trong thư mục này. Có kèm công cụ: tạo thư mục `ten-quy-tac/`.
2. Thêm một dòng vào bảng trên. Trong file ghi rõ: bắt buộc điều gì, cấm điều gì, vì sao, kiểm tra thế nào.
3. Máy kiểm tra được thì viết thêm `kiem-ten-quy-tac.py` cạnh file quy tắc: nhận thư mục phim, mã thoát 0 là đạt, 1 là không đạt. Mọi skill tự chạy nó trước khi dựng phim. Quy tắc cho cả bộ dựng hình thì viết `kho-ten-quy-tac.py`, nhận thư mục bộ dựng hình.
'''
def tim(mau):
    r = sorted([*RIENG.glob(mau), *RIENG.glob('*/' + mau)]) if RIENG else []
    return r + [f for f in sorted((SKILL/'ban-do').glob(mau)) if f.name not in {x.name for x in r}]
def tao():
    d = pathlib.Path(CONFIG['videos'] or sys.exit('Skill chưa cài xong: config.json chưa có đường dẫn.'))/'quy-tac'; d.mkdir(exist_ok=True)
    if not (d/'README.md').exists(): (d/'README.md').write_text(MAU, 'utf-8', newline='\n')
    for f in SKILL.parent.glob('*/config.json'):
        c = json.loads(f.read_text('utf-8'))
        if c.get('quy_tac') == '' and c.get('videos') == CONFIG['videos']: c['quy_tac'] = d.as_posix(); f.write_text(json.dumps(c, ensure_ascii=False, indent=2) + '\n', 'utf-8'); print('Đã nối', f.parent.name)
    print('Thư mục quy tắc:', d)
def main(a):
    if a == '--tao': return tao()
    if RIENG and not (RIENG/'README.md').is_file(): sys.exit(f'KHÔNG ĐẠT: không thấy thư mục quy tắc {RIENG}. Sửa mục quy_tac trong config.json, đừng bỏ qua.')
    if a == '--kho':
        if not (SKILL/'ban.json').is_file(): return print('Skill này không dùng bộ dựng hình riêng.')
        dich = pathlib.Path(CONFIG[json.loads((SKILL/'ban.json').read_text('utf-8'))['khoa']]); ds = tim('kho-*.py')
    else: dich = pathlib.Path(a).resolve(); ds = tim('kiem-*.py')
    if not dich.is_dir(): sys.exit(f'KHÔNG ĐẠT: không thấy {dich}')
    if not ds: sys.exit('KHÔNG ĐẠT: không tìm thấy bài kiểm tra nào, skill bị thiếu file.')
    hong = []
    for f in ds:
        r = subprocess.run([sys.executable, '-X', 'utf8', str(f), str(dich)], capture_output=True, text=True, encoding='utf-8', errors='replace')
        print(f'[{f.stem}] {(r.stdout + r.stderr).strip()[-3000:]}')
        if r.returncode: hong.append(f.stem)
    if RIENG:   # quy tắc chỉ có chữ: máy không kiểm tra được, phải nói ra
        chu = [m.relative_to(RIENG).as_posix() for m in sorted([*RIENG.glob('*.md'), *RIENG.glob('*/*.md')]) if m.name != 'README.md'
               and not (list(m.parent.glob('kiem-*.py')) if m.parent != RIENG else (RIENG/f'kiem-{m.stem}.py').is_file())]
        if chu: print('TỰ SOÁT, máy không kiểm tra được: ' + ', '.join(chu))
    print('QUY TẮC KHÔNG ĐẠT: ' + ', '.join(hong) if hong else 'QUY TẮC ĐẠT'); sys.exit(bool(hong))
if __name__ == '__main__':
    if len(sys.argv) != 2: sys.exit(__doc__)
    main(sys.argv[1])
