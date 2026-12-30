"""Chuẩn bị ảnh, clip, mô hình 3D cho một dự án. File gốc chỉ được đọc, không bao giờ bị sửa.

  python prep_media.py <dự-án> anh.jpg clip.mp4 xe.glb ["clip.mp4#5-12"] ...   (#a-b: chỉ lấy từ giây a đến b)

In ra thẻ HTML để dán vào cảnh. Tiếng gốc của clip bị bỏ. Ghi media/manifest.json, media/kho.js (ảnh và mô hình cho cảnh 3D) và media/_xem.jpg (bảng ảnh thu nhỏ để xem nội dung từng file)."""
from common import du_an
import sys, json, re, subprocess, pathlib, unicodedata, base64
from PIL import Image, ImageOps, ImageDraw
sys.stdout.reconfigure(encoding='utf-8')
IMG = {'.jpg', '.jpeg', '.png', '.webp', '.bmp', '.gif', '.tif', '.tiff'}
VID = {'.mp4', '.mov', '.mkv', '.webm', '.avi', '.m4v'}
MAX = 1920

def slug(s):
    s = unicodedata.normalize('NFD', s.replace('đ', 'd').replace('Đ', 'D'))
    return re.sub(r'[^a-z0-9]+', '-', ''.join(c for c in s if not unicodedata.combining(c)).lower()).strip('-') or 'media'

def main():
    if len(sys.argv) < 3: sys.exit(__doc__)
    media = du_an(sys.argv[1]) / 'media'; media.mkdir(parents=True, exist_ok=True)
    mf = media / 'manifest.json'
    items = json.loads(mf.read_text('utf-8'))['items'] if mf.exists() else {}
    for arg in sys.argv[2:]:
        m = re.match(r'^(.*)#([\d.]+)-([\d.]+)$', arg)
        path = pathlib.Path(m[1] if m else arg); a, b = (float(m[2]), float(m[3])) if m else (0, None)
        if not path.is_file(): sys.exit(f'Không thấy file: {path}')
        base = slug(path.stem) + (f'-{m[2]}-{m[3]}'.replace('.', '_') if m else ''); id_ = base; n = 2
        while id_ in items and items[id_]['from'] != arg: id_ = f'{base}-{n}'; n += 1
        ext = path.suffix.lower()
        if ext in IMG:
            im = ImageOps.exif_transpose(Image.open(path)); im.thumbnail((2400, 2400), Image.LANCZOS)
            alpha = im.mode in ('RGBA', 'LA', 'P') and im.convert('RGBA').getextrema()[3][0] < 255
            name = id_ + ('.png' if alpha else '.jpg')
            im.convert('RGBA' if alpha else 'RGB').save(media / name, quality=93)
            items[id_] = dict(type='image', src=name, w=im.width, h=im.height, **{'from': arg})
        elif ext in VID:
            out = media / f'{id_}.mp4'; cut = (['-ss', str(a)] if a else []) + (['-t', str(b - a)] if b else [])
            vf = f"fps=30,scale='min({MAX},iw)':'min({MAX},ih)':force_original_aspect_ratio=decrease:force_divisible_by=2,format=yuv420p"   # mỗi nửa giây một khung khóa để tua nhanh và đúng
            r = subprocess.run(['ffmpeg', '-v', 'error', '-y', *cut, '-i', str(path), '-an', '-vf', vf, '-c:v', 'libx264', '-crf', '16', '-preset', 'fast', '-g', '15', '-movflags', '+faststart', str(out)], capture_output=True, text=True, encoding='utf-8', errors='replace')
            q = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height,duration', '-of', 'csv=p=0', str(out)], capture_output=True, text=True).stdout.strip().split(',')
            if r.returncode or len(q) < 3: sys.exit(f'Không đọc được clip {path}: {r.stderr[-400:]}')
            items[id_] = dict(type='clip', src=out.name, duration=round(float(q[2]), 3), w=int(q[0]), h=int(q[1]), **{'from': arg})
        elif ext == '.glb': (media / f'{id_}.glb').write_bytes(path.read_bytes()); items[id_] = dict(type='3d', src=f'{id_}.glb', **{'from': arg})
        else: sys.exit(f'Chưa hỗ trợ định dạng {ext}. Đổi sang JPG/PNG, MP4 hoặc GLB trước.')
        i = items[id_]; print({'image': f'<img src="./media/{i["src"]}" data-tu="CÂU" class="day">', 'clip': f'<video src="./media/{i["src"]}" data-tu="CÂU" class="day" muted playsinline></video>   dài {i.get("duration")}s', '3d': f"P.mau3d('{id_}')"}[i['type']])
    mf.write_text(json.dumps({'items': items}, ensure_ascii=False, indent=1), 'utf-8')
    loai = {'.png': 'image/png', '.jpg': 'image/jpeg', '.glb': 'model/gltf-binary'}   # nhúng thẳng vì trang mở từ đĩa không được đọc file ảnh vào cảnh 3D
    (media / 'kho.js').write_text('window.PHIM_KHO = ' + json.dumps({k: f"data:{loai[pathlib.Path(v['src']).suffix]};base64," + base64.b64encode((media / v['src']).read_bytes()).decode() for k, v in items.items() if v['type'] != 'clip'}) + ';\n', 'utf-8')
    rows = []
    for id_, it in items.items():
        if it['type'] == '3d': continue
        ims = []
        for k, q in enumerate((0,) if it['type'] == 'image' else (.02, .35, .68, .95)):
            f = media / it['src']
            if it['type'] == 'clip': f = media / f'_tam{k}.jpg'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(it['duration'] * q), '-i', str(media / it['src']), '-frames:v', '1', str(f)], check=True)
            ims.append(ImageOps.contain(Image.open(f).convert('RGB'), (300, 300)))
            if it['type'] == 'clip': f.unlink()
        rows.append((id_, it, ims))
    if not rows: return
    sheet = Image.new('RGB', (1240, 330 * len(rows)), '#222'); dr = ImageDraw.Draw(sheet)
    for r, (id_, it, ims) in enumerate(rows):
        dr.text((8, r * 330 + 6), f'{id_}  {it["w"]}x{it["h"]}  {it.get("duration", "")}', fill='white')
        for c, im in enumerate(ims): sheet.paste(im, (c * 308 + 4, r * 330 + 24))
    sheet.save(media / '_xem.jpg', quality=88); print('Xem nội dung:', media / '_xem.jpg')
main()
