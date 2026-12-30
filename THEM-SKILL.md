# Quản lý và thêm skill

Bản để chỉnh sửa hằng ngày nằm ngoài repo, ở `skills\<tên>` cạnh `dong-goi.py`. Repo giữ bản để chia sẻ. **Luôn sửa bản hằng ngày trước, rồi để `dong-goi.py` chép sang**; trong repo chỉ sửa `README.md` và `goi.json` của skill, các file khác sẽ bị ghi đè.

## Thêm skill mới

1. Làm skill ở `skills\<tên>\SKILL.md` và dùng thử cho chạy tốt.
2. `python dong-goi.py --moi <tên>` tạo khung thư mục trong repo.
3. Điền `goi.json` và `README.md` của skill. Cần tải thêm công cụ thì chép `scripts/cai_dat.py` từ skill có sẵn vào bản hằng ngày và thêm phần của skill mới; file này phải giống hệt nhau ở mọi skill. Thêm câu cài skill mới vào `README.md` chính.
4. `python dong-goi.py <tên>` chép skill, kiểm tra, cập nhật bảng ở README và tạo file zip.
5. Commit, push, tạo Release.

## Cập nhật một skill

1. Tăng `phien_ban` trong `goi.json` của skill đó.
2. `python dong-goi.py <tên>`, commit, push.
3. Tạo Release với tag `<tên>-v<phiên bản>`, ví dụ `explainer-video-v1.1`, kèm file zip vừa tạo.

Mỗi skill có số phiên bản riêng. Sửa skill này không cần phát hành lại skill khác.

## Quy tắc để không lẫn

- Tên thư mục, `name` trong SKILL.md và lệnh gõ trong Claude Code phải giống nhau: chữ thường không dấu, có gạch ngang, theo công cụ hoặc loại video. Tên không được trùng.
- Mô tả trong SKILL.md phải nói rõ **khi nào dùng skill này thay vì skill kia**. Claude chọn skill dựa vào mô tả, nên hai mô tả na ná nhau sẽ khiến nó gọi nhầm.
- Mỗi skill tự đủ, không gọi file của skill khác. Người dùng có thể chỉ cài một cái.
- Commit bắt đầu bằng tên skill: `explainer-video: sửa ngắt phụ đề`.
- Không đưa lên: API key, giọng clone, video, đường dẫn máy riêng. `dong-goi.py` sẽ chặn những thứ nó nhận ra, nhưng vẫn nên tự xem lại trước khi push. Skill cần API key thì hướng dẫn người dùng tự đặt bằng biến môi trường.
