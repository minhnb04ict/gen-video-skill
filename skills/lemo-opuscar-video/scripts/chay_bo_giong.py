"""Giữ bộ giọng khác chạy nền cho voice.py: nhận từng yêu cầu JSON qua stdin, trả JSON qua stdout. voice.py tự gọi, chỉ dùng thư viện chuẩn."""
import importlib.util, json, os, pathlib, sys, traceback
that = os.fdopen(os.dup(1), 'w', encoding='utf-8'); os.dup2(2, 1); sys.stdout = sys.stderr   # thư viện của bộ giọng có in gì cũng không lẫn vào câu trả lời
d = pathlib.Path(sys.argv[1]); os.chdir(d); sys.path.insert(0, str(d)); mod = None
for dong in sys.stdin:
    try:
        v = json.loads(dong)
        if mod is None: s = importlib.util.spec_from_file_location('ket_noi', d/'ket_noi.py'); mod = importlib.util.module_from_spec(s); s.loader.exec_module(mod)
        if v['viec'] == 'danh_sach': r = [[str(a), str(b)] for a, b in mod.danh_sach()]
        else: mod.doc(v['text'], v['giong'], v['ra']); r = os.path.getsize(v['ra'])
        out = {'ok': r}
    except BaseException as e: out = {'loi': f'{type(e).__name__}: {e}'[:600], 'cho': traceback.format_exc()[-1500:]}
    that.write(json.dumps(out) + '\n'); that.flush()
