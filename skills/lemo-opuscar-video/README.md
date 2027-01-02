# lemo-opuscar-video: phim ngắn nghệ thuật tiếng Việt

Một skill trong bộ [**Gen Video Skill**](https://github.com/minhnb04ict/gen-video-skill).

Skill cho [Claude Code](https://claude.com/claude-code), [Codex](https://openai.com/codex/) và [Google Antigravity](https://antigravity.google/) trên Windows: biến một ý tưởng, kịch bản hoặc file SRT thành phim ngắn có phong cách mỹ thuật, giọng đọc tiếng Việt, nhạc và tiếng động. Hình và giọng được tạo ngay trên máy bạn, không mất phí API.

> Đây là dự án độc lập, không phải của tác giả Lemo-Opuscar hay VieNeu. Skill dùng [Lemo-Opuscar](https://github.com/lemomo-ai/lemo-opuscar) để dựng hình và [VieNeu-TTS](https://github.com/pnnbao97/VieNeu-TTS) để đọc lời.

Làm video giải thích kiến thức, hướng dẫn, số liệu thì dùng [`explainer-video`](../explainer-video/README.md). Hai skill cài cùng một thư mục được và dùng chung giọng đọc.

**Mục lục:** [Làm được gì](#làm-được-gì) · [Cần có trước](#cần-có-trước) · [Cài đặt](#cài-đặt) · [Dùng lần đầu](#dùng-lần-đầu) · [Đổi mặc định](#đổi-mặc-định) · [Cập nhật](#cập-nhật) · [Gỡ cài đặt](#gỡ-cài-đặt) · [Khi gặp lỗi](#khi-gặp-lỗi) · [Giấy phép](#giấy-phép)

## Làm được gì

- Bắt đầu từ con số không (skill gợi 5 ý tưởng), từ một ý tưởng, một kịch bản, hoặc một file SRT. Ảnh và clip không bắt buộc.
- 99 phong cách: giấy cắt, màu nước, tranh khắc, hoạt hình, phim cũ, pixel, 3D thu nhỏ... Trong đó Manga Panels, Text Flash Cuts và Comic History cần công cụ tạo ảnh AI nên chưa hỗ trợ. Không cần biết tên: skill đọc câu chuyện, cảm xúc hoặc lời bạn tả rồi đề xuất 3 phong cách kèm ảnh mẫu.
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
| [Claude Code](https://claude.com/claude-code), [Codex](https://openai.com/codex/) hoặc [Google Antigravity](https://antigravity.google/) | Đã đăng nhập và dùng được |
| Khoảng 4 GB trống | Cài xong chiếm khoảng 2 GB, gồm giọng đọc và thư viện phong cách |
| Mạng Internet | Chỉ cần lúc cài. Dựng hình và đọc giọng không cần mạng, riêng AI thì có |

Không cần card đồ họa rời để tạo giọng. Bộ cài còn cần năm công cụ dưới đây. **Bạn không phải tự cài**: AI kiểm tra và xin phép cài giúp thứ còn thiếu.

| Công cụ | Lệnh cài, chạy trong PowerShell |
|---|---|
| Git | `winget install -e --id Git.Git` |
| Node.js 20 trở lên | `winget install -e --id OpenJS.NodeJS.LTS` |
| Python 3.12 | `winget install -e --id Python.Python.3.12` |
| FFmpeg | `winget install -e --id Gyan.FFmpeg` |
| Chrome hoặc Edge | `winget install -e --id Google.Chrome` |

Máy đã có Python bản khác vẫn cần thêm 3.12. Hai bản nằm cạnh nhau, không ảnh hưởng tới nhau.

## Cài đặt

Mở **Claude Code**, **Codex** hoặc **Google Antigravity**, dán câu này:

```text
Cài skill lemo-opuscar-video từ https://github.com/minhnb04ict/gen-video-skill cho tôi
```

AI sẽ hỏi bạn muốn đặt ở thư mục nào và dùng giọng đọc nào, tự kiểm tra máy, xin phép trước khi cài thứ còn thiếu, rồi tải khoảng 1 GB. Bạn chỉ cần bấm đồng ý khi được hỏi. Đứt mạng thì bảo "cài tiếp", phần đã xong được bỏ qua.

Dùng trong **ứng dụng Gemini** thì lấy bản chỉ có chữ ở [`gemini/lemo-opuscar-video`](../../gemini/lemo-opuscar-video), đọc bằng giọng Gemini TTS. Cách làm: xem [README chính](../../README.md#dùng-trong-ứng-dụng-gemini).

Cài xong, mở **cuộc trò chuyện mới** và gõ `/lemo-opuscar-video` (Claude Code, Antigravity) hoặc `$lemo-opuscar-video` (Codex).

### Giọng đọc

Bạn chọn bộ giọng, AI ưu tiên lựa chọn của bạn. Chưa có ý thì AI gợi ý **VieNeu**: miễn phí, chạy trên máy, 25 giọng Bắc Trung Nam, và chỉ cài khi bạn đồng ý.

Muốn dùng bộ khác, cứ nói tên, ví dụ "dùng bộ giọng ... thay VieNeu". AI sẽ tìm hiểu, cho bạn biết giấy phép và chi phí, rồi cài và nối vào skill nếu bộ đó đọc được tiếng Việt. Đổi sau khi cài cũng được. Bộ ngoài VieNeu chưa được thử sẵn, bạn cần nghe thử trước khi dùng.

### Máy sẽ thay đổi những gì

- Trong thư mục bạn chọn: thêm `vieneu` (giọng đọc, dùng chung cho các skill) và `lemo-opuscar` (thư viện phong cách). Dự án nằm trong `video-projects`, phim xuất xong nằm trong `video-final`.
- Skill được đặt vào `.claude\skills\lemo-opuscar-video` (Claude Code), `.agents\skills\lemo-opuscar-video` (Codex, Gemini CLI) hoặc `.gemini\config\skills\lemo-opuscar-video` (Google Antigravity) trong thư mục người dùng. Bản cũ cùng tên, nếu có, được cất vào `old-skills` ở thư mục cài.
- Không sửa Python hay chương trình khác của bạn.

**Đừng đổi tên hay di chuyển thư mục cài.** Lỡ rồi thì nhờ AI cài lại vào vị trí mới.

### Tự cài bằng dòng lệnh

```powershell
git clone https://github.com/minhnb04ict/gen-video-skill.git
python gen-video-skill\skills\lemo-opuscar-video\scripts\cai_dat.py --cho claude --giong vieneu --thu-muc D:\GenVideo
```

Đổi `claude` thành `codex` hoặc `ca-hai` nếu cần. Thêm `--kiem-tra` để chỉ xem máy còn thiếu gì.

## Dùng lần đầu

Mở một **cuộc trò chuyện mới**, gõ `/lemo-opuscar-video` rồi nói điều bạn muốn. Trong Codex, thay dấu `/` bằng `$`:

| Bạn đang có | Thử nói |
|---|---|
| Chưa có gì | `/lemo-opuscar-video Tôi chưa có ý tưởng, gợi ý giúp tôi` |
| Một ý tưởng | `/lemo-opuscar-video Làm phim 30 giây về chiếc xe đạp cũ của bố` |
| Kịch bản | `/lemo-opuscar-video Dựng video từ kịch bản này: ...` |
| File SRT | `/lemo-opuscar-video Biến file D:\phu-de.srt thành video` |
| Ảnh, clip | Thêm vào câu trên: `dùng các ảnh trong D:\anh-du-lich` |
| Chỉ hình dung được kiểu hình | `/lemo-opuscar-video Phim về bà ngoại, kiểu sách tranh vẽ tay, buồn nhẹ` |
| Một câu hỏi | `/lemo-opuscar-video Có phong cách nào hợp với chuyện cổ tích ban đêm?` |

Skill dừng bốn lần để bạn quyết định:

1. **Kịch bản, phong cách, bảng cảnh.** Nên sửa nhiều nhất ở bước này.
2. **Ba khung hình mẫu**, để biết phim sẽ trông ra sao.
3. **Giọng đọc:** nghe thử rồi chọn. AI không nghe được âm thanh, nên bạn là người duyệt.
4. **Bản xem trước:** ưng rồi mới xuất 1080p.

Phim hoàn chỉnh nằm ở `<thư mục cài>\video-final\`, chung cho mọi skill; các file để sửa lại phim nằm ở `<thư mục cài>\video-projects\<tên video>\`. Tên file có ngày giờ và hậu tố `LO` cho biết phim làm bằng skill này, ví dụ `ten-phim-20261230124105-LO.mp4`; bản xem thử có thêm `xem-truoc`. Mỗi lần dựng là một file mới, không đè bản cũ. Máy cần vài phút để dựng một phim khoảng 30 giây.

## Đổi mặc định

Nói thẳng với AI, ví dụ "từ giờ dùng giọng Trúc Ly và khổ ngang". Hoặc tự sửa `config.json` trong thư mục skill:

| Mục | Ý nghĩa | Ví dụ |
|---|---|---|
| `voice` | Giọng đọc | `Adam bựa`, `Trúc Ly`, `Thiện Minh` |
| `aspect` | Khổ hình | `9:16`, `16:9` |
| `fps` | Số khung hình mỗi giây | `24`, `30` |
| `grain` | Hạt phim, 0 là tắt | `0`, `2` |
| `captions` | Phụ đề trên hình | `true`, `false` |

## Cập nhật

Dán vào Claude Code, Codex hoặc Google Antigravity:

```text
Cập nhật skill lemo-opuscar-video từ https://github.com/minhnb04ict/gen-video-skill cho tôi
```

Phần đã tải, video, sổ ý tưởng và các mặc định bạn đã đổi được giữ lại. Đừng cập nhật thư viện bằng `setup.sh` của nó, vì bản gốc có quy tắc bản đồ sai.

Bộ dựng hình cũ hơn bản skill cần cũng được nâng theo; bản cũ cất trong `old-versions` ở thư mục cài.

Muốn nâng bộ dựng hình trước khi skill có bản mới, nói với AI: "bộ dựng hình của lemo-opuscar-video có gì mới không?". AI tải bản mới ra chỗ riêng, soát quy tắc, dựng thử, báo cho bạn rồi mới đổi. Không ưng thì nói "quay lại bản cũ".

## Quy tắc riêng

Nói với AI "từ nay mọi phim luôn..." hoặc "đừng bao giờ...". Quy tắc được ghi vào thư mục `rules` ở nơi cài, dùng chung cho các skill trong bộ và không mất khi cập nhật. Quy tắc máy kiểm tra được thì phim vi phạm sẽ không dựng được; quy tắc còn lại AI tự đối chiếu, bạn vẫn nên xem lại.

Quy tắc bản đồ Việt Nam có sẵn trong skill: không có đường lưỡi bò, Hoàng Sa và Trường Sa ghi đúng tên và là của Việt Nam. Máy không nhìn được đường vẽ sẵn trong ảnh, nên phim có bản đồ thì bạn cần tự xem.

## Gỡ cài đặt

1. Chép `video-final` (phim hoàn chỉnh) và `video-projects` (file để sửa lại phim) ra chỗ khác nếu muốn giữ.
2. Xóa thư mục skill: `.claude\skills\lemo-opuscar-video` hoặc `.agents\skills\lemo-opuscar-video` trong thư mục người dùng.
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
| "đã có nhưng không phải thư viện Lemo-Opuscar" | Thư mục bạn chọn có sẵn thư mục `lemo-opuscar` khác. Chọn chỗ khác |
| "Chưa gỡ sạch quy tắc bản đồ cũ" | Đừng dùng thư viện lúc này. Nhờ AI cài lại; vẫn báo thì mở Issues |
| Gõ `/lemo-opuscar-video` không thấy skill | Mở cuộc trò chuyện mới, hoặc đóng hẳn ứng dụng rồi mở lại |
| Skill báo thiếu VieNeu hay thư viện | Thư mục cài đã bị đổi tên hoặc di chuyển. Nhờ AI cài lại |
| Giọng đọc sai một từ hoặc con số | Nhờ AI đổi cách đọc riêng câu đó, ví dụ "câu 3 đọc là hai phẩy năm" |

Vẫn chưa được thì mở [**Issues**](https://github.com/minhnb04ict/gen-video-skill/issues), ghi `lemo-opuscar-video` ở đầu tiêu đề và dán thông báo lỗi. Nhớ xóa tên người dùng và đường dẫn riêng trước khi dán.

## Giấy phép

Mã của skill này: MIT, xem file `LICENSE`.

Những phần sau không nằm trong repo. Bộ cài tải chúng từ nguồn gốc và chúng giữ giấy phép riêng:

- [Lemo-Opuscar](https://github.com/lemomo-ai/lemo-opuscar), lemomo-ai: mã nguồn MIT, tài liệu và phim mẫu CC BY-NC 4.0
- [VieNeu-TTS](https://github.com/pnnbao97/VieNeu-TTS) và [mô hình v3 Turbo](https://huggingface.co/pnnbao-ump/VieNeu-TTS-v3-Turbo), pnnbao: Apache 2.0
- [MOSS Audio Tokenizer Nano](https://huggingface.co/OpenMOSS-Team/MOSS-Audio-Tokenizer-Nano-ONNX), OpenMOSS: Apache 2.0

Chỉ nhân bản giọng của người đã đồng ý. Kiểm tra lại số liệu trong video trước khi đăng.
