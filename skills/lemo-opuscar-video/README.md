# lemo-opuscar-video: phim ngắn nghệ thuật tiếng Việt

Một skill trong bộ [**Gen Video Skill**](https://github.com/minhnb04ict/gen-video-skill).

Skill cho [Claude Code](https://claude.com/claude-code) trên Windows: biến một ý tưởng, kịch bản hoặc file SRT thành phim ngắn có phong cách mỹ thuật, giọng đọc tiếng Việt, nhạc và tiếng động. Hình và giọng được tạo ngay trên máy bạn, không mất phí API.

> Đây là dự án độc lập, không phải của tác giả Lemo-Opuscar hay VieNeu. Skill dùng [Lemo-Opuscar](https://github.com/lemomo-ai/lemo-opuscar) để dựng hình và [VieNeu-TTS](https://github.com/pnnbao97/VieNeu-TTS) để đọc lời.

Làm video giải thích kiến thức, hướng dẫn, số liệu thì dùng [`explainer-video`](../explainer-video/README.md). Hai skill cài cùng một thư mục được và dùng chung giọng đọc.

**Mục lục:** [Làm được gì](#làm-được-gì) · [Cần có trước](#cần-có-trước) · [Cài đặt](#cài-đặt) · [Dùng lần đầu](#dùng-lần-đầu) · [Đổi mặc định](#đổi-mặc-định) · [Cập nhật](#cập-nhật) · [Gỡ cài đặt](#gỡ-cài-đặt) · [Khi gặp lỗi](#khi-gặp-lỗi) · [Giấy phép](#giấy-phép)

## Làm được gì

- Bắt đầu từ con số không (skill gợi 5 ý tưởng), từ một ý tưởng, một kịch bản, hoặc một file SRT. Ảnh và clip không bắt buộc.
- 99 phong cách: giấy cắt, màu nước, tranh khắc, hoạt hình, phim cũ, pixel, 3D thu nhỏ... Trong đó Manga Panels, Text Flash Cuts và Comic History cần công cụ tạo ảnh AI nên chưa hỗ trợ.
- Nhiều nhân vật, mỗi người một giọng: người lớn, trẻ em, người già, nam, nữ.
- Phim dài chia thành nhiều phần, giữ nhân vật và bối cảnh thống nhất.
- Chỉ dùng phông có đủ dấu tiếng Việt.
- Bản đồ theo quy tắc Việt Nam: chặn đường lưỡi bò, Hoàng Sa và Trường Sa ghi đúng tên và chủ quyền. Bộ cài gỡ hướng dẫn bản đồ sai trong thư viện gốc.
- Xuất MP4 1080p kèm file SRT.

**Không làm được:** người thật, cảnh quay thật, khớp khẩu hình. Whiteboard, Chalkboard và Pen Plotter chưa viết từng nét được chữ có dấu.

## Cần có trước

| Thứ cần có | Ghi chú |
|---|---|
| Windows 10 hoặc 11, 64-bit | Chưa hỗ trợ macOS và Linux |
| [Claude Code](https://claude.com/claude-code) | Đã đăng nhập và dùng được |
| Khoảng 4 GB trống | Cài xong chiếm khoảng 2 GB, gồm giọng đọc và thư viện phong cách |
| Mạng Internet | Chỉ cần lúc cài. Dựng hình và đọc giọng không cần mạng, riêng Claude Code thì có |

Không cần card đồ họa rời để tạo giọng. Bộ cài còn cần năm công cụ dưới đây. **Chưa biết máy có đủ chưa thì cứ sang phần Cài đặt**: bộ cài tự kiểm tra và chỉ ra thứ còn thiếu.

| Công cụ | Lệnh cài, chạy trong PowerShell |
|---|---|
| Git | `winget install -e --id Git.Git` |
| Node.js 20 trở lên | `winget install -e --id OpenJS.NodeJS.LTS` |
| Python 3.12 | `winget install -e --id Python.Python.3.12` |
| FFmpeg | `winget install -e --id Gyan.FFmpeg` |
| Chrome hoặc Edge | `winget install -e --id Google.Chrome` |

Máy đã có Python bản khác vẫn cần thêm 3.12. Hai bản nằm cạnh nhau, không ảnh hưởng tới nhau.

## Cài đặt

### Bước 1. Tải về

- **Cách dễ nhất:** vào mục [**Releases**](https://github.com/minhnb04ict/gen-video-skill/releases), tải file có tên bắt đầu bằng `lemo-opuscar-video-v`.
- Nếu chưa có bản nào trong Releases: ở [trang chính của repo](https://github.com/minhnb04ict/gen-video-skill), bấm nút xanh **Code → Download ZIP**. Sau khi giải nén, mở thư mục `skills\lemo-opuscar-video`.

### Bước 2. Giải nén

Bấm chuột phải vào file zip, chọn **Extract All**. Đừng chạy file ngay trong cửa sổ zip, vì bộ cài sẽ không tìm thấy các file đi kèm.

### Bước 3. Chạy bộ cài

Mở thư mục vừa giải nén, bấm đúp **`cai-dat.bat`**.

Windows có thể hiện cảnh báo màu xanh vì file được tải từ mạng. Chọn **More info → Run anyway**. Muốn chắc chắn, bạn mở `cai-dat.ps1` bằng Notepad để xem trước nó làm gì.

### Bước 4. Cài thứ còn thiếu, nếu được yêu cầu

Nếu máy thiếu công cụ, cửa sổ sẽ in ra danh sách lệnh, ví dụ:

```text
Máy còn thiếu. Mở PowerShell, chạy từng lệnh sau, rồi ĐÓNG cửa sổ này và chạy lại cai-dat.bat:
  winget install -e --id Gyan.FFmpeg
```

1. Mở menu Start, gõ `PowerShell` và mở nó.
2. Dán từng lệnh, bấm Enter, đợi xong mới sang lệnh sau.
3. Đóng cửa sổ bộ cài rồi bấm đúp `cai-dat.bat` lần nữa. Phải mở lại thì Windows mới nhận công cụ vừa cài.

### Bước 5. Chọn thư mục

Bộ cài hỏi muốn cài vào đâu. Bấm **Enter** để dùng thư mục `GenVideo` trong thư mục người dùng, hoặc gõ đường dẫn khác như `D:\GenVideo`. Video làm ra cũng nằm ở đây.

### Bước 6. Đợi tải xong

Bộ cài chạy sáu phần, từ `1/6` đến `6/6`, và tải tổng cộng khoảng 1 GB. Đứt mạng thì chạy lại `cai-dat.bat` với đúng thư mục đó, phần đã xong được bỏ qua. Khi thấy dòng này là xong:

```text
CÀI XONG. Mở cuộc trò chuyện mới trong Claude Code rồi gõ /lemo-opuscar-video
```

### Cài bằng dòng lệnh

Dành cho người quen dùng Git:

```powershell
git clone https://github.com/minhnb04ict/gen-video-skill.git
cd gen-video-skill\skills\lemo-opuscar-video
powershell -ExecutionPolicy Bypass -File .\cai-dat.ps1 -Thu-muc D:\GenVideo
```

### Bộ cài thay đổi gì trên máy

- Tạo hai thư mục `lemo-opuscar` (thư viện phong cách) và `vieneu` (giọng đọc) trong thư mục bạn chọn.
- Đặt skill vào `C:\Users\<tên bạn>\.claude\skills\lemo-opuscar-video`. Nếu ở đó đã có skill trùng tên, bản cũ được cất vào thư mục cài.
- Không sửa Python hay các chương trình khác của bạn.

**Đừng đổi tên hay di chuyển thư mục cài.** Lỡ rồi thì chạy lại bộ cài và chọn vị trí mới.

## Dùng lần đầu

Mở một **cuộc trò chuyện mới** trong Claude Code, gõ `/lemo-opuscar-video` rồi nói điều bạn muốn:

| Bạn đang có | Thử nói |
|---|---|
| Chưa có gì | `/lemo-opuscar-video Tôi chưa có ý tưởng, gợi ý giúp tôi` |
| Một ý tưởng | `/lemo-opuscar-video Làm phim 30 giây về chiếc xe đạp cũ của bố` |
| Kịch bản | `/lemo-opuscar-video Dựng video từ kịch bản này: ...` |
| File SRT | `/lemo-opuscar-video Biến file D:\phu-de.srt thành video` |
| Ảnh, clip | Thêm vào câu trên: `dùng các ảnh trong D:\anh-du-lich` |
| Một câu hỏi | `/lemo-opuscar-video Có phong cách nào hợp với chuyện cổ tích ban đêm?` |

Skill dừng bốn lần để bạn quyết định:

1. **Kịch bản, phong cách, bảng cảnh.** Nên sửa nhiều nhất ở bước này.
2. **Ba khung hình mẫu**, để biết phim sẽ trông ra sao.
3. **Giọng đọc:** nghe thử rồi chọn. Claude không nghe được âm thanh, nên bạn là người duyệt.
4. **Bản xem trước:** ưng rồi mới xuất 1080p.

Phim hoàn chỉnh nằm ở `<thư mục cài>\<tên video>\xuat\`, tên file kèm ngày giờ nên không đè bản cũ. Máy cần vài phút để dựng một phim khoảng 30 giây.

## Đổi mặc định

Nói thẳng với Claude, ví dụ "từ giờ dùng giọng Trúc Ly và khổ ngang". Hoặc tự sửa `config.json` trong thư mục skill:

| Mục | Ý nghĩa | Ví dụ |
|---|---|---|
| `voice` | Giọng đọc | `Adam bựa`, `Trúc Ly`, `Thiện Minh` |
| `aspect` | Khổ hình | `9:16`, `16:9` |
| `fps` | Số khung hình mỗi giây | `24`, `30` |
| `grain` | Hạt phim, 0 là tắt | `0`, `2` |
| `captions` | Phụ đề trên hình | `true`, `false` |

## Cập nhật

1. Tải bản mới và giải nén.
2. Chạy `cai-dat.bat`, chọn **đúng thư mục đã cài trước đó**.

Phần đã tải được giữ lại. Đừng cập nhật thư viện bằng `setup.sh` của nó, vì bản gốc có quy tắc bản đồ sai. Video và sổ ý tưởng không bị đụng tới. Nếu bạn từng sửa `config.json`, hãy sửa lại sau khi cập nhật; bản cũ nằm trong thư mục `skill-cu-…` ở thư mục cài.

## Gỡ cài đặt

1. Chép các video muốn giữ ra chỗ khác.
2. Xóa `C:\Users\<tên bạn>\.claude\skills\lemo-opuscar-video`.
3. Xóa thư mục cài.

Git, Node.js, Python, FFmpeg và Chrome là chương trình riêng, gỡ trong Settings của Windows nếu không cần.

## Khi gặp lỗi

| Hiện tượng | Cách xử lý |
|---|---|
| Cài FFmpeg, Git... xong vẫn báo thiếu | Đóng cửa sổ bộ cài rồi mở lại. Vẫn báo thiếu thì khởi động lại máy |
| `winget` không được nhận ra | Cài **App Installer** từ Microsoft Store, hoặc tải công cụ từ trang chính thức của nó |
| "Không tải được từ GitHub", "Không cài được VieNeu", "Không tải được mô hình giọng" | Kiểm tra mạng, tắt VPN hoặc proxy nếu có, rồi chạy lại |
| "Ổ đĩa chỉ còn ... GB" | Dọn ổ đĩa, hoặc chọn thư mục ở ổ khác |
| "đã có nhưng không phải thư viện Lemo-Opuscar" | Thư mục bạn chọn có sẵn thư mục `lemo-opuscar` khác. Chọn chỗ khác |
| "Chưa gỡ sạch quy tắc bản đồ cũ" | Đừng dùng thư viện lúc này. Chạy lại bộ cài; vẫn báo thì mở Issues |
| Gõ `/lemo-opuscar-video` không thấy skill | Mở cuộc trò chuyện mới, hoặc đóng hẳn Claude Code rồi mở lại |
| Skill báo thiếu VieNeu hay thư viện | Thư mục cài đã bị đổi tên hoặc di chuyển. Chạy lại bộ cài |
| Giọng đọc sai một từ hoặc con số | Nhờ Claude đổi cách đọc riêng câu đó, ví dụ "câu 3 đọc là hai phẩy năm" |

Vẫn chưa được thì mở [**Issues**](https://github.com/minhnb04ict/gen-video-skill/issues), ghi `lemo-opuscar-video` ở đầu tiêu đề và dán nội dung cửa sổ cài đặt hoặc thông báo lỗi. Nhớ xóa tên người dùng và đường dẫn riêng trước khi dán.

## Giấy phép

Mã của skill này: MIT, xem file `LICENSE`.

Những phần sau không nằm trong repo. Bộ cài tải chúng từ nguồn gốc và chúng giữ giấy phép riêng:

- [Lemo-Opuscar](https://github.com/lemomo-ai/lemo-opuscar), lemomo-ai: mã nguồn MIT, tài liệu và phim mẫu CC BY-NC 4.0
- [VieNeu-TTS](https://github.com/pnnbao97/VieNeu-TTS) và [mô hình v3 Turbo](https://huggingface.co/pnnbao-ump/VieNeu-TTS-v3-Turbo), pnnbao: Apache 2.0
- [MOSS Audio Tokenizer Nano](https://huggingface.co/OpenMOSS-Team/MOSS-Audio-Tokenizer-Nano-ONNX), OpenMOSS: Apache 2.0

Chỉ nhân bản giọng của người đã đồng ý. Kiểm tra lại số liệu trong video trước khi đăng.
