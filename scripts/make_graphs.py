#!/usr/bin/env python3
"""Строит SVG-графики по фактически собранным CSV. Не рисует вымышленные данные."""
from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
GRAPHS = RESULTS / "graphs"


def svg_bars(path: Path, title: str, labels: list[str], values: list[float], unit: str) -> None:
    width, height = 900, 420
    left, bottom, top = 70, 80, 60
    chart_w, chart_h = width - left - 40, height - bottom - top
    max_v = max(values) if values else 1
    if max_v <= 0:
        max_v = 1
    bar_w = chart_w / max(len(values), 1) * 0.55
    colors = ["#3b82f6", "#22d3ee", "#818cf8", "#34d399", "#f59e0b"]
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#0b1220"/>',
        f'<text x="24" y="36" fill="#e6eefc" font-size="20" font-family="Segoe UI, sans-serif">{title}</text>',
        f'<text x="24" y="{height - 20}" fill="#93a4c3" font-size="12" font-family="Segoe UI, sans-serif">Источник: results/*.csv · единица: {unit}</text>',
    ]
    for i, (label, value) in enumerate(zip(labels, values)):
        x = left + i * (chart_w / max(len(values), 1)) + 30
        h = (value / max_v) * chart_h
        y = top + chart_h - h
        color = colors[i % len(colors)]
        parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w:.1f}" height="{h:.1f}" rx="8" fill="{color}"/>')
        parts.append(f'<text x="{x + bar_w / 2:.1f}" y="{y - 8:.1f}" fill="#e6eefc" font-size="13" text-anchor="middle">{value}</text>')
        parts.append(f'<text x="{x + bar_w / 2:.1f}" y="{height - 48}" fill="#93a4c3" font-size="13" text-anchor="middle">{label}</text>')
    parts.append("</svg>")
    path.write_text("\n".join(parts), encoding="utf-8")


def parse_mem_mb(text: str) -> float:
    # Пример: "4.32MiB / 64MiB"
    used = text.split("/")[0].strip()
    number = "".join(ch for ch in used if ch.isdigit() or ch == ".")
    if not number:
        return 0.0
    value = float(number)
    if "GiB" in used or "GB" in used:
        value *= 1024
    return round(value, 2)


def parse_cpu(text: str) -> float:
    return float(text.replace("%", "").strip() or 0)


def parse_size_mb(text: str) -> float:
    number = "".join(ch for ch in text if ch.isdigit() or ch == ".")
    value = float(number or 0)
    if "GB" in text:
        value *= 1024
    return round(value, 2)


def main() -> None:
    GRAPHS.mkdir(parents=True, exist_ok=True)

    stats_path = RESULTS / "stats.csv"
    images_path = RESULTS / "images.csv"
    http_path = RESULTS / "http_timings.csv"

    if stats_path.exists():
        names, ram, cpu = [], [], []
        with stats_path.open(encoding="utf-8-sig") as fh:
            for row in csv.DictReader(fh):
                names.append(row["name"].replace("lab7-", ""))
                ram.append(parse_mem_mb(row["mem_usage"]))
                cpu.append(parse_cpu(row["cpu"]))
        svg_bars(GRAPHS / "ram.svg", "Использование RAM контейнерами", names, ram, "MiB")
        svg_bars(GRAPHS / "cpu.svg", "Использование CPU контейнерами", names, cpu, "%")

    if images_path.exists():
        labels, sizes = [], []
        with images_path.open(encoding="utf-8-sig") as fh:
            for row in csv.DictReader(fh):
                labels.append(f'{row["repository"].replace("lab7-", "")}:{row["tag"]}')
                sizes.append(parse_size_mb(row["size"]))
        svg_bars(GRAPHS / "images.svg", "Размеры Docker-образов", labels, sizes, "MB")

    startup_path = RESULTS / "startup_times.csv"
    if startup_path.exists():
        labels, values = [], []
        with startup_path.open(encoding="utf-8-sig") as fh:
            for row in csv.DictReader(fh):
                labels.append(row["service"].replace("lab7-", ""))
                values.append(round(float(row["ms"]) / 1000, 2))
        svg_bars(GRAPHS / "startup.svg", "Время запуска до healthy", labels, values, "s")

    if http_path.exists():
        groups: dict[str, list[float]] = {}
        with http_path.open(encoding="utf-8-sig") as fh:
            for row in csv.DictReader(fh):
                groups.setdefault(row["target"], []).append(float(row["ms"]))
        labels = list(groups)
        values = [round(sum(v) / len(v), 1) for v in groups.values()]
        svg_bars(GRAPHS / "http.svg", "Среднее время HTTP-ответов", labels, values, "ms")

    print(f"Graphs written to {GRAPHS}")


if __name__ == "__main__":
    main()
