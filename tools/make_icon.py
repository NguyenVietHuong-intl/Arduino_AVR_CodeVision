"""Generate assets/app.ico (a stylised DIP chip) with Pillow."""
from pathlib import Path
from PIL import Image, ImageDraw

S = 256
img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
d.rounded_rectangle((8, 8, S - 8, S - 8), radius=48, fill=(11, 16, 27, 255))
for i in range(4):
    y = 64 + i * 40
    col = (34, 197, 94, 255) if i % 2 else (245, 158, 11, 255)
    d.rounded_rectangle((34, y - 9, 74, y + 9), 4, fill=col)
    d.rounded_rectangle((S - 74, y - 9, S - 34, y + 9), 4, fill=col)
d.rounded_rectangle((70, 36, S - 70, S - 36), 14, fill=(30, 41, 59, 255), outline=(192, 132, 252, 255), width=6)
d.ellipse((S / 2 - 12, 30, S / 2 + 12, 54), fill=(11, 16, 27, 255))
d.text((S / 2, S / 2 + 6), "AVR", fill=(233, 213, 255, 255), font_size=40, anchor="mm")
out = Path(__file__).resolve().parent.parent / "assets" / "app.ico"
img.save(out, sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
img.save(out.with_suffix(".png"))
print("wrote", out)
