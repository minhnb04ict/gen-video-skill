# Dựng cảnh

Một phim là một trang `index.html`: lớp 3D `#nen3d` nằm dưới, mỗi cảnh một `<section class="canh">` nằm trên, phụ đề trên cùng. Đừng sửa `lib/`.

## Mốc thời gian
Không gõ số giây tuyệt đối; bám vào câu đọc để đổi giọng thì hình tự dời theo.
```html
<section class="canh" data-tu="c02" data-den="c03"> ... </section>      <!-- hiện từ câu c02 tới hết c03 -->
<video src="./media/clip.mp4" data-tu="c02" class="day" muted playsinline></video>
```
`film.mjs` điền mốc thật. Bỏ `data-den` thì cảnh kéo tới lúc cảnh sau mở. `data-som="0.4"` hiện sớm, `data-giu="0.4"` giữ lại thêm: dùng khi hai cảnh chuyển chồng nhau. `<video>` thêm `data-media-start="2"` (bắt đầu từ giây 2 của clip), `data-playback-rate="0.8"`.

Trong `moPhim(P => { ... })`:

| Gọi | Để làm gì |
|---|---|
| `P.cau('c02').start`, `.end` | Mốc của câu |
| `P.luc('c02', 'hai mươi')` | Lúc đọc tới cụm từ (ước lượng, lệch vài phần mười giây) |
| `P.T.fromTo(el, {từ}, {đến, duration, ease}, giây)` | Chuyển động GSAP. Luôn có mốc ở cuối |
| `P.chu('#t', giây, { kieu, don, ra })` | Chữ động. `kieu`: `len`, `mo`, `bung`, `quet`, `go`. `don`: `tu`, `chu`, `dong` |
| `P.dem('#so', giây, { den: 1250000, sau: ' đ' })` | Số chạy, viết kiểu Việt Nam |
| `P.ve(t => { ... })` | Tự vẽ theo giây `t` (canvas, SVG, biểu đồ) |
| `P.tieng('dap', giây, .3)` | Tiếng động: `vut bup tach ting dap dang go lap nhieu tram` |
| `P.phuDe({ kieu })` | Phụ đề: `nhan` (tô chữ đang đọc), `the` (có thẻ nền), `thuong` |
| `P.W`, `P.H`, `P.doc`, `P.safe` | Khổ hình, có phải khổ dọc, vùng an toàn |
| `P.ngauNhien(7)`, `P.doan(t, a, b)`, `P.kep` | Ngẫu nhiên lặp lại được, tiến độ 0..1, kẹp giá trị |

GSAP có sẵn SplitText, DrawSVG (vẽ nét), MorphSVG (biến hình), MotionPath (chạy theo đường), CustomEase.

**Mọi hình chỉ phụ thuộc giây `t`**, vì các khung được vẽ song song, không theo thứ tự. Không dùng `Math.random`, `Date.now`, `requestAnimationFrame`, `setInterval`; không cộng dồn từ khung trước. Mô phỏng thì tính sẵn cả đoạn vào mảng rồi tra theo `t`.

## Cảnh 3D
```js
const s = P.san('#nen3d', { fov: 30, nen: '#3f86d8', sang: .45 });   // nen: null là trong suốt
const den = new THREE.DirectionalLight('#fff0d0', 3); den.position.set(8, 16, 10); den.castShadow = true; s.scene.add(den);
const n = s.lop('c03', 'c05'); n.add(vat);                           // nhóm chỉ hiện trong các câu này
P.T.to(s.camera.position, { z: 6, duration: 2, ease: 'power2.inOut' }, P.cau('c03').start);
P.T.to(s.nhin, { y: 1, duration: 2 }, P.cau('c03').start);           // điểm máy quay nhìn vào
s.moi(t => { vat.rotation.y = t * .4; });
```
Cả phim dùng **một** `P.san`; đổi cảnh bằng `s.lop`. Mỗi sân khấu thêm tốn bộ nhớ card đồ họa.

- **Thế giới khối, gạch đồ chơi:** `const m = P.khoi([{ x, y, z, mau }], { num: true })`, `m.dat(i, { y, co })` trong `s.moi` để khối rơi, bung, xếp dần. Vài nghìn khối vẫn nhanh.
- **Ảnh của người dùng trên vật 3D:** `new THREE.MeshStandardMaterial({ map: P.anh3d('anh-san-pham') })`. Mô hình: `P.mau3d('xe')`, cạnh dài nhất bằng 2, `g.chay(t)` chạy cử động có sẵn.
- **Hào quang, xóa phông:** `s.composer = new THREE.EffectComposer(s.renderer)` rồi thêm `RenderPass`, `UnrealBloomPass`, `BokehPass`, cuối cùng `OutputPass`. Hào quang nhẹ thôi, nó ăn mất chi tiết.
- Bóng đổ: chỉnh `den.shadow.camera` vừa khít cảnh và `mapSize` 2048, nếu không bóng mất hoặc răng cưa.
- Vật chính chiếm ít nhất một phần ba khung. Bay tới, chui vào hơn là quay vòng quanh.

## Ảnh và clip
`prep_media.py` in sẵn thẻ để dán. Mặc định `class="day"` lấp kín khung nên có thể cắt mất rìa: máy báo phần trăm, hỏi người dùng rồi thêm `data-cat`. Muốn thấy trọn thì `style="object-fit: contain"`. Hết clip trước khi hết cảnh thì máy báo; lấy đoạn dài hơn hoặc giảm tốc.

## Bố cục
- Khổ dọc: chữ và phụ đề nằm trong `P.safe` (đã chừa chỗ cho nút của TikTok, Reels, Shorts); hình nền trải kín. Chi tiết quan trọng đừng để ở mép phải, nửa dưới.
- `.canh` đã có lề an toàn, xếp từ trên xuống. Khổ ngang thường đẹp hơn khi chữ một bên, hình một bên.
- Chữ chính từ 80px, chữ nhỏ nhất 34px. Mỗi cảnh một ý lớn. Chữ trên nền động cần bóng, thẻ nền, hoặc vùng tối phía sau.
- Đổi trọng tâm hình 3 đến 5 giây một lần. Hai giây đầu phải có thứ đáng xem, khung đầu tiên không trống.
- Chuyển cảnh: cắt thẳng theo nhịp là chính; thêm lướt, phóng qua, biến hình ở chỗ đổi ý.
- Mỗi phim một bảng màu và một chất riêng. Tránh nền tím xanh phát sáng và thẻ kính mờ, trông như mọi video AI khác.
- Khoảng đứng yên trên 3 giây máy sẽ báo `dead_stretch`. Cố ý thì thêm `data-hold` vào thẻ trong cảnh đó.

## Nhòe chuyển động
`"nhoe": 8` trong `project.json` khi có vật lướt nhanh. Dựng chậm hơn chút ít.

## Nhạc
Theo thứ tự: `nhac.py` của phim, file `nhac.mp3` hoặc `.wav` người dùng đưa (họ phải có quyền dùng), rồi nhạc tự sinh theo `nhac` trong `project.json`. `nhac.py` có hàm `nhac(dai, tl, ev, SR)` trả mảng numpy (số mẫu, 2), và `TIENG = {'ten': ham}` để thêm tiếng động riêng. Nhạc tự nhỏ đi lúc có lời; cả phim được đưa về -14 LUFS.

## Đọc kết quả kiểm tra
`LỖI` thì phải sửa. `LƯU Ý` thì tự quyết sau khi mở ảnh: `contrast_aa_failure` là chữ khó đọc, `line_unread` là chữ hiện quá ngắn, `outside_safe_zone` là chữ có thể bị nút che, `blank_span` là khung trống. Chi tiết ở `dung/soat.json`.
