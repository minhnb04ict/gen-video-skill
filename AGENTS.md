# Cài skill trong repo này giúp người dùng

Tài liệu cho AI (Claude Code, Codex, Google Antigravity, Gemini CLI). Trả lời người dùng bằng tiếng Việt, lời thường. Chỉ hỗ trợ Windows 10/11.

**Bạn là ứng dụng Gemini, chế độ Nhiệm vụ?** Đừng dùng thư mục `skills/`: nó có file mã và cần máy Windows. Mở `gemini/<tên skill>/SKILL.md` cùng các file `.md` bên cạnh rồi làm theo. Bản đó chỉ có chữ và dùng giọng Gemini TTS. Người dùng muốn lưu thành skill trong Gemini thì tạo skill từ đúng các file đó.

Các bước dưới đây dành cho AI chạy được lệnh trên **máy Windows của người dùng**.

Mỗi thư mục `skills/<tên>` là một skill độc lập; tên và công dụng xem bảng trong `README.md`. Chép riêng thư mục skill là chưa đủ, vì skill cần giọng đọc và bộ dựng hình. `scripts/cai_dat.py` lo cả hai việc.

## Các bước

Gom các câu hỏi ở bước 1, 2 và 4 vào ít lượt nhất có thể.

1. **Chọn skill.** Người dùng nói "tất cả" thì cài mọi thư mục trong `skills/`; nói tên thì chỉ cài skill đó; chưa nói thì đưa bảng cho họ chọn.
2. **Chọn thư mục cài.** Hỏi trong cùng lượt đó: đặt ở đâu, mặc định là `GenVideo` trong thư mục người dùng. Cần khoảng 4 GB trống, tải khoảng 1 GB cho một skill, thêm khoảng 0,5 GB cho mỗi skill nữa. Dự án (`video-projects`) và phim hoàn chỉnh (`video-final`) cũng nằm ở đây. Máy đã cài một skill trong bộ thì bỏ qua câu này: script tự dùng lại chỗ cũ.
3. **Tải repo** vào một thư mục tạm, nếu chưa có: `git clone --depth 1 https://github.com/minhnb04ict/gen-video-skill.git`. Máy chưa có Git thì xin phép rồi chạy `winget install -e --id Git.Git`.
4. **Kiểm tra máy:** `python skills/<tên>/scripts/cai_dat.py --kiem-tra`. Script in sẵn lệnh `winget` cho từng công cụ còn thiếu. Nói cho người dùng biết sẽ cài gì, họ đồng ý mới chạy, rồi kiểm tra lại. Không cần khởi động lại máy giữa chừng.
   Script cũng cho biết máy đã có giọng đọc tiếng Việt chưa. Người dùng đã nêu bộ giọng nào thì **ưu tiên bộ đó**. Chưa nêu và máy chưa có thì **hỏi**, đừng tự cài VieNeu: gợi ý VieNeu (miễn phí, chạy trên máy, 25 giọng, khoảng 1 GB), hoặc họ nói tên bộ khác. Chọn bộ khác thì làm theo `skills/<tên>/references/bo-giong-khac.md`: tìm hiểu, báo giấy phép và chi phí, được đồng ý mới cài và nối.
   Máy chưa có Python (lệnh `python` không chạy hoặc mở Microsoft Store): xin phép cài `winget install -e --id Python.Python.3.12`, rồi dùng `%LOCALAPPDATA%\Programs\Python\Python312\python.exe`.
5. **Cài**, lần lượt từng skill, không chạy song song vì chúng dùng chung giọng đọc:
   ```
   python skills/<tên>/scripts/cai_dat.py --cho claude --giong <bộ giọng> --thu-muc "D:/GenVideo"
   ```
   `--giong` theo lựa chọn của người dùng: `vieneu`, hoặc tên ngắn của bộ khác (khi đó VieNeu không được cài). Mã thoát 3: chưa hỏi giọng đọc. Mã thoát 2: còn phải nối bộ giọng.
   `--cho` theo AI của bạn: `claude`, `codex`, hoặc `gemini` cho Google Antigravity và Gemini CLI. Người dùng muốn dùng ở cả ba thì `tat-ca`. Lần đầu có thể mất hơn 10 phút: chạy nền hoặc đặt thời gian chờ dài, đừng ngắt giữa chừng. Lỡ bị ngắt thì chạy lại đúng lệnh đó, script tải tiếp phần thiếu.
   Mọi phong cách được tải luôn trong bước này. Với `explainer-video` và `lemo-opuscar-video`, script in `Phong cách: đủ ...`; thiếu thì nó dừng và chưa in `CÀI XONG`.
6. **Báo kết quả.** Chỉ nói đã xong khi script in `CÀI XONG` và mã thoát là 0. Nhắc người dùng mở cuộc trò chuyện mới, gõ `/<tên>` trong Claude Code và Antigravity, `$<tên>` trong Codex, hoặc nói "dùng skill <tên>" trong Gemini CLI. Rồi xóa thư mục tạm đã tải ở bước 3.

## Lưu ý

- **Đừng dùng lệnh cài skill có sẵn** (`gemini skills install`, `$skill-installer`, `npx skills add`): chúng chỉ chép thư mục skill, thiếu giọng đọc, bộ dựng hình và phong cách. Lỡ dùng rồi thì vẫn chạy `cai_dat.py` như bước 5, nó cài nốt vào đúng bản đó.
- **Codex, Antigravity, Gemini CLI:** lệnh cài cần mạng và ghi ra ngoài thư mục làm việc, nên xin quyền chạy ngoài sandbox cho riêng lệnh đó.
- **Cập nhật:** tải bản mới của repo rồi chạy lại bước 5, không cần `--thu-muc` hay `--giong`. Mặc định người dùng đã đổi, quy tắc riêng và video được giữ; bản skill cũ nằm trong `old-skills` ở thư mục cài. Bộ dựng hình cũ hơn bản skill cần thì script tự nâng và cất bản cũ vào `old-versions`; mới hơn thì giữ nguyên. Script in `LƯU Ý` có dự án cũ nằm ngoài `video-projects` thì hỏi người dùng, họ đồng ý mới chuyển.
- **Quy tắc:** script soát bộ dựng hình theo quy tắc đi kèm skill (thư mục `rules` trong skill, hiện có bản đồ Việt Nam) và quy tắc riêng của người dùng (thư mục `rules` ở nơi cài, nếu có). Báo `KHÔNG ĐẠT` thì chưa được dùng, đừng bỏ bước này.
- **Thư mục cài** mỗi máy một khác. Lấy từ `config.json` của skill, đừng dùng đường dẫn trong ví dụ.
- **Lỗi:** đọc dòng `DỪNG:` cho người dùng. Đừng tự đổi giọng đọc, sửa phiên bản, hay cài tay từng phần.
- **`lemo-opuscar-video`:** chỉ cài thư viện của nó qua script. Bản gốc có hướng dẫn bản đồ sai chủ quyền Việt Nam, script gỡ phần đó.
- **`hyperframes-threejs-ffmpeg-video`:** cần Node.js 22.19 trở lên. Bộ máy chỉ cài qua script (gói npm khóa bản, gỡ công cụ bản đồ sai). seek2mp4 nên có card NVIDIA; tự thử hỏng thì báo người dùng.

Sửa hoặc thêm skill vào repo: xem `THEM-SKILL.md`.
