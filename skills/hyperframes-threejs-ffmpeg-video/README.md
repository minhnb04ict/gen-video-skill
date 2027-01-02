# hyperframes-threejs-ffmpeg-video: video đồ họa chuyển động và 3D

Một skill trong bộ [**Gen Video Skill**](https://github.com/minhnb04ict/gen-video-skill).

Skill cho [Claude Code](https://claude.com/claude-code), [Codex](https://openai.com/codex/) và [Google Antigravity](https://antigravity.google/) trên Windows: bạn chỉ cần đưa một ý tưởng hoặc file SRT, skill hỏi rõ phần còn thiếu, chờ bạn duyệt, rồi tự kết hợp HyperFrames, Three.js, GSAP, FFmpeg và giọng đọc tiếng Việt thành video. Tất cả chạy trên máy bạn, không mất phí API.

> Đây là dự án độc lập, không phải của tác giả các công cụ trên.

Video giảng giải kiến thức thì dùng [`explainer-video`](../explainer-video/README.md), phim kể chuyện nghệ thuật thì dùng [`lemo-opuscar-video`](../lemo-opuscar-video/README.md). Các skill cài cùng một thư mục được và dùng chung giọng đọc.

**Mục lục:** [Làm được gì](#làm-được-gì) · [Cần có trước](#cần-có-trước) · [Cài đặt](#cài-đặt) · [Dùng lần đầu](#dùng-lần-đầu) · [Đổi mặc định](#đổi-mặc-định) · [Cập nhật](#cập-nhật) · [Gỡ cài đặt](#gỡ-cài-đặt) · [Khi gặp lỗi](#khi-gặp-lỗi) · [Giấy phép](#giấy-phép)

## Làm được gì

- Giới thiệu sản phẩm, ứng dụng, thương hiệu; quảng cáo ngắn; chữ động; số liệu chuyển động; cảnh 3D; thế giới khối (voxel), gạch đồ chơi.
- Bắt đầu từ một ý tưởng, một kịch bản, một file SRT, hoặc chưa có gì (skill gợi 5 ý).
- Đề xuất 3 hướng phong cách hợp nội dung (chất liệu, màu, phông, một cảnh cụ thể). Skill này không có phong cách mẫu dựng sẵn nên không có ảnh để xem trước.
- Hỏi gọn một lượt về nơi đăng, tỷ lệ, độ dài, ảnh và số liệu tham chiếu. Bạn duyệt bản tóm tắt rồi mới bắt đầu làm.
- Lồng ảnh, clip và mô hình 3D `.glb` của bạn vào phim.
- Khổ dọc 9:16, ngang 16:9, vuông 1:1 và 4:5; 30 hoặc 60 khung hình mỗi giây; có nhòe chuyển động.
- Nhiều nhân vật, mỗi người một giọng; phim dài chia thành nhiều phần.
- Phụ đề tô chữ đang đọc, nhạc và tiếng động có sẵn, hoặc dùng nhạc của bạn.
- Bản đồ theo quy tắc Việt Nam: chặn đường lưỡi bò, Hoàng Sa và Trường Sa ghi đúng tên và chủ quyền. Công cụ bản đồ của HyperFrames bị gỡ vì thiếu hai quần đảo này.
- Xuất MP4 1080p kèm file SRT.

**Không làm được:** tạo người thật, cảnh quay thật, khớp khẩu hình. Nhân vật 3D tả thực cần bạn đưa file `.glb`.

## Cần có trước

| Thứ cần có | Ghi chú |
|---|---|
| Windows 10 hoặc 11, 64-bit | Chưa hỗ trợ macOS và Linux |
| [Claude Code](https://claude.com/claude-code), [Codex](https://openai.com/codex/) hoặc [Google Antigravity](https://antigravity.google/) | Đã đăng nhập và dùng được |
| Khoảng 4 GB trống | Cài xong chiếm khoảng 2 GB, gồm giọng đọc và bộ máy dựng phim |
| Mạng Internet | Chỉ cần lúc cài. Dựng hình và đọc giọng không cần mạng, riêng AI thì có |

Không cần card đồ họa rời để tạo giọng. **Nên có card NVIDIA** để dựng hình nhanh: skill được thử trên RTX 2060. Card khác hoặc không có card rời thì chưa thử, có thể chậm hơn nhiều. Bộ cài còn cần năm công cụ dưới đây. **Bạn không phải tự cài**: AI kiểm tra và xin phép cài giúp thứ còn thiếu.

| Công cụ | Lệnh cài, chạy trong PowerShell |
|---|---|
| Git | `winget install -e --id Git.Git` |
| Node.js 22.19 trở lên | `winget install -e --id OpenJS.NodeJS.LTS` |
| Python 3.12 | `winget install -e --id Python.Python.3.12` |
| FFmpeg | `winget install -e --id Gyan.FFmpeg` |
| Chrome hoặc Edge | `winget install -e --id Google.Chrome` |

Máy đã có Python bản khác vẫn cần thêm 3.12. Hai bản nằm cạnh nhau, không ảnh hưởng tới nhau.

## Cài đặt

Mở **Claude Code**, **Codex** hoặc **Google Antigravity**, dán câu này:

```text
Cài skill hyperframes-threejs-ffmpeg-video từ https://github.com/minhnb04ict/gen-video-skill cho tôi
```

AI sẽ hỏi bạn muốn đặt ở thư mục nào và dùng giọng đọc nào, tự kiểm tra máy, xin phép trước khi cài thứ còn thiếu, rồi tải khoảng 1 GB. Bạn chỉ cần bấm đồng ý khi được hỏi. Đứt mạng thì bảo "cài tiếp", phần đã xong được bỏ qua.

Dùng trong **ứng dụng Gemini** thì lấy bản chỉ có chữ ở [`gemini/hyperframes-threejs-ffmpeg-video`](../../gemini/hyperframes-threejs-ffmpeg-video), đọc bằng giọng Gemini TTS. Cách làm: xem [README chính](../../README.md#dùng-trong-ứng-dụng-gemini).

Cài xong, mở **cuộc trò chuyện mới** và gõ `/hyperframes-threejs-ffmpeg-video` (Claude Code, Antigravity) hoặc `$hyperframes-threejs-ffmpeg-video` (Codex).

### Giọng đọc

Bạn chọn bộ giọng, AI ưu tiên lựa chọn của bạn. Chưa có ý thì AI gợi ý **VieNeu**: miễn phí, chạy trên máy, 25 giọng Bắc Trung Nam, và chỉ cài khi bạn đồng ý.

Muốn dùng bộ khác, cứ nói tên, ví dụ "dùng bộ giọng ... thay VieNeu". AI sẽ tìm hiểu, cho bạn biết giấy phép và chi phí, rồi cài và nối vào skill nếu bộ đó đọc được tiếng Việt. Đổi sau khi cài cũng được. Bộ ngoài VieNeu chưa được thử sẵn, bạn cần nghe thử trước khi dùng.

### Máy sẽ thay đổi những gì

- Trong thư mục bạn chọn: thêm `vieneu` (giọng đọc, dùng chung cho các skill) và `hyperframes-video` (bộ máy dựng phim, khoảng 500 MB). Dự án nằm trong `video-projects`, phim xuất xong nằm trong `video-final`.
- Skill được đặt vào `.claude\skills\hyperframes-threejs-ffmpeg-video` (Claude Code), `.agents\skills\hyperframes-threejs-ffmpeg-video` (Codex, Gemini CLI) hoặc `.gemini\config\skills\hyperframes-threejs-ffmpeg-video` (Google Antigravity) trong thư mục người dùng. Bản cũ cùng tên, nếu có, được cất vào `old-skills` ở thư mục cài.
- seek2mp4 ghi kết quả tự thử vào `AppData\Local\seek2mp4`. Nếu HyperFrames cần trình duyệt riêng, nó để ở `.cache\hyperframes`.
- Không gửi số liệu sử dụng: phần thống kê của HyperFrames được tắt.
- Không sửa Python hay chương trình khác của bạn.

**Đừng đổi tên hay di chuyển thư mục cài.** Lỡ rồi thì nhờ AI cài lại vào vị trí mới.

### Tự cài bằng dòng lệnh

```powershell
git clone https://github.com/minhnb04ict/gen-video-skill.git
python gen-video-skill\skills\hyperframes-threejs-ffmpeg-video\scripts\cai_dat.py --cho claude --giong vieneu --thu-muc D:\GenVideo
```

Đổi `claude` thành `codex` hoặc `ca-hai` nếu cần. Thêm `--kiem-tra` để chỉ xem máy còn thiếu gì.

## Dùng lần đầu

Mở một **cuộc trò chuyện mới**, gõ `/hyperframes-threejs-ffmpeg-video` rồi nói điều bạn muốn. Trong Codex, thay dấu `/` bằng `$`:

| Bạn đang có | Thử nói |
|---|---|
| Chưa có gì | `/hyperframes-threejs-ffmpeg-video Tôi chưa có ý tưởng, gợi ý giúp tôi` |
| Một ý tưởng | `/hyperframes-threejs-ffmpeg-video Video 30 giây giới thiệu quán cà phê của tôi, kiểu thế giới khối` |
| Chỉ hình dung được kiểu hình | `/hyperframes-threejs-ffmpeg-video Quảng cáo nến thơm, tối giản, sang, màu kem` |
| File SRT | `/hyperframes-threejs-ffmpeg-video Biến file D:\phu-de.srt thành video` |
| Ảnh, clip | Thêm vào câu trên: `dùng ảnh trong D:\anh-san-pham` |

Skill dừng ba lần để bạn quyết định:

1. **Bản tóm tắt**: tỷ lệ, độ dài, phong cách, lời đọc, từng cảnh. Chưa duyệt thì chưa làm gì. Nên sửa nhiều nhất ở bước này.
2. **Giọng đọc:** nghe thử rồi chọn. AI không nghe được âm thanh, nên bạn là người duyệt.
3. **Bản xem trước:** ưng rồi mới xuất 1080p.

Phim hoàn chỉnh nằm ở `<thư mục cài>\video-final\`, chung cho mọi skill; các file để sửa lại phim nằm ở `<thư mục cài>\video-projects\<tên video>\`. Tên file có ngày giờ và hậu tố `HF` cho biết phim làm bằng skill này, ví dụ `ten-phim-20261230124105-HF.mp4`; bản xem thử có thêm `xem-truoc`. Mỗi lần dựng là một file mới, không đè bản cũ. Trên máy thử (i5-12400F, RTX 2060), một phim 12 giây có cảnh 3D dựng hình hết khoảng 4 giây; phần lâu nhất là AI viết cảnh.

## Đổi mặc định

Nói thẳng với AI, ví dụ "từ giờ dùng giọng Trúc Ly và khổ ngang". Hoặc tự sửa `config.json` trong thư mục skill:

| Mục | Ý nghĩa | Ví dụ |
|---|---|---|
| `voice` | Giọng đọc | `Adam bựa`, `Trúc Ly`, `Thiện Minh` |
| `aspect` | Khổ hình | `9:16`, `16:9`, `1:1`, `4:5` |
| `fps` | Số khung hình mỗi giây | `30`, `60` |
| `nhac` | Kiểu nhạc nền | `nhe`, `vui`, `manh`, `khong` |
| `captions` | Phụ đề trên hình | `true`, `false` |

## Cập nhật

Dán vào Claude Code, Codex hoặc Google Antigravity:

```text
Cập nhật skill hyperframes-threejs-ffmpeg-video từ https://github.com/minhnb04ict/gen-video-skill cho tôi
```

Phần đã tải, video, sổ ý tưởng và các mặc định bạn đã đổi được giữ lại. HyperFrames và các thư viện được khóa ở bản đã thử, đừng tự nâng bằng lệnh của chúng; muốn nâng thì nhờ AI.

## Quy tắc riêng

Nói với AI "từ nay mọi phim luôn..." hoặc "đừng bao giờ...". Quy tắc được ghi vào thư mục `rules` ở nơi cài, dùng chung cho các skill trong bộ và không mất khi cập nhật. Quy tắc máy kiểm tra được thì phim vi phạm sẽ không dựng được; quy tắc còn lại AI tự đối chiếu, bạn vẫn nên xem lại.

Quy tắc bản đồ Việt Nam có sẵn trong skill: không có đường lưỡi bò, Hoàng Sa và Trường Sa ghi đúng tên và là của Việt Nam. Máy không nhìn được đường vẽ sẵn trong ảnh, nên phim có bản đồ thì bạn cần tự xem.

## Gỡ cài đặt

1. Chép `video-final` (phim hoàn chỉnh) và `video-projects` (file để sửa lại phim) ra chỗ khác nếu muốn giữ.
2. Xóa thư mục skill: `.claude\skills\hyperframes-threejs-ffmpeg-video` hoặc `.agents\skills\hyperframes-threejs-ffmpeg-video` trong thư mục người dùng.
3. Xóa thư mục cài. Nếu còn dùng skill khác trong bộ thì giữ lại `vieneu`.

Git, Node.js, Python, FFmpeg và Chrome là chương trình riêng, gỡ trong Settings của Windows nếu không cần.

## Khi gặp lỗi

| Hiện tượng | Cách xử lý |
|---|---|
| Cài FFmpeg, Git... xong mà skill vẫn báo thiếu | Đóng hẳn Claude Code, Codex hoặc Google Antigravity rồi mở lại. Vẫn báo thiếu thì khởi động lại máy |
| Codex báo không có mạng hoặc không ghi được thư mục | Cho phép khi Codex xin chạy lệnh ngoài vùng an toàn |
| `winget` không được nhận ra | Cài **App Installer** từ Microsoft Store, hoặc tải công cụ từ trang chính thức của nó |
| "Không tải được từ GitHub", "Không cài được VieNeu", "Không tải được mô hình giọng" | Kiểm tra mạng, tắt VPN hoặc proxy nếu có, rồi bảo AI cài tiếp |
| "Ổ đĩa còn ... GB" | Dọn ổ đĩa, hoặc chọn thư mục ở ổ khác |
| "đã có nhưng không phải bộ máy của skill" | Thư mục bạn chọn có sẵn thư mục `hyperframes-video` khác. Chọn chỗ khác |
| "npm không cài được", có chữ EBUSY hoặc EPERM | Đóng các cửa sổ đang mở thư mục `hyperframes-video` rồi cài tiếp |
| "seek2mp4 không qua được bài tự thử" | Cập nhật driver card đồ họa rồi cài tiếp. Vẫn không được thì nhờ AI dựng bằng HyperFrames, chậm hơn |
| "bộ máy còn nội dung bản đồ bị cấm" | Đừng dùng lúc này. Nhờ AI cài lại; vẫn báo thì mở Issues |
| Gõ `/hyperframes-threejs-ffmpeg-video` không thấy skill | Mở cuộc trò chuyện mới, hoặc đóng hẳn ứng dụng rồi mở lại |
| Skill báo thiếu VieNeu hay bộ máy | Thư mục cài đã bị đổi tên hoặc di chuyển. Nhờ AI cài lại |
| Giọng đọc sai một từ hoặc con số | Nhờ AI đổi cách đọc riêng câu đó, ví dụ "câu 3 đọc là hai phẩy năm" |

Vẫn chưa được thì mở [**Issues**](https://github.com/minhnb04ict/gen-video-skill/issues), ghi `hyperframes-threejs-ffmpeg-video` ở đầu tiêu đề và dán thông báo lỗi. Nhớ xóa tên người dùng và đường dẫn riêng trước khi dán.

## Giấy phép

Mã của skill này: MIT, xem file `LICENSE`.

Những phần sau không nằm trong repo. Bộ cài tải chúng từ nguồn gốc và chúng giữ giấy phép riêng:

- [HyperFrames](https://github.com/heygen-com/hyperframes) và [seek2mp4](https://github.com/TongDucThanhNam/seek2mp4): Apache 2.0
- [Three.js](https://github.com/mrdoob/three.js): MIT
- [GSAP](https://gsap.com): giấy phép riêng, miễn phí kể cả làm video kinh doanh; không được dùng để làm công cụ dựng hoạt hình kéo thả cạnh tranh với Webflow
- Phông [Be Vietnam Pro](https://fonts.google.com/specimen/Be+Vietnam+Pro): SIL Open Font License
- [VieNeu-TTS](https://github.com/pnnbao97/VieNeu-TTS) và [mô hình v3 Turbo](https://huggingface.co/pnnbao-ump/VieNeu-TTS-v3-Turbo), pnnbao: Apache 2.0
- [MOSS Audio Tokenizer Nano](https://huggingface.co/OpenMOSS-Team/MOSS-Audio-Tokenizer-Nano-ONNX), OpenMOSS: Apache 2.0

Chỉ nhân bản giọng của người đã đồng ý. Kiểm tra lại số liệu trong video trước khi đăng.
