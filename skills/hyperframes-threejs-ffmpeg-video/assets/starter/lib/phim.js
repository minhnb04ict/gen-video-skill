/* Khung phim HyperFrames: một timeline GSAP + cảnh Three.js + phụ đề, tất cả bám mốc giọng thật trong lib/du-lieu.js.
 * film.mjs điền du-lieu.js, kích thước, độ dài và data-start của từng cảnh trước khi dựng.
 * Mọi hình chỉ phụ thuộc giây t: khung hình được vẽ theo thứ tự bất kỳ. */
(function () {
  const { pj, tl } = window.PHIM_DL, KHO = { '9:16': [1080, 1920], '16:9': [1920, 1080], '1:1': [1080, 1080], '4:5': [1080, 1350] };
  const [W, H] = KHO[pj.aspect], doc = H > W, $ = (s, g = document) => g.querySelector(s), $$ = (s, g = document) => [...g.querySelectorAll(s)];
  // Vùng an toàn: khổ dọc chừa chỗ cho tên, chú thích và nút của TikTok, Reels, Shorts. Hình nền vẫn trải kín khung.
  const safe = pj.aspect === '9:16' ? { left: 120, right: 960, top: 300, bottom: 1248 } : pj.aspect === '16:9' ? { left: 110, right: 1810, top: 80, bottom: 1000 } : { left: 70, right: W - 70, top: 70, bottom: H - 80 };
  Object.assign(safe, { w: safe.right - safe.left, h: safe.bottom - safe.top });
  for (const [k, v] of Object.entries({ '--w': W, '--h': H, '--trai': safe.left, '--phai': W - safe.right, '--tren': safe.top, '--duoi': H - safe.bottom })) document.documentElement.style.setProperty(k, v + 'px');
  gsap.registerPlugin(...[window.SplitText, window.DrawSVGPlugin, window.MorphSVGPlugin, window.MotionPathPlugin, window.CustomEase].filter(Boolean));

  /** Ngẫu nhiên lặp lại được: const r = ngauNhien(7); r() → 0..1 */
  const ngauNhien = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let x = Math.imul(s ^ s >>> 15, 1 | s); x = x + Math.imul(x ^ x >>> 7, 61 | x) ^ x; return ((x ^ x >>> 14) >>> 0) / 4294967296; };
  const kep = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), doan = (t, a, b) => kep((t - a) / (b - a));
  const cau = id => tl.lines.find(l => l.id === id) || (() => { throw new Error(`Không có câu "${id}" trong lines.json`); })();

  /** Ai đang nói ở giây t và miệng mở bao nhiêu (0..1), lấy từ chính tiếng nói. */
  function noi(t) {
    const l = tl.lines.find(l => l.vai && t >= l.start && t < l.end); if (!l) return { vai: null, id: null, mo: 0 };
    const x = (t - l.start) * 20, i = Math.floor(x), m = l.mieng || [], a = m[i] ?? 0, b = m[i + 1] ?? 0; return { vai: l.vai, id: l.id, mo: a + (b - a) * (x - i) };
  }
  /** Mốc của một từ hay cụm từ trong câu (ước theo số chữ, lệch vài phần mười giây). Dùng để hình rơi đúng lúc nói. */
  function luc(id, cum) {
    const l = cau(id), s = l.text.replace(/\|/g, ' ').replace(/\s+/g, ' '), i = s.toLowerCase().indexOf(cum.toLowerCase()); if (i < 0) throw new Error(`Câu ${id} không có chữ "${cum}"`);
    const tu = x => x.trim() ? x.trim().split(/\s+/).length : 0; return l.start + (l.end - l.start) * tu(s.slice(0, i)) / tu(s);
  }

  window.moPhim = function (dung) {
    const T = gsap.timeline({ paused: true }), ve = [], ev = window.PHIM_EV = [], goc = $('#root');
    /** Tiếng động khớp với điều thấy trên hình. Tên có sẵn: xem scripts/am.py. */
    const tieng = (type, t, gain = .25, pan = 0) => ev.push({ type, t, gain, pan });

    /** Chữ động. kieu: 'len' (trồi lên), 'mo' (rõ dần), 'bung' (bật ra), 'quet' (quét lộ), 'go' (gõ từng chữ). don: 'tu' | 'chu' | 'dong'. Trả giây xong. */
    function chu(chon, t, { kieu = 'len', don = 'tu', cach, giay = .5, ra } = {}) {
      const el = typeof chon === 'string' ? $(chon) : chon; if (!el) throw new Error(`Không thấy ${chon}`);
      const m = don === 'dong' ? [el] : tach(el, don), c = cach ?? (don === 'chu' ? .03 : .07), v = { opacity: 1, duration: giay, stagger: c };
      if (kieu === 'len') T.fromTo(m, { y: '0.7em', opacity: 0 }, { ...v, y: 0, ease: 'power3.out' }, t);
      else if (kieu === 'mo') T.fromTo(m, { opacity: 0, filter: 'blur(10px)' }, { ...v, filter: 'blur(0px)', ease: 'power2.out' }, t);
      else if (kieu === 'bung') T.fromTo(m, { scale: .3, opacity: 0 }, { ...v, scale: 1, ease: 'back.out(2)' }, t);
      else if (kieu === 'quet') T.fromTo(el, { clipPath: 'inset(-10% 100% -20% 0%)' }, { clipPath: 'inset(-10% -5% -20% 0%)', duration: giay, ease: 'power3.inOut' }, t);
      else if (kieu === 'go') T.fromTo(m, { opacity: 0 }, { opacity: 1, duration: .01, stagger: c }, t);
      else throw new Error(`Không có kiểu chữ "${kieu}"`);
      if (ra != null) T.to(el, { opacity: 0, y: '-0.4em', duration: .3, ease: 'power2.in' }, ra);
      return t + giay + c * (m.length - 1);
    }
    /** Tách chữ thành từ hoặc ký tự; ký tự luôn nằm trong từ nên không bị xuống dòng giữa từ, dấu tiếng Việt không rời khỏi chữ. */
    function tach(el, don = 'tu') {
      if (el.dataset.tach) return $$(don === 'chu' ? '.kt' : '.tu', el); el.dataset.tach = don;
      const di = n => { for (const c of [...n.childNodes]) { if (c.nodeType === 1) { if (c.tagName !== 'BR') di(c); continue; } if (c.nodeType !== 3) continue;
        const f = document.createDocumentFragment(); for (const w of c.data.normalize('NFC').split(/(\s+)/)) { if (!w.trim()) { f.append(w ? ' ' : ''); continue; }
          const s = document.createElement('span'); s.className = 'tu'; if (don === 'chu') for (const k of w) { const x = document.createElement('span'); x.className = 'kt'; x.textContent = k; s.append(x); } else s.textContent = w; f.append(s); } c.replaceWith(f); } };
      di(el); return $$(don === 'chu' ? '.kt' : '.tu', el);
    }

    /** Sân khấu 3D: const s = san('#nen3d'); s.scene, s.camera, s.renderer. s.moi(t => {...}) chạy trước mỗi lần vẽ. sang: độ sáng môi trường. */
    function san(chon = '#nen3d', { fov = 35, nen = null, sang = .45, bong = true, toi = 1 } = {}) {
      const cv = $(chon), w = cv.clientWidth || W, h = cv.clientHeight || H, r = new THREE.WebGLRenderer({ canvas: cv, antialias: true, alpha: nen === null, preserveDrawingBuffer: true });
      r.setPixelRatio(1); r.setSize(w, h, false); r.toneMapping = THREE.NeutralToneMapping; r.toneMappingExposure = toi; r.shadowMap.enabled = bong; r.shadowMap.type = THREE.PCFShadowMap;
      const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(fov, w / h, .1, 200), cb = []; camera.position.set(0, 0, 10); if (nen !== null) scene.background = new THREE.Color(nen);
      if (sang) { const p = new THREE.PMREMGenerator(r); scene.environment = p.fromScene(new THREE.RoomEnvironment(), .04).texture; scene.environmentIntensity = sang; }
      const s = { scene, camera, renderer: r, composer: null, moi: f => (cb.push(f), s), nhin: new THREE.Vector3(0, 0, 0) };
      
      /** Nhóm vật chỉ hiện từ câu này tới hết câu kia: const n = s.lop('c03', 'c05'); n.add(vat). */
      s.lop = (tu, den = tu, { som = 0, giu = 0 } = {}) => { const g = new THREE.Group(), i = tl.lines.findIndex(l => l.id === den), a = (cau(tu) === tl.lines[0] ? 0 : cau(tu).start) - som, b = (tl.lines[i + 1]?.start ?? tl.duration + 1) + giu; cau(den); scene.add(g); cb.push(t => { g.visible = t >= a && t < b; }); return g; };
      ve.push(t => { for (const f of cb) f(t); camera.lookAt(s.nhin); s.composer ? s.composer.render() : r.render(scene, camera); }); return s;
    }

    /** Phụ đề theo mốc file SRT. kieu: 'thuong' | 'nhan' (tô chữ đang đọc) | 'the' (thẻ nền). Đổi màu bằng biến CSS --pd-*. */
    function phuDe({ kieu = 'nhan' } = {}) {
      if (pj.captions === false) return; const hop = document.createElement('div'); hop.id = 'phu-de'; hop.className = 'pd-' + kieu; hop.setAttribute('data-layout-allow-caption-zone', ''); goc.append(hop);
      const ds = tl.captions.map(c => { const d = document.createElement('div'); d.className = 'pd'; for (const [i, w] of c.text.split(' ').entries()) { if (i) d.append(' '); const s = document.createElement('span'); s.textContent = w; d.append(s); } hop.append(d); return d; });
      ve.push(t => tl.captions.forEach((c, i) => { const on = t >= c.start && t < c.end; ds[i].style.visibility = on ? 'visible' : 'hidden'; if (!on) return;
        ds[i].style.opacity = kep((t - c.start) / .1 + .3); if (kieu !== 'nhan') return; const n = ds[i].children.length, k = Math.floor((t - c.start) / (c.end - c.start) * n); for (let j = 0; j < n; j++) ds[i].children[j].classList.toggle('dang', j === k); }));
    }

    /** Khối hộp xếp thành hình (voxel, gạch đồ chơi): khoi([{ x, y, z, mau }], { num: true }) trả InstancedMesh. num: có núm tròn trên mặt. dat(i, { x, y, z, co, xoay }) dời khối i. */
    function khoi(ds, { canh = .96, bo = .06, num = false, nham = .45 } = {}) {
      let g = new THREE.RoundedBoxGeometry(canh, canh, canh, 2, bo); if (num) { const n = new THREE.CylinderGeometry(canh * .3, canh * .3, canh * .2, 20).toNonIndexed(); n.translate(0, canh * .6, 0); g = THREE.BufferGeometryUtils.mergeGeometries([g.index ? g.toNonIndexed() : g, n]); }
      const m = new THREE.InstancedMesh(g, new THREE.MeshStandardMaterial({ roughness: nham }), ds.length), o = new THREE.Object3D(), c = new THREE.Color(); m.castShadow = m.receiveShadow = true; m.frustumCulled = false;
      m.dat = (i, { x = ds[i].x, y = ds[i].y, z = ds[i].z, co = 1, xoay = 0 } = {}) => { o.position.set(x, y, z); o.scale.setScalar(Math.max(1e-4, co)); o.rotation.set(0, xoay, 0); o.updateMatrix(); m.setMatrixAt(i, o.matrix); m.instanceMatrix.needsUpdate = true; };
      ds.forEach((d, i) => { m.dat(i); m.setColorAt(i, c.set(d.mau)); }); return m;
    }
    /** Số chạy, viết kiểu Việt Nam: dem('#gia', 3.2, { tu: 0, den: 1250000, sau: ' đ' }) */
    function dem(chon, t, { tu = 0, den, giay = 1.2, le = 0, truoc = '', sau = '' }) {
      const el = typeof chon === 'string' ? $(chon) : chon, o = { v: tu }, ghi = () => { el.textContent = truoc + o.v.toLocaleString('vi-VN', { minimumFractionDigits: le, maximumFractionDigits: le }) + sau; }; el.style.fontVariantNumeric = 'tabular-nums'; ghi(); T.fromTo(o, { v: tu }, { v: den, duration: giay, ease: 'power2.out', onUpdate: ghi }, t); return t + giay;
    }
    const cho = [], kho = id => (window.PHIM_KHO || {})[id] || (() => { throw new Error(`Không có "${id}" trong media/kho.js. Chạy prep_media.py trước.`); })();
    /** Ảnh dùng làm bề mặt trong cảnh 3D. Ảnh phẳng thì dùng <img> cho nét hơn. */
    function anh3d(id) { const x = new THREE.Texture(); x.colorSpace = THREE.SRGBColorSpace; x.anisotropy = 8; const im = new Image(); im.src = kho(id); cho.push(im.decode().then(() => { x.image = im; x.needsUpdate = true; })); return x; }
    /** Mô hình .glb: const g = mau3d('xe'); s.scene.add(g). Cử động có sẵn: g.chay(giây). */
    function mau3d(id) { const g = new THREE.Group(); let mx = null; g.chay = () => {}; const b = atob(kho(id).split(',')[1]), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i);
      cho.push(new THREE.GLTFLoader().parseAsync(u.buffer, '').then(r => { r.scene.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; }); const h = new THREE.Box3().setFromObject(r.scene), c = h.getCenter(new THREE.Vector3()), k = 2 / Math.max(...h.getSize(new THREE.Vector3()).toArray()); r.scene.scale.multiplyScalar(k); r.scene.position.sub(c.multiplyScalar(k)); g.add(r.scene);   // cỡ chuẩn: cạnh dài nhất là 2, tâm ở gốc
        if (r.animations.length) { mx = new THREE.AnimationMixer(r.scene); r.animations.forEach(a => mx.clipAction(a).play()); g.chay = t => mx.setTime(t); } })); return g; }

    const P = { khoi, dem, anh3d, mau3d, pj, tl, T, W, H, doc, safe, cau, luc, noi, chu, tach, san, phuDe, tieng, ngauNhien, kep, doan, $, $$, ve: f => ve.push(f), dai: tl.duration };
    const hien = $$('[data-bat]').map(e => [e, +e.dataset.bat, +e.dataset.het]); ve.push(t => { for (const [e, a, b] of hien) e.style.visibility = t >= a - 1e-4 && t < b - 1e-4 || b >= tl.duration && t >= a ? 'visible' : 'hidden'; });
    dung(P); for (const f of window.PHIM_PHAN || []) f(P);
    // Đồng hồ duy nhất: timeline đăng ký với HyperFrames chỉ chạy giây, còn lại đi theo.
    const dh = { t: 0 }, dat = t => { dh.cuoi = t; T.time(Math.min(t, T.duration()), false); for (const f of ve) f(t); };
    const M = gsap.timeline({ paused: true }).fromTo(dh, { t: 0 }, { t: tl.duration, duration: tl.duration, ease: 'none', onUpdate: () => dat(dh.t) });
    window.addEventListener('hf-seek', e => dat(e.detail.time)); (window.__timelines ||= {}).main = M; dat(0);
    if (cho.length) { const x = Promise.all(cho).then(() => dat(dh.cuoi)); ((window.__hf ||= {}).buildReady ||= {}).phim = x; window.ready = x; }
  };
  window.PHIM = { ngauNhien, kep, doan, cau, noi, luc, W, H, doc, safe };
})();
