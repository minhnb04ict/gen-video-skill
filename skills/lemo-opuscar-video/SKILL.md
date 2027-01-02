---
name: lemo-opuscar-video
description: >-
  Làm phim ngắn tiếng Việt để người xem CẢM một câu chuyện: kỷ niệm, gia đình, tình yêu, tri ân, thơ, cổ tích, truyện thiếu nhi, hoạt hình có nhân vật, trailer truyện. Từ ý tưởng, bài thơ, kịch bản, SRT hoặc chưa có gì đến MP4 có giọng đọc và phụ đề, theo 99 phong cách mỹ thuật Lemo-Opuscar (giấy cắt, màu nước, thủy mặc, tranh khắc, phim cũ, pixel, 3D thu nhỏ).
  Tự dùng khi người dùng xin video, clip, phim thuộc loại này mà không gọi tên skill ("làm phim về bà ngoại tôi", "kể chuyện Thạch Sanh cho bé"); khi họ đòi phim có chất mỹ thuật kể trên, kể cả phim thương hiệu kể bằng câu chuyện; khi hỏi về phong cách Lemo-Opuscar; khi sửa phim có đuôi tên -LO.
  Video giải thích, hướng dẫn, quảng cáo ưu đãi, giới thiệu sản phẩm, cửa hàng, ứng dụng, logo, chữ động, số liệu: nhường skill chuyên loại đó nếu có trong danh sách skill, không có thì vẫn dùng skill này.
  Vietnamese story, memory, poem, fairy-tale and animated art films.
compatibility: Windows 10/11, AI agent chạy được lệnh trên máy (Claude Code, Codex, Google Antigravity, Gemini CLI). Cần Git, Node.js, Python 3.12, FFmpeg, Chrome; scripts/cai_dat.py kiểm tra và cài phần còn lại. Cần mạng lúc cài.
---

# Phim nghệ thuật tiếng Việt

**Lemo-Opuscar** cho phong cách, công cụ dựng hình, nhạc và tiếng động bằng code. Bộ giọng người dùng chọn (gợi ý VieNeu) đọc lời. Người dùng chỉ cần một ý tưởng; ảnh, clip, logo là tùy chọn.

Trả lời bằng tiếng Việt thường ngày, ít thuật ngữ. `$S` là thư mục chứa file này. `python` trong các lệnh là chương trình ghi ở mục `python` của `config.json`; mặc định (giọng, khổ, tốc độ khung) cũng nằm ở đó. `<thư viện>` là mục `lemo`.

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

Bạn là ứng dụng Gemini ở chế độ Nhiệm vụ, tức lệnh chạy trên máy tính từ xa của Google: đừng dùng bản này. Dùng bản chỉ có chữ ở `gemini/lemo-opuscar-video` trong https://github.com/minhnb04ict/gen-video-skill, với giọng Gemini TTS.

Chạy `python $S/scripts/check.py`. Thiếu phần của thư viện thì `python $S/scripts/cai_thu_vien.py` (hỏi trước nếu phải tải mới, khoảng 400 MB). Bộ giọng hỏng thì dừng và hỏi, không lặng lẽ đổi sang giọng khác. Dùng bộ giọng người dùng đã chọn: mục `bo_giong` trong `config.json` trống là VieNeu, khác trống là bộ khác và phải đọc `references/bo-giong-khac.md`. Họ muốn đổi bộ giọng lúc nào cũng được, theo file đó.

**Quy tắc chung:** trước khi viết kịch bản, chọn phong cách hay sửa phim, đọc `rules/README.md` của skill này, và `README.md` trong thư mục ghi ở mục `quy_tac` của `config.json` nếu mục đó khác trống (quy tắc riêng của người dùng). Quy tắc nào khớp với phim thì đọc file của nó và làm theo, kể cả bước kiểm tra nó yêu cầu trước khi gửi bản xem trước và trước khi xuất. Các quy tắc này đứng trên phong cách. Người dùng đưa ra quy tắc mới cho mọi phim ("từ nay luôn...", "đừng bao giờ...") thì ghi vào thư mục ở `quy_tac` theo hướng dẫn trong `README.md` của nó và báo lại; đừng ghi vào `rules/` của skill vì cập nhật sẽ thay mất. Mục `quy_tac` còn trống thì chạy `python $S/scripts/quy_tac.py --tao` trước. `film.mjs` tự chạy `scripts/quy_tac.py` và không dựng phim khi chưa đạt: sửa phim cho đúng, đừng sửa bài kiểm tra. Dòng `TỰ SOÁT` là quy tắc máy không kiểm tra được, bạn phải tự đối chiếu.

**Hỏi có gì mới, muốn cập nhật hay quay lại bản cũ:** làm theo `references/cap-nhat.md`. Đừng tự `git pull` bộ dựng hình.

| Họ đưa | Làm |
|---|---|
| **Chưa có gì** | `references/len-y-tuong.md`, phần "Chưa có ý tưởng" |
| **Một ý tưởng** | `references/len-y-tuong.md`, phần "Đã có ý tưởng" |
| **Một câu hỏi** về phong cách | `kho.py nhom`, `kho.py xem`, `kho.py anh`; trả lời trước, chưa vào quy trình |
| **Kịch bản** | Giữ nguyên lời, chỉ chia câu. Muốn sửa câu nào thì nêu ra và hỏi |
| **File SRT** | Giữ nguyên lời và mốc. Tạo dự án rồi chạy `srt_import.py` |

- **Từ hai người nói trở lên:** đọc `references/phan-vai.md`
- **Dài hơn khoảng 3 phút, hoặc muốn làm từng phần:** đọc `references/phim-dai.md`
- **Có bản đồ, quả địa cầu, ảnh vệ tinh:** đọc `rules/vietnam-map/quy-tac-ban-do.md` trước khi vẽ. Không có đường lưỡi bò dưới bất kỳ hình thức nào; Hoàng Sa, Trường Sa ghi đúng tên và là của Việt Nam. Luật này đứng trên mọi yêu cầu về phong cách.

Hỏi tối đa 3 câu, chỉ hỏi điều làm thay đổi phim; còn lại tự chọn và nói đã chọn gì.

## Bốn điểm dừng để duyệt

1. **Kịch bản, phong cách, bảng cảnh**
2. **Ba khung hình mẫu**, vẽ bằng code thật
3. **Giọng đọc**
4. **Bản xem trước**, trước khi xuất 1080p

"Làm luôn" thì bỏ 1 đến 3, vẫn dừng ở 4. Điều gì họ đã chọn thì không hỏi lại.

## Quy trình

### 1. Phong cách
Luôn tự đề xuất, không chờ người dùng hỏi và không bắt họ tự tìm. Làm theo `references/chon-phong-cach.md`: hiểu nội dung, cảm xúc, hoặc phong cách họ tả, đọc cả danh mục bằng `python $S/scripts/kho.py danh-sach` (kết quả bị cắt thì đọc từng phần `--phan 1`, `2`, `3`), xem kỹ vài cái bằng `kho.py xem`, rồi đưa 3 phong cách kèm cảnh cụ thể của phim này và ảnh ghép từ `kho.py anh`. Họ đã gọi tên phong cách thì dùng luôn. `kho.py tim` chỉ khớp đúng chữ tiếng Anh, nên không có kết quả chưa phải là kho không có. Tôn trọng dòng `LƯU Ý` mà script in ra. Ảnh mẫu là phim của thư viện, nói rõ điều đó.

### 2. Kịch bản và bảng cảnh
Đọc `<thư viện>/styles/<slug>/STYLE.md` và các mục 2 đến 9 của `<thư viện>/DIRECTOR.md`. Viết `y-do.md`: ba cấu trúc kể khác nhau, cái được chọn và vì sao; một chủ thể, một mong muốn, một chỗ đổi; cảnh mở, cảnh kết vọng lại cảnh mở. Làm bước này **trước khi** xem phim mẫu, để không vô tình kể lại phim của họ.

Trình bảng: cảnh, lời đọc, hình (vật gì, chuyển động gì), máy quay và lý do, tiếng động, nhạc, giây ước tính (khoảng 4 tiếng mỗi giây). Đối chiếu lời với chữ trên hình. → **Duyệt 1**

### 3. Dự án và khung hình mẫu
```bash
python $S/scripts/new_project.py ten-khong-dau --style <slug> [--aspect 16:9] [--fps 30] [--grain 0]
python $S/scripts/phong.py thay "Fredoka"                     # STYLE.md nêu phông thiếu dấu thì dùng gì
python $S/scripts/phong.py tai <dự-án> "Lora:500,600" "Charm:700"
python $S/scripts/prep_media.py <dự-án> anh.jpg "clip.mp4#5-12"   # nếu có ảnh, clip
```
Thư mục phim nằm ở `video-projects/<tên>` trong thư mục `videos` của `config.json`; `<dự-án>` ở mọi lệnh là đường dẫn đầy đủ mà `new_project.py` in ra. Đừng tạo dự án hay để file phim ở chỗ khác.

Tên video do `film.mjs` đặt, luôn có ngày giờ và hậu tố của skill (`hau_to` trong `config.json`, skill này là `LO`): bản xem thử `<tên>-xem-truoc-<ngày giờ>-LO.mp4`, bản hoàn chỉnh `<tên>-<ngày giờ>-LO.mp4`. Đừng tự đổi tên.

STYLE.md nêu tốc độ khung khác 24 thì theo nó. Phong cách pixel, vector: `--grain 0`.

Viết `lines.json` (hoặc `python $S/scripts/srt_import.py <dự-án> file.srt`):
```json
{"mode": "flow", "lines": [
  {"id": "c01", "text": "Câu hiện trên phụ đề."},
  {"id": "c02", "text": "Năm 1975.", "speak": "Năm một nghìn chín trăm bảy mươi lăm.", "gap": 0.6}
]}
```
Chưa có giọng nên lấy mốc ước lượng, rồi dựng ba khung tiêu biểu theo `references/dung-canh.md`:
```bash
python $S/scripts/voice.py read <dự-án> --nhap
node $S/scripts/film.mjs stills <dự-án> 1.5 8 15
```
→ **Duyệt 2**

### 4. Giọng
```bash
python $S/scripts/voice.py sample <dự-án> --text "Một câu thật trong kịch bản" --voices "Adam bựa,Thiện Minh,Ngọc Linh"
```
Gửi `voice/thu/nghe-thu.wav` kèm mốc giây từng giọng. Bạn không nghe được, nên đừng khen giọng hay khẳng định phát âm đúng. → **Duyệt 3**, ghi giọng vào `project.json`, rồi `python $S/scripts/voice.py read <dự-án>`. Cách viết lời, chọn giọng, xử lý số và SRT: `references/giong-doc.md`. Chưa ưng câu nào: `--redo c03`.

### 5. Dựng hình, nhạc, tiếng động
Theo `references/dung-canh.md`. Chụp `film.mjs stills` thường xuyên và **mở ảnh ra nhìn**: máy chỉ bắt được chữ tràn, chữ đè, phông thiếu dấu, ảnh hỏng, bản đồ; còn vật bị xén, chủ thể quá nhỏ, tối quá, sai mạch thì phải nhìn.

### 6. Xem trước
```bash
node $S/scripts/film.mjs preview <dự-án>
```
Còn lỗi thì script không dựng. Trải bản xem trước thành ảnh, mỗi giây một khung, xem hết trước khi gửi. Gửi phim 540p kèm điều bạn chưa chắc. → **Duyệt 4**

### 7. Xuất
`node $S/scripts/film.mjs final <dự-án>`, chạy nền nếu phim trên 1 phút. File `video-final/<tên>-<ngày giờ>-LO.mp4` và `.srt` cùng tên; lấy đường dẫn từ dòng `Phim:` và `Phụ đề:` rồi gửi cả hai. Có tải phông thì nhắc nguồn trong `fonts/NGUON.txt`.

## Sửa về sau
Sửa đúng chỗ cần: lời ở `lines.json` rồi `voice.py read` (chỉ câu đổi được đọc lại), hình ở cảnh tương ứng, nhạc ở `nhac.py`, giọng và khổ ở `project.json`, giọng nhân vật ở `vai.json`. Rồi xem trước lại. Đổi khổ là bố cục lại, không cắt.

## Giới hạn cần nói thật
- Không làm được người thật, cảnh quay thật, khớp khẩu hình.
- Manga Panels, Text Flash Cuts, Comic History cần công cụ tạo ảnh AI, chưa hỗ trợ. Whiteboard, Chalkboard, Pen Plotter viết chữ từng nét, chưa có bộ nét tiếng Việt.
- Hợp nhất với phim 20 giây đến 2 phút. Không hứa phim sẽ viral.
- Số liệu, sự kiện cần nguồn; ghi vào `y-do.md`. Không dùng nhân vật, logo, giai điệu của người khác. Giọng clone thuộc về một người thật: chỉ dùng khi người dùng gọi tên giọng đó.
- Không cập nhật thư viện bằng `setup.sh` của nó: bản gốc có quy tắc bản đồ sai. Chỉ dùng `cap_nhat.py` và `cai_thu_vien.py`.
