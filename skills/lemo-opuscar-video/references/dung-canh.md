# Dựng cảnh

## Trang phim
`index.html` gọi `moPhim(async p => t => { ... })` trong `lib/phim.js`. Hàm trong cùng vẽ khung hình tại giây `t`, được gọi theo thứ tự bất kỳ, nên **hình chỉ phụ thuộc `t`**: không `Math.random()`, không `Date.now()`, không nhớ khung trước. Ngẫu nhiên thì `mulberry(seed)`, rung nhẹ thì `vnoise(t)` từ `/core/lib.js` (còn có `seg ss eio eo back spring track`).

| Có sẵn | Dùng để |
|---|---|
| `p.ctx, p.W, p.H, p.safe` | canvas 1080x1920 hoặc 1920x1080, vùng an toàn |
| `p.canh(t)` | câu đang chiếu: `{line, s, u, i, noi}`; `s` giây trong cảnh, `u` 0..1, `noi` ai đang nói |
| `p.line('c03')`, `p.tl.captions` | mốc thật của giọng. Gắn chuyển động vào đây, không gõ cứng khi còn có thể đổi lời |
| `p.chu(text, {x, y, size, family, weight, color, align, maxW, alpha, id})` | chữ trên hình: tự xuống dòng, được soát tràn, đè, đủ lâu để đọc. `y` là mép trên. `luot: true` cho chữ chỉ lướt qua |
| `p.phuDe(t, {family, color, size, y})` | phụ đề theo phong cách phim; `y` là mép dưới |
| `p.media.draw(id, {x, y, w, h, time, fit})` | ảnh, clip. `fit: 'blur'` thấy trọn hình; `'cover'` có cắt, cần người dùng đồng ý |
| `p.ev.push({t, type, gain, pan})` | tiếng động |

Chữ vẽ bằng cách khác (đổ bóng 3D, từng nét) thì máy không soát được: tự nhìn, hoặc vẽ thêm vào danh sách bằng `p.chu` với cùng nội dung.

Chỉ tiếng Việt trên hình. STYLE.md hay ghi hai dòng Trung và Anh: đó là hai thứ tiếng của phim mẫu, phim của ta chỉ một dòng ở vị trí dòng chính.

Phong cách 3D: `import * as THREE from 'three'` (đã có import map), vẽ ra canvas riêng rồi `ctx.drawImage`. Dựng scene một lần, mỗi khung chỉ đặt vị trí theo `t`.

## Lấy kỹ thuật từ phim mẫu
Sau khi kịch bản được duyệt, `kho.py mau <slug>` tải mã của phim mẫu. Học cách làm vật liệu, ánh sáng, nét; không lấy lại truyện, cảnh, đạo cụ, đường máy. Chép phần cần vào thư mục phim, không sửa trong thư viện. Tự viết gọn bằng canvas 2D thường nhanh hơn là gỡ một phim mẫu lớn, miễn giữ đúng phần "Essence" và "Pitfalls" của STYLE.md.

Vật vẽ tốn công mà không đổi thì vẽ một lần vào canvas phụ rồi dán lại; đó là khác biệt giữa vài phút và vài chục phút dựng.

## Hình
- Khung đầu tiên hiện ra gần như ngay: trong nửa giây đầu phải thấy hình.
- Chủ thể đủ lớn, nằm trên vùng phụ đề. Khổ dọc xếp theo chiều đứng.
- Phim có ít nhất bốn kiểu máy quay hay cỡ cảnh, một cảnh đáng nhớ, và một chuyển cảnh làm từ chính chất liệu.
- Chuyển động có chuẩn bị, có đà, có dừng. Ghép các tư thế bằng hàm mượt, không nhảy bằng `if`.
- Hành động rơi đúng chữ được đọc: lấy mốc từ `p.tl.captions`.
- Chữ trên hình không chép lại phụ đề.

## Nhạc và tiếng động
Viết lại `nhac.py` cho từng phim, theo mục "Sound palette" của STYLE.md: mỗi cảnh một mật độ, có chỗ lặng trước lúc quan trọng, tiếng đầu tiên sau chỗ lặng phải đáng nghe.
- `P.pluck(nhạc cụ, 'D4', giây, vel=)`: `harp koto nylon_guitar acoustic_guitar music_box kalimba guqin pipa shamisen banjo upright_bass_pizz`. Không phải nhạc cụ Việt; nói thật nếu người dùng muốn đàn tranh, đàn bầu.
- Tiếng động có sẵn: `click clack crash whoosh creak thump step ding pop rumble ignite heartbeat`. Tiếng riêng (giấy, nước, gió) viết thành hàm rồi thêm vào `TIENG`.
- Nhạc cụ thu thật (`core/audio/sampler.py`) phải tải 70 đến 400 MB mỗi bộ: hỏi trước.
- `am.py` tự cân giọng, hạ nhạc khi có lời, đưa về −14 LUFS. Không có nhạc thì `nhac()` trả `None`.

## Lỗi đã gặp
- Lỗ đục trên nền trời hiện màu đen: phải tô màu sáng phía sau trước.
- Cảnh dựa vào khung trước: đoạn dựng riêng sẽ bị nhảy.
- `ctx.filter = 'blur'` mỗi khung rất chậm: làm mờ sẵn một lần.
