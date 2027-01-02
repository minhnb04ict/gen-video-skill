# Lên ý tưởng

## Chưa có ý tưởng
1. Đọc sổ ý tưởng (đường dẫn `ideas` trong config.json) nếu có: ý còn để dành, ý đã loại, video đã làm.
2. Hỏi gọn một lượt, tối đa 3 câu, cho phép bỏ qua: **video cho ai xem**, **để làm gì** (chia sẻ kiến thức, bán hàng, giải trí), **chủ đề thích hoặc muốn tránh**. Họ bỏ qua thì tự chọn và nói đã chọn gì.
3. Đưa **5 ý khác hẳn nhau**, khác cả góc nhìn lẫn kiểu hình, không phải 5 biến thể của một ý:

| | Tên | Câu mở đầu (3 giây) | Nội dung một câu | Style | Dài | Độ khó dựng | Ảnh/clip nên có |
|---|---|---|---|---|---|---|---|

   Tìm style theo `chon-phong-cach.md`, tra bằng `kho.py danh-sach` (id phải có thật) và gửi ảnh mẫu bằng `kho.py anh`. Nói ý bạn chọn và vì sao.
4. Cùng chỉnh: họ chọn một, ghép hai, hoặc xin 5 ý khác. Không lặp lại ý đã loại.
5. Chốt ý rồi viết kịch bản, đi tiếp quy trình chung.

**Nguồn gợi ý khác:**
- Chính kho Explainer Video: `kho.py nhom` để đi qua các nhóm chưa dùng, `kho.py kenh <chủ đề>` để xem đề tài nào đang có người xem, và các công thức mở đầu trong `retention-hooks.md`. Xem `hoi-kho.md`.
- Họ có thư mục ảnh/clip: xem nội dung trước, rồi đề xuất câu chuyện kể được từ chính những hình đó.
- Chủ đề rộng ("tài chính cá nhân"): chẻ thành góc hẹp, mỗi góc trả lời một câu hỏi cụ thể.
- Tin tức, xu hướng: chỉ tìm trên mạng khi họ muốn; ghi nguồn và ngày.
- Đã có video: phần tiếp theo, góc ngược lại, hoặc câu hỏi người xem hay hỏi.

## Đã có ý tưởng
Đưa **3 hướng** cho cùng ý đó: câu mở đầu, mạch kể, style. Ví dụ với "vì sao nên ngủ sớm": (a) theo chân cơ thể qua một đêm, (b) hai người, hai giờ ngủ, bảy ngày sau, (c) đếm ngược 5 điều mất đi sau nửa đêm. Họ chọn rồi mới viết kịch bản.

## Viết kịch bản
- Câu đầu nêu thẳng nghịch lý, con số hoặc hình ảnh lạ. Không chào hỏi.
- Mỗi câu một ý, mỗi ý một hình. Đọc to thấy hụt hơi thì tách.
- Đổi hình mỗi 3,5 đến 5 giây. Kết bằng một điều người xem mang về hoặc làm được.
- 30 giây khoảng 110 đến 130 tiếng.

## Sổ ý tưởng
Khi họ để dành hoặc loại ý, ghi vào sổ (tạo nếu chưa có), không xóa mục cũ:
```markdown
## Để dành
- [2026-12-30] Tên ý · câu mở đầu · style · ghi chú
## Đã loại
- [2026-12-30] Tên ý · lý do nếu có
## Đã làm
- [2026-12-30] Tên ý · dự án ở `video-projects/<tên>`, phim ở `video-final`
```
