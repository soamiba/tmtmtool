"""Generate a tiny offline .ico asset with only the Python standard library."""

from __future__ import annotations

import struct
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ICON_PATH = ROOT / "assets" / "app.ico"


def bgra(r: int, g: int, b: int, a: int = 255) -> bytes:
    return bytes((b, g, r, a))


def pixel(x: int, y: int, size: int) -> bytes:
    border = x < 3 or y < 3 or x >= size - 3 or y >= size - 3
    slash = abs((x - y) - 4) < 3
    shield = 8 <= x <= 23 and 6 <= y <= 26 and not (y > 20 and (x < 12 or x > 19))
    if border:
        return bgra(28, 36, 48)
    if slash:
        return bgra(220, 53, 69)
    if shield:
        return bgra(32, 128, 96)
    return bgra(245, 247, 250)


def make_icon(size: int = 32) -> bytes:
    header = struct.pack("<IIIHHIIIIII", 40, size, size * 2, 1, 32, 0, size * size * 4, 0, 0, 0, 0)
    rows = []
    for y in range(size - 1, -1, -1):
        rows.append(b"".join(pixel(x, y, size) for x in range(size)))
    xor_bitmap = b"".join(rows)
    and_mask = b"\x00" * (size * size // 8)
    image = header + xor_bitmap + and_mask
    directory = struct.pack("<HHH", 0, 1, 1)
    entry = struct.pack("<BBBBHHII", size, size, 0, 0, 1, 32, len(image), 6 + 16)
    return directory + entry + image


def main() -> None:
    ICON_PATH.parent.mkdir(parents=True, exist_ok=True)
    ICON_PATH.write_bytes(make_icon())
    print(f"Generated {ICON_PATH}")


if __name__ == "__main__":
    main()

