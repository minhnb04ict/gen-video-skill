# Nâng HyperFrames, seek2mp4, GSAP, Three.js

Các bản đã thử nằm trong thư mục `assets/engine/` (`package.json`, `package-lock.json`). Đừng dùng lệnh tự nâng của HyperFrames: bản mới có thể mang theo nội dung bản đồ sai hoặc đổi cách chạy.

1. `npm view hyperframes version`, `npm view seek2mp4 version`. Đọc phần thay đổi, kể lại bằng lời thường, hỏi có nâng không. seek2mp4 không bao giờ dùng bản 0.2.11 trở xuống (có lỗi bảo mật đã sửa).
2. Đồng ý rồi: cất `assets/engine/` cũ sang chỗ khác, sửa số bản trong `package.json`, chạy `npm install --package-lock-only --ignore-scripts` trong một bản sao thư mục đó để có `package-lock.json` mới, chép hai file về.
3. Đóng các cửa sổ đang mở thư mục `hyperframes-video`, chạy `scripts/cai_thu_vien.py`. Script gỡ công cụ bản đồ bị cấm và soát lại; không đạt thì trả bản cũ.
4. `scripts/check.py`, `scripts/thu_phim.py`, rồi xem trước lại một phim đã làm và nhìn ảnh. Hỏng thì chép `assets/engine/` cũ về và chạy lại bước 3.
5. Báo kết quả. Chỉ nâng một thư viện mỗi lần nếu gặp lỗi khó hiểu.
