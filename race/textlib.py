import os, functools
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
ANTON = os.path.join(HERE, "..", "fonts", "Anton-Regular.ttf")
ARCHIVO = os.path.join(HERE, "..", "fonts", "ArchivoBlack-Regular.ttf")
WHITE = (245, 245, 240)

@functools.lru_cache(None)
def font(path, size):
    return ImageFont.truetype(path, size)

# ---------- text ----------
@functools.lru_cache(None)
def text_layer(txt, size, color=WHITE, fpath=ANTON, maxw=920, stroke=0, glow=None, lh=1.05):
    f = font(fpath, size)
    words = txt.split(" "); lines = []; cur = ""
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    for w_ in words:
        test = (cur + " " + w_).strip()
        if tmp.textlength(test, font=f) <= maxw or not cur: cur = test
        else: lines.append(cur); cur = w_
    lines.append(cur)
    asc, desc = f.getmetrics(); lhpx = int(size * lh * 1.18)
    pad = 60
    lw = int(max(tmp.textlength(l, font=f) for l in lines))
    im = Image.new("RGBA", (lw + pad * 2, lhpx * len(lines) + pad * 2), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        x = pad + (lw - tmp.textlength(l, font=f)) / 2
        dr.text((x, pad + i * lhpx), l, font=f, fill=color, stroke_width=stroke, stroke_fill=(0, 0, 0))
    if glow:
        g = Image.new("RGBA", im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        for i, l in enumerate(lines):
            x = pad + (lw - tmp.textlength(l, font=f)) / 2
            gd.text((x, pad + i * lhpx), l, font=f, fill=glow + (255,))
        g = g.filter(ImageFilter.GaussianBlur(22))
        g.alpha_composite(im); im = g
    return im

def put(img, layer, cx, cy, scale=1.0, alpha=1.0):
    if alpha <= 0.01 or scale <= 0.01: return
    if abs(scale - 1) > 0.01:
        layer = layer.resize((max(1, int(layer.width * scale)), max(1, int(layer.height * scale))), Image.BILINEAR)
    if alpha < 0.99:
        layer = layer.copy(); a = layer.getchannel("A").point(lambda v: int(v * alpha)); layer.putalpha(a)
    img.alpha_composite(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)))

