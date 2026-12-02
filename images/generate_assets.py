#!/usr/bin/env python3
"""Генерация локальных PNG-иллюстраций для контейнера images. Без внешних CDN."""
from __future__ import annotations

import math
import struct
import zlib
from pathlib import Path

ASSETS = Path(__file__).resolve().parent / "assets"


def png_chunk(tag: bytes, data: bytes) -> bytes:
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


def write_png(path: Path, width: int, height: int, rgba_rows: list[bytes]) -> None:
    raw = b"".join(b"\x00" + row for row in rgba_rows)
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + png_chunk(b"IHDR", ihdr) + png_chunk(b"IDAT", zlib.compress(raw, 9)) + png_chunk(b"IEND", b"")
    path.write_bytes(png)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def mix(c1: tuple[int, int, int], c2: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return (
        int(lerp(c1[0], c2[0], t)),
        int(lerp(c1[1], c2[1], t)),
        int(lerp(c1[2], c2[2], t)),
    )


def in_circle(x: float, y: float, cx: float, cy: float, r: float) -> bool:
    return (x - cx) ** 2 + (y - cy) ** 2 <= r ** 2


def rounded_rect(x: float, y: float, left: float, top: float, right: float, bottom: float, r: float) -> bool:
    if x < left or x > right or y < top or y > bottom:
        return False
    if left + r <= x <= right - r or top + r <= y <= bottom - r:
        return True
    corners = (
        (left + r, top + r),
        (right - r, top + r),
        (left + r, bottom - r),
        (right - r, bottom - r),
    )
    return any(in_circle(x, y, cx, cy, r) for cx, cy in corners)


def make_avatar(path: Path, size: int = 512) -> None:
    bg1, bg2 = (15, 23, 42), (30, 64, 175)
    skin, hair, shirt = (226, 196, 164), (30, 41, 59), (37, 99, 235)
    rows = []
    for y in range(size):
        row = bytearray()
        for x in range(size):
            nx, ny = x / size, y / size
            color = mix(bg1, bg2, (nx + ny) / 2)
            if in_circle(x, y, size * 0.5, size * 0.5, size * 0.46):
                color = mix((17, 24, 39), (30, 58, 138), ny)
            if in_circle(x, y, size * 0.5, size * 0.42, size * 0.16):
                color = skin
            if in_circle(x, y, size * 0.5, size * 0.34, size * 0.17) and y < size * 0.42:
                color = hair
            if rounded_rect(x, y, size * 0.28, size * 0.58, size * 0.72, size * 0.92, size * 0.08):
                color = shirt
            row.extend((*color, 255))
        rows.append(bytes(row))
    write_png(path, size, size, rows)


def make_hero(path: Path, width: int = 960, height: int = 540) -> None:
    rows = []
    boxes = [
        (120, 90, 300, 220, (37, 99, 235)),
        (360, 160, 560, 320, (14, 165, 233)),
        (600, 120, 820, 280, (59, 130, 246)),
        (220, 300, 440, 460, (99, 102, 241)),
        (500, 340, 760, 480, (56, 189, 248)),
    ]
    for y in range(height):
        row = bytearray()
        for x in range(width):
            t = (x / width + y / height) / 2
            color = mix((8, 15, 32), (15, 40, 90), t)
            if (x + y) % 42 == 0:
                color = mix(color, (96, 165, 250), 0.35)
            for left, top, right, bottom, fill in boxes:
                if rounded_rect(x, y, left, top, right, bottom, 18):
                    color = fill
                    if abs(x - left) < 3 or abs(x - right) < 3 or abs(y - top) < 3 or abs(y - bottom) < 3:
                        color = (226, 232, 240)
            row.extend((*color, 255))
        rows.append(bytes(row))
    write_png(path, width, height, rows)


def make_icon(path: Path, kind: str, size: int = 256) -> None:
    palettes = {
        "education": ((30, 64, 175), (96, 165, 250)),
        "skills": ((8, 47, 73), (34, 211, 238)),
        "projects": ((30, 27, 75), (129, 140, 248)),
        "contact": ((20, 83, 45), (74, 222, 128)),
        "docker": ((12, 74, 110), (56, 189, 248)),
    }
    c1, c2 = palettes[kind]
    rows = []
    for y in range(size):
        row = bytearray()
        for x in range(size):
            nx, ny = (x / size) * 2 - 1, (y / size) * 2 - 1
            color = mix(c1, c2, (nx + 1 + ny + 1) / 4)
            if in_circle(x, y, size / 2, size / 2, size * 0.46):
                color = mix(c1, c2, (ny + 1) / 2)
            else:
                color = (11, 18, 32)
            if kind == "education" and rounded_rect(x, y, 70, 110, 186, 170, 8):
                color = (248, 250, 252)
            if kind == "skills":
                for i in range(4):
                    left = 70 + i * 30
                    top = 170 - i * 22
                    if rounded_rect(x, y, left, top, left + 20, 180, 4):
                        color = (224, 242, 254)
            if kind == "projects" and rounded_rect(x, y, 78, 78, 178, 178, 16):
                color = (238, 242, 255)
            if kind == "contact" and in_circle(x, y, 128, 118, 28):
                color = (240, 253, 244)
            if kind == "docker":
                for col in range(3):
                    for row_i in range(2):
                        left = 80 + col * 32
                        top = 96 + row_i * 28
                        if rounded_rect(x, y, left, top, left + 26, top + 22, 4):
                            color = (224, 242, 254)
            row.extend((*color, 255))
        rows.append(bytes(row))
    write_png(path, size, size, rows)


def make_utm_mark(path: Path, size: int = 256) -> None:
    rows = []
    for y in range(size):
        row = bytearray()
        for x in range(size):
            color = (15, 23, 42)
            if in_circle(x, y, 128, 128, 110):
                color = (30, 64, 175)
            if in_circle(x, y, 128, 128, 88):
                color = (15, 23, 42)
            if abs(x - 128) < 14 and 70 <= y <= 186:
                color = (191, 219, 254)
            if 86 <= x <= 170 and 70 <= y <= 96:
                color = (191, 219, 254)
            row.extend((*color, 255))
        rows.append(bytes(row))
    write_png(path, size, size, rows)


def make_architecture_preview(path: Path, width: int = 1100, height: int = 620) -> None:
    nodes = [
        (80, 240, 280, 380, "Browser"),
        (400, 80, 700, 210, "web :8080"),
        (400, 250, 700, 380, "images"),
        (400, 420, 700, 550, "styles"),
        (780, 250, 1040, 380, "volume"),
    ]
    rows = []
    for y in range(height):
        row = bytearray()
        for x in range(width):
            color = mix((8, 12, 24), (17, 24, 39), y / height)
            if 320 <= x <= 340 and 140 <= y <= 480:
                color = (56, 189, 248)
            for left, top, right, bottom, _name in nodes:
                if rounded_rect(x, y, left, top, right, bottom, 18):
                    color = (30, 58, 138) if "web" in _name else (15, 23, 42)
                    if "Browser" in _name:
                        color = (30, 41, 59)
                    if "volume" in _name:
                        color = (22, 78, 99)
                    if abs(x - left) < 3 or abs(x - right) < 3 or abs(y - top) < 3 or abs(y - bottom) < 3:
                        color = (147, 197, 253)
            row.extend((*color, 255))
        rows.append(bytes(row))
    write_png(path, width, height, rows)
    _ = math.pi


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    make_avatar(ASSETS / "avatar.png")
    make_hero(ASSETS / "hero.png")
    make_utm_mark(ASSETS / "utm-mark.png")
    make_architecture_preview(ASSETS / "architecture-preview.png")
    for kind in ("education", "skills", "projects", "contact", "docker"):
        make_icon(ASSETS / f"icon-{kind}.png", kind)
    print(f"Generated assets in {ASSETS}")


if __name__ == "__main__":
    main()
