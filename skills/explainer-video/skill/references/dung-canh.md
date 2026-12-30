# Dựng cảnh

`index.html` đọc `project.json` và `timeline.json`, nên không ghi cứng thời gian: mỗi câu là một cảnh, và `SCENES[id]` nhận `{t, s, u, line, st, ctx, W, H, safe}` với `s` là giây trong cảnh, `u` chạy 0 đến 1. Muốn khớp một chữ cụ thể, dùng mốc trong `tl.captions`.

## Dùng style
Đọc `style-goc/STYLE.md` và `style-goc/index.html`, lấy lại phần dựng thế giới (vật liệu, ánh sáng, camera, nét vẽ) và thay nội dung demo. Style WebGL: dựng `scene` một lần ngoài `stage.start`, trong vòng vẽ chỉ đặt vị trí theo `t` rồi `world.renderToStage({ctx, width: W, height: H})`. Tài nguyên demo dùng đường dẫn tương đối thì thêm `style-goc/`. Phong cách tham khảo từ kênh thật: mượn ngôn ngữ hình, không dùng tên hay logo của kênh.

Hướng dẫn sâu hơn trong engine: `skills/explainer-video/references/director-playbook.md`.

## Quy tắc giúp bản xuất giống bản xem
- Hình chỉ phụ thuộc `t`. Không `Math.random()`, `Date.now()`; cần ngẫu nhiên thì `createRng(seed)` từ `/core/runtime/motion.js`.
- Chữ chính vẽ bằng `st.drawText`, `st.drawParagraph` để được kiểm tra tự động. Chữ trong màn hình 3D thì tự soát trên ảnh.
- Font có đủ dấu tiếng Việt: Segoe UI, Arial, Georgia, Times New Roman, Consolas. Font khác thì thử "Ữ ệ ỗ ẵ" và nhìn ảnh.
- Mỗi cảnh một chữ hoặc số lớn. Phụ đề đã có lời, nên chữ trên hình bổ sung chứ không chép lại nguyên câu.
- Khung hình đầu tiên phải có sẵn hình và chữ mở đầu, không mờ dần từ trống: đó là thứ người lướt nhìn thấy, và nhiều nền tảng lấy làm ảnh bìa.
- Giữ nội dung trong `safe`; phụ đề nằm sát `safe.bottom`, chừa khoảng 130 px phía trên mép đó.
- Khổ dọc: xếp theo chiều đứng, vật nằm ngang thì nâng camera hoặc thêm lớp trên/dưới để tránh hai khoảng trống lớn.
- Luôn có chuyển động nhẹ, nhưng khi người xem cần đọc thì giữ yên.

## Ảnh và clip
```js
media.draw('clip-bien', { x, y, w, h, time: s, fit: 'blur', zoom: 1 + 0.05 * u, radius: 28, border: 14, shadow: 40 });
```
- `time` là giây trong clip; hết clip thì giữ khung cuối, `loop: true` để lặp. Làm chậm: `time: s * 0.5`.
- `fit: 'blur'` (mặc định) và `'contain'` thấy trọn hình. `'cover'` lấp kín nhưng cắt; `film.mjs` sẽ báo phần trăm bị cắt, cần người dùng đồng ý. `focusX/focusY` chọn phần giữ lại. `zoom` cũng che bớt mép, nên giữ dưới 1,08.
- Đưa lên vật thể 3D: `const bmp = media.frame(id, s)`; khi `bmp` khác null thì vẽ vào canvas của `CanvasTexture` và đặt `needsUpdate = true`.
- Hòa vào style: khung giấy, viền polaroid, màn hình thiết bị; phủ một lớp màu nhẹ của bảng màu style nếu ảnh lạc tông.

## Âm thanh
`bgm` trong `project.json`: `editorial_pulse`, `minimal_pad`, `cyber_grid`, `docu_drone`, `bento_warm`, `finance_drive`, `none`.
`events: [{t, sfx, gain}]` với `paper_flip marker whoosh pop click keystroke riser sub_drop chime radar_ping data_tick glitch shutter stamp`. Gắn vào chuyển động thấy được trên hình, `gain` 0,2 đến 0,5 để không lấn giọng. Muốn chỉ có giọng: `bgm` là `none` và `events` rỗng.
