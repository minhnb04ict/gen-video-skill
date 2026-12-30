# Phân vai nhiều giọng

Dùng khi kịch bản có người nói khác nhau. Phim chỉ có một người kể thì bỏ qua file này.

## 1. Lập bảng phân vai
Đọc kịch bản, đưa người dùng bảng: vai, tuổi, giới tính, vùng miền, giọng đề xuất. Mỗi vai một giọng, và hai vai hay nói chuyện với nhau nên khác hẳn nhau. Duyệt xong ghi `vai.json` ở thư mục dự án:
```json
{
  "Dẫn chuyện": {"giong": "Thiện Minh", "mo_ta": "người kể, không xuất hiện"},
  "Tí":  {"giong": "Trúc Ly", "kieu": "tre-em", "mo_ta": "bé trai 8 tuổi, áo vàng, cặp đỏ"},
  "Bà":  {"giong": "Ngọc Linh", "kieu": "ba", "mo_ta": "65 tuổi, tóc bạc búi"},
  "Ông": {"giong": "Thanh Bình", "kieu": "ong", "mo_ta": "70 tuổi, râu bạc"}
}
```
`giong` phải có trong `voice.py list`. Người lớn không cần `kieu`.

VieNeu không có giọng trẻ em hay người già, nên `kieu` chỉnh từ giọng người lớn. Bốn cặp trên đã được người dùng nghe và duyệt, nên là lựa chọn đầu tiên:

| `kieu` | Dùng cho | Giọng gốc nên thử |
|---|---|---|
| `tre-em` | trẻ em, nâng rõ | Trúc Ly, Đoan Trang, Ngọc Huyền |
| `tre-em-nhe` | thiếu niên, hoặc khi `tre-em` nghe như hoạt hình | Trúc Ly |
| `ong` | ông, trầm, chậm, hơi run | Thanh Bình |
| `ong-nhe` | ông, khi giọng gốc đã trầm | Thiện Minh |
| `ba` | bà, trầm, chậm, hơi run | Ngọc Linh, Quỳnh Anh |

Cần khác nữa thì ghi thông số riêng: `"kieu": {"st": 4, "f": 1.12, "toc": 1, "rung": 0}` (nâng cao độ theo nửa cung, cỡ khoang giọng, tốc độ, độ run).

Giọng thu từ người thật chỉ dùng khi người đó đồng ý; trẻ em cần cha mẹ đồng ý.

## 2. Gán vai cho câu
Mỗi câu trong `lines.json` thêm `"vai": "Bà"`. Câu không có `vai` dùng giọng mặc định trong `project.json`. Một câu chỉ có một người nói; câu lẫn lời dẫn và lời thoại thì tách.

**Từ SRT:** ghi `vai.json` trước, rồi chạy `srt_import.py`. Dòng `Bà: Cháu ăn cơm chưa?` được gán cho Bà, tên không bị đọc và không hiện trên phụ đề. Script in vai của từng câu và báo tên lạ như `Chú Tư:`; đưa danh sách này cho người dùng xác nhận. SRT không ghi tên thì tự đoán vai từ nội dung, **trình bảng đoán để họ duyệt**, rồi thêm `vai` vào `lines.json`.

## 3. Nghe thử
```bash
python $S/scripts/voice.py vai <dự-án>
python $S/scripts/voice.py vai <dự-án> --vai "Tí" --voices "Trúc Ly,Đoan Trang"
```
Lệnh đầu đọc một câu thoại thật của từng vai; lệnh sau so nhiều giọng cho một vai. Gửi `voice/thu/nghe-vai.wav` kèm mốc giây → **chờ duyệt**. Sau đó giữ nguyên `vai.json` cho cả phim, kể cả phim nhiều phần: đổi giọng của một vai là mọi câu của vai đó được đọc lại.

## 4. Nhân vật cử động theo lời
`P.noi(t)` trả `{ vai, id, mo }`: ai đang nói và miệng mở bao nhiêu (0 đến 1), tính từ chính tiếng nói.
```js
s.moi(t => { const n = P.noi(t); mieng.scale.y = .1 + (n.vai === 'Bà' ? n.mo : 0); dau.rotation.x = n.vai === 'Bà' ? .08 * Math.sin(t * 6) : 0; });
```
Người đang nói nên có cử động lớn hơn (gật, đưa tay), người nghe quay mặt về phía họ. Tên người nói để màu riêng thì đổi `--pd-nhan` hoặc đặt nhãn cạnh nhân vật.
