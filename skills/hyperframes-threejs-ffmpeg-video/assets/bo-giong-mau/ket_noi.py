"""Đầu nối bộ giọng __TEN__ với các skill làm video. Chỉ cần hai hàm dưới đây; hướng dẫn ở references/bo-giong-khac.md của skill.
Chạy bằng python ghi trong ket_noi.json. Nạp mô hình một lần rồi giữ lại, vì doc() được gọi nhiều lần trong một phiên."""

def danh_sach():
    """[(tên giọng, mô tả)]. Tên là chữ người dùng sẽ gọi và ghi vào project.json, vai.json."""
    raise NotImplementedError('Chưa viết danh_sach()')

def doc(text, giong, ra):
    """Đọc text bằng giọng `giong`, ghi file âm thanh vào đường dẫn ra. Định dạng nào FFmpeg đọc được cũng nhận."""
    raise NotImplementedError('Chưa viết doc()')
