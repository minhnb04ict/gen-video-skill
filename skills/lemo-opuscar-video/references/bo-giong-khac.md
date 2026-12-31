# Dùng bộ giọng tiếng Việt khác VieNeu

Lựa chọn của người dùng luôn đứng trước. VieNeu chỉ là gợi ý, vì miễn phí, chạy trên máy và đã thử với skill này. Người dùng nêu bộ khác thì làm theo các bước dưới, đừng cài VieNeu kèm theo. Đừng tự đề nghị đổi khi họ đang dùng tốt.

## 1. Tìm hiểu và xin phép

Họ đã nói tên thì tìm trang chính thức của bộ đó. Chưa có tên thì tìm và đưa 2 đến 3 lựa chọn. Đọc tài liệu gốc, đừng dựa vào trí nhớ. Nói ngắn gọn cho họ trước khi cài:

- Có đọc tiếng Việt không, những giọng nào.
- Giấy phép, có được dùng cho video kiếm tiền không.
- Chạy trên máy (nặng bao nhiêu, có cần card đồ họa) hay qua mạng (lời thoại được gửi đi đâu, giá).
- Có gì chưa chắc.

Không đọc được tiếng Việt, nguồn không rõ, hoặc chỉ dùng được bằng cách lách quy định của dịch vụ thì nói thẳng và gợi ý VieNeu. **Chờ họ đồng ý rồi mới tải.**

Bộ cần khóa API: nhờ họ tự đặt vào biến môi trường của Windows, ghi *tên* biến vào `bien_khoa`. Không xin khóa trong trò chuyện, không ghi khóa vào file. Nhân bản giọng người thật chỉ khi người dùng nói rõ họ được phép dùng giọng đó.

## 2. Tạo chỗ và cài

```
python scripts/cai_dat.py --cho claude --giong <ten-ngan>
```

`<ten-ngan>`: chữ thường không dấu, ví dụ `piper`. Lệnh này cài phần còn lại của skill và tạo `<thư mục cài>/voices/<ten-ngan>/` gồm `ket_noi.py`, `ket_noi.json`. Mã thoát 2 nghĩa là chỉ còn bước nối giọng.

Cài bộ giọng vào chính thư mục đó, bằng môi trường Python riêng (`<thư mục>/env`), không cài vào Python của máy hay của skill. Mô hình cũng tải vào đây. Khóa đúng phiên bản đã cài.

## 3. Viết đầu nối

`ket_noi.json`:

| Mục | Ghi gì |
|---|---|
| `ten` | Tên hiển thị |
| `python` | Python của bộ giọng, ví dụ `env/Scripts/python.exe`. Trống: dùng Python của skill, đủ cho dịch vụ gọi qua mạng bằng thư viện chuẩn |
| `giong_mac_dinh` | Một tên có trong `danh_sach()` |
| `can_mang` | `true` nếu lời thoại được gửi ra ngoài |
| `bien_khoa` | Tên các biến môi trường chứa khóa |

`ket_noi.py` cần hai hàm, xem chú thích trong file: `danh_sach()` trả tên giọng kèm mô tả, `doc(text, giong, ra)` ghi file âm thanh vào đường dẫn `ra`. Chỉ liệt kê giọng đọc được tiếng Việt. Skill tự cắt lặng, chỉnh âm lượng, đổi tần số.

## 4. Nối và nghe

Chạy lại đúng lệnh ở bước 2, hoặc:

```
python $S/scripts/voice.py noi "<thư mục cài>/voices/<ten-ngan>"
```

Lệnh đọc thử một câu, đạt mới đổi `config.json`; hỏng thì giọng cũ vẫn nguyên. Gửi `nghe-thu.wav` cho người dùng nghe. Bạn không nghe được, nên họ là người quyết định giọng có đúng dấu tiếng Việt không.

Có nhiều skill trong bộ thì nối từng skill. Quay về VieNeu: `voice.py noi vieneu`; máy chưa có VieNeu thì `cai_dat.py --cho claude --giong vieneu`.

## Khi làm phim

- Quy trình không đổi. Lấy tên giọng từ `voice.py list`, bảng tên giọng trong `giong-doc.md` chỉ dành cho VieNeu.
- Phim cũ ghi tên giọng VieNeu: hỏi người dùng muốn giọng nào thay, rồi đọc lại toàn bộ để không lẫn hai giọng.
- Mức chỉnh giọng trẻ em, người già trong `phan-vai.md` được duyệt với VieNeu. Với bộ khác phải cho nghe thử lại.
- Bộ giọng lỗi thì dừng và hỏi, không tự chuyển sang bộ khác.
