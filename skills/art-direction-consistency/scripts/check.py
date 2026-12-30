"""Run python3 scripts/check.py reference.png candidate.png with Pillow installed. It summarizes alpha-weighted RGB channel means and visible bounds per PNG. Backgrounds and lighting affect these values. Inspect both images directly."""

import argparse
import json
from pathlib import Path


def require(valid, message):
    if not valid:
        raise ValueError(message)


def load(path):
    from PIL import Image

    with Image.open(path) as src:
        require(src.format == "PNG" and src.n_frames == 1, "expected single-frame PNG")
        return src.convert("RGBA")


def check(before, after):

    from PIL import ImageStat

    def describe(image):
        alpha = image.getchannel("A")
        weight = ImageStat.Stat(alpha).sum[0]
        require(weight > 0, "empty image")
        # Premultiply in floating point so faint edges retain their contribution.
        values = (
            [ImageStat.Stat(channel).mean[0] for channel in image.split()[:3]]
            if alpha.getextrema() == (255, 255)
            else [
                sum(v * a for v, a in zip(channel.getdata(), alpha.getdata())) / weight
                for channel in image.split()[:3]
            ]
        )
        return {
            "size": image.size,
            "visible_bounds": alpha.getbbox(),
            "mean_rgb": values,
        }

    return {
        "reference": describe(before),
        "candidate": describe(after),
        "status": "VISUAL_REVIEW_REQUIRED",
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
