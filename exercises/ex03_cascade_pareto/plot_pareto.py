"""Vẽ đường Pareto từ pareto.csv ra pareto.svg (SVG thuần, không cần matplotlib).

    cd exercises
    python ex03_cascade_pareto/cascade.py        # sinh pareto.csv
    python ex03_cascade_pareto/plot_pareto.py    # sinh pareto.svg
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import cascade  # noqa: E402

GATE = 0.90
W, H = 760, 460
L, R, T, B = 70, 30, 50, 60
XMAX, YMIN, YMAX = 0.0095, 0.80, 1.0


def sx(v: float) -> float:
    return L + v / XMAX * (W - L - R)


def sy(v: float) -> float:
    return T + (YMAX - v) / (YMAX - YMIN) * (H - T - B)


def main(csv_path: str = "pareto.csv", out_path: str = "pareto.svg") -> None:
    with open(csv_path, encoding="utf-8") as f:
        rows = [{k: float(v) for k, v in r.items()} for r in csv.DictReader(f)]
    base = cascade.large_only(cascade.generate_eval_dataset())
    best = cascade.choose_threshold(rows, GATE)

    # Gộp các ngưỡng cho cùng một điểm (0.0–0.3 trùng nhau vì confidence thấp nhất là 0.30).
    groups: dict[tuple[float, float], list[float]] = {}
    for r in rows:
        groups.setdefault((r["cost_per_resolved"], r["resolution_rate"]), []).append(r["threshold"])
    pts = sorted(groups.items())

    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="sans-serif" font-size="12">',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
         f'<text x="{L}" y="26" font-size="15" font-weight="bold" fill="#222">'
         'Pareto: cost per resolved ticket vs resolution rate (cascade Haiku → Sonnet)</text>']

    for i in range(0, 5):  # lưới y: 0.80 .. 1.00
        v = YMIN + i * 0.05
        o.append(f'<line x1="{L}" x2="{W - R}" y1="{sy(v):.1f}" y2="{sy(v):.1f}" stroke="#e5e5e5"/>')
        o.append(f'<text x="{L - 8}" y="{sy(v) + 4:.1f}" text-anchor="end" fill="#555">{v:.0%}</text>')
    for i in range(0, 10):  # lưới x: $0 .. $0.009
        v = i * 0.001
        o.append(f'<line x1="{sx(v):.1f}" x2="{sx(v):.1f}" y1="{T}" y2="{H - B}" stroke="#f0f0f0"/>')
        o.append(f'<text x="{sx(v):.1f}" y="{H - B + 18}" text-anchor="middle" fill="#555">${v:.3f}</text>')
    o.append(f'<text x="{(L + W - R) / 2}" y="{H - 14}" text-anchor="middle" fill="#333">cost per resolved ticket (USD)</text>')
    o.append(f'<text x="18" y="{(T + H - B) / 2}" text-anchor="middle" fill="#333" '
             f'transform="rotate(-90 18 {(T + H - B) / 2})">resolution rate</text>')

    o.append(f'<line x1="{L}" x2="{W - R}" y1="{sy(GATE):.1f}" y2="{sy(GATE):.1f}" '
             'stroke="#c0392b" stroke-dasharray="6 4"/>')
    o.append(f'<text x="{W - R - 4}" y="{sy(GATE) + 15:.1f}" text-anchor="end" fill="#c0392b">eval gate 90%</text>')

    path = " ".join(f"{sx(c):.1f},{sy(r):.1f}" for (c, r), _ in pts)
    o.append(f'<polyline points="{path}" fill="none" stroke="#2c6fbb" stroke-width="2"/>')

    for (c, r), ths in pts:
        chosen = best is not None and best["threshold"] in ths
        color = "#2e8b57" if chosen else ("#2c6fbb" if r >= GATE else "#888")
        o.append(f'<circle cx="{sx(c):.1f}" cy="{sy(r):.1f}" r="{7 if chosen else 5}" fill="{color}"/>')
        label = f"{min(ths):.1f}–{max(ths):.1f}" if len(ths) > 1 else f"{ths[0]:.1f}"
        o.append(f'<text x="{sx(c):.1f}" y="{sy(r) + 20:.1f}" text-anchor="middle" fill="#333">th {label}</text>')

    bx, by = sx(base["cost_per_resolved"]), sy(base["resolution_rate"])
    o.append(f'<rect x="{bx - 5:.1f}" y="{by - 5:.1f}" width="10" height="10" fill="#d98a00"/>')
    o.append(f'<text x="{bx:.1f}" y="{by - 12:.1f}" text-anchor="end" fill="#a86400">100% Sonnet</text>')

    cx, cy = sx(best["cost_per_resolved"]), sy(best["resolution_rate"])
    o.append(f'<text x="{cx + 12:.1f}" y="{cy - 10:.1f}" fill="#2e8b57" font-weight="bold">'
             f'chọn th {best["threshold"]:.1f}: {best["resolution_rate"]:.1%}, '
             f'${best["cost_per_resolved"]:.5f}</text>')
    o.append("</svg>")
    Path(out_path).write_text("\n".join(o), encoding="utf-8")
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main(*sys.argv[1:])
