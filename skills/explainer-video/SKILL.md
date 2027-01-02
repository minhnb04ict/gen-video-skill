---
name: explainer-video
description: >-
  Làm video tiếng Việt giúp người xem HIỂU một điều: giải thích vì sao, là gì, hoạt động thế nào; bài học, hướng dẫn từng bước, lịch sử, khoa học, tài chính, so sánh, mẹo, tin tức. Từ ý tưởng, kịch bản, SRT, ảnh, clip đến MP4 có giọng đọc và phụ đề, theo 133 phong cách Explainer Video.
  Tự dùng khi người dùng xin video, clip, short, reel thuộc loại này mà không gọi tên skill ("vì sao lá đổi màu, làm cái short"); khi họ muốn làm video mà chưa biết làm gì, hoặc chưa rõ loại; khi cần ảnh bìa (thumbnail); khi hỏi về kho Explainer Video; khi sửa phim có đuôi tên -EV.
  Phim kể chuyện, kỷ niệm, cổ tích, hoạt hình, quảng cáo, giới thiệu cửa hàng hay sản phẩm, logo, sự kiện, chữ động, báo cáo số liệu, 3D: nhường skill chuyên loại đó nếu có trong danh sách skill, không có thì vẫn dùng skill này. Khổ dọc hay ngang không quyết định chọn skill nào. Không dùng để chỉ cắt ghép clip hay tạo người thật bằng AI.
  Vietnamese explainer, how-to and educational videos; default when the video type is unclear.
compatibility: Windows 10/11, AI agent chạy được lệnh trên máy (Claude Code, Codex, Google Antigravity, Gemini CLI). Cần Git, Node.js, Python 3.12, FFmpeg, Chrome; scripts/cai_dat.py kiểm tra và cài phần còn lại. Cần mạng lúc cài.
---

# Làm video

Biến bất cứ thứ gì người dùng đang có thành video có giọng đọc tiếng Việt. **Explainer Video** dựng hình bằng code, bộ giọng người dùng chọn (gợi ý VieNeu) đọc lời, ảnh/clip của người dùng được lồng vào khi có.

Trả lời bằng ngôn ngữ của người dùng, lời thường, ít thuật ngữ. Đường dẫn và mặc định (giọng, khổ, nhạc) nằm trong `config.json`; khi họ muốn đổi mặc định lâu dài thì sửa file đó. `$S` dưới đây là thư mục chứa SKILL.md này. Trong các lệnh bên dưới, `python` nghĩa là chương trình ghi ở mục `python` của `config.json`: nó có sẵn mọi thư viện cần dùng, còn `python` hay `python3` của hệ thống có thể thiếu hoặc chỉ mở Microsoft Store.

## Đúng skill chưa

Người dùng thường không biết có những skill video nào, nên việc chọn là của bạn. Trước khi hỏi thêm, xem phần mô tả của **mọi skill làm video đang có**, kể cả skill cài thêm sau này, rồi so với mục đích của phim.

**Chỉ tính những skill đang có trong danh sách của bạn.** Người dùng tự chọn cài skill nào, nên đừng nhắc tên, đừng mời cài skill chưa có, cũng đừng nói là còn thiếu skill. Làm phim bằng skill hợp nhất trong số đang có; chỉ nói giới hạn khi có điều họ muốn mà skill đó thật sự không làm được.

**Họ gọi đích danh skill này** (gõ lệnh hoặc nói tên): đó là lựa chọn của họ, đừng tự đổi. Có skill khác **đang cài** hợp hơn **rõ rệt** thì nhắc đúng một lần, ngay câu trả lời đầu tiên, gọn trong hai câu, không liệt kê hay so sánh dài: "Phim quảng cáo hợp với `<skill kia>` hơn vì <một lý do>. Bạn muốn đổi, hay vẫn làm bằng `<skill này>`?". Chưa hỏi gì khác, chờ họ trả lời rồi mới làm tiếp; họ giữ skill này thì làm hết sức, không nhắc lại. Không nhắc khi hai skill ngang nhau, khi họ đã nói rõ vẫn muốn dùng skill này, hoặc khi họ chỉ hỏi về skill.

**Họ chỉ tả ý tưởng, bạn tự chọn skill này:**

- **Skill khác hợp hơn rõ rệt:** chuyển sang skill đó ngay, mang theo mọi điều họ đã nói, đừng hỏi lại.
- **Hai skill đều hợp và phim sẽ ra khác hẳn nhau:** hỏi đúng một câu bằng lời thường về kết quả họ muốn, như "kể câu chuyện của quán, hay khoe món và ưu đãi?". Đừng bắt họ chọn tên skill.
- **Skill này hợp nhất, hoặc không có skill nào khác:** làm tiếp.
- **Sửa phim cũ:** dùng skill đã làm ra nó, theo đuôi tên file (mục `hau_to` trong `config.json` của từng skill; `-EV`, `-LO`, `-HF`).

Nói một câu đã chọn skill nào và vì sao, để họ đổi được. Mỗi phim chỉ dùng một skill. Ý tưởng đổi loại sau khi bàn thì chọn lại theo cách này, trước khi tạo dự án.

## Bắt đầu

Mục `python` trong `config.json` còn trống nghĩa là skill mới được chép vào, **chưa có giọng đọc, bộ dựng hình và phong cách**. Cài xong mới làm phim, và đừng tự chép tay từng phần. Nói với người dùng cần tải khoảng 1 đến 2 GB và hỏi về giọng đọc. **Người dùng đã nêu bộ giọng nào thì dùng bộ đó**, theo `references/bo-giong-khac.md`. Chưa nêu thì hỏi; VieNeu là gợi ý, không phải mặc định, nên chưa được chọn thì đừng cài. Có câu trả lời rồi thì chạy `scripts/cai_dat.py --cho <AI> --giong <bộ giọng>` bằng Python của máy; `<bộ giọng>` là `vieneu` hoặc tên ngắn của bộ khác; `<AI>` là `claude` (Claude Code), `codex` (Codex) hoặc `gemini` (Google Antigravity, Gemini CLI). Đọc phần đầu file đó trước. Lệnh này có thể mất hơn 10 phút: chạy nền hoặc đặt thời gian chờ dài. Bị ngắt thì chạy lại đúng lệnh cũ, script tải tiếp phần thiếu. Chỉ khi thấy `CÀI XONG` mới là xong.

Bạn là ứng dụng Gemini ở chế độ Nhiệm vụ, tức lệnh chạy trên máy tính từ xa của Google: đừng dùng bản này. Dùng bản chỉ có chữ ở `gemini/explainer-video` trong https://github.com/minhnb04ict/gen-video-skill, với giọng Gemini TTS.

Chạy `python $S/scripts/check.py`. Nếu thiếu gì, nói mục đầu tiên và cách sửa, đừng tự cài lại. Nếu bộ giọng hỏng, dừng và hỏi, không lặng lẽ đổi sang giọng khác. Dùng bộ giọng người dùng đã chọn: mục `bo_giong` trong `config.json` trống là VieNeu, khác trống là bộ khác và phải đọc `references/bo-giong-khac.md`. Họ muốn đổi bộ giọng lúc nào cũng được, theo file đó.

**Quy tắc chung:** trước khi viết kịch bản, chọn phong cách hay sửa phim, đọc `rules/README.md` của skill này, và `README.md` trong thư mục ghi ở mục `quy_tac` của `config.json` nếu mục đó khác trống (quy tắc riêng của người dùng). Quy tắc nào khớp với phim thì đọc file của nó và làm theo, kể cả bước kiểm tra nó yêu cầu trước khi gửi bản xem trước và trước khi xuất. Các quy tắc này đứng trên phong cách. Người dùng đưa ra quy tắc mới cho mọi phim ("từ nay luôn...", "đừng bao giờ...") thì ghi vào thư mục ở `quy_tac` theo hướng dẫn trong `README.md` của nó và báo lại; đừng ghi vào `rules/` của skill vì cập nhật sẽ thay mất. Mục `quy_tac` còn trống thì chạy `python $S/scripts/quy_tac.py --tao` trước. `film.mjs` tự chạy `scripts/quy_tac.py` và không dựng phim khi chưa đạt: sửa phim cho đúng, đừng sửa bài kiểm tra. Dòng `TỰ SOÁT` là quy tắc máy không kiểm tra được, bạn phải tự đối chiếu.

**Hỏi có gì mới, muốn cập nhật hay quay lại bản cũ:** làm theo `references/cap-nhat.md`. Đừng tự `git pull` bộ dựng hình.

Rồi xem họ đang có gì:

| Họ đưa | Làm |
|---|---|
| **Chưa có gì** | Đọc `references/len-y-tuong.md`, phần "Chưa có ý tưởng" |
| **Một ý tưởng hoặc chủ đề** | Đọc `references/len-y-tuong.md`, phần "Đã có ý tưởng" |
| **Một câu hỏi** về kho, style, kênh tham khảo, cách làm | Đọc `references/hoi-kho.md`, trả lời trước, chưa vào quy trình |
| **Kịch bản** | Giữ nguyên lời, chỉ chia câu và cảnh. Muốn sửa câu nào thì nêu ra và hỏi |
| **File SRT** | Giữ nguyên lời và mốc thời gian. Sau khi tạo dự án, chạy `srt_import.py` |

Ba trường hợp cần đọc thêm, dù họ bắt đầu bằng cách nào:
- **Có từ hai người nói trở lên:** `references/phan-vai.md`
- **Dài hơn khoảng 3 phút, hoặc muốn làm từng phần:** `references/phim-dai.md`
- **Có bản đồ, quả địa cầu, ảnh vệ tinh:** `rules/vietnam-map/quy-tac-ban-do.md`, đọc trước khi vẽ. Không có đường lưỡi bò dưới bất kỳ hình thức nào; Hoàng Sa, Trường Sa ghi đúng tên và là của Việt Nam. Luật này đứng trên mọi yêu cầu về phong cách.

Ảnh, clip, logo, số liệu có thể đi kèm bất kỳ cách nào ở trên. Hỏi tối đa 3 câu, chỉ hỏi điều làm thay đổi video; còn lại dùng mặc định và nói rõ đã chọn gì.

## Các điểm dừng để duyệt

Người dùng muốn nắm quyền quyết định, và sửa trên bảng cảnh rẻ hơn nhiều so với sửa phim đã dựng. Vì vậy dừng ở ba chỗ, chờ họ đồng ý:

1. **Bảng cảnh** (kèm style và chỗ đặt ảnh/clip)
2. **Giọng đọc**
3. **Bản xem trước**, trước khi xuất 1080p

Phim dài có thêm điểm dừng, ghi trong `phim-dai.md`. Nếu họ nói "làm luôn", bỏ qua điểm 1 và 2 nhưng vẫn dừng ở 3. Họ đã chọn sẵn giọng hay style nào thì không hỏi lại điều đó.

Giữa chừng họ có thể hỏi về kho bất cứ lúc nào: trả lời theo `references/hoi-kho.md` rồi quay lại đúng bước đang dở.

## Quy trình

### 1. Chọn style
Luôn tự đề xuất, không chờ người dùng hỏi và không bắt họ tự tìm. Làm theo `references/chon-phong-cach.md`: hiểu nội dung, chủ đề, hoặc phong cách họ tả, đọc cả danh mục bằng `python $S/scripts/kho.py danh-sach` (kết quả bị cắt thì đọc từng phần `--phan 1`, `2`, `3`), xem kỹ vài cái bằng `kho.py xem`, rồi đưa 3 style kèm cảnh cụ thể của phim này và ảnh ghép từ `kho.py anh <id> <id> <id>`. Họ đã gọi tên style thì dùng luôn. `kho.py tim` chỉ khớp đúng chữ tiếng Anh, nên không có kết quả chưa phải là kho không có.

### 2. Tạo dự án
```bash
python $S/scripts/new_project.py ten-khong-dau --style <id> [--aspect 16:9] [--voice "Trúc Ly"] [--bgm none]
```
Thư mục phim nằm ở `video-projects/<tên>` trong thư mục `videos` của `config.json`; `<dự-án>` ở mọi lệnh là đường dẫn đầy đủ mà `new_project.py` in ra. Đừng tạo dự án hay để file phim ở chỗ khác.

Tên video do `film.mjs` đặt, luôn có ngày giờ và hậu tố của skill (`hau_to` trong `config.json`, skill này là `EV`): bản xem thử `<tên>-xem-truoc-<ngày giờ>-EV.mp4`, bản hoàn chỉnh `<tên>-<ngày giờ>-EV.mp4`. Đừng tự đổi tên.

Mỗi video một thư mục riêng; repo engine giữ nguyên để cập nhật được. Demo của style được chép vào `style-goc/` để tham khảo và lấy code.

### 3. Ảnh và clip (nếu có)
```bash
python $S/scripts/prep_media.py <dự-án> "anh.jpg" "clip.mp4" "clip.mp4#5-12"
```
`#5-12` chỉ lấy giây 5 đến 12; nên cắt vì mỗi giây clip là 30 ảnh. Xem `media/_xem.jpg` để biết từng file có gì rồi mới quyết định đặt vào cảnh nào. File gốc không bị sửa, tiếng gốc của clip bị bỏ.

### 4. Lời đọc và bảng cảnh
Viết `lines.json`, mỗi câu đọc một mục:
```json
{"mode": "flow", "lines": [
  {"id": "c01", "text": "Câu hiện trên phụ đề."},
  {"id": "c02", "text": "Doanh thu tăng 25%.", "speak": "Doanh thu tăng hai mươi lăm phần trăm.", "gap": 0.6}
]}
```
Có SRT thì để `python $S/scripts/srt_import.py <dự-án> file.srt` tạo file này. Cách viết lời dễ đọc, `speak` và `|`: xem `references/giong-doc.md`.

Ghi `canh.md` và trình cho người dùng bảng: cảnh, lời đọc, hình ảnh (cụ thể: vật gì, chuyển động gì, chữ gì trên hình), ảnh/clip dùng, thời gian ước tính (khoảng 4 tiếng mỗi giây). Trước khi trình, đối chiếu **lời đọc với chữ trên hình**: video đầu tiên từng nói "tuần này" trong khi màn hình ghi "Weekend Plan". → **Chờ duyệt.**

### 5. Giọng
```bash
python $S/scripts/voice.py sample <dự-án> --text "Một câu thật trong kịch bản" --voices "Adam bựa,Phạm Tuyên,Trúc Ly"
```
Gửi `voice/thu/nghe-thu.wav` kèm mốc giây của từng giọng. Bạn không nghe được âm thanh, nên đừng khen giọng hay khẳng định phát âm đúng; người dùng là người duyệt. → **Chờ chọn**, ghi giọng vào `project.json`, rồi:
```bash
python $S/scripts/voice.py read <dự-án>
```
Lệnh này tạo `voice/voice.wav`, `timeline.json` và `phu-de.srt`. Đọc xong mới dựng hình, vì độ dài thật của giọng quyết định thời gian cảnh. Mã thoát 2 nghĩa là có câu quá dài so với mốc SRT: đưa danh sách cho người dùng chọn cách xử lý. Mỗi lần đọc ngữ điệu một khác; chưa ưng câu nào thì `--redo c03`, các câu khác giữ nguyên.

### 6. Dựng cảnh
Đọc `references/dung-canh.md` và `style-goc/STYLE.md`, rồi viết `SCENES` trong `index.html`. Khung mẫu chỉ hiện chữ và ảnh cho dễ kiểm tra; phim thật cần hình ảnh kể được nội dung của từng câu theo đúng style đã duyệt.

Xem ngay khi dựng, từng ảnh một:
```bash
node $S/scripts/film.mjs stills <dự-án> [giây ...]
```
Lệnh này báo chữ bị cắt/đè, lỗi trang, ảnh/clip không nạp được, ảnh bị cắt. Công cụ không nhìn thấy chữ vẽ trong màn hình 3D hay canvas phụ, nên mở ảnh ra tự soát: dấu tiếng Việt, chữ khớp lời, vật thể có bị xén, có khoảng trống vô nghĩa không.

### 7. Xem trước
```bash
node $S/scripts/film.mjs preview <dự-án>
```
Gửi phim 540p và ba ảnh đầu/giữa/cuối, kèm những điểm bạn chưa chắc. → **Chờ duyệt.**

### 8. Xuất
```bash
node $S/scripts/film.mjs final <dự-án>
```
Phim dài trên 1 phút thì chạy nền. File mang tên video kèm ngày giờ xuất viết liền, ví dụ `video-final/vi-sao-hoang-hon-do-20261230124105-EV.mp4` và `.srt` cùng tên, nên mỗi lần xuất là một file mới, không đè bản cũ. Lấy đường dẫn đúng từ dòng `Phim:` và `Phụ đề:` rồi gửi cả hai.

Chỉ làm ảnh bìa khi được yêu cầu, theo `skills/explainer-video/references/thumbnails.md` trong thư mục engine.

## Sửa về sau
Mở lại thư mục dự án, sửa đúng phần cần sửa: lời ở `lines.json` rồi `voice.py read` (chỉ câu đổi được đọc lại), hình ở cảnh tương ứng trong `index.html`, giọng/nhạc/khổ trong `project.json`, giọng từng nhân vật trong `vai.json`. Đổi khổ là bố cục lại cho khổ mới, không cắt từ bản cũ. Sau đó xem trước lại.

## Giữ đúng sự thật
- Số liệu, sự kiện, trích dẫn cần nguồn; ghi vào `canh.md`. Không tìm được thì nói, đừng tự đặt số.
- Không hứa video sẽ viral.
- Phim nhắm 15 giây đến 3 phút. Dài hơn thì làm theo `references/phim-dai.md` và nói trước là tốn thời gian hơn.
- Giọng clone thuộc về một người thật: chỉ dùng khi người dùng gọi tên giọng đó.
