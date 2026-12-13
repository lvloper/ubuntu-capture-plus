# SPDX-License-Identifier: GPL-3.0-or-later
from pathlib import Path

from PIL import Image, ImageChops

folder = Path.home()
orig = Image.open(sorted((folder / "Screenshots").glob("*.png"))[-1]).convert("RGB")
result = Image.open(folder / "clipboard.png").convert("RGB")
print("image", orig.size, "clipboard", result.size)
assert orig.size == result.size
bbox = ImageChops.difference(orig, result).getbbox()
print("Difference", bbox)
assert bbox and 0 < bbox[0] < bbox[2] < orig.width
rgb = result.tobytes()
pixels = sum(
    r > 220 and b < 130 and g < 130 for r, g, b in zip(rgb[::3], rgb[1::3], rgb[2::3], strict=True)
)
print("red pixels", pixels)
assert pixels > 100
print("PASS")
