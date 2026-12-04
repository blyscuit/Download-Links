#!/usr/bin/env python3

import argparse
from pathlib import Path

from PIL import Image

JPEG_QUALITY = 95
BACKGROUND_COLOR = (255, 255, 255)
SKIP_EXISTING = True


def convert_png_to_jpg(input_path: Path, output_path: Path) -> None:
    if SKIP_EXISTING and output_path.exists():
        print(f"Skipped: {output_path.name}")
        return

    with Image.open(input_path) as image:
        # Convert transparent areas to a white background.
        if image.mode in ("RGBA", "LA") or (
            image.mode == "P" and "transparency" in image.info
        ):
            image = image.convert("RGBA")
            background = Image.new("RGB", image.size, BACKGROUND_COLOR)
            background.paste(image, mask=image.getchannel("A"))
            image = background
        else:
            image = image.convert("RGB")

        image.save(
            output_path,
            format="JPEG",
            quality=JPEG_QUALITY,
            optimize=True,
        )

    print(f"Converted: {input_path.name} -> {output_path}")


def main():
    parser = argparse.ArgumentParser(
        description="Convert PNG images to JPG."
    )
    parser.add_argument(
        "folder",
        type=Path,
        help="Folder containing PNG images.",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Output folder (default: same as input folder).",
    )

    args = parser.parse_args()

    input_dir = args.folder
    output_dir = args.output if args.output else input_dir

    if not input_dir.is_dir():
        parser.error(f"Folder does not exist: {input_dir}")

    output_dir.mkdir(parents=True, exist_ok=True)

    png_files = sorted(
        path
        for path in input_dir.iterdir()
        if path.is_file() and path.suffix.lower() == ".png"
    )

    if not png_files:
        print(f"No PNG files found in {input_dir}")
        return

    converted = 0
    skipped = 0

    for input_path in png_files:
        output_path = output_dir / f"{input_path.stem}.jpg"

        if SKIP_EXISTING and output_path.exists():
            print(f"Skipped: {output_path.name}")
            skipped += 1
            continue

        convert_png_to_jpg(input_path, output_path)
        converted += 1

    print(f"\nFinished. Converted: {converted}, Skipped: {skipped}")


if __name__ == "__main__":
    main()
