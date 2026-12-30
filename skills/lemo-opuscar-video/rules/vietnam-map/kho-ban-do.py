"""Kiểm tra bộ dựng hình theo quy tắc bản đồ: python kho-ban-do.py <thư mục>
Lemo-Opuscar thì gỡ quy tắc sai của bản gốc rồi kiểm tra (va-thu-vien.py). Bộ khác thì tìm tên và dữ liệu bị cấm. Mã thoát 0 = sạch."""
import pathlib, subprocess, sys
if len(sys.argv) != 2: sys.exit(__doc__)
L = pathlib.Path(sys.argv[1]); D = pathlib.Path(__file__).parent; lemo = (L/'DIRECTOR.md').is_file() and (L/'styles').is_dir()
sys.exit(subprocess.run([sys.executable, '-X', 'utf8', *([D/'va-thu-vien.py'] if lemo else [D/'kiem-ban-do.py', '--kho']), L]).returncode)
