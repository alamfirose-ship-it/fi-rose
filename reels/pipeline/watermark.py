import sys
from PIL import Image, ImageDraw, ImageFont
font, out, kind = sys.argv[1], sys.argv[2], sys.argv[3]
s = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
name = "অজানা রহস্য" if kind == "youtube" else "Fi-rose"
letter = "অ" if kind == "youtube" else "F"
ring = (255, 196, 0, 255) if kind == "youtube" else (230, 40, 90, 255)
f = ImageFont.truetype(font, int(40 * s), layout_engine=ImageFont.Layout.RAQM)
fl = ImageFont.truetype(font, int(38 * s), layout_engine=ImageFont.Layout.RAQM)
tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
tw = tmp.textlength(name, font=f)
d = int(64 * s); pad = int(10 * s)
W = int(d + 14 * s + tw + 26 * s + pad); H = d + 2 * pad
im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
g.rounded_rectangle([0, 0, W - 1, H - 1], radius=H // 2, fill=(0, 0, 0, 120))
g.ellipse([pad, pad, pad + d, pad + d], fill=(15, 15, 25, 230), outline=ring, width=max(3, int(4 * s)))
lw = g.textlength(letter, font=fl); bb = g.textbbox((0, 0), letter, font=fl)
g.text((pad + (d - lw) / 2, pad + (d - (bb[3] - bb[1])) / 2 - bb[1]), letter, font=fl, fill=ring)
bb = g.textbbox((0, 0), name, font=f)
g.text((pad + d + 14 * s, (H - (bb[3] - bb[1])) / 2 - bb[1]), name, font=f, fill=(255, 255, 255, 235), stroke_width=max(1, int(2 * s)), stroke_fill=(0, 0, 0, 200))
im.save(out)
