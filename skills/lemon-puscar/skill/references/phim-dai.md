# Phim dài nhiều phần

Dùng khi phim dài hơn khoảng 3 phút, hoặc người dùng muốn làm và duyệt từng phần. Mỗi phần 1 đến 2 phút, ngắt ở chỗ chuyển ý hay chuyển cảnh, không ngắt giữa một cuộc nói chuyện.

Cả phim vẫn là **một dự án, một `timeline.json`, một bộ nhân vật**. Phần chỉ là cách chia để dựng, duyệt và sửa. Nhờ vậy giọng, nhạc, phụ đề liền mạch, còn nhân vật không thể khác nhau giữa hai phần.

Trước khi bắt đầu, nói rõ thời gian dựng và lượng token tăng theo độ dài, và hỏi ngân sách nếu phim trên 5 phút. Cách này mới được thử bằng phim ngắn chia phần, chưa có phim nhiều phút nào được dựng, nên đừng hứa trước.

## Thứ tự
1. **Trọn kịch bản trước.** Viết hoặc nhận lời cho cả phim, chia phần, trình dàn ý: mỗi phần mở bằng gì, kết ở đâu, để lại câu hỏi gì cho phần sau. → **Duyệt**
2. **Khóa nhân vật và bối cảnh.** Điền hai bảng đầu của `noi-tiep.md`, vẽ vào `chung/`, chụp `stills` cho người dùng xem. → **Duyệt**. Sửa `chung/` về sau làm mọi phần phải dựng lại, nên duyệt kỹ ở đây.
3. **Giọng cho cả phim** (`voice.py read`), vì độ dài thật quyết định mốc của mọi phần.
4. **Dựng phần 1**, gửi `preview --phan p01`. → **Duyệt**, rồi mới dựng tiếp từng phần.
5. **Soát chỗ nối** (`film.mjs noi`), **xem trước cả phim**. → **Duyệt**, rồi xuất.

Người dùng nói "làm luôn" thì chỉ dừng ở bản xem trước cả phim.

## Lệnh
```bash
python $S/scripts/phan.py <dự-án> p01=c01:"Về nhà" p02=c14:"Trong bếp"   # mã phần = câu đầu tiên của phần
python $S/scripts/voice.py read <dự-án>
node $S/scripts/film.mjs stills  <dự-án> --phan p01
node $S/scripts/film.mjs preview <dự-án> --phan p01
node $S/scripts/film.mjs noi     <dự-án>
node $S/scripts/film.mjs preview <dự-án>
node $S/scripts/film.mjs final   <dự-án>
```
`phan.py` tạo những file còn thiếu và không đè file đã có. Chạy lại `srt_import.py` thì phải chạy lại `phan.py`.

Phần không đổi được **dùng lại**, chỉ phần có sửa mới dựng. Bị ngắt giữa chừng thì chạy lại đúng lệnh đó, máy làm tiếp từ đoạn dang dở. Thêm bớt lời ở một phần làm các phần sau dời giờ nên cũng dựng lại. Hình dựng dở nằm trong `dung/`, xóa được sau khi xong phim. Hình có dùng độ dài cả phim (thanh tiến độ chẳng hạn) thì thêm `--lam-lai het`.

Đo trên máy này: hình 2D đơn giản xuất 1080p mất khoảng 2 phút cho mỗi phút phim; cảnh nhiều lớp hoặc 3D lâu hơn. Lần dựng đầu của phim cho biết con số thật, báo lại cho người dùng.

Chạy nền khi dựng cả phim, và báo tiến độ theo dòng `xong 3/40 đoạn`.

## Giữ mạch
- **`chung/nhan-vat.js`, `chung/boi-canh.js`**: bản vẽ duy nhất của mỗi nhân vật và nơi chốn. `phan/*.js` chỉ gọi và truyền trạng thái (đứng đâu, cầm gì, mặc gì, mấy giờ), không vẽ lại.
- **`DAU` và `CUOI`** trong mỗi `phan/pNN.js`: trạng thái lúc phần bắt đầu và kết thúc. `film.mjs` so `CUOI` phần trước với `DAU` phần sau và không cho dựng khi lệch. Đổi có chủ ý thì ghi vào `DOI` kèm lý do, và lời kể hoặc hình phải cho người xem hiểu sự thay đổi đó.
- Máy so **điều bạn khai**, không so được hình. Cho cảnh đọc thẳng từ `DAU`/`CUOI` (`cap: DAU.cap`) thay vì gõ lại, và mở ảnh `xem-truoc/noi/` ra nhìn: trang phục, đồ cầm, vị trí, ánh sáng, hướng nhìn.
- Ghi trạng thái cuối mỗi phần vào `noi-tiep.md` ngay khi dựng xong. Quay lại làm tiếp ở phiên khác thì đọc file này và `chung/` trước.
