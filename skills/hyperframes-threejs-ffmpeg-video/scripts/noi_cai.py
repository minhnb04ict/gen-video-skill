"""Nơi từng AI tìm skill. Giống hệt nhau ở mọi skill. Dùng cho cai_dat.py, quy_tac.py, cap_nhat.py."""
import os, pathlib
NHA = pathlib.Path.home()
NOI = {'claude': pathlib.Path(os.environ.get('CLAUDE_CONFIG_DIR') or NHA/'.claude')/'skills',
       'codex': NHA/'.agents/skills',           # nơi dùng chung: Codex, Gemini CLI, Antigravity
       'gemini': NHA/'.gemini/config/skills'}   # Antigravity: ứng dụng, IDE và CLI
# Nơi AI cũng đọc, nhưng bộ cài không tự đặt vào: lệnh cài skill của Codex, Gemini CLI và các bản Antigravity cũ để ở đây.
NOI_KHAC = [pathlib.Path(os.environ.get('CODEX_HOME') or NHA/'.codex')/'skills', NHA/'.gemini/skills', NHA/'.gemini/antigravity-cli/skills', NHA/'.gemini/antigravity/skills']
MOI_NOI = [*NOI.values(), *NOI_KHAC]
