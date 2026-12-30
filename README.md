# Gen Video Skill

Bộ skill làm video bằng AI cho [Claude Code](https://claude.com/claude-code), hướng dẫn bằng tiếng Việt. Mỗi skill nằm trong một thư mục riêng, có hướng dẫn và cách cài riêng. Bạn chỉ cần cài skill mình dùng.

## Danh sách skill

<!-- DANH-SACH: dong-goi.py tự tạo bảng này từ các file goi.json, đừng sửa tay -->

| Skill | Làm gì | Dùng công cụ | Phiên bản |
|---|---|---|---|
| [`/explainer-video`](skills/explainer-video/README.md) | Từ ý tưởng, kịch bản hoặc file SRT thành video giải thích có giọng đọc tiếng Việt | Explainer Video, VieNeu-TTS | 1.0 |
| [`/lemo-opuscar-video`](skills/lemo-opuscar-video/README.md) | Phim ngắn nghệ thuật, kể chuyện tiếng Việt theo 99 phong cách (giấy cắt, màu nước, hoạt hình, 3D thu nhỏ...) | Lemo-Opuscar, VieNeu-TTS | 1.0 |

<!-- HET-DANH-SACH -->

## Cài một skill

1. Bấm vào tên skill ở bảng trên để đọc yêu cầu máy và hướng dẫn cài chi tiết.
2. Vào [**Releases**](https://github.com/minhnb04ict/gen-video-skill/releases), tải file zip **có tên bắt đầu bằng tên skill đó**.
3. Giải nén, rồi làm theo hướng dẫn trong `README.md` của skill.

Chưa có bản nào trong Releases thì bấm **Code → Download ZIP**, giải nén và mở thư mục `skills\<tên skill>`.

## Cấu trúc

```text
gen-video-skill/
├── README.md            trang này
├── LICENSE
├── THEM-SKILL.md        dành cho người quản lý repo
└── skills/
    └── <tên skill>/     mỗi skill một thư mục, không dùng chung file với skill khác
        ├── README.md    hướng dẫn cài và dùng
        ├── goi.json     phiên bản, mô tả
        ├── cai-dat.*    bộ cài, nếu skill cần
        └── skill/       phần được đặt vào Claude Code
```

## Báo lỗi

Mở [**Issues**](https://github.com/minhnb04ict/gen-video-skill/issues), ghi **tên skill** ở đầu tiêu đề và dán thông báo lỗi. Nhớ xóa tên người dùng và đường dẫn riêng trước khi dán.

## Giấy phép

Mã trong repo này: [MIT](LICENSE). Công cụ và mô hình bên thứ ba mà từng skill dùng giữ giấy phép riêng, ghi trong README của skill đó. Đây là dự án độc lập, không phải của các tác giả đó.
