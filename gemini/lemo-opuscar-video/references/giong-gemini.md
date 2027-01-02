# Giọng đọc Gemini TTS, không cần API key

Dùng bộ giọng **Google Gemini TTS** (`google-tts`): Kore, Puck, Zephyr, Charon, Aoede, Fenrir, Leda, Orus... Có tiếng Việt, tự nhận ngôn ngữ từ lời đưa vào.

**Không gọi Gemini API hay Google Cloud bằng khóa, và đừng hỏi xin API key của người dùng.** Không dùng giọng Google Dịch (`gTTS`), không cài VieNeu, không tự đổi sang dịch vụ khác.

## Lấy giọng bằng cách nào
1. **Công cụ tạo giọng nói có sẵn trong phiên làm việc này** (trong chế độ Nhiệm vụ ngày 31/12/2026 tên là `text_to_speech:generate_speech`, chỗ khác có thể là `google-tts`; đặt ngôn ngữ `vi-VN`, cách đọc ở tham số `style`). **Gọi thử một câu ngắn rồi mới kết luận là không có:** danh sách công cụ có lúc không hiện nó dù gọi vẫn được. Chưa gọi thử thì đừng báo người dùng là thiếu. Chọn giọng theo tên và xuất ra file âm thanh.
2. **Không có công cụ đó:** nói thật với người dùng, rồi nhờ họ tự tạo ở [trang tạo giọng của Google AI Studio](https://aistudio.google.com/generate-speech). Trang này chạy trong trình duyệt, chỉ cần đăng nhập tài khoản Google. Soạn sẵn cho họ: tên giọng, cách đọc, và lời đã chia câu để dán vào. Họ tải file về rồi gửi vào đây, bạn cắt theo câu.
3. **Cả hai đều không được:** để người dùng chọn đưa file giọng của họ, làm phim chỉ có nhạc và phụ đề, hoặc dừng.

## Chọn giọng
Đề xuất 2 đến 3 giọng hợp với phim, đọc thử **cùng một câu thật trong kịch bản**, gửi kèm tên từng giọng. Được chọn rồi mới đọc cả bài. Cột "Tính chất" là mô tả của Google, chưa chắc đúng y vậy với tiếng Việt, nên để người dùng nghe và quyết. Đừng tự khen giọng hay khẳng định phát âm đúng.

| Giọng | Tính chất | Giọng | Tính chất |
|---|---|---|---|
| Zephyr | sáng | Puck | vui, sôi nổi |
| Charon | rõ thông tin | Kore | chắc, dứt khoát |
| Fenrir | hào hứng | Leda | trẻ trung |
| Orus | chắc, dứt khoát | Aoede | nhẹ nhàng, thoáng |
| Callirrhoe | thoải mái | Autonoe | sáng |
| Enceladus | nhiều hơi | Iapetus | rõ ràng |
| Umbriel | thoải mái | Algieba | mượt |
| Despina | mượt | Erinome | rõ ràng |
| Algenib | khàn, trầm | Rasalgethi | rõ thông tin |
| Laomedeia | vui, sôi nổi | Achernar | mềm |
| Alnilam | chắc, dứt khoát | Schedar | đều |
| Gacrux | chín chắn | Pulcherrima | thẳng thắn |
| Achird | thân thiện | Zubenelgenubi | đời thường |
| Vindemiatrix | dịu dàng | Sadachbia | sinh động |
| Sadaltager | am hiểu | Sulafat | ấm |

## Cách đọc
- Giữ **một giọng, một cách đọc** cho cả phim. Mô tả cách đọc để riêng ở phần phong cách của công cụ, ví dụ "kể chuyện ấm, chậm vừa, giọng miền Bắc". Đừng viết mô tả lẫn vào lời, vì nó có thể bị đọc thành tiếng. Google không cam kết giọng vùng miền, nên phải nghe thử.
- Tạo **một file cho mỗi câu**, đặt tên theo mã câu. Đo độ dài thật của từng file rồi mới xếp giờ cho cảnh. Tổng dài hơn yêu cầu quá 10% thì báo người dùng trước khi dựng, kèm câu đề nghị rút gọn; nghỉ 0,3 đến 0,6 giây giữa các câu. File ra thường là WAV 24 kHz một kênh.
- Viết số, đơn vị, chữ viết tắt thành chữ khi đưa vào đọc: "25%" đọc là "hai mươi lăm phần trăm". Phụ đề vẫn giữ "25%".
- **Nhiều nhân vật:** mỗi người một giọng khác nhau, tạo riêng từng câu theo người nói. Ghi lại bảng ai dùng giọng nào để sửa về sau không lẫn.
- Hết lượt miễn phí hoặc bị báo quá tải thì báo người dùng và đợi, đừng gửi dồn dập và đừng đổi giọng giữa phim.
- Câu nào bị đọc thiếu, thừa hay sai thì chỉ tạo lại câu đó.
