# Giọng đọc VieNeu

`python $S/scripts/voice.py list` cho danh sách đầy đủ, gồm giọng clone. Đề xuất 3 đến 4 giọng hợp nội dung:

| Kiểu | Nam Bắc | Nữ Bắc | Nam Nam | Nữ Nam | Miền Trung |
|---|---|---|---|---|---|
| Tự nhiên | Adam bựa (tên hiển thị: Adam giọng Bắc), Hải Đăng, Phạm Tuyên, Xuân Vĩnh, Quốc Tuấn | Trúc Ly, Đoan Trang, Ngọc Huyền | Adam | | Quang Sơn (nam), Ngọc Trân (nữ) |
| Kể chuyện | Thiện Minh, Thiền Tâm Đức, Thanh Bình | Ngọc Linh, Quỳnh Anh | Thái Sơn, Đức Trí | Thục Đoan, Mỹ Duyên, Kim Thanh | |
| Tin tức | Minh Đức | Mai Anh | Minh Triết | Thùy Dung | |

Người dùng gọi "Adam giọng Bắc" thì tên cần truyền là `Adam bựa`.

## Viết để đọc hay
- Ngữ điệu đi theo dấu câu: dấu phẩy để nghỉ, "?" và "!" để đổi giọng. Viết hoa đầu câu, kết câu bằng dấu.
- `text` là chữ trên phụ đề, `speak` là cách đọc. Dùng `speak` cho số, ngày, đơn vị, viết tắt và từ nước ngoài: `"text": "AI tăng 2,5 lần"`, `"speak": "Ây ai tăng hai phẩy năm lần"`. Chưa chắc máy đọc đúng thì nhờ người dùng nghe riêng câu đó.
- Phụ đề tự ngắt theo cụm. `voice.py read` liệt kê các chỗ có thể xé đôi từ ghép ("điện / thoại"); chỗ nào xấu, đặt `|` vào `text`: `"Giọng đọc | tiếng Việt"`. Dấu này không được đọc.
- `gap`: giây nghỉ sau câu (mặc định 0,35), tăng lên trước câu chốt. `voice` trong một mục cho câu đó dùng giọng khác; phim có nhân vật thì dùng `vai`, xem `phan-vai.md`. Ở cấp ngoài cùng: `lead` (nghỉ đầu phim, 0,4) và `tail` (giữ hình cuối, 1,2).

## Từ SRT
Phụ đề giữ nguyên mốc. Các dòng của một câu được gộp để đọc liền, nên trong một câu dài tiếng có thể lệch nhẹ so với từng dòng. Câu dài hơn chỗ trống được đọc nhanh tối đa 1,15 lần; quá mức đó script báo để người dùng chọn: rút lời, nới mốc, hoặc cho phép nhanh hơn bằng `--max-speed`.
Khi SRT thưa thoại (nhiều khoảng lặng), để hình kể tiếp ở những đoạn đó.
