"""Chuẩn bị ảnh/clip cho một dự án. File gốc chỉ được đọc, không bao giờ bị sửa.

  python prep_media.py <dự-án> anh.jpg clip.mp4 ["clip.mp4#5-12"] ...   (#a-b: chỉ lấy từ giây a đến b)

Ghi media/manifest.json và media/_xem.jpg (bảng ảnh thu nhỏ để xem nội dung từng file)."""
from common import du_an
import sys, json, re, subprocess, shutil, pathlib, unicodedata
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
            d = media / id_
            if d.exists(): shutil.rmtree(d)
            d.mkdir()
            cut = (['-ss', str(a)] if a else []) + (['-t', str(b - a)] if b else [])
            vf = f"fps=30,scale='min({MAX},iw)':'min({MAX},ih)':force_original_aspect_ratio=decrease"
            r = subprocess.run(['ffmpeg', '-v', 'error', '-y', *cut, '-i', str(path), '-an', '-vf', vf, '-q:v', '3', str(d / '%05d.jpg')], capture_output=True, text=True, encoding='utf-8', errors='replace')
            frames = sorted(d.glob('*.jpg'))
            if r.returncode or not frames: sys.exit(f'Không đọc được clip {path}: {r.stderr[-400:]}')
            w, h = Image.open(frames[0]).size
            items[id_] = dict(type='clip', dir=id_, fps=30, count=len(frames), duration=round(len(frames) / 30, 3), w=w, h=h, **{'from': arg})
        else: sys.exit(f'Chưa hỗ trợ định dạng {ext}. Đổi sang JPG/PNG hoặc MP4 trước.')
        print(id_, json.dumps(items[id_], ensure_ascii=False))
    mf.write_text(json.dumps({'items': items}, ensure_ascii=False, indent=1), 'utf-8')
    rows = []
    for id_, it in items.items():
        src = [media / it['src']] if it['type'] == 'image' else [media / it['dir'] / f'{max(1, round(it["count"] * q)):05d}.jpg' for q in (.02, .35, .68, 1)]
        rows.append((id_, it, [ImageOps.contain(Image.open(s).convert('RGB'), (300, 300)) for s in src]))
    sheet = Image.new('RGB', (1240, 330 * len(rows)), '#222'); dr = ImageDraw.Draw(sheet)
    for r, (id_, it, ims) in enumerate(rows):
        dr.text((8, r * 330 + 6), f'{id_}  {it["w"]}x{it["h"]}  {it.get("duration", "")}', fill='white')
        for c, im in enumerate(ims): sheet.paste(im, (c * 308 + 4, r * 330 + 24))
    sheet.save(media / '_xem.jpg', quality=88); print('Xem nội dung:', media / '_xem.jpg')
main()
