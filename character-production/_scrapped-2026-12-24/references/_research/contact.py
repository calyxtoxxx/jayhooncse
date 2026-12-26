import sys, os, glob
from PIL import Image, ImageDraw, ImageFont

folder, out = sys.argv[1], sys.argv[2]
pattern = sys.argv[3] if len(sys.argv) > 3 else "*.jpg"
cols = int(sys.argv[4]) if len(sys.argv) > 4 else 4
files = sorted(glob.glob(os.path.join(folder, pattern)))
tw, th = 330, 390
label_h = 34
pad = 12
rows = (len(files) + cols - 1) // cols
W = cols * tw + (cols + 1) * pad
H = rows * (th + label_h) + (rows + 1) * pad
sheet = Image.new("RGB", (W, H), (24, 24, 28))
draw = ImageDraw.Draw(sheet)
try:
    font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 17)
except Exception:
    font = ImageFont.load_default()
for i, f in enumerate(files):
    r, c = divmod(i, cols)
    x = pad + c * (tw + pad)
    y = pad + r * (th + label_h + pad)
    try:
        im = Image.open(f).convert("RGB")
    except Exception as e:
        draw.text((x + 4, y + 8), "ERR " + os.path.basename(f), fill="red", font=font)
        continue
    scale = min(tw / im.width, th / im.height)
    nw, nh = int(im.width * scale), int(im.height * scale)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)
    sheet.paste(im, (x + (tw - nw) // 2, y + (th - nh) // 2))
    name = os.path.basename(f).replace("2026", "26").replace("2025", "25").replace("2024", "24")
    if len(name) > 35:
        name = name[:35]
    draw.text((x + 2, y + th + 7), f"{name}  {Image.open(f).size[0]}x{Image.open(f).size[1]}", fill=(240, 240, 240), font=font)
sheet.save(out, quality=90)
print(out, len(files), sheet.size)
