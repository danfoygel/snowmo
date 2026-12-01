#!/usr/bin/env python3
"""Re-download and normalize the model photos listed in models/img/sources.json.

Usage: python3 models/img/fetch.py [name.webp ...]
With no arguments, rebuilds every photo. Needs Pillow (pip install pillow).

To add or change a photo: edit sources.json (key = output file name,
"source" = the manufacturer's studio image URL), run this, then set the
model's rows' "image" field to "img/<name>.webp" and run models/validate.py.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
W, H, PAD = 640, 400, 16   # output canvas and inner margin (see SCHEMA.md, "Photos")
ALPHA_CUT = 32             # ignore faint shadow haze when trimming
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"


def normalize(src, dst):
    im = Image.open(src).convert("RGBA")
    mask = im.getchannel("A").point(lambda v: 255 if v > ALPHA_CUT else 0)
    im = im.crop(mask.getbbox())
    s = min((W - 2 * PAD) / im.width, (H - 2 * PAD) / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # centered horizontally, standing on a common ground line
    canvas.alpha_composite(im, ((W - im.width) // 2, H - PAD - im.height))
    canvas.save(dst, "WEBP", quality=82, method=6)


def main(names):
    sources = json.loads((HERE / "sources.json").read_text())
    with tempfile.TemporaryDirectory() as tmp:
        for name in names or sources:
            url = sources[name]["source"]
            raw = Path(tmp) / "raw"
            subprocess.run(["curl", "-sfL", "-A", UA, "-o", str(raw), url], check=True)
            normalize(raw, HERE / name)
            print("ok ", name)


if __name__ == "__main__":
    main(sys.argv[1:])
