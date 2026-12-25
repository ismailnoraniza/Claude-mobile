# Potong helaian hijau jadi bahagian watak, lalu tanam dalam gambar.html
import base64, io, pathlib, re
import numpy as np
from PIL import Image
from scipy import ndimage

D = pathlib.Path(__file__).parent
BOXES = {
    "suami": {"mukaHappy": (55, 70, 335, 375), "mukaSad": (385, 75, 675, 375), "badan": (165, 475, 555, 815),
              "tanganKi": (20, 485, 160, 845), "tanganKa": (560, 485, 700, 845),
              "kakiKi": (105, 855, 305, 1220), "kakiKa": (410, 855, 610, 1220)},
    "bini": {"kepala": (65, 15, 360, 435), "kepalaGarang": (378, 15, 675, 435), "tunjuk": (5, 505, 232, 710),
             "baju": (212, 470, 532, 1262), "lengan": (555, 530, 690, 900)},
}

def potong(sheet, box):
    a = np.array(sheet.crop(box).convert("RGB")).astype(float)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    spill = g - np.maximum(r, b)
    alpha = np.clip((110 - spill) / 70, 0, 1)
    label, n = ndimage.label(alpha > 0.5)  # simpan bahagian terbesar je
    size = ndimage.sum(np.ones_like(alpha), label, range(1, n + 1))
    keep = ndimage.binary_dilation(label == int(np.argmax(size)) + 1, iterations=2)
    alpha *= keep
    a[..., 1] = np.where(spill > 0, np.maximum(r, b), g)  # buang pantulan hijau
    out = Image.fromarray(np.dstack([a, alpha * 255]).astype(np.uint8), "RGBA")
    return out.crop(out.getbbox())

def uri(img, fmt):
    f = io.BytesIO()
    img.save(f, fmt, **({"quality": 86} if fmt == "JPEG" else {"optimize": True}))
    return f"data:image/{fmt.lower()};base64," + base64.b64encode(f.getvalue()).decode()

art = {"latar": uri(Image.open(D / "gambar/bg.png").convert("RGB"), "JPEG")}
for name, parts in BOXES.items():
    sheet = Image.open(D / f"gambar/{name}.png")
    for key, box in parts.items():
        img = potong(sheet, box)
        print(name, key, img.size)
        art[key] = uri(img, "PNG")
html = (D / "gambar.html").read_text()
line = "const ART = {" + ",".join(f'"{k}":"{v}"' for k, v in art.items()) + "};"
(D / "gambar.html").write_text(re.sub(r"^const ART = .*$", lambda m: line, html, flags=re.M))
