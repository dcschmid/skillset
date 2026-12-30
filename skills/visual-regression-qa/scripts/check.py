"""Run python3 scripts/check.py approved.png candidate.png with Pillow installed. Compare single-frame same-size PNGs pixel by pixel in decoded RGBA. The box uses exclusive right and bottom bounds. Inspect color profiles separately."""

import argparse
import json
from pathlib import Path

from functools import reduce


def require(valid, message):
    if not valid:
        raise ValueError(message)


def load(path):
    from PIL import Image

    with Image.open(path) as src:
        require(src.format == "PNG" and src.n_frames == 1, "expected single-frame PNG")
        return src.convert("RGBA")


def check(before, after):

    from PIL import ImageChops

    require(before.size == after.size, "CAPTURE_MISMATCH: dimensions differ")
    channels = ImageChops.difference(before, after).split()
    delta = reduce(ImageChops.lighter, channels)
    hist = delta.histogram()
    total = before.width * before.height
    changed = total - hist[0]
    return {
        "size": before.size,
        "changed_pixels": changed,
        "changed_fraction": changed / total,
        "max_channel_delta": delta.getextrema()[1],
        "box": delta.getbbox(),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", type=Path, nargs=2)
    args = parser.parse_args()
    try:
        print(json.dumps(check(*(load(p) for p in args.files)), allow_nan=False))
    except (
        OSError,
        ValueError,
        TypeError,
        KeyError,
        ImportError,
        ArithmeticError,
    ) as error:
        parser.error(str(error))
