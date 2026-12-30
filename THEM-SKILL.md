# Quản lý và thêm skill

Bản để chỉnh sửa hằng ngày nằm ngoài repo, ở `skills\<tên>` cạnh `dong-goi.py`. Repo giữ bản để chia sẻ. **Luôn sửa bản hằng ngày trước, rồi để `dong-goi.py` chép sang**; trong repo chỉ sửa `README.md` và `goi.json` của skill, các file khác sẽ bị ghi đè.

## Thêm skill mới

1. Làm skill ở `skills\<tên>\SKILL.md`. Phần đầu có đoạn "Quy tắc chung của người dùng" chép từ skill có sẵn. Lệnh dựng phim gọi `scripts/quy_tac.py` trước khi dựng và dừng khi nó báo không đạt.
2. `python dong-goi.py --moi <tên>`: chép phần dùng chung còn thiếu (bộ cài, giọng đọc, quy tắc, cập nhật), tạo `config.json` và khung trong repo.
3. Viết phần riêng của skill:
   - `ban.json`: kho gốc của bộ dựng hình, bản đã thử. Skill không cần kho riêng thì bỏ.
   - `scripts/cai_thu_vien.py`: cài bộ dựng hình đó. Gọi `cai(chuan_bi)` của `kho_goc.py`.
   - `scripts/check.py`: mã thoát 1 khi thiếu công cụ.
   - `scripts/thu_phim.py`: dựng một phim ngắn từ đầu tới cuối, mã thoát 0 là đạt.
   - `goi.json`, `README.md` trong repo, và câu cài skill mới trong `README.md` chính.
4. `python dong-goi.py --thu <tên>` cho tới khi đạt, rồi `python dong-goi.py --thu` để chắc skill mới không làm hỏng skill cũ.
5. Commit, push.

Gói Python riêng của bộ dựng hình phải cài vào môi trường riêng của nó (xem `cai_thu_vien.py` của `lemo-opuscar-video`), không cài thêm vào `vieneu`, vì mọi skill dùng chung chỗ đó.

## Cập nhật một skill

1. Sửa bản hằng ngày, tăng `phien_ban` trong `goi.json` của skill đó.
2. `python dong-goi.py --thu`: chép, kiểm tra, cài thử như người dùng mới cho cả Claude Code và Codex. Không đạt thì chưa push.
3. Commit, push. Người khác cài từ link nên nhận ngay bản mới; không cần file zip hay Release.

Đổi phần dùng chung (danh sách `CHUNG` trong `dong-goi.py`) thì chép sang mọi skill và tăng phiên bản mọi skill.

**Nâng bộ dựng hình:** theo `references/cap-nhat.md` của skill. Đổi xong, `ban.json` ghi bản mới; đóng gói và phát hành thì người khác cập nhật skill sẽ được nâng theo.

Mỗi skill có số phiên bản riêng. Sửa skill này không cần phát hành lại skill khác.

## Quy tắc để không lẫn

- Tên thư mục, `name` trong SKILL.md và lệnh gõ trong Claude Code phải giống nhau: chữ thường không dấu, có gạch ngang, theo công cụ hoặc loại video. Tên không được trùng.
- Mô tả trong SKILL.md phải nói rõ **khi nào dùng skill này thay vì skill kia**. Claude chọn skill dựa vào mô tả, nên hai mô tả na ná nhau sẽ khiến nó gọi nhầm.
- Mỗi skill tự đủ, không gọi file của skill khác. Người dùng có thể chỉ cài một cái.
- Commit bắt đầu bằng tên skill: `explainer-video: sửa ngắt phụ đề`.
- Không ghi cứng thư mục máy bạn trong skill: đường dẫn chỉ lấy từ `config.json`, bộ cài điền theo máy người dùng.
- Không đưa lên: API key, giọng clone, video, đường dẫn máy riêng. `dong-goi.py` sẽ chặn những thứ nó nhận ra, nhưng vẫn nên tự xem lại trước khi push. Skill cần API key thì hướng dẫn người dùng tự đặt bằng biến môi trường.
