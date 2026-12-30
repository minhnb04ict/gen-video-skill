# Gen Video Skill

Bộ skill làm video bằng AI cho [Claude Code](https://claude.com/claude-code) và [Codex](https://openai.com/codex/) trên Windows, hướng dẫn bằng tiếng Việt.

## Cài đặt

Mở Claude Code hoặc Codex, dán **một** trong các câu sau:

```text
Cài tất cả skill từ https://github.com/minhnb04ict/gen-video-skill cho tôi
```

```text
Cài skill explainer-video từ https://github.com/minhnb04ict/gen-video-skill cho tôi
```

```text
Cài skill lemo-opuscar-video từ https://github.com/minhnb04ict/gen-video-skill cho tôi
```

```text
Cài skill hyperframes-threejs-ffmpeg-video từ https://github.com/minhnb04ict/gen-video-skill cho tôi
```

Chưa biết chọn gì thì chỉ dán link và nói "cài skill cho tôi", AI sẽ hỏi. Máy chưa có giọng đọc tiếng Việt thì AI gợi ý cài VieNeu, hoặc nối bộ giọng khác mà bạn chọn. AI tự kiểm tra máy, xin phép trước khi cài thứ còn thiếu, rồi tải về. Cần khoảng 4 GB trống. Xong thì mở cuộc trò chuyện mới và gõ tên skill.

> **Dành cho AI đang cài giúp người dùng:** đừng chỉ chép thư mục skill. Hãy `git clone` repo này rồi làm theo [AGENTS.md](AGENTS.md); mỗi skill có `scripts/cai_dat.py` để cài luôn các công cụ nó cần.

## Danh sách skill

<!-- DANH-SACH: skill-packaging.py tự tạo bảng này từ các file goi.json, đừng sửa tay -->

| Skill | Làm gì | Dùng công cụ | Phiên bản |
|---|---|---|---|
| [`/explainer-video`](skills/explainer-video/README.md) | Từ ý tưởng, kịch bản hoặc file SRT thành video giải thích có giọng đọc tiếng Việt | Explainer Video, VieNeu-TTS | 1.4 |
| [`/hyperframes-threejs-ffmpeg-video`](skills/hyperframes-threejs-ffmpeg-video/README.md) | Video đồ họa chuyển động và 3D: giới thiệu sản phẩm, quảng cáo, chữ động, số liệu, thế giới khối, lồng ảnh và clip | HyperFrames, Three.js, GSAP, seek2mp4, FFmpeg, VieNeu-TTS | 1.1 |
| [`/lemo-opuscar-video`](skills/lemo-opuscar-video/README.md) | Phim ngắn nghệ thuật, kể chuyện tiếng Việt theo 99 phong cách (giấy cắt, màu nước, hoạt hình, 3D thu nhỏ...) | Lemo-Opuscar, VieNeu-TTS | 1.4 |

<!-- HET-DANH-SACH -->

## Video nằm ở đâu

Mọi skill dùng chung hai thư mục trong nơi bạn chọn lúc cài:

| Thư mục | Bên trong |
|---|---|
| `video-projects\<tên video>\` | Mỗi video một thư mục: lời, giọng, hình và bản xem thử (trong `xem-truoc`), để sửa lại về sau |
| `video-final\` | Phim hoàn chỉnh của mọi skill, MP4 kèm SRT |

Tên file có ngày giờ và hậu tố cho biết skill nào làm ra: `EV` là explainer-video, `LO` là lemo-opuscar-video, `HF` là hyperframes-threejs-ffmpeg-video. Ví dụ `vi-sao-hoang-hon-do-20261230124105-EV.mp4`, bản xem thử là `vi-sao-hoang-hon-do-xem-truoc-20261230124105-EV.mp4`.

## Cấu trúc

```text
gen-video-skill/
├── README.md            trang này
├── AGENTS.md            các bước để AI cài giúp bạn
├── CLAUDE.md            trỏ tới AGENTS.md
├── LICENSE
├── THEM-SKILL.md        dành cho người quản lý repo
└── skills/
    └── <tên skill>/     mỗi skill một thư mục, không dùng chung file với skill khác
        ├── SKILL.md     phần AI đọc khi dùng skill
        ├── README.md    hướng dẫn cho người dùng
        ├── goi.json     phiên bản, mô tả
        └── scripts/cai_dat.py   bộ cài
```

## Báo lỗi

Mở [**Issues**](https://github.com/minhnb04ict/gen-video-skill/issues), ghi **tên skill** ở đầu tiêu đề và dán thông báo lỗi. Nhớ xóa tên người dùng và đường dẫn riêng trước khi dán.

## Giấy phép

Mã trong repo này: [MIT](LICENSE). Công cụ và mô hình bên thứ ba mà từng skill dùng giữ giấy phép riêng, ghi trong README của skill đó. Đây là dự án độc lập, không phải của các tác giả đó.
