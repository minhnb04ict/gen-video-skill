# Quản lý và thêm skill

Bản để chỉnh sửa hằng ngày nằm ngoài repo, ở `skills\<tên>` cạnh `skill-packaging.py`. Repo giữ bản để chia sẻ. **Luôn sửa bản hằng ngày trước, rồi để `skill-packaging.py` chép sang**; trong repo chỉ sửa `README.md` và `goi.json` của skill, các file khác sẽ bị ghi đè.

## Thêm skill mới

1. Làm skill ở `skills\<tên>\SKILL.md`. Phần đầu có đoạn "Quy tắc chung" chép từ skill có sẵn. Lệnh dựng phim gọi `scripts/quy_tac.py` trước khi dựng và dừng khi nó báo không đạt.
2. `python skill-packaging.py --moi <tên>`: chép phần dùng chung còn thiếu (bộ cài, giọng đọc, quy tắc, cập nhật), tạo `config.json` và khung trong repo.
3. Viết phần riêng của skill:
   - `ban.json`: kho gốc của bộ dựng hình, bản đã thử. Skill không cần kho riêng thì bỏ.
   - `scripts/cai_thu_vien.py`: cài bộ dựng hình đó. Gọi `cai(chuan_bi)` của `kho_goc.py`.
   - `scripts/check.py`: mã thoát 1 khi thiếu công cụ.
   - `scripts/new_project.py`: tạo phim trong `video-projects`, lấy từ biến `DU_AN` của `common.py`.
   - `scripts/film.mjs`: `final <dự-án>` đưa MP4 và SRT vào `video-final`. Bài cài thử xuất một phim thật để kiểm tra chỗ này.
   - `config.json`: mục `hau_to`, 2 đến 4 chữ in hoa viết tắt tên skill, không trùng skill khác (đang có `EV`, `LO`, `HF`). `film.mjs` đặt tên `<tên>-<ngày giờ>-<hậu tố>.mp4`, bản xem thử `<tên>-xem-truoc-<ngày giờ>-<hậu tố>.mp4`; bài cài thử kiểm tra đúng mẫu này.
   - `scripts/thu_phim.py`: dựng một phim ngắn từ đầu tới cuối, mã thoát 0 là đạt.
   - `goi.json` (thêm `"node": "22.19"` nếu cần Node.js mới hơn 20), `README.md` trong repo, và câu cài skill mới trong `README.md` chính.
4. `python skill-packaging.py --thu <tên>` cho tới khi đạt, rồi `python skill-packaging.py --thu` để chắc skill mới không làm hỏng skill cũ.
5. Commit, push.

Gói Python riêng của bộ dựng hình phải cài vào môi trường riêng của nó (xem `cai_thu_vien.py` của `lemo-opuscar-video`), không cài thêm vào `vieneu`, vì mọi skill dùng chung chỗ đó.

## Cập nhật một skill

1. Sửa bản hằng ngày, tăng `phien_ban` trong `goi.json` của skill đó.
2. `python skill-packaging.py --thu`: chép, kiểm tra, cài thử như người dùng mới cho Claude Code, Codex và Gemini. Không đạt thì chưa push.
3. Commit, push. Người khác cài từ link nên nhận ngay bản mới; không cần file zip hay Release.

Đổi phần dùng chung (danh sách `CHUNG` trong `skill-packaging.py`) thì chép sang mọi skill và tăng phiên bản mọi skill.

**Nâng bộ dựng hình:** theo `references/cap-nhat.md` của skill. Đổi xong, `ban.json` ghi bản mới; đóng gói và phát hành thì người khác cập nhật skill sẽ được nâng theo.

Mỗi skill có số phiên bản riêng. Sửa skill này không cần phát hành lại skill khác.

## Quy tắc để không lẫn

- Tên thư mục, `name` trong SKILL.md và lệnh gõ trong Claude Code phải giống nhau: chữ thường không dấu, có gạch ngang, theo công cụ hoặc loại video. Tên không được trùng.
- Người dùng thường chỉ tả ý tưởng, không gọi tên skill. AI chọn skill dựa vào `description` trong SKILL.md, nên viết theo thứ tự: phim giúp người xem làm gì; các loại video thuộc về skill này; "tự dùng khi" kèm một hai câu nói thật của người dùng; đuôi tên phim của skill; loại nào thì nhường skill khác. Đừng ghi tên skill khác, vì người dùng có thể không cài nó: viết "nhường skill chuyên loại đó nếu có trong danh sách skill, không có thì vẫn dùng skill này". Hai mô tả na ná nhau sẽ khiến AI gọi nhầm. Tối đa 1.024 ký tự.
- Chép nguyên mục "Đúng skill chưa" trong SKILL.md từ skill có sẵn, đặt trước "Bắt đầu". Nhờ mục này, skill được gọi nhầm sẽ tự chuyển sang skill hợp hơn, kể cả skill thêm sau. `skill-packaging.py` báo lỗi nếu thiếu.
- Thêm skill mới thì xem lại mô tả các skill cũ: loại video nào nay thuộc về skill mới thì chuyển sang phần "nhường" ở skill cũ. Sửa cả bản `gemini/`.
- `SKILL.md` theo chuẩn [Agent Skills](https://agentskills.io/specification) để AI nào cũng đọc được. `skill-packaging.py` kiểm tra: mục được phép ở phần mở đầu, độ dài mô tả, dung lượng file, tên thư mục.
- Hướng dẫn trong skill không dựa vào tính năng riêng của một AI. Nơi từng AI tìm skill chỉ ghi ở `scripts/noi_cai.py`.
- Mỗi skill tự đủ, không gọi file của skill khác. Người dùng có thể chỉ cài một cái.
- Commit bắt đầu bằng tên skill: `explainer-video: sửa ngắt phụ đề`.
- Không ghi cứng thư mục máy bạn trong skill: đường dẫn chỉ lấy từ `config.json`, bộ cài điền theo máy người dùng.
- Không đưa lên: API key, giọng clone, video, đường dẫn máy riêng. `skill-packaging.py` sẽ chặn những thứ nó nhận ra, nhưng vẫn nên tự xem lại trước khi push. Skill cần API key thì hướng dẫn người dùng tự đặt bằng biến môi trường.

## Bản cho ứng dụng Gemini

Ứng dụng Gemini có thể từ chối skill có file mã, nên mỗi skill có thêm bản chỉ có chữ ở `gemini/<tên>`.

- Viết tay: `SKILL.md`. Chép `references/giong-gemini.md` từ skill có sẵn, giữ giống nhau. Chỉ được có file `.md`, và không giấu mã trong đó.
- Tự tạo: `rules/` và `references/phong-cach.md`. Quy tắc nào có nhắc tới file mã thì viết thêm bản chữ cạnh nó trong `rules`, tên `<quy tắc>.gemini.md`.
- Sửa quy trình ở `skills/<tên>` thì xem bản này có cần sửa theo không.
