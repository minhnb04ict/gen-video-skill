"""Nhạc và tiếng động riêng của phim. Trả về mảng (số mẫu, 2) ở 48 kHz, hoặc None nếu không có nhạc.
Viết lại cho hợp mạch phim: nhạc cụ theo mục "Sound palette" của STYLE.md. Đừng để nguyên bản mẫu này cho mọi phim."""
import numpy as np
from core.audio import pluck as P
from core.audio.sfx import SR, add

def nhac(dur, tl, ev):
    buf = np.zeros((int(dur * SR) + SR * 4, 2), np.float32); nhip = 0.75
    hop = [['D3', 'A3', 'D4', 'F#4'], ['B2', 'F#3', 'B3', 'D4'], ['G2', 'D3', 'G3', 'B3'], ['A2', 'E3', 'A3', 'C#4']]
    t, i = 0.0, 0
    while t < dur - 2.5:
        h = hop[(i // 8) % 4]; add(buf, P.pluck('nylon_guitar', h[[0, 2, 1, 3, 2, 3, 1, 2][i % 8]], 1.6, vel=.55 if i % 8 else .7), t, 1.0, (-.25, .25)[i % 2]); t += nhip / 2; i += 1
    return buf[:int(dur * SR)]

# Tiếng động tự làm: tên → hàm trả mảng mono. Dùng trong p.ev với type cùng tên.
TIENG = {}
