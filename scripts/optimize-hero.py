"""Build responsive hero assets from the original. Requires Pillow with AVIF support."""

import argparse
from pathlib import Path

from PIL import Image, ImageOps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    root = Path(__file__).resolve().parents[1]
    source = root / "public/images/background/bg.avif"
    output = args.output or source.parent
    output.mkdir(parents=True, exist_ok=True)

    with Image.open(source) as image:
        original = ImageOps.exif_transpose(image).convert("RGB")

    # The existing hero uses object-cover with a centred crop. Preserve that focus
    # while avoiding downloading the invisible sides on portrait phone screens.
    crop_width = original.height // 2
    left = (original.width - crop_width) // 2
    portrait = original.crop((left, 0, left + crop_width, original.height))

    for kind, image, widths in (
        ("mobile", portrait, (480, 720)),
        ("desktop", original, (960, 1440, 1920)),
    ):
        for width in widths:
            if width > image.width:
                raise ValueError(f"Source too small for {kind} {width}px")
            height = round(image.height * width / image.width)
            resized = image.resize((width, height), Image.Resampling.LANCZOS)
            target = output / f"bg-hero-v1-{kind}-{width}.avif"
            resized.save(target, "AVIF", quality=45, speed=4, subsampling="4:2:0")
            with Image.open(target) as result:
                result.load()
                if result.size != (width, height):
                    raise ValueError(f"Invalid generated dimensions: {target}")
            print(f"{target.name}: {width}x{height}, {target.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
