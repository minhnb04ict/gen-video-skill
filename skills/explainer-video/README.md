# explainer-video: video giải thích tiếng Việt

Một skill trong bộ [**Gen Video Skill**](https://github.com/minhnb04ict/gen-video-skill).

Skill cho [Claude Code](https://claude.com/claude-code), [Codex](https://openai.com/codex/) và [Google Antigravity](https://antigravity.google/) trên Windows: biến ý tưởng, kịch bản hoặc file SRT thành video có giọng đọc tiếng Việt. Hình và giọng đều được tạo ngay trên máy bạn, không mất phí API tạo hình hay tạo giọng.

> Đây là dự án độc lập, không phải của tác giả Explainer Video hay VieNeu. Skill dùng [Explainer Video](https://github.com/doorlessai/explainer-video) để dựng hình và [VieNeu-TTS](https://github.com/pnnbao97/VieNeu-TTS) để đọc lời.

**Mục lục:** [Làm được gì](#làm-được-gì) · [Cần có trước](#cần-có-trước) · [Cài đặt](#cài-đặt) · [Dùng lần đầu](#dùng-lần-đầu) · [Đổi mặc định](#đổi-mặc-định) · [Cập nhật](#cập-nhật) · [Gỡ cài đặt](#gỡ-cài-đặt) · [Khi gặp lỗi](#khi-gặp-lỗi) · [Giấy phép](#giấy-phép)

## Làm được gì

- Bắt đầu từ con số không (skill gợi 5 ý tưởng), từ một ý tưởng, một kịch bản, hoặc một file SRT.
- 133 phong cách hình, khổ dọc 9:16 hoặc ngang 16:9. Không cần biết tên: skill đọc nội dung, chủ đề hoặc lời bạn tả rồi đề xuất 3 phong cách kèm ảnh mẫu.
- 25 giọng đọc Bắc, Trung, Nam; có phụ đề, nhạc nền và tiếng động.
- Lồng ảnh và clip của bạn vào video.
- Nhiều nhân vật, mỗi người một giọng: người lớn, trẻ em, người già, nam, nữ.
- Video dài chia thành nhiều phần, giữ nhân vật và bối cảnh thống nhất.
- Hỏi đáp về phong cách, kênh tham khảo và cách mở đầu video.
- Xuất MP4 1080p kèm file SRT.

**Không làm được:** người thật, cảnh quay thật, khớp khẩu hình.

## Cần có trước

| Thứ cần có | Ghi chú |
|---|---|
| Windows 10 hoặc 11, 64-bit | Chưa hỗ trợ macOS và Linux |
| [Claude Code](https://claude.com/claude-code), [Codex](https://openai.com/codex/) hoặc [Google Antigravity](https://antigravity.google/) | Đã đăng nhập và dùng được |
| Khoảng 4 GB trống | Cài xong chiếm khoảng 2 GB |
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
Cài skill explainer-video từ https://github.com/minhnb04ict/gen-video-skill cho tôi
```

AI sẽ hỏi bạn muốn đặt ở thư mục nào và dùng giọng đọc nào, tự kiểm tra máy, xin phép trước khi cài thứ còn thiếu, rồi tải khoảng 1 GB. Bạn chỉ cần bấm đồng ý khi được hỏi. Đứt mạng thì bảo "cài tiếp", phần đã xong được bỏ qua.

Dùng trong **ứng dụng Gemini** thì lấy bản chỉ có chữ ở [`gemini/explainer-video`](../../gemini/explainer-video), đọc bằng giọng Gemini TTS. Cách làm: xem [README chính](../../README.md#dùng-trong-ứng-dụng-gemini).

Cài xong, mở **cuộc trò chuyện mới** và gõ `/explainer-video` (Claude Code, Antigravity) hoặc `$explainer-video` (Codex).

### Giọng đọc

Bạn chọn bộ giọng, AI ưu tiên lựa chọn của bạn. Chưa có ý thì AI gợi ý **VieNeu**: miễn phí, chạy trên máy, 25 giọng Bắc Trung Nam, và chỉ cài khi bạn đồng ý.

Muốn dùng bộ khác, cứ nói tên, ví dụ "dùng bộ giọng ... thay VieNeu". AI sẽ tìm hiểu, cho bạn biết giấy phép và chi phí, rồi cài và nối vào skill nếu bộ đó đọc được tiếng Việt. Đổi sau khi cài cũng được. Bộ ngoài VieNeu chưa được thử sẵn, bạn cần nghe thử trước khi dùng.

### Máy sẽ thay đổi những gì

- Trong thư mục bạn chọn: thêm `vieneu` (giọng đọc, dùng chung cho các skill) và `explainer-video` (dựng hình). Dự án nằm trong `video-projects`, phim xuất xong nằm trong `video-final`.
- Skill được đặt vào `.claude\skills\explainer-video` (Claude Code), `.agents\skills\explainer-video` (Codex, Gemini CLI) hoặc `.gemini\config\skills\explainer-video` (Google Antigravity) trong thư mục người dùng. Bản cũ cùng tên, nếu có, được cất vào `old-skills` ở thư mục cài.
- Không sửa Python hay chương trình khác của bạn.

**Đừng đổi tên hay di chuyển thư mục cài.** Lỡ rồi thì nhờ AI cài lại vào vị trí mới.

### Tự cài bằng dòng lệnh

```powershell
git clone https://github.com/minhnb04ict/gen-video-skill.git
python gen-video-skill\skills\explainer-video\scripts\cai_dat.py --cho claude --giong vieneu --thu-muc D:\GenVideo
```

Đổi `claude` thành `codex` hoặc `ca-hai` nếu cần. Thêm `--kiem-tra` để chỉ xem máy còn thiếu gì.

## Dùng lần đầu

Mở một **cuộc trò chuyện mới**, gõ `/explainer-video` rồi nói điều bạn muốn. Trong Codex, thay dấu `/` bằng `$`:

| Bạn đang có | Thử nói |
|---|---|
| Chưa có gì | `/explainer-video Tôi chưa có ý tưởng, gợi ý giúp tôi` |
| Một ý tưởng | `/explainer-video Làm video 45 giây về vì sao nên ngủ sớm` |
| Kịch bản | `/explainer-video Dựng video từ kịch bản này: ...` |
| File SRT | `/explainer-video Biến file D:\phu-de.srt thành video` |
| Ảnh, clip | Thêm vào câu trên: `dùng các ảnh trong D:\anh-du-lich` |
| Chỉ hình dung được kiểu hình | `/explainer-video Video về lạm phát, kiểu giấy cắt, màu ấm` |
| Một câu hỏi | `/explainer-video Có phong cách nào hợp với chủ đề tài chính?` |

Skill dừng ba lần để bạn quyết định:

1. **Bảng cảnh:** lời đọc và hình của từng cảnh. Nên sửa nhiều nhất ở bước này.
2. **Giọng đọc:** nghe thử vài giọng rồi chọn. AI không nghe được âm thanh, nên bạn là người duyệt.
3. **Bản xem trước:** ưng rồi mới xuất 1080p.

Phim hoàn chỉnh nằm ở `<thư mục cài>\video-final\`, chung cho mọi skill; các file để sửa lại phim nằm ở `<thư mục cài>\video-projects\<tên video>\`. Tên file có ngày giờ và hậu tố `EV` cho biết phim làm bằng skill này, ví dụ `ten-phim-20261230124105-EV.mp4`; bản xem thử có thêm `xem-truoc`. Mỗi lần dựng là một file mới, không đè bản cũ. Máy cần vài phút để dựng một video khoảng 45 giây.

## Đổi mặc định

Nói thẳng với AI, ví dụ "từ giờ dùng giọng Trúc Ly và khổ ngang". Hoặc tự sửa `config.json` trong thư mục skill:

| Mục | Ý nghĩa | Ví dụ |
|---|---|---|
| `voice` | Giọng đọc | `Adam bựa`, `Trúc Ly`, `Thiện Minh` |
| `aspect` | Khổ hình | `9:16`, `16:9` |
| `bgm` | Nhạc nền | `minimal_pad`, `editorial_pulse`, `none` |
| `captions` | Phụ đề trên hình | `true`, `false` |

## Cập nhật

Dán vào Claude Code, Codex hoặc Google Antigravity:

```text
Cập nhật skill explainer-video từ https://github.com/minhnb04ict/gen-video-skill cho tôi
```

Phần đã tải, video, sổ ý tưởng và các mặc định bạn đã đổi được giữ lại.

Bộ dựng hình cũ hơn bản skill cần cũng được nâng theo; bản cũ cất trong `old-versions` ở thư mục cài.

Muốn nâng bộ dựng hình trước khi skill có bản mới, nói với AI: "bộ dựng hình của explainer-video có gì mới không?". AI tải bản mới ra chỗ riêng, soát quy tắc, dựng thử, báo cho bạn rồi mới đổi. Không ưng thì nói "quay lại bản cũ".

## Quy tắc riêng

Nói với AI "từ nay mọi phim luôn..." hoặc "đừng bao giờ...". Quy tắc được ghi vào thư mục `rules` ở nơi cài, dùng chung cho các skill trong bộ và không mất khi cập nhật. Quy tắc máy kiểm tra được thì phim vi phạm sẽ không dựng được; quy tắc còn lại AI tự đối chiếu, bạn vẫn nên xem lại.

Quy tắc bản đồ Việt Nam có sẵn trong skill: không có đường lưỡi bò, Hoàng Sa và Trường Sa ghi đúng tên và là của Việt Nam. Máy không nhìn được đường vẽ sẵn trong ảnh, nên phim có bản đồ thì bạn cần tự xem.

## Gỡ cài đặt

1. Chép `video-final` (phim hoàn chỉnh) và `video-projects` (file để sửa lại phim) ra chỗ khác nếu muốn giữ.
2. Xóa thư mục skill: `.claude\skills\explainer-video` hoặc `.agents\skills\explainer-video` trong thư mục người dùng.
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
| "đã có nhưng không phải bộ dựng hình" | Thư mục bạn chọn có sẵn thư mục `explainer-video` khác. Chọn chỗ khác |
| Gõ `/explainer-video` không thấy skill | Mở cuộc trò chuyện mới, hoặc đóng hẳn ứng dụng rồi mở lại |
| Skill báo thiếu VieNeu hay bộ dựng hình | Thư mục cài đã bị đổi tên hoặc di chuyển. Nhờ AI cài lại |
| Giọng đọc sai một từ hoặc con số | Nhờ AI đổi cách đọc riêng câu đó, ví dụ "câu 3 đọc là hai phẩy năm" |

Vẫn chưa được thì mở [**Issues**](https://github.com/minhnb04ict/gen-video-skill/issues), ghi `explainer-video` ở đầu tiêu đề và dán thông báo lỗi. Nhớ xóa tên người dùng và đường dẫn riêng trước khi dán.

## Giấy phép

Mã của skill này: MIT, xem file `LICENSE`.

Những phần sau không nằm trong repo. Bộ cài tải chúng từ nguồn gốc và chúng giữ giấy phép riêng:

- [Explainer Video](https://github.com/doorlessai/explainer-video), doorlessai: MIT
- [VieNeu-TTS](https://github.com/pnnbao97/VieNeu-TTS) và [mô hình v3 Turbo](https://huggingface.co/pnnbao-ump/VieNeu-TTS-v3-Turbo), pnnbao: Apache 2.0
- [MOSS Audio Tokenizer Nano](https://huggingface.co/OpenMOSS-Team/MOSS-Audio-Tokenizer-Nano-ONNX), OpenMOSS: Apache 2.0

Chỉ nhân bản giọng của người đã đồng ý. Kiểm tra lại số liệu trong video trước khi đăng.
