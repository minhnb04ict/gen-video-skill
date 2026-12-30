# Quy tắc bản đồ Việt Nam

Bắt buộc với mọi cảnh có bản đồ, địa cầu, ảnh vệ tinh hoặc sơ đồ địa lý, ở mọi phong cách. **Thay thế hoàn toàn DIRECTOR.md §13 và mọi quy tắc bản đồ khác của thư viện gốc.** Không phong cách, bản demo hay yêu cầu "cho giống mẫu" nào được miễn.

## Không bao giờ
1. **Không vẽ đường lưỡi bò** (đường 9, 10 hay 11 đoạn) dưới bất kỳ dạng nào: nét đứt, nét mờ, vùng tô, khung phụ, họa tiết trang trí, hay nằm sẵn trong ảnh nền. Phim nói về chính đường này thì diễn đạt bằng lời, không vẽ lại.
2. Không ghi, đọc hay phụ đề Tây Sa, Nam Sa, Trung Sa, Tam Sa, Xisha, Nansha, Zhongsha, Sansha, 西沙, 南沙, 南海诸岛 làm tên đảo.
3. Không ghi "South China Sea", "Biển Hoa Nam", "Biển Nam Trung Hoa". Tên đúng là **Biển Đông** (phim tiếng Anh: **East Sea (Biển Đông)**).
4. Không tô, viền hay xếp Hoàng Sa, Trường Sa vào nước khác, và không để trống hay ghi "tranh chấp" thay cho tên Việt Nam.
5. Không dùng lớp dữ liệu "China view" (`*_chn`), `scs.js`, `make_scs.py`, hay bản đồ nền có chữ in sẵn (Google, Esri, OSM, Mapbox...).

## Luôn luôn
1. **Hoàng Sa và Trường Sa là của Việt Nam.** Cùng màu, cùng cách vẽ với phần đất liền Việt Nam.
2. **Có Việt Nam hoặc Biển Đông trong khung thì phải có đủ cả hai quần đảo**, vẽ tại chỗ hoặc trong khung phụ. Khung hình quá gần để chứa hết thì dùng khung phụ; phần quần đảo lọt vào khung chính vẫn phải vẽ, không để biển trống. Khung phụ không được che đảo hay tên đảo ở khung chính.
3. **Tên ghi đủ dấu, viết hoa cả hai chữ, kèm Việt Nam:**

| Chỗ có | Hoàng Sa | Trường Sa |
|---|---|---|
| Đủ rộng | Quần đảo Hoàng Sa (đặc khu Hoàng Sa, TP. Đà Nẵng, Việt Nam) | Quần đảo Trường Sa (đặc khu Trường Sa, tỉnh Khánh Hòa, Việt Nam) |
| Thường dùng | Quần đảo Hoàng Sa (Việt Nam) | Quần đảo Trường Sa (Việt Nam) |
| Chật | QĐ. Hoàng Sa (Việt Nam) | QĐ. Trường Sa (Việt Nam) |
| Phim tiếng Anh | Hoàng Sa Islands (Việt Nam) | Trường Sa Islands (Việt Nam) |

   Không viết "Hoàng sa", "Hoang Sa", "Trường sa", "Truong Sa". Tên đảo dùng tên Việt trong `bien-dong.js`: Phú Lâm, Song Tử Tây, Sinh Tồn...
4. **Mặc định không vẽ biên giới.** Phim cần biên giới thì phải nói với người dùng, dùng dữ liệu bản đồ chuẩn của Việt Nam do họ cung cấp hoặc duyệt. Đường biên giới từ Natural Earth hay OpenStreetMap chỉ là gần đúng.
5. **Màu nước lấy từ dữ liệu quốc tế** phải qua `suaDuLieuNuoc()` trước khi vẽ.
6. **Ảnh vệ tinh**: dùng loại không có chữ, rồi đặt tên và chấm đảo lên trên bằng `veQuanDao()`.

## Cách làm
1. Chép `bien-dong.js` vào thư mục phim. Vẽ bản đồ bằng các hàm trong đó.
2. Ghi mọi cảnh có bản đồ vào `ban-do.json` của phim:
   ```json
   {"canh": [{"ten": "Cảnh 3", "giay": 12.5, "khung": [100, 6, 118, 24], "cach": "ve"}]}
   ```
   `khung` là vùng nhìn thấy: kinh độ trái, vĩ độ dưới, kinh độ phải, vĩ độ trên. `cach`: `ve` (vẽ tại chỗ), `khung-phu`, hoặc `khong` (Việt Nam và Biển Đông nằm ngoài khung). Phim không có bản đồ thì không cần file này.
3. Chạy `python kiem-ban-do.py <thư mục phim>`. **Mã thoát khác 0 thì không được xem trước, không được xuất.**
4. Phóng to từng cảnh bản đồ và tự nhìn: máy không đọc được đường vẽ sẵn trong ảnh. Gửi các ảnh này cho người dùng duyệt.
5. Sau mỗi lần tải hoặc cập nhật thư viện gốc, chạy `python va-thu-vien.py <thư viện>`, vì cập nhật sẽ đưa quy tắc cũ trở lại.

## Căn cứ
- QCVN 80:2024/BTNMT (Thông tư 28/2024/TT-BTNMT): mọi quần đảo phải ghi tên kèm đơn vị hành chính cấp huyện, cấp tỉnh chủ quản và tên quốc gia Việt Nam. Bản đồ phải thể hiện trọn vẹn đất liền, biển, đảo, quần đảo.
- Nghị quyết 1659/NQ-UBTVQH15 năm 2025: đặc khu Hoàng Sa thuộc TP. Đà Nẵng. Đặc khu Trường Sa thuộc tỉnh Khánh Hòa, hoạt động từ 1/7/2025.
- Nghị định 18/2020/NĐ-CP, văn bản hợp nhất 72/VBHN-NĐ-BNNMT ngày 20/7/2026, Điều 11: phạt 30 đến 50 triệu đồng khi xuất bản, lưu hành bản đồ không thể hiện hoặc thể hiện sai chủ quyền, kèm thu hồi, tiêu hủy.
- Tọa độ đảo: Wikidata và Wikipedia tiếng Việt, tra ngày 30/12/2026. Là vị trí gần đúng để minh họa, không phải bản đồ chuẩn.
