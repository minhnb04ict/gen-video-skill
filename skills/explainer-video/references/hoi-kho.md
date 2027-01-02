# Hỏi về kho Explainer Video

Người dùng hỏi để hiểu kho có gì, làm được gì, và để nảy ra ý tưởng. Đây là trò chuyện: trả lời câu hỏi trước, không ép họ vào quy trình, không tạo dự án hay dựng gì khi chưa được yêu cầu.

## Tra ở đâu
Tra trong kho rồi mới trả lời; đừng trả lời theo trí nhớ, vì kho có thể đã cập nhật. `K` là `python $S/scripts/kho.py`, các đường dẫn khác tính từ thư mục engine.

| Họ hỏi | Tra |
|---|---|
| Kho có những gì, có bao nhiêu kiểu | `K nhom` |
| Chủ đề này hợp style nào, có kiểu nào giống... | `K danh-sach`, chọn theo nghĩa như `chon-phong-cach.md`. `K tim` chỉ khớp đúng chữ tiếng Anh |
| Style X là gì, khác Y chỗ nào | `K xem X Y`, `styles/<id>/STYLE.md`, `K anh X Y` |
| Kênh nào làm kiểu này, video nào đông người xem | `K kenh <từ khóa>` |
| Mở đầu sao cho cuốn, biến ý trừu tượng thành hình | `skills/explainer-video/references/retention-hooks.md` |
| Cách kể chuyện, nhịp, máy quay | `skills/explainer-video/references/director-playbook.md` |
| Nhạc, tiếng động | `skills/explainer-video/references/audio-tts-guide.md` (phần giọng đọc thì theo VieNeu, không theo file đó) |
| Ảnh bìa | `skills/explainer-video/references/thumbnails.md`, `docs/thumbnails/` |
| Bản quyền, kiếm tiền, khổ hình, so với công cụ khác | `README.md` phần FAQ, `LICENSE` |
| Làm video từ một repo GitHub, đưa mô hình 3D vào | `core/repo-ingest.mjs`, style `glb-3d-showcase` |
| Vẽ được hiệu ứng này không | `core/runtime/*.js` (grep `export`), `docs/ARCHITECTURE.md` |
| Có gì mới | `docs/CHANGELOG.md` |

Câu hỏi về chính skill này (giọng, SRT, chèn clip) thì tra SKILL.md và các file references bên cạnh.

## Cách trả lời
- Trả lời bằng lời thường, tiếng Việt, dịch nội dung tiếng Anh hoặc Trung trong kho. Giữ nguyên id style để họ gọi tên được.
- Hỏi về hình thì cho xem hình: `K anh` ghép tối đa khoảng 6 ảnh mẫu vào một tấm, rồi gửi file đó. Ảnh mẫu là nội dung demo, nói rõ điều này.
- Đề xuất ít mà rõ: 3 style kèm lý do hữu ích hơn danh sách 15 cái.
- Phân biệt ba điều: kho **có sẵn**, **dựng được nhưng phải viết thêm**, và **không làm được** (người thật, cảnh quay thật, khớp khẩu hình).
- Số lượt xem, người đăng ký là ảnh chụp tại ngày ghi trong kho; nêu ngày đó. Muốn số mới thì hỏi họ có muốn tìm trên mạng không. Kênh tham khảo cho thấy chủ đề có người quan tâm, không bảo đảm video của họ sẽ đông người xem, và chỉ học cách kể chứ không chép nội dung.
- README của kho có lời quảng cáo và liên kết đối tác. Chỉ nêu khi họ hỏi, và nói đó là lời của kho, nhất là chuyện kiếm tiền hay bản quyền.

## Nối sang ý tưởng
Khi câu trả lời gợi ra video làm được, kết bằng 1 đến 3 ý ngắn gắn với điều họ vừa hỏi (câu mở đầu + style), và để họ quyết định đi tiếp hay hỏi thêm. Họ chỉ hỏi cho biết thì thôi, không gợi ý lần nữa. Ý nào họ thích nhưng chưa làm thì ghi vào sổ ý tưởng. Họ chọn làm thì sang `len-y-tuong.md`, phần "Đã có ý tưởng".
