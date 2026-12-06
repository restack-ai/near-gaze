"""Draw the README figures as SVG, in a light and a dark variant.

    python3 scripts/make_readme_figures.py

Writes assets/readme/{hero,results,transfer,pipeline}-{light,dark}.svg. Every number below is copied from report.md,
and the script stops if report.md no longer holds one of them.
"""

import math
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "readme"

SANS = "system-ui, -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

# Chart chrome and the first two categorical slots of the reference palette. Both pairs pass validate_palette.js.
THEMES = {
    "light": dict(surface="#ffffff", edge="#e7e7e7", ink="#191919", ink2="#666666", grid="#e7e7e7", axis="#c2c2c2",
                  plain="#257de0", calibrated="#f47230"),
    "dark": dict(surface="#191919", edge="#303030", ink="#efefef", ink2="#9c9c9c", grid="#303030", axis="#474747",
                 plain="#338ced", calibrated="#e76624"),
}

# Frame p50 in degrees on the 7 VRGaze test subjects, mean over 3 seeds: (no calibration, 9-frame calibration).
RESULTS = [
    ("NO REAL LABELS", [
        ("Straight ahead, no image", "18.63", None),
        ("Public synthetic set (RIT-Eyes)", "16.84 ± 0.34", None),
        ("DINOv2 ViT-B on matched renders (b)", "12.24 ± 0.12", "4.58 ± 0.29"),
        ("+ unlabeled real frames (c)", "14.07 ± 1.48", "3.12 ± 0.44"),
        ("Student, 0.71M, distilled from (c)", "14.30 ± 1.50", "3.28 ± 0.43"),
    ]),
    ("LABELS FROM ANOTHER DEVICE (ARIA)", [
        ("Aria-trained model, as it is", "12.73 ± 0.57", "4.68 ± 0.46"),
        ("+ 5 labeled subjects of the new device", "4.06 ± 0.43", "2.42 ± 0.20"),
    ]),
    ("LABELS FROM THE TARGET DEVICE, 55 SUBJECTS", [
        ("ResNet-18", "2.84 ± 0.13", None),
        ("DINOv2 ViT-S", "2.56 ± 0.12", "1.53 ± 0.01"),
    ]),
]
LABELED_ROWS = {"+ unlabeled real frames (c)", "+ 5 labeled subjects of the new device", "ResNet-18"}

# Phase 5 curve: labeled target subjects, fine-tuned from the Aria model, trained from scratch.
TRANSFER = [
    (1, "8.35 ± 1.68", "13.20 ± 2.94"),
    (2, "7.33 ± 1.54", "10.55 ± 1.37"),
    (5, "4.06 ± 0.43", "5.77 ± 0.35"),
    (11, "3.32 ± 0.19", "4.64 ± 0.32"),
    (24, "2.83 ± 0.53", "3.47 ± 0.56"),
    (55, "2.49 ± 0.20", "2.48 ± 0.02"),
]


def mean(cell: str) -> float:
    return float(cell.split("±")[0])


def sd(cell: str) -> float:
    return float(cell.split("±")[1]) if "±" in cell else 0.0


def check_against_report() -> None:
    report = (ROOT / "report.md").read_text()
    cells = [c for _, rows in RESULTS for _, a, b in rows for c in (a, b) if c]
    cells += [c for _, a, b in TRANSFER for c in (a, b)]
    missing = sorted({c for c in cells if c not in report})
    if missing:
        raise SystemExit(f"report.md no longer holds: {missing}")


class Svg:
    def __init__(self, height: int, theme: dict, title: str, desc: str):
        self.t, self.h = theme, height
        self.parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{height}" viewBox="0 0 1200 {height}" '
            f'role="img" aria-labelledby="title desc" font-family="{SANS}">',
            f'<title id="title">{escape(title)}</title>',
            f'<desc id="desc">{escape(desc)}</desc>',
            f'<rect x="0.5" y="0.5" width="1199" height="{height - 1}" rx="20" fill="{theme["surface"]}" '
            f'stroke="{theme["edge"]}"/>',
        ]

    def text(self, x, y, s, size=20, fill="ink", anchor="start", weight=400, mono=False, spacing=0):
        extra = f' font-family="{MONO}"' if mono else ""
        extra += f' letter-spacing="{spacing}"' if spacing else ""
        self.parts.append(
            f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" fill="{self.t[fill]}" '
            f'text-anchor="{anchor}"{extra}>{escape(s)}</text>'
        )

    def line(self, x1, y1, x2, y2, stroke="grid", width=1):
        self.parts.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{self.t[stroke]}" '
            f'stroke-width="{width}" stroke-linecap="round"/>'
        )

    def dot(self, x, y, series, r=7):
        self.parts.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{self.t[series]}" stroke="{self.t["surface"]}" '
            f'stroke-width="2"/>'
        )

    def path(self, points, series):
        d = " ".join(f"{'M' if i == 0 else 'L'}{x:.1f} {y:.1f}" for i, (x, y) in enumerate(points))
        self.parts.append(
            f'<path d="{d}" fill="none" stroke="{self.t[series]}" stroke-width="2" stroke-linejoin="round" '
            f'stroke-linecap="round"/>'
        )

    def box(self, x, y, w, h):
        self.parts.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w}" height="{h}" rx="12" fill="none" stroke="{self.t["axis"]}"/>'
        )

    def arrow(self, x1, y, x2):
        self.line(x1, y, x2 - 8, y, "ink2", 2)
        self.parts.append(
            f'<path d="M{x2 - 10:.1f} {y - 6:.1f} L{x2:.1f} {y:.1f} L{x2 - 10:.1f} {y + 6:.1f}" fill="none" '
            f'stroke="{self.t["ink2"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
        )

    def legend(self, x, y, items):
        for series, label, width in items:
            self.dot(x + 8, y - 7, series)
            self.text(x + 24, y, label, 18, "ink2")
            x += width

    def save(self, name: str) -> None:
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / name).write_text("\n".join(self.parts + ["</svg>"]) + "\n")


def hero(theme: dict) -> Svg:
    s = Svg(452, theme, "near-gaze", "How far a near-eye gaze model goes with public data and one 16 GB GPU: "
            "18.63 degrees with no model, 14.07 with the label-free recipe, 3.12 after a 9-frame calibration, "
            "2.84 with real labels.")
    s.text(64, 70, "NEAR-EYE GAZE ESTIMATION  ·  PUBLIC DATA  ·  ONE 16 GB GPU", 18, "ink2", mono=True, spacing=1.5)
    s.text(60, 150, "near-gaze", 80, weight=700)
    s.text(64, 200, "How far can a near-eye gaze model go", 28)
    s.text(64, 238, "with public data and one 16 GB GPU?", 28)

    x0, x1, y = 64, 1136, 356
    px = lambda deg: x0 + deg / 20 * (x1 - x0)
    s.line(x0, y, x1, y, "axis", 2)
    for deg in range(21):
        s.line(px(deg), y, px(deg), y + (14 if deg % 5 == 0 else 7), "axis", 2 if deg % 5 == 0 else 1)
        if deg % 5 == 0:
            s.text(px(deg), y + 40, f"{deg}°", 18, "ink2", "middle")
    s.text(x0, y + 72, "median angular error on unseen subjects, lower is better", 18, "ink2")

    s.line(px(2.84), y - 62, px(2.84), y + 14, "ink2", 2)
    s.text(px(2.84) + 10, y - 50, "2.84°  real labels", 20, "ink2")
    s.dot(px(3.12), y, "calibrated", 9)
    s.text(px(3.12) + 18, y - 16, "3.12°  + 9-frame calibration", 20, weight=600)
    s.dot(px(14.07), y, "plain", 9)
    s.text(px(14.07) + 12, y - 22, "14.07°  label-free recipe", 20, "ink", "end", 600)
    s.dot(px(18.63), y, "plain", 9)
    s.text(px(18.63) + 12, y - 22, "18.63°  no model", 20, "ink", "end", 600)
    return s


def results(theme: dict) -> Svg:
    rows = sum(len(r) for _, r in RESULTS)
    pitch, head = 40, 56
    top = 104
    height = top + rows * pitch + len(RESULTS) * head + 62
    s = Svg(height, theme, "Median angular error by training condition",
            "Dumbbell chart of the median angular error on 7 unseen VRGaze subjects, without calibration and after a "
            "9-frame per-user calibration. The table under the figure holds every value.")
    s.text(64, 56, "Median angular error on 7 unseen VRGaze subjects", 22, weight=600)
    s.legend(700, 56, [("plain", "no calibration", 190), ("calibrated", "9-frame calibration", 0)])

    x0, x1 = 500, 1120
    px = lambda deg: x0 + deg / 20 * (x1 - x0)
    y_axis = height - 62
    for deg in (0, 5, 10, 15, 20):
        s.line(px(deg), top - 14, px(deg), y_axis, "grid")
        s.text(px(deg), y_axis + 30, f"{deg}°", 18, "ink2", "middle")
    s.line(x0, y_axis, x1, y_axis, "axis")

    y = top
    for group, items in RESULTS:
        s.text(64, y + 28, group, 16, "ink2", mono=True, spacing=1.2)
        y += head
        for label, plain, calibrated in items:
            s.text(64, y, label, 20)
            cy = y - 7
            if calibrated:
                s.line(px(mean(calibrated)), cy, px(mean(plain)), cy, "axis", 2)
                s.dot(px(mean(calibrated)), cy, "calibrated")
            s.dot(px(mean(plain)), cy, "plain")
            if label in LABELED_ROWS:
                s.text(px(mean(plain)) + 14, y, f"{mean(plain):.2f}°", 18, "ink2")
                if calibrated:
                    s.text(px(mean(calibrated)) - 14, y, f"{mean(calibrated):.2f}°", 18, "ink2", "end")
            y += pitch
    return s


def transfer(theme: dict) -> Svg:
    s = Svg(500, theme, "Error against labeled subjects of a new device",
            "Line chart. Fine-tuning a model trained on Project Aria beats training from scratch on VRGaze from 1 to "
            "24 labeled subjects and ties at 55. The table under the figure holds every value.")
    s.text(64, 56, "How many labeled subjects does a new device need?", 22, weight=600)
    s.legend(64, 92, [("plain", "fine-tuned from the Aria model", 320), ("calibrated", "trained from scratch", 0)])

    x0, x1, y0, y1 = 110, 1120, 420, 130
    px = lambda n: x0 + math.log(n) / math.log(55) * (x1 - x0)
    py = lambda deg: y0 + deg / 16 * (y1 - y0)
    for deg in (0, 4, 8, 12, 16):
        s.line(x0, py(deg), x1, py(deg), "grid")
        s.text(x0 - 14, py(deg) + 6, f"{deg}°", 18, "ink2", "end")
    s.line(x0, y0, x1, y0, "axis")
    for n, _, _ in TRANSFER:
        s.text(px(n), y0 + 30, str(n), 18, "ink2", "middle")
    s.text(x1, y0 + 60, "labeled subjects from the new device, log scale", 18, "ink2", "end")
    s.text(x1, 92, "median error, no calibration", 18, "ink2", "end")

    s.line(x0, py(2.84), x1, py(2.84), "axis", 2)
    s.text(x0 + 12, py(2.84) + 26, "2.84°  supervised baseline, 55 subjects", 18, "ink2")
    s.line(x0, py(12.73), x1, py(12.73), "axis", 2)
    s.text(x1 - 12, py(12.73) - 10, "12.73°  Aria model with no labels of the new device", 18, "ink2", "end")

    for column, series in ((2, "calibrated"), (1, "plain")):
        for row in TRANSFER:
            x, m, d = px(row[0]), mean(row[column]), sd(row[column])
            s.line(x, py(m - d), x, py(m + d), series, 2)
        s.path([(px(row[0]), py(mean(row[column]))) for row in TRANSFER], series)
        for row in TRANSFER:
            s.dot(px(row[0]), py(mean(row[column])), series, 6)
    s.text(px(1) + 16, py(13.20) - 10, "13.20°", 18, "ink2")
    s.text(px(1) + 16, py(8.35) + 26, "8.35°", 18, "ink2")
    s.text(px(55), py(2.49) + 28, "2.49° and 2.48°", 18, "ink2", "end")
    return s


def pipeline(theme: dict) -> Svg:
    s = Svg(330, theme, "The recipe and what each stage scores",
            "Synthetic renders with labels and real frames without labels train a DINOv2 teacher at 14.07 degrees. "
            "A 0.71M student distilled from it scores 14.30 degrees, and 3.28 degrees after a 9-frame calibration.")
    w, h, gap, x = 230, 84, (1072 - 4 * 230) / 3, 64
    cols = [x + i * (w + gap) for i in range(4)]
    s.text(64, 52, "The recipe, and what each stage scores on unseen subjects", 22, weight=600)

    for y, title, sub in ((84, "Synthetic renders", "with gaze labels"), (188, "Real frames", "no labels used")):
        s.box(cols[0], y, w, h)
        s.text(cols[0] + 20, y + 36, title, 20, weight=600)
        s.text(cols[0] + 20, y + 62, sub, 18, "ink2")
    stages = (("Teacher", "DINOv2 ViT-B, 85.4M", "14.07°", "plain"),
              ("Student", "ResNet-18 ¼, 0.71M", "14.30°", "plain"),
              ("Calibration", "9 frames per user", "3.28°", "calibrated"))
    for i, (title, sub, value, series) in enumerate(stages, start=1):
        s.box(cols[i], 136, w, h)
        s.text(cols[i] + 20, 172, title, 20, weight=600)
        s.text(cols[i] + 20, 198, sub, 18, "ink2")
        s.dot(cols[i] + 30, 266, series, 8)
        s.text(cols[i] + 50, 278, value, 36, weight=600)
        s.arrow(cols[i - 1] + w + 10, 178, cols[i] - 10)
    s.text(64, 306, "median angular error, 7 unseen VRGaze subjects", 18, "ink2")
    return s


def main() -> None:
    check_against_report()
    for name, theme in THEMES.items():
        for figure in (hero, results, transfer, pipeline):
            figure(theme).save(f"{figure.__name__}-{name}.svg")
    print(f"wrote {len(THEMES) * 4} files to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
