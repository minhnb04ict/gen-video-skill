# Cài skill trong repo này giúp người dùng

Tài liệu cho AI (Claude Code, Codex). Trả lời người dùng bằng tiếng Việt, lời thường. Chỉ hỗ trợ Windows 10/11.

Mỗi thư mục `skills/<tên>` là một skill độc lập; tên và công dụng xem bảng trong `README.md`. Chép riêng thư mục skill là chưa đủ, vì skill cần giọng đọc và bộ dựng hình. `scripts/cai_dat.py` lo cả hai việc.

## Các bước

Gom các câu hỏi ở bước 1, 2 và 4 vào ít lượt nhất có thể.

1. **Chọn skill.** Người dùng nói "tất cả" thì cài mọi thư mục trong `skills/`; nói tên thì chỉ cài skill đó; chưa nói thì đưa bảng cho họ chọn.
2. **Chọn thư mục cài.** Hỏi trong cùng lượt đó: đặt ở đâu, mặc định là `GenVideo` trong thư mục người dùng. Cần khoảng 4 GB trống, tải khoảng 1 GB cho một skill, thêm khoảng 0,5 GB cho mỗi skill nữa. Dự án (`video-projects`) và phim hoàn chỉnh (`video-final`) cũng nằm ở đây. Máy đã cài một skill trong bộ thì bỏ qua câu này: script tự dùng lại chỗ cũ.
3. **Tải repo** vào một thư mục tạm, nếu chưa có: `git clone --depth 1 https://github.com/minhnb04ict/gen-video-skill.git`. Máy chưa có Git thì xin phép rồi chạy `winget install -e --id Git.Git`.
4. **Kiểm tra máy:** `python skills/<tên>/scripts/cai_dat.py --kiem-tra`. Script in sẵn lệnh `winget` cho từng công cụ còn thiếu. Nói cho người dùng biết sẽ cài gì, họ đồng ý mới chạy, rồi kiểm tra lại. Không cần khởi động lại máy giữa chừng.
   Script cũng cho biết máy đã có giọng đọc tiếng Việt chưa. Chưa có thì **hỏi người dùng**, đừng tự chọn: gợi ý cài VieNeu (miễn phí, chạy trên máy, 25 giọng, khoảng 1 GB), hoặc họ nói tên bộ khác. Chọn bộ khác thì làm theo `skills/<tên>/references/bo-giong-khac.md`: tìm hiểu, báo giấy phép và chi phí, được đồng ý mới cài và nối.
   Máy chưa có Python (lệnh `python` không chạy hoặc mở Microsoft Store): xin phép cài `winget install -e --id Python.Python.3.12`, rồi dùng `%LOCALAPPDATA%\Programs\Python\Python312\python.exe`.
5. **Cài**, lần lượt từng skill, không chạy song song vì chúng dùng chung giọng đọc:
   ```
   python skills/<tên>/scripts/cai_dat.py --cho claude --giong vieneu --thu-muc "D:/GenVideo"
   ```
   Bộ giọng khác: thay `vieneu` bằng tên ngắn của nó. Mã thoát 3: chưa hỏi giọng đọc. Mã thoát 2: còn phải nối bộ giọng.
   `--cho codex` nếu bạn là Codex, `--cho ca-hai` nếu người dùng muốn dùng ở cả hai. Lần đầu có thể mất hơn 10 phút: chạy nền hoặc đặt thời gian chờ dài. Bị ngắt thì chạy lại đúng lệnh đó, phần đã xong được bỏ qua.
6. **Báo kết quả.** Chỉ nói đã xong khi script in `CÀI XONG` và mã thoát là 0. Nhắc người dùng mở cuộc trò chuyện mới, gõ `/<tên>` trong Claude Code hoặc `$<tên>` trong Codex. Rồi xóa thư mục tạm đã tải ở bước 3.

## Lưu ý

- **Codex:** lệnh cài cần mạng và ghi ra ngoài thư mục làm việc, nên xin quyền chạy ngoài sandbox cho riêng lệnh đó.
- **Cập nhật:** tải bản mới của repo rồi chạy lại bước 5, không cần `--thu-muc` hay `--giong`. Mặc định người dùng đã đổi, quy tắc riêng và video được giữ; bản skill cũ nằm trong `old-skills` ở thư mục cài. Bộ dựng hình cũ hơn bản skill cần thì script tự nâng và cất bản cũ vào `old-versions`; mới hơn thì giữ nguyên. Script in `LƯU Ý` có dự án cũ nằm ngoài `video-projects` thì hỏi người dùng, họ đồng ý mới chuyển.
- **Quy tắc:** script soát bộ dựng hình theo quy tắc đi kèm skill (thư mục `rules` trong skill, hiện có bản đồ Việt Nam) và quy tắc riêng của người dùng (thư mục `rules` ở nơi cài, nếu có). Báo `KHÔNG ĐẠT` thì chưa được dùng, đừng bỏ bước này.
- **Thư mục cài** mỗi máy một khác. Lấy từ `config.json` của skill, đừng dùng đường dẫn trong ví dụ.
- **Lỗi:** đọc dòng `DỪNG:` cho người dùng. Đừng tự đổi giọng đọc, sửa phiên bản, hay cài tay từng phần.
- **`lemo-opuscar-video`:** chỉ cài thư viện của nó qua script. Bản gốc có hướng dẫn bản đồ sai chủ quyền Việt Nam, script gỡ phần đó.
- **`hyperframes-threejs-ffmpeg-video`:** cần Node.js 22.19 trở lên. Bộ máy chỉ cài qua script (gói npm khóa bản, gỡ công cụ bản đồ sai). seek2mp4 nên có card NVIDIA; tự thử hỏng thì báo người dùng.

Sửa hoặc thêm skill vào repo: xem `THEM-SKILL.md`.
