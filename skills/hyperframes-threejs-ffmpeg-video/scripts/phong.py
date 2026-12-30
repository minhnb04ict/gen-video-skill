"""Phông chữ có đủ dấu tiếng Việt. Phông nằm trong dự án nên lúc dựng không gọi ra mạng.
  python phong.py thay "Fredoka" "Cinzel"               phông của style thiếu dấu thì dùng gì thay
  python phong.py tai <dự-án> "Lora:500,700" "Charm:700"  tải từ Google Fonts vào fonts/, tạo fonts.css
  python phong.py soat <dự-án>                          kiểm tra phông và chữ Hán còn sót (film.mjs tự gọi)"""
from common import *
import subprocess, urllib.request, urllib.parse
THAY = {'Fredoka': 'Baloo 2', 'Lilita One': 'Paytone One', 'Titan One': 'Sigmar One', 'Bagel Fat One': 'Coiny', 'Shrikhand': 'Lobster', 'Oleo Script': 'Lobster', 'McLaren': 'Itim',
 'IM Fell English': 'EB Garamond', 'IM Fell English SC': 'Alegreya SC', 'Cinzel': 'Playfair Display SC', 'Uncial Antiqua': 'Grenze Gotisch', 'Bodoni Moda': 'Playfair Display', 'Italiana': 'Cormorant', 'Limelight': 'Yeseva One', 'Poiret One': 'Josefin Sans',
 'Caveat': 'Patrick Hand', 'Kalam': 'Patrick Hand', 'Architects Daughter': 'Mali', 'Reenie Beanie': 'Mynerve', 'Gaegu': 'Pangolin', 'Klee One': 'Mali', 'Sacramento': 'Dancing Script', 'Long Cang': 'Charm', 'Ma Shan Zheng': 'Charm', 'Yuji Syuku': 'Charm', 'Shippori Mincho': 'Cormorant Garamond', 'ZCOOL KuaiLe': 'Baloo 2',
 'Rajdhani': 'Chakra Petch', 'Share': 'Saira', 'Share Tech': 'Chakra Petch', 'Share Tech Mono': 'JetBrains Mono', 'Michroma': 'Exo 2', 'Orbit': 'Exo 2', 'DM Mono': 'JetBrains Mono', 'Courier Prime': 'Cousine', 'Silkscreen': 'VT323', 'Press Start 2P': 'VT323', 'Pixelify Sans': 'Handjet',
 'Archivo Black': 'Archivo', 'Outfit': 'Be Vietnam Pro', 'Instrument Sans': 'Be Vietnam Pro', 'Schibsted Grotesk': 'Be Vietnam Pro', 'Cairo': 'Be Vietnam Pro', 'Actor': 'Be Vietnam Pro', 'Sunflower': 'Be Vietnam Pro', 'Ledger': 'Lora', 'Redaction': 'Lora', 'Marvel': 'Barlow Condensed', 'Crushed': 'Barlow Condensed', 'Oxanium': 'Chakra Petch', 'Comic Neue': 'Itim', 'Gochi Hand': 'Patrick Hand'}
VIET = 'aăâbcdđeêghiklmnoôơpqrstuưvxyAĂÂBCDĐEÊGHIKLMNOÔƠPQRSTUƯVXY0123456789áàảãạắằẳẵặấầẩẫậéèẻẽẹếềểễệíìỉĩịóòỏõọốồổỗộớờởỡợúùủũụứừửữựýỳỷỹỵÁÀẢÃẠẮẰẲẴẶẤẦẨẪẬÉÈẺẼẸẾỀỂỄỆÍÌỈĨỊÓÒỎÕỌỐỒỔỖỘỚỜỞỠỢÚÙỦŨỤỨỪỬỮỰÝỲỶỸỴ'
lenh, a = (sys.argv[1], sys.argv[2:]) if len(sys.argv) > 2 else sys.exit(__doc__)
if lenh != 'thay' and not pathlib.Path(a[0]).is_dir(): a[0] = str(du_an(a[0]))
if lenh == 'thay':
    for f in a: print(f'{f} → {THAY[f]}' if f in THAY else f'{f}: không có trong bảng. Cứ thử tai, script sẽ báo nếu thiếu dấu.')
elif lenh == 'tai':
    d = pathlib.Path(a[0])/'fonts'; d.mkdir(exist_ok=True); css = (d/'fonts.css').read_text('utf-8') if (d/'fonts.css').exists() else ''
    lay = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36'}), timeout=40).read()
    for x in a[1:]:
        ten, _, do = x.partition(':'); do = sorted(int(w) for w in (do or '400').split(','))
        if ten in THAY: sys.exit(f'{ten} thiếu dấu tiếng Việt. Dùng {THAY[ten]}.')
        try: s = lay('https://fonts.googleapis.com/css2?family=' + urllib.parse.quote_plus(ten) + ':wght@' + ';'.join(map(str, do))).decode()
        except urllib.error.HTTPError: sys.exit(f'Google Fonts không có {ten} với độ đậm {do}. Bỏ bớt độ đậm rồi thử lại.')
        khoi = [(n, b) for n, b in re.findall(r'/\* ([\w-]+) \*/\s*(@font-face \{.*?\})', s, re.S) if n in ('vietnamese', 'latin', 'latin-ext')]
        if not any(n == 'vietnamese' for n, _ in khoi): sys.exit(f'{ten} không có dấu tiếng Việt. Chọn phông khác.')
        css = re.sub(r'/\* ' + re.escape(ten) + r' \*/.*?/\* hết \*/\n?', '', css, flags=re.S); moi = ''; url = {}
        for n, b in khoi:
            u = re.search(r'url\((https://fonts\.gstatic\.com/[^)]+)\)', b)[1]
            if u not in url: url[u] = f"{re.sub(r'[^a-z0-9]+', '-', ten.lower())}-{n}-{len(url)}.woff2"; (d/url[u]).write_bytes(lay(u))
            moi += b.replace(u, './' + url[u]).replace('font-display: swap', 'font-display: block') + '\n'
        css += f'/* {ten} */\n{moi}/* hết */\n'; print(f'{ten} {do}: {len(url)} file'); ng = d/'NGUON.txt'; g = f'{ten}: Google Fonts, giấy phép ở https://fonts.google.com/specimen/{ten.replace(" ", "+")}/license\n'; cu = ng.read_text('utf-8') if ng.exists() else ''; ng.write_text(cu if g in cu else cu + g, 'utf-8')
    (d/'fonts.css').write_text(css, 'utf-8'); h = pathlib.Path(a[0])/'index.html'; s = h.read_text('utf-8') if h.exists() else ''
    if s and '<link rel="stylesheet" href="./fonts/fonts.css">\n' not in s: h.write_text(s.replace('</head>', '<link rel="stylesheet" href="./fonts/fonts.css">\n</head>', 1), 'utf-8', newline='\n')
    print('Đã nối vào index.html')
elif lenh == 'soat':
    P = pathlib.Path(a[0]); loi = []; pj = json.loads((P/'project.json').read_text('utf-8')); css = (P/'fonts/fonts.css').read_text('utf-8') if (P/'fonts/fonts.css').exists() else ''
    if css:
        ma = "const k=require(process.argv[1]),o={};for(const f of process.argv.slice(2))o[f]=k.openSync(f).characterSet;console.log(JSON.stringify(o))"
        files = {m: str(P/'fonts'/m) for m in re.findall(r'url\(\./([^)]+)\)', css)}; r = subprocess.run(['node', '-e', ma, str((MAY/'node_modules/fontkit').resolve()), *files.values()], capture_output=True, text=True, encoding='utf-8')
        if r.returncode: sys.exit('LỖI: không đọc được file phông: ' + r.stderr[-300:])
        cm = json.loads(r.stdout); ho = {}
        for b in re.findall(r'@font-face \{.*?\}', css, re.S): ho.setdefault(re.search(r"font-family: '([^']+)'", b)[1], set()).update(cm[files[re.search(r'url\(\./([^)]+)\)', b)[1]]])
        for t, c in ho.items():
            thieu = [x for x in VIET if ord(x) not in c]
            if thieu: loi.append(f'phông {t} thiếu {len(thieu)} chữ tiếng Việt: {"".join(thieu[:12])}')
    for f in [*P.glob('*.html'), *P.glob('*.js'), *P.glob('*.json'), *P.glob('lib/du-lieu.js'), *P.glob('chung/*.js'), *P.glob('phan/*.js')]:
        s = f.read_text('utf-8')
        for t in THAY:
            if re.search(r'["\'`,]\s*' + re.escape(t) + r'\s*["\'`,]', s) or re.search(r'px\s+["\']?' + re.escape(t) + r'(?![\w ])', s): loi.append(f'{f.name}: phông {t} thiếu dấu tiếng Việt, đổi sang {THAY[t]}')
        han = re.search(r'[\u3400-\u9fff\u3040-\u30ff\uac00-\ud7af]+', s)
        if han and not pj.get('cho_chu_han'): loi.append(f'{f.name}: còn chữ Hán/Nhật/Hàn "{han[0][:12]}" từ bản mẫu')
        if re.search(r'fonts\.(googleapis|gstatic)\.com', s): loi.append(f'{f.name}: phông phải nằm trong fonts/, dùng phong.py tai')
    for l in loi: print('LỖI:', l)
    sys.exit(bool(loi))
else: sys.exit(__doc__)
