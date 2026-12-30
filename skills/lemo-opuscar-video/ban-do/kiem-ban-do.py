"""Kiểm tra bản đồ trong một phim: python kiem-ban-do.py <thư mục phim>
Mã thoát 0 = đạt, 1 = có lỗi (cấm xem trước và xuất), 2 = gọi sai."""
import json, os, pathlib, re, sys, unicodedata
sys.stdout.reconfigure(encoding='utf-8')
KHO = '--kho' in sys.argv[1:]   # soát cả bộ dựng hình: chỉ tìm tên và dữ liệu bị cấm
if KHO: sys.argv.remove('--kho')
if len(sys.argv) != 2 or not pathlib.Path(sys.argv[1]).is_dir(): print(__doc__); sys.exit(2)
P = pathlib.Path(sys.argv[1]).resolve(); BO = {'node_modules', '.git', '.venv', 'out', '__pycache__'}
CHU = {'.js', '.mjs', '.ts', '.html', '.json', '.geojson', '.topojson', '.svg', '.css', '.py', '.srt', '.vtt', '.txt', '.csv', '.kml', '.sh'}
CAM = [(r'九段|十段|十一段|\b(nine|ten|eleven|9|10|11)[- ]dash(ed)?[- ]line|\bU-shaped line', 'đường lưỡi bò'),
       (r'đường (lưỡi bò|chữ U|(chín|9|mười|10) đoạn)', 'nhắc đường lưỡi bò: chỉ được nói trong lời, không vẽ', 'nhac'),
       (r'西沙|南沙|中沙|三沙|南海诸岛|曾母|\b([Xx]i ?sha|[Nn]an ?sha|[Zz]hong ?sha|[Ss]an ?sha)\b|(Tây|Nam|Trung|Tam) Sa\b(?! ?mạc)', 'tên Trung Quốc đặt cho đảo'),
       (r'南海|[Ss]outh China Sea|SOUTH CHINA SEA|[Bb]iển (Hoa Nam|Nam Trung Hoa|Nam Trung Quốc)', 'phải ghi "Biển Đông"'),
       (r'_chn\b|china[-_ ]view|make_scs|\bscs\.js|bzdt\.', 'dữ liệu theo quan điểm Trung Quốc'),
       (r'\b[Pp]aracels?\b|\b[Ss]pratlys?\b|PARACEL|SPRATLY', 'phải ghi Hoàng Sa / Trường Sa'),
       (r'\bHoang Sa\b|\bTruong Sa\b|Hoàng sa\b|Trường sa\b|\bhoàng sa\b|\btrường sa\b|HOANG SA\b|TRUONG SA\b', 'sai chính tả, phải là "Hoàng Sa", "Trường Sa"'),
       (r'tile\.openstreetmap|arcgisonline|(maps|mt\d?)\.google|api\.mapbox|basemaps\.cartocdn|tiles\.stadiamaps', 'bản đồ nền có chữ in sẵn')]
# Chữ chắc chắn có mặt (viết thường) nếu mẫu cùng thứ tự ở CAM khớp: không có thì khỏi dò, nhanh hơn nhiều với file lớn
KHOA = [('九段', '十段', '十一段', 'dash-line', 'dash line', 'dashed-line', 'dashed line', 'u-shaped'), ('đường lưỡi bò', 'đường chữ u', ' đoạn'), ('西沙', '南沙', '中沙', '三沙', '南海', '曾母', 'xisha', 'xi sha', 'nansha', 'nan sha', 'zhongsha', 'zhong sha', 'sansha', 'san sha', 'tây sa', 'nam sa', 'trung sa', 'tam sa'), ('南海', 'south china sea', 'biển '),
        ('_chn', 'china', 'make_scs', 'scs.js', 'bzdt.'), ('paracel', 'spratly'), ('hoang sa', 'truong sa', 'hoàng sa', 'trường sa'), ('openstreetmap', 'arcgisonline', '.google', 'mapbox', 'cartocdn', 'stadiamaps')]
assert len(KHOA) == len(CAM)
BAN_DO = re.compile(r'(?i)geojson|topojson|d3-geo|geoMercator|mercator|natural ?earth|world-atlas|ne_\d+m|coastline|đường bờ biển|bản đồ|blue ?marble|\blonlat\b|\blon\s*,\s*lat\b')
# Điểm giữa từng đoạn, chỉ để nhận ra và chặn
DOAN = [(121.45, 21.31), (119.57, 18.31), (119.07, 15.6), (112.2, 3.49), (108.32, 6.78), (110.31, 12.05), (109.59, 16.08), (116.2, 7.8), (118.6, 10.9)]
SO = r'-?\d{1,3}\.\d+|-?\d{1,3}'; CAP = re.compile(rf'(?<![\d.])({SO})\s*[,;\s]\s*(?=({SO})(?![\d.]))')
HOP = [(111.0, 15.6, 113.0, 17.3, 'Hoàng Sa'), (111.7, 7.7, 116.0, 11.7, 'Trường Sa')]; VN = (102, 8, 109.6, 23.5)
loi, nhac, anh, co_ban_do, chuoi = [], [], [], [], ''
MAU = re.compile(r'''["'`(]\s*(\.{0,2}/)*style-goc/''')   # phim nạp thẳng file của phim mẫu thì soát cả phim mẫu
def tep():
    ds = []
    for d, con, ten in os.walk(P): con[:] = [c for c in con if c not in BO]; ds += [pathlib.Path(d)/t for t in ten]
    ds.sort()
    mau = [p for p in ds if p.relative_to(P).parts[0] == 'style-goc']; phim = [p for p in ds if p not in set(mau)]
    return ds if KHO or any(p.suffix.lower() in CHU and MAU.search(p.read_text('utf-8', 'ignore')) for p in phim) else phim
def doan_trung(t):
    """Đoạn của đường lưỡi bò có tọa độ trong file, theo cả hai thứ tự kinh-vĩ và vĩ-kinh."""
    thay = set()
    for m in CAP.finditer(t):
        a, b = float(m[1]), float(m[2])
        for x, y in ((a, b), (b, a)):
            if 105 < x < 123 and 2 < y < 26: thay |= {i for i, (u, v) in enumerate(DOAN) if abs(u - x) < .35 and abs(v - y) < .35}
    return thay
def manh(g):
    return [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates'] if g['type'] == 'MultiPolygon' else []
for p in tep():
    ten = p.relative_to(P).as_posix()
    if p.suffix.lower() in {'.png', '.jpg', '.jpeg', '.webp', '.tif', '.tiff', '.hdr'}: anh.append(ten); continue
    if p.suffix.lower() not in CHU or p.name in ('bien-dong.js', 'ban-do.json'): continue
    t = unicodedata.normalize('NFC', p.read_text('utf-8', 'ignore')); chuoi += '' if KHO else t
    thap = t.lower()
    for (r, y, *muc), k in zip(CAM, KHOA):
        if not any(x in thap for x in k): continue
        for m in list(re.finditer(r, t))[:3]: (nhac if muc else loi).append(f'{ten}:{t.count(chr(10), 0, m.start()) + 1}: "{m[0]}" — {y}')
    n = doan_trung(t)
    if len(n) >= 4: loi.append(f'{ten}: tọa độ trùng {len(n)} đoạn của đường lưỡi bò')
    if p.suffix.lower() in {'.json', '.geojson'} and '"features"' in t:
        co_ban_do.append(ten)
        try: fs = json.loads(t)['features']
        except Exception: fs = []
        for f in fs:
            q = f.get('properties') or {}; nuoc = str(q.get('ADMIN') or q.get('NAME') or q.get('name') or '?')
            if re.fullmatch(r'(?i)vi[eệ]t ?nam', nuoc): continue
            for m in manh(f.get('geometry') or {'type': ''}):
                x = sum(a[0] for a in m[0]) / len(m[0]); y = sum(a[1] for a in m[0]) / len(m[0])
                for h in HOP:
                    if h[0] - .3 < x < h[2] + .3 and h[1] - .9 < y < h[3] + .3 and 'suaDuLieuNuoc' not in chuoi: nhac.append(f'{ten}: có mảnh đất ở {h[4]} đang ghi thuộc "{nuoc}", phải qua suaDuLieuNuoc()')
    elif not KHO and BAN_DO.search(t): co_ban_do.append(ten)
if KHO:
    print('LỖI:\n  ' + '\n  '.join(dict.fromkeys(loi)) + '\nKHÔNG ĐẠT' if loi else 'ĐẠT'); sys.exit(bool(loi))
khai = P/'ban-do.json'; canh = []
if khai.is_file():
    try: canh = json.loads(khai.read_text('utf-8'))['canh']
    except Exception as e: loi.append(f'ban-do.json không đọc được: {e}')
if co_ban_do and not khai.is_file(): loi.append(f'Phim có vẻ có bản đồ ({", ".join(co_ban_do[:4])}) nhưng thiếu ban-do.json')
cat = lambda a, b: a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]
for c in canh:
    k, cach = c.get('khung'), c.get('cach'); ten = c.get('ten', '?')
    if not (isinstance(k, list) and len(k) == 4 and k[0] < k[2] and k[1] < k[3]): loi.append(f'{ten}: "khung" phải là [Tây, Nam, Đông, Bắc]'); continue
    du = all(k[0] <= h[0] and k[1] <= h[1] and k[2] >= h[2] and k[3] >= h[3] for h in HOP); dinh = cat(k, VN) or any(cat(k, h) for h in HOP)
    if cach not in ('ve', 'khung-phu', 'khong'): loi.append(f'{ten}: "cach" phải là ve, khung-phu hoặc khong')
    elif dinh and cach == 'khong': loi.append(f'{ten}: thấy Việt Nam hoặc Biển Đông nhưng không có hai quần đảo')
    elif dinh and cach == 've' and not du: loi.append(f'{ten}: khung không chứa hết hai quần đảo, phải dùng khung-phu')
    if cach == 've' and 'veQuanDao(' not in chuoi: loi.append(f'{ten}: ghi "ve" nhưng phim không gọi veQuanDao()')
    if cach == 'khung-phu' and any(cat(k, h) for h in HOP) and 'veQuanDao(' not in chuoi: loi.append(f'{ten}: khung chính có vùng biển của quần đảo nhưng để trống, phải gọi thêm veQuanDao()')
    if cach == 'khung-phu' and 'veKhungPhu(' not in chuoi: loi.append(f'{ten}: ghi "khung-phu" nhưng phim không gọi veKhungPhu()')
if any(c.get('cach') in ('ve', 'khung-phu') for c in canh):
    a, b = P/'bien-dong.js', pathlib.Path(__file__).with_name('bien-dong.js')
    if not a.is_file() or a.read_text('utf-8').replace('\r', '') != b.read_text('utf-8').replace('\r', ''): loi.append('bien-dong.js thiếu hoặc đã bị sửa: chép lại bản gốc')
# phần nhắc về dữ liệu nước chỉ là lỗi khi không gọi hàm sửa
for n in [n for n in nhac if 'suaDuLieuNuoc' in n]:
    nhac.remove(n)
    if 'suaDuLieuNuoc(' not in chuoi: loi.append(n)
for tieu, ds in (('LỖI', loi), ('XEM LẠI', nhac)):
    if ds: print(f'{tieu}:\n  ' + '\n  '.join(dict.fromkeys(ds)))
if canh or co_ban_do: print(f'TỰ NHÌN BẰNG MẮT: phóng to {len(canh)} cảnh bản đồ' + (f' và các ảnh nền: {", ".join(anh[:12])}' if anh else '') + '. Máy không thấy đường vẽ sẵn trong ảnh.')
print('KHÔNG ĐẠT' if loi else 'ĐẠT' + ('' if canh else ' (không có cảnh bản đồ)')); sys.exit(bool(loi))
