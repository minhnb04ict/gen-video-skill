# Gen Video Skill

Bộ skill làm video bằng AI cho [Claude Code](https://claude.com/claude-code), [Codex](https://openai.com/codex/) và [Google Antigravity](https://antigravity.google/) trên Windows, hướng dẫn bằng tiếng Việt.

## Cài đặt

Mở Claude Code, Codex hoặc Google Antigravity, dán **một** trong các câu sau:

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

Chưa biết chọn gì thì chỉ dán link và nói "cài skill cho tôi", AI sẽ hỏi. Máy chưa có giọng đọc tiếng Việt thì AI hỏi bạn muốn dùng bộ giọng nào và ưu tiên lựa chọn của bạn; VieNeu chỉ là gợi ý. AI tự kiểm tra máy, xin phép trước khi cài thứ còn thiếu, rồi tải về. Cần khoảng 4 GB trống. Xong thì mở cuộc trò chuyện mới và gõ tên skill.

> **Dành cho AI đang cài giúp người dùng:** đừng chỉ chép thư mục skill. Hãy `git clone` repo này rồi làm theo [AGENTS.md](AGENTS.md); mỗi skill có `scripts/cai_dat.py` để cài luôn các công cụ nó cần.

## Dùng được ở đâu

Skill chỉ cài qua AI agent, không có file cài riêng. Bộ cài đầy đủ (giọng đọc bạn chọn, phong cách, công cụ dựng phim) dành cho AI chạy được lệnh trên máy Windows của bạn.

| AI | Cài được | Gọi skill |
|---|---|---|
| Claude Code | Có | `/explainer-video` |
| Codex | Có | `$explainer-video` |
| Google Antigravity (của Google, chạy Gemini) | Có | `/explainer-video` |
| Gemini CLI | Có | Nói "dùng skill explainer-video" |
| Ứng dụng Gemini, chế độ Nhiệm vụ | Có, bằng bản riêng, xem ngay dưới | `/explainer-video` hoặc `@explainer-video` |

**Không cần nhớ tên skill.** Cứ mô tả video bạn muốn, AI tự chọn skill hợp nhất trong số đã cài:

| Bạn nói | Skill được chọn |
|---|---|
| "Vì sao lá cây đổi màu, làm cho tôi cái short" | `explainer-video` |
| "Làm phim ngắn về bà ngoại tôi, buồn nhẹ" | `lemo-opuscar-video` |
| "Quảng cáo 20 giây cho quán trà sữa" | `hyperframes-threejs-ffmpeg-video` |

AI nói đã chọn skill nào và vì sao, bạn muốn đổi thì cứ nói. Gõ thẳng tên skill thì AI dùng đúng skill đó; nếu một skill khác bạn đã cài hợp hơn rõ rệt, AI nhắc một câu và để bạn quyết. Bạn cài skill nào thì AI chỉ dùng và gợi ý trong số đó, không đòi cài thêm.

Muốn dùng ở nhiều AI cùng lúc thì nói thêm "cài cho cả Claude Code, Codex và Gemini". Khi cập nhật từ một AI, các AI còn lại cũng nhận bản mới.

### Dùng trong ứng dụng Gemini

Ứng dụng Gemini có thể từ chối skill có file mã, nên có bản riêng trong thư mục [`gemini`](gemini), chỉ gồm hướng dẫn bằng chữ. Bản này đọc lời bằng giọng Gemini TTS của Google (Kore, Puck, Zephyr...), không cần API key. Chọn một trong hai cách:

- **Dùng ngay:** chọn Nhiệm vụ rồi dán câu này, đổi tên skill nếu cần:
  ```text
  Đọc https://raw.githubusercontent.com/minhnb04ict/gen-video-skill/main/gemini/explainer-video/SKILL.md và các file .md nó nhắc tới, rồi làm video theo đúng bản đó cho tôi. Bỏ qua kỹ năng cùng tên đã cài trong Gemini nếu có.
  ```
- **Lưu thành skill:** tải repo về máy (nút Code, Download ZIP) và giải nén. Vào gemini.google.com, chọn Tùy chỉnh, Skills, Tạo, Tải lên, rồi chọn thư mục `gemini/explainer-video`. Mỗi lần tải lên một skill. Đừng chọn thư mục trong `skills`, vì đó là bản có mã.
- **Đã lưu bản cũ trong Gemini:** xóa bản cũ ở mục Kỹ năng rồi tải bản mới lên. Còn bản cũ thì Gemini có thể dùng nó thay cho link bạn dán.

Gemini cần mạng cho máy tính từ xa: bật "Network access for remote computer" trong cài đặt Nhiệm vụ. Google đang mở dần tùy chọn này nên có thể tài khoản của bạn chưa có.

## Danh sách skill

<!-- DANH-SACH: skill-packaging.py tự tạo bảng này từ các file goi.json, đừng sửa tay -->

| Skill | Làm gì | Dùng công cụ | Phiên bản |
|---|---|---|---|
| [`/explainer-video`](skills/explainer-video/README.md) | Từ ý tưởng, kịch bản hoặc file SRT thành video giải thích có giọng đọc tiếng Việt | Explainer Video, giọng đọc tự chọn (gợi ý VieNeu-TTS) | 1.7 |
| [`/hyperframes-threejs-ffmpeg-video`](skills/hyperframes-threejs-ffmpeg-video/README.md) | Video đồ họa chuyển động và 3D: giới thiệu sản phẩm, quảng cáo, chữ động, số liệu, thế giới khối, lồng ảnh và clip | HyperFrames, Three.js, GSAP, seek2mp4, FFmpeg, giọng đọc tự chọn (gợi ý VieNeu-TTS) | 1.4 |
| [`/lemo-opuscar-video`](skills/lemo-opuscar-video/README.md) | Phim ngắn nghệ thuật, kể chuyện tiếng Việt theo 99 phong cách (giấy cắt, màu nước, hoạt hình, 3D thu nhỏ...) | Lemo-Opuscar, giọng đọc tự chọn (gợi ý VieNeu-TTS) | 1.7 |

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
