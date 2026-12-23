"""Render the cover graphical abstract, evidence plates and registered figures.

Every plotted value is read from the frozen measurement JSON at generation
time. The output is deterministic, offline and RGB on a white background.
"""

import json
import math
import shutil
import sys
from fractions import Fraction
from pathlib import Path

import matplotlib
from PIL import Image, ImageDraw, ImageFont
import yaml

ROOT = Path(__file__).resolve().parents[1]

PAPER = ROOT / "docs/manuscript"
FIG = PAPER / "figures"
OUT = ROOT / "output/figures"
SPEC = json.loads((ROOT / "scripts/edition.json").read_text())
PUB = json.loads((ROOT / "publication.json").read_text())
PILOT = json.loads((ROOT / "evidence/pilot.json").read_text())
ROBUST = json.loads((ROOT / "evidence/robustness.json").read_text())
EXT = json.loads((ROOT / "evidence/extension.json").read_text())
GEN = json.loads((ROOT / "evidence/generative.json").read_text())
MODEL = json.loads((ROOT / "evidence/model-study.json").read_text())
SUMMARY = json.loads((ROOT / "evidence/public-summary.json").read_text())
AUDIT = json.loads((ROOT / "evidence/public-audit.json").read_text())
DOMAIN_CHECK = json.loads((ROOT / "evidence/domain-check.json").read_text())

ACCENT = SPEC["color"]
LIGHT = SPEC["light"]
INK = "#10263D"
MUTED = "#486175"
RULE = "#D2DCE3"
WHITE = "#FFFFFF"
PALE = "#F4F1FC"
CREAM = "#FBF3EA"
TEAL = "#006E69"
ORANGE = "#AE4B16"
SOFT_ACCENT = "#E7E2F7"
FONTS = Path(matplotlib.get_data_path()) / "fonts/ttf"
REGULAR = "DejaVuSans.ttf"
BOLD = "DejaVuSans-Bold.ttf"
MONO = "DejaVuSansMono.ttf"
MONO_BOLD = "DejaVuSansMono-Bold.ttf"


def face(size, name=REGULAR):
    return ImageFont.truetype(str(FONTS / name), int(size))


def fit_size(d, s, size, width, name=REGULAR, minimum=12):
    while d.textlength(s, font=face(size, name)) > width and size > minimum:
        size -= 1
    if d.textlength(s, font=face(size, name)) > width:
        raise ValueError(f"Text too long for {width}px: {s}")
    return size


def text(d, xy, s, size, color=INK, name=REGULAR, anchor="lm", width=None):
    if width is not None:
        size = fit_size(d, s, size, width, name)
    d.text(xy, s, font=face(size, name), fill=color, anchor=anchor)


def wrapped(d, s, size, width, name=REGULAR):
    lines, current = [], ""
    for word in s.split():
        trial = (current + " " + word).strip()
        if not current or d.textlength(trial, font=face(size, name)) <= width:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    for line in lines:
        if d.textlength(line, font=face(size, name)) > width:
            raise ValueError(f"Unbreakable line too wide: {line}")
    return lines


def paragraph(d, xy, s, size, width, color=INK, name=REGULAR, leading=None):
    x, y = xy
    leading = leading or int(size * 1.42)
    for line in wrapped(d, s, size, width, name):
        text(d, (x, y), line, size, color, name)
        y += leading
    return y


def dot(d, x, y, r, color):
    d.ellipse((x - r, y - r, x + r, y + r), fill=color)


def marker(d, x, y, kind, color, size=11):
    if kind == "circle":
        dot(d, x, y, size, color)
    elif kind == "square":
        d.rectangle((x - size, y - size, x + size, y + size), fill=color)
    elif kind == "diamond":
        d.polygon(((x, y - size - 2), (x + size + 2, y), (x, y + size + 2), (x - size - 2, y)), fill=color)
    elif kind == "triangle":
        d.polygon(((x, y - size - 1), (x + size, y + size), (x - size, y + size)), fill=color)
    else:
        raise ValueError(kind)


def save(im, name):
    if im.mode != "RGB":
        im = im.convert("RGB")
    im.save(FIG / name, format="PNG")


def fmt(v, digits=5):
    if isinstance(v, int):
        return str(v)
    return format(v, f".{digits}g").replace("-", "−")


def pct(value, total):
    return f"{100 * value / total:.1f}%"


def case_name(label):
    return label.replace("-", " ").capitalize()


def comparison(summary):
    """Project the held-out reader means onto a labelled display record."""
    spec = summary["spec"]
    data = summary["phases"]["heldout"]
    names = [spec["baseline"], spec["proposal"]]
    names.extend(name for name in data["scores"] if name not in names)
    direction = "Lower" if spec["direction"] == "min" else "Higher"
    return dict(
        title="Held-out performance",
        unit=spec["unit"],
        labels=[name.replace("_", " ") for name in names],
        values=[data["scores"][k]["mean"] for k in names],
        caption=(
            f"Mean {spec['unit']} across the {data['n']} held-out worlds. "
            f"{direction} values are preferred; whiskers show ±1 SE and the first "
            "two rows form the paired comparison."
        ),
    )


def plate_frame(title, number, subtitle):
    im = Image.new("RGB", (1800, 1350), WHITE)
    d = ImageDraw.Draw(im)
    d.rectangle((64, 32, 1736, 42), fill=ACCENT)
    text(d, (72, 88), "GNN   /   " + SPEC["series"].upper(), 27, ACCENT, BOLD)
    text(d, (1728, 88), f"PLATE {number:02d}  /  04", 25, INK, MONO, anchor="rm")
    text(d, (72, 172), title, 48, INK, BOLD, width=1656)
    text(d, (72, 240), subtitle, 28, MUTED, width=1656)
    return im, d


def plate_takeaway(d, note, source):
    d.line((72, 1090, 1728, 1090), fill=RULE, width=2)
    text(d, (72, 1136), "TAKEAWAY", 24, ACCENT, BOLD)
    paragraph(d, (72, 1182), note, 30, 1656, INK, leading=42)
    text(d, (72, 1306), source, 21, MUTED, MONO, width=1656)


def draw_panel_1(p):
    title = p["title"]
    im, d = plate_frame(
        title,
        1,
        "Copy probabilities on which the copy-blind and copy-aware choices differ (deterministic grid, 1,001 points per case).",
    )
    names = [case_name(x) for x in p["labels"]]
    values = p["values"]
    cases = list(PILOT["copy_sweeps"].values())
    total = cases[0]["grid_points"]
    left, right = 490, 1380
    top, bottom = 330, 900
    gap = (bottom - top) / len(values)
    for i, (name, value, sweep) in enumerate(zip(names, values, cases, strict=True)):
        y = top + gap * (i + 0.5)
        text(d, (72, y - 34), name, 36, INK, BOLD, width=400)
        switches = sweep["true_action_switches"]
        if switches:
            switch = switches[0]
            annotation = f"switch at c={switch['copy']:.3f}: {switch['from']} to {switch['to']}"
        else:
            annotation = "no switch: fresh preferred throughout"
        paragraph(d, (72, y + 12), annotation, 23, 400, MUTED, leading=28)
        d.rounded_rectangle((left, y - 23, right, y + 23), 12, fill=SOFT_ACCENT)
        width = round((right - left) * value / total)
        if width > 0:
            d.rounded_rectangle((left, y - 23, left + width, y + 23), 12, fill=ACCENT)
        if value == 0:
            dot(d, left + 4, y, 10, INK)
        text(d, (1728, y - 4), f"{value} / {total}", 35, INK, MONO_BOLD, anchor="rm")
        text(d, (1728, y + 38), pct(value, total), 25, MUTED, MONO, anchor="rm")
    axis_y = 962
    d.line((left, axis_y, right, axis_y), fill=INK, width=3)
    for tick in (0, 250, 500, 750, 1000):
        x = left + (right - left) * tick / total
        d.line((x, axis_y - 8, x, axis_y + 8), fill=INK, width=2)
        text(d, (x, axis_y + 38), str(tick), 24, MUTED, MONO, anchor="mm")
    text(d, (right, axis_y + 82), f"copy-grid points (of {total})", 24, MUTED, anchor="rm")
    plate_takeaway(
        d,
        SPEC["interpretation"][0],
        "Source: evidence/pilot.json · copy_sweeps.choice_disagreements and true_action_switches",
    )
    save(im, "panel-1.png")
    alt = (
        f"Deterministic copy-grid disagreement counts out of {total} per case: "
        + "; ".join(f"{n} {v} ({pct(v, total)})" for n, v in zip(names, values, strict=True))
        + ". Copy-aware switch points: "
        + "; ".join(
            f"{n} " + (f"c={s['true_action_switches'][0]['copy']:.3f}" if s["true_action_switches"] else "none")
            for n, s in zip(names, cases, strict=True)
        )
        + "."
    )
    return alt


def draw_panel_2(p):
    im, d = plate_frame(
        p["title"],
        2,
        "Frozen action-choice penalty L(a0,p) - L(a*,p) in nats: the copy-blind action is scored under the true posterior.",
    )
    names = [case_name(x) for x in p["labels"]]
    values = p["values"]
    sweeps = list(PILOT["copy_sweeps"].values())
    vmax = max(values) * 1.18 or 1.0
    left, right = 490, 1360
    top, bottom = 340, 860
    gap = (bottom - top) / len(values)
    for i, (name, value, sweep) in enumerate(zip(names, values, sweeps, strict=True)):
        y = top + gap * (i + 0.5)
        frozen = sweep["frozen"]
        text(d, (72, y - 34), name, 36, INK, BOLD, width=400)
        text(d, (72, y + 2), f"c={frozen['copy']:.2f} · copy-blind {frozen['naive_action']}", 22, MUTED, width=400)
        text(d, (72, y + 32), f"optimum {frozen['true_action']}", 22, MUTED, width=400)
        d.line((left, y, right, y), fill=SOFT_ACCENT, width=12)
        x = left + (right - left) * value / vmax
        d.line((left, y, x, y), fill=ACCENT, width=12)
        marker(d, x, y, "diamond", ACCENT, 16)
        if value == 0:
            marker(d, left, y, "circle", INK, 10)
        text(d, (1728, y - 4), f"{value:.6f} nats", 32, INK, MONO_BOLD, anchor="rm")
    axis_y = 940
    d.line((left, axis_y, left + (right - left) * (math.floor(vmax * 50) / 50) / vmax, axis_y), fill=INK, width=3)
    step = 0.02
    for k in range(0, int(math.floor(vmax / step)) + 1):
        val = k * step
        x = left + (right - left) * val / vmax
        d.line((x, axis_y - 8, x, axis_y + 8), fill=INK, width=2)
        text(d, (x, axis_y + 36), fmt(val, 3), 24, MUTED, MONO, anchor="mm")
    text(d, (72, axis_y), "nats", 24, MUTED)
    plate_takeaway(d, SPEC["interpretation"][1], "Source: evidence/pilot.json · copy_sweeps.*.frozen.choice_penalty")
    save(im, "panel-2.png")
    alt = (
        "Frozen action-choice penalties in nats: "
        + "; ".join(
            f"{n} {v:.6f} (copy-blind {s['frozen']['naive_action']} vs optimum {s['frozen']['true_action']} at c={s['frozen']['copy']:.2f})"
            for n, v, s in zip(names, values, sweeps, strict=True)
        )
        + "."
    )
    return alt


def draw_panel_3(p):
    im, d = plate_frame(
        p["title"],
        3,
        "Frozen penalty decomposition in nats: choice penalty (orange) plus posterior belief penalty (violet).",
    )
    names = [case_name(x) for x in p["labels"]]
    values = p["values"]
    sweeps = list(PILOT["copy_sweeps"].values())
    totals = [s["frozen"]["total_penalty"] for s in sweeps]
    choices = [s["frozen"]["choice_penalty"] for s in sweeps]
    vmax = max(totals) * 1.18 or 1.0
    left, right = 520, 1300
    top, bottom = 330, 900
    gap = (bottom - top) / len(values)
    for i, (name, belief, total, choice) in enumerate(
        zip(names, values, totals, choices, strict=True)
    ):
        y = top + gap * (i + 0.5)
        text(d, (72, y - 32), name, 36, INK, BOLD, width=420)
        text(d, (72, y + 12), f"total penalty {total:.6f} nats", 23, MUTED, width=420)
        w_choice = (right - left) * choice / vmax
        w_belief = (right - left) * belief / vmax
        d.rounded_rectangle((left, y - 24, left + w_choice, y + 24), 8, fill=ORANGE)
        if w_belief > 0:
            d.rounded_rectangle((left + w_choice, y - 24, left + w_choice + w_belief, y + 24), 8, fill=ACCENT)
        else:
            dot(d, left, y, 9, INK)
        text(d, (left + w_choice / 2, y - 48), "choice", 20, ORANGE, BOLD, anchor="mm")
        text(d, (left + w_choice + w_belief / 2, y + 48), "belief", 20, ACCENT, BOLD, anchor="mm")
        text(d, (1728, y - 4), f"{belief:.6f} nats", 31, INK, MONO_BOLD, anchor="rm")
        text(d, (1728, y + 38), f"choice {choice:.6f}", 22, MUTED, MONO, anchor="rm")
    axis_y = 950
    step = 0.05
    ticks = [k * step for k in range(0, int(math.floor(vmax / step)) + 1)]
    d.line((left, axis_y, left + (right - left) * ticks[-1] / vmax, axis_y), fill=INK, width=3)
    for val in ticks:
        x = left + (right - left) * val / vmax
        d.line((x, axis_y - 8, x, axis_y + 8), fill=INK, width=2)
        text(d, (x, axis_y + 36), fmt(val, 2), 24, MUTED, MONO, anchor="mm")
    text(d, (72, axis_y), "nats", 24, MUTED)
    plate_takeaway(d, SPEC["interpretation"][2], "Source: evidence/pilot.json · copy_sweeps.*.frozen.belief_penalty and total_penalty")
    save(im, "panel-3.png")
    alt = (
        "Frozen posterior belief penalties in nats with choice and total decomposition: "
        + "; ".join(
            f"{n} belief {b:.6f}, choice {c:.6f}, total {t:.6f}"
            for n, b, c, t in zip(names, values, choices, totals, strict=True)
        )
        + "."
    )
    return alt


def draw_panel_4(p):
    im, d = plate_frame(
        p["title"],
        4,
        "Largest combined penalty across the 1,001-point grid in nats, with component maxima on the same scale.",
    )
    names = [case_name(x) for x in p["labels"]]
    values = p["values"]
    sweeps = list(PILOT["copy_sweeps"].values())
    max_choice = [s["max_choice_penalty"] for s in sweeps]
    max_belief = [s["max_belief_penalty"] for s in sweeps]
    vmax = max(values) * 1.15 or 1.0
    left, right = 490, 1370
    top, bottom = 350, 850
    gap = (bottom - top) / len(values)
    for i, (name, total, choice, belief) in enumerate(
        zip(names, values, max_choice, max_belief, strict=True)
    ):
        y = top + gap * (i + 0.5)
        text(d, (72, y - 34), name, 36, INK, BOLD, width=400)
        text(d, (72, y + 2), f"max choice {choice:.6f}", 22, MUTED, width=400)
        text(d, (72, y + 32), f"max belief {belief:.6f}", 22, MUTED, width=400)
        d.line((left, y, right, y), fill=SOFT_ACCENT, width=8)
        d.line((left, y, left + (right - left) * total / vmax, y), fill=ACCENT, width=8)
        marker(d, left + (right - left) * total / vmax, y, "diamond", ACCENT, 17)
        marker(d, left + (right - left) * choice / vmax, y, "triangle", ORANGE, 11)
        marker(d, left + (right - left) * belief / vmax, y, "square", TEAL, 10)
        text(d, (1728, y - 4), f"{total:.6f} nats", 31, INK, MONO_BOLD, anchor="rm")
    legend_y = 920
    marker(d, left, legend_y, "diamond", ACCENT, 13)
    text(d, (left + 24, legend_y), "max combined", 23, INK)
    marker(d, left + 290, legend_y, "triangle", ORANGE, 11)
    text(d, (left + 314, legend_y), "max choice", 23, INK)
    marker(d, left + 520, legend_y, "square", TEAL, 10)
    text(d, (left + 544, legend_y), "max belief", 23, INK)
    axis_y = 985
    step = 0.1
    ticks = [k * step for k in range(0, int(math.floor(vmax / step)) + 1)]
    d.line((left, axis_y, left + (right - left) * ticks[-1] / vmax, axis_y), fill=INK, width=3)
    for val in ticks:
        x = left + (right - left) * val / vmax
        d.line((x, axis_y - 8, x, axis_y + 8), fill=INK, width=2)
        text(d, (x, axis_y + 34), fmt(val, 2), 24, MUTED, MONO, anchor="mm")
    text(d, (72, axis_y), "nats", 24, MUTED)
    plate_takeaway(d, SPEC["interpretation"][3], "Source: evidence/pilot.json · copy_sweeps.*.max_total_penalty, max_choice_penalty, max_belief_penalty")
    save(im, "panel-4.png")
    alt = (
        "Maximum combined penalties in nats over 1,001 copy probabilities, with separate component maxima: "
        + "; ".join(
            f"{n} total {t:.6f}, choice {c:.6f}, belief {b:.6f}"
            for n, t, c, b in zip(names, values, max_choice, max_belief, strict=True)
        )
        + "."
    )
    return alt


def draw_panel_5(p):
    im = Image.new("RGB", (1800, 1120), WHITE)
    d = ImageDraw.Draw(im)
    d.rectangle((64, 32, 1736, 42), fill=ACCENT)
    text(d, (72, 88), "GNN   /   " + SPEC["series"].upper(), 27, ACCENT, BOLD)
    text(d, (1728, 88), "FOLLOW-UP", 25, INK, MONO, anchor="rm")
    text(d, (72, 170), p["title"], 48, INK, BOLD, width=1656)
    text(
        d,
        (72, 238),
        "Fresh choices out of 101 copy probabilities per case at the original (1x) and doubled (2x) fresh-source price.",
        26,
        MUTED,
        width=1656,
    )
    labels = p["labels"]
    values = p["values"]
    total = 101
    case_keys = list(ROBUST["cases"].keys())
    left, right = 430, 1280
    top = 340
    row_gap = 205
    for case_index, key in enumerate(case_keys):
        case = ROBUST["cases"][key]
        y = top + case_index * row_gap
        text(d, (72, y - 14), case_name(key[3:]), 32, INK, BOLD, width=340)
        cost = case["parameters"]["fresh_cost"]
        text(d, (72, y + 30), f"fresh price {cost:.3f} to {2 * cost:.3f} nats", 22, MUTED, width=340)
        one = values[case_index * 2]
        two = values[case_index * 2 + 1]
        d.line((left, y, right, y), fill=SOFT_ACCENT, width=10)
        x1 = left + (right - left) * one / total
        x2 = left + (right - left) * two / total
        d.line((x1, y, x2, y), fill=ACCENT, width=8)
        marker(d, x1, y, "circle", ACCENT, 16)
        marker(d, x2, y, "square", ORANGE, 14)
        offset = 44 if one == two else 0
        text(d, (x1, y - 44 - offset), f"1x: {one}/101", 24, ACCENT, MONO_BOLD, anchor="mm")
        text(d, (x2, y + 44 + offset), f"2x: {two}/101", 24, ORANGE, MONO_BOLD, anchor="mm")
        delta = two - one
        text(d, (1728, y - 6), f"{delta:+d} fresh points" if delta else "no change", 27, INK, MONO_BOLD, anchor="rm")
    axis_y = 960
    d.line((left, axis_y, right, axis_y), fill=INK, width=3)
    for tick in (0, 25, 50, 75, 100):
        x = left + (right - left) * tick / total
        d.line((x, axis_y - 8, x, axis_y + 8), fill=INK, width=2)
        text(d, (x, axis_y + 32), str(tick), 22, MUTED, MONO, anchor="mm")
    text(d, (72, axis_y), "copy-grid points (of 101)", 23, MUTED)
    d.line((72, 1024, 1728, 1024), fill=RULE, width=2)
    text(
        d,
        (72, 1068),
        "Deterministic fixture sensitivity with fixed repeat cost and observation channels; counts are not sampling estimates.",
        23,
        MUTED,
        width=1656,
    )
    save(im, "panel-5.png")
    alt = (
        "Number of the 101 copy probabilities selecting fresh at original and doubled fresh-source price: "
        + "; ".join(f"{n} {v}" for n, v in zip(labels, values, strict=True))
        + "."
    )
    return alt


def draw_panel_6(p):
    im = Image.new("RGB", (1800, 1120), WHITE)
    d = ImageDraw.Draw(im)
    d.rectangle((64, 32, 1736, 42), fill=ACCENT)
    text(d, (72, 88), "GNN   /   " + SPEC["series"].upper(), 27, ACCENT, BOLD)
    text(d, (1728, 88), "CONTRAST", 25, INK, MONO, anchor="rm")
    text(d, (72, 170), p["title"], 48, INK, BOLD, width=1656)
    text(
        d,
        (72, 238),
        "Ordinary repeat information (light) plus the information supplied by the copy flag (violet), in nats per repeat.",
        26,
        MUTED,
        width=1656,
    )
    labels = p["labels"]
    values = p["values"]
    cases = list(EXT["cases"].values())
    tagged = [c["frozen"]["tagged_information_nats"] for c in cases]
    untagged = [c["frozen"]["untagged_information_nats"] for c in cases]
    ceilings = [c["frozen"]["tag_price_ceiling_nats"] for c in cases]
    vmax = max(tagged) * 1.12
    left, right = 500, 1250
    top, bottom = 360, 830
    gap = (bottom - top) / len(values)
    for i, (name, flag_only, ordinary, total, ceiling, case) in enumerate(
        zip(labels, values, untagged, tagged, ceilings, cases, strict=True)
    ):
        y = top + gap * (i + 0.5)
        text(d, (72, y - 32), name, 35, INK, BOLD, width=390)
        text(d, (72, y + 12), f"frozen copy c={float(Fraction(case['frozen']['copy'])):.2f}", 22, MUTED, width=390)
        w_ord = (right - left) * ordinary / vmax
        w_flag = (right - left) * flag_only / vmax
        d.rounded_rectangle((left, y - 24, left + w_ord, y + 24), 8, fill=LIGHT)
        d.rounded_rectangle((left + w_ord, y - 24, left + w_ord + w_flag, y + 24), 8, fill=ACCENT)
        text(d, (1728, y - 6), f"flag-only {flag_only:.6f} nats", 29, INK, MONO_BOLD, anchor="rm")
        ceiling_text = f"price ceiling {ceiling:.6f} nats" if ceiling > 0 else "price ceiling 0 (fresh already preferred)"
        text(d, (1728, y + 36), ceiling_text, 22, MUTED, anchor="rm")
    axis_y = 920
    step = 0.02
    ticks = [k * step for k in range(0, int(math.floor(vmax / step)) + 1)]
    d.line((left, axis_y, left + (right - left) * ticks[-1] / vmax, axis_y), fill=INK, width=3)
    for val in ticks:
        x = left + (right - left) * val / vmax
        d.line((x, axis_y - 8, x, axis_y + 8), fill=INK, width=2)
        text(d, (x, axis_y + 34), fmt(val, 3), 22, MUTED, MONO, anchor="mm")
    d.rectangle((500, 990, 545, 1020), fill=LIGHT)
    text(d, (562, 1005), "ordinary repeat", 22, INK)
    d.rectangle((800, 990, 845, 1020), fill=ACCENT)
    text(d, (862, 1005), "flag-only increment", 22, INK)
    text(d, (72, axis_y), "nats per repeat", 23, MUTED)
    d.line((72, 1050, 1728, 1050), fill=RULE, width=2)
    text(
        d,
        (72, 1088),
        "Flag-only information equals tagged minus untagged repeat information; ceilings use frozen sampling costs.",
        22,
        MUTED,
        width=1656,
    )
    save(im, "panel-6.png")
    alt = (
        "Information in a copy flag at frozen settings in nats per repeat (ordinary + flag-only = tagged): "
        + "; ".join(
            f"{n} flag-only {v:.6f} (ordinary {o:.6f}, tagged {t:.6f}, ceiling {c:.6f})"
            for n, v, o, t, c in zip(labels, values, untagged, tagged, ceilings, strict=True)
        )
        + "."
    )
    return alt


def draw_panel_7(p):
    held = GEN["phases"]["heldout"]
    scores = held["scores"]
    contrast = held["contrast"]
    n = held["n"]
    order = [GEN["spec"]["baseline"], GEN["spec"]["proposal"]] + [
        k for k in scores if k not in (GEN["spec"]["baseline"], GEN["spec"]["proposal"])
    ]
    display = {
        "ignore flag": "Ignore flag (baseline)",
        "transported": "Transported (proposal)",
        "fresh only": "Fresh only",
        "recalibrated": "Recalibrated oracle",
    }
    im = Image.new("RGB", (1800, 1120), WHITE)
    d = ImageDraw.Draw(im)
    d.rectangle((64, 32, 1736, 42), fill=ACCENT)
    text(d, (72, 88), "GNN   /   " + SPEC["series"].upper(), 27, ACCENT, BOLD)
    text(d, (1728, 88), "HELD OUT", 25, INK, MONO, anchor="rm")
    text(d, (72, 170), p["title"], 48, INK, BOLD, width=1656)
    text(
        d,
        (72, 238),
        f"Mean nats per decision across {n} held-out worlds (lower is better); whiskers show ±1 SE.",
        26,
        MUTED,
        width=1656,
    )
    left, right = 620, 1480
    lo, hi = 0.33, 0.54

    def xloc(value):
        return left + (right - left) * (value - lo) / (hi - lo)

    y_positions = [375, 495, 615, 735]
    for j, (name, y) in enumerate(zip(order, y_positions, strict=True)):
        arm = scores[name]
        label = display.get(name.replace("_", " "), name)
        color = ACCENT if name == GEN["spec"]["proposal"] else TEAL if name == GEN["spec"]["baseline"] else MUTED
        text(d, (72, y - 10), label, 29, INK if color != MUTED else MUTED, BOLD if color != MUTED else REGULAR, width=470)
        x = xloc(arm["mean"])
        x_err_lo = xloc(arm["mean"] - arm["se"])
        x_err_hi = xloc(arm["mean"] + arm["se"])
        d.line((x_err_lo, y, x_err_hi, y), fill=color, width=4)
        d.line((x_err_lo, y - 9, x_err_lo, y + 9), fill=color, width=3)
        d.line((x_err_hi, y - 9, x_err_hi, y + 9), fill=color, width=3)
        if name == GEN["spec"]["proposal"]:
            marker(d, x, y, "square", color, 12)
        elif name == GEN["spec"]["baseline"]:
            marker(d, x, y, "circle", color, 12)
        else:
            marker(d, x, y, "diamond", color, 11)
        text(d, (1728, y - 14), f"{arm['mean']:.5f}", 28, INK, MONO_BOLD, anchor="rm")
        text(d, (1728, y + 22), f"SE {arm['se']:.5f}", 20, MUTED, MONO, anchor="rm")
    axis_y = 810
    d.line((left, axis_y, right, axis_y), fill=INK, width=3)
    for tick in (0.34, 0.38, 0.42, 0.46, 0.50, 0.54):
        x = xloc(tick)
        d.line((x, axis_y - 8, x, axis_y + 8), fill=INK, width=2)
        text(d, (x, axis_y + 34), f"{tick:.2f}", 22, MUTED, MONO, anchor="mm")
    text(d, (left, axis_y + 76), "nats per decision", 23, MUTED)
    d.rounded_rectangle((72, 920, 1728, 1054), 22, fill=PALE, outline=RULE, width=2)
    diff = contrast["mean"]
    se = contrast["se"]
    lo95, hi95 = diff - 1.96 * se, diff + 1.96 * se
    text(d, (102, 954), "PAIRED CONTRAST  (transported − ignore flag)", 21, ACCENT, BOLD)
    text(
        d,
        (102, 1004),
        f"+{diff:.5f} nats per decision   ·   SE {se:.5f}   ·   ±1.96 SE [{lo95:.5f}, {hi95:.5f}]   ·   "
        f"better in {contrast['favorable']}/{n}, worse in {contrast['adverse']}/{n}",
        24,
        INK,
        width=1600,
    )
    save(im, "panel-7.png")
    alt = (
        f"Held-out reader losses in nats per decision over {n} worlds with +/-1 SE: "
        + "; ".join(
            f"{name.replace('_', ' ')} {scores[name]['mean']:.5f} (SE {scores[name]['se']:.5f})"
            for name in order
        )
        + f". Paired transported minus ignore_flag contrast +{diff:.5f} nats/decision (SE {se:.5f}; "
        f"better in {contrast['favorable']} worlds, worse in {contrast['adverse']}, ties {contrast['ties']})."
    )
    return alt


def draw_protocol():
    im = Image.new("RGB", (1800, 1260), WHITE)
    d = ImageDraw.Draw(im)
    d.rectangle((64, 32, 1736, 42), fill=ACCENT)
    text(d, (72, 88), "GNN   /   " + SPEC["series"].upper(), 27, ACCENT, BOLD)
    text(d, (1728, 88), "METHODS  ·  DESIGN", 25, INK, MONO, anchor="rm")
    text(d, (72, 166), "Audit design and information boundary", 48, INK, BOLD, width=1656)
    text(
        d,
        (72, 232),
        "Four evidence streams, each computed from frozen inputs and bound to its own JSON record.",
        27,
        MUTED,
        width=1656,
    )
    metrics = [v for row in PILOT["cases"].values() for v in row["metrics"].values()]
    max_deviation = max(v["deviation"] for v in metrics)
    max_entropy = max(s["max_entropy_crosscheck_deviation"] for s in PILOT["copy_sweeps"].values())
    grid_total = sum(s["grid_points"] for s in PILOT["copy_sweeps"].values())
    negative = PILOT["negative_controls"]
    statuses = {}
    for row in negative.values():
        statuses[row["status"]] = statuses.get(row["status"], 0) + 1
    rows = [
        (
            "1",
            "Frozen arithmetic controls",
            [
                f"{len(PILOT['cases'])} declared cases · {len(metrics)} metrics · tolerance {PILOT['tolerance']:.0e} · max |Δ| {max_deviation:.3e}",
                f"{len(negative)} altered receipts rejected: {statuses.get('missing', 0)} missing · {statuses.get('incompatible', 0)} incompatible · {statuses.get('invalid', 0)} invalid · {statuses.get('numerical_failure', 0)} numerical",
            ],
            "evidence/pilot.json",
        ),
        (
            "2",
            "Prospective paired audit",
            [
                f"{AUDIT['study_count']} studies × 512 labels · {SUMMARY['settings']} main settings · {SUMMARY['pairs']:,} pairs · {SUMMARY['ties']:,} ties · {SUMMARY['changed_ties']:,} changed ties",
                f"{AUDIT['settings']} settings incl. restored · {AUDIT['posteriors']} posterior rows · {AUDIT['categorical_probes']} categorical probes · {len(AUDIT['rejected_corruptions'])} corruption classes rejected",
            ],
            "public-summary.json · public-audit.json",
        ),
        (
            "3",
            "Decision and channel sweeps",
            [
                f"{len(PILOT['copy_sweeps'])} copy-sweep cases × 1,001 points = {grid_total:,} grid points · max entropy cross-check {max_entropy:.2e} nats",
                f"{len(EXT['cases'])} flag cases × 101 copy probabilities · {MODEL['filter_count']} passive filters ({MODEL['strict_gap_count']}/{MODEL['filter_count']} strict gap; max {MODEL['filters'][MODEL['largest_gap']]['gap_nats']:.6f} nats)",
            ],
            "pilot · extension · model-study",
        ),
        (
            "4",
            "Held-out transport test",
            [
                f"{GEN['phases']['heldout']['n']} held-out worlds ({GEN['phases']['development']['n']} development) · {len(GEN['phases']['heldout']['scores'])} readers · paired transported − flag-blind +{GEN['phases']['heldout']['contrast']['mean']:.5f} nats/decision (SE {GEN['phases']['heldout']['contrast']['se']:.5f})",
                f"better in {GEN['phases']['heldout']['contrast']['favorable']} / worse in {GEN['phases']['heldout']['contrast']['adverse']} worlds · shifted oracle {GEN['phases']['heldout']['scores']['recalibrated']['mean']:.5f} vs transported {GEN['phases']['heldout']['scores']['transported']['mean']:.5f} nats/decision",
            ],
            "evidence/generative.json",
        ),
    ]
    y0 = 292
    card_h = 158
    card_gap = 22
    for index, (number, title, lines, source) in enumerate(rows):
        top = y0 + index * (card_h + card_gap)
        d.rounded_rectangle((72, top, 1728, top + card_h), 24, fill=PALE if index % 2 == 0 else WHITE, outline=RULE, width=2)
        d.ellipse((96, top + 42, 168, top + 114), fill=ACCENT)
        text(d, (132, top + 78), number, 34, WHITE, BOLD, anchor="mm")
        text(d, (194, top + 46), title, 30, INK, BOLD, width=1040)
        text(d, (194, top + 96), lines[0], 23, INK, width=1460)
        text(d, (194, top + 130), lines[1], 22, MUTED, width=1460)
        text(d, (1696, top + 46), source, 19, ACCENT, MONO, anchor="rm", width=430)
        if index < len(rows) - 1:
            x = 132
            d.line((x, top + card_h + 4, x, top + card_h + card_gap - 4), fill=LIGHT, width=4)
            d.polygon(
                ((x - 9, top + card_h + card_gap - 12), (x + 9, top + card_h + card_gap - 12), (x, top + card_h + card_gap - 2)),
                fill=LIGHT,
            )
    band_top = 1030
    d.rounded_rectangle((72, band_top, 1728, 1160), 24, fill=CREAM, outline="#E8CDB8", width=2)
    text(d, (102, band_top + 36), "INFORMATION BOUNDARY", 23, ORANGE, BOLD)
    paragraph(
        d,
        (102, band_top + 76),
        "Synthetic finite models and declared channels only · shared simulator inputs remain a common assumption · "
        "arithmetic and replay checks do not authenticate producer execution · no field validation, external replication or peer review.",
        22,
        1590,
        INK,
        leading=31,
    )
    text(
        d,
        (72, 1216),
        "Sources: evidence/pilot.json · robustness.json · extension.json · model-study.json · generative.json · public-summary.json · public-audit.json",
        19,
        MUTED,
        MONO,
        width=1656,
    )
    save(im, "protocol.png")
    alt = (
        f"Audit design schematic with four streams. Frozen arithmetic controls: {len(PILOT['cases'])} cases, {len(metrics)} metrics, "
        f"tolerance {PILOT['tolerance']:.0e}, max deviation {max_deviation:.3e}, {len(negative)} altered receipts rejected. "
        f"Prospective paired audit: {AUDIT['study_count']} studies, {SUMMARY['settings']} main settings, {SUMMARY['pairs']} pairs, "
        f"{SUMMARY['ties']} ties, {SUMMARY['changed_ties']} changed ties, {AUDIT['settings']} settings with restored, "
        f"{AUDIT['posteriors']} posterior rows, {AUDIT['categorical_probes']} categorical probes, "
        f"{len(AUDIT['rejected_corruptions'])} corruption classes rejected. Decision and channel sweeps: {grid_total} copy-grid points, "
        f"{len(EXT['cases'])} flag cases, {MODEL['filter_count']} filters. Held-out transport: {GEN['phases']['heldout']['n']} worlds, "
        f"contrast +{GEN['phases']['heldout']['contrast']['mean']:.5f} with SE {GEN['phases']['heldout']['contrast']['se']:.5f}. "
        "Boundary: synthetic models only, no field validation or producer attestation."
    )
    return alt


def draw_sensitivity():
    im = Image.new("RGB", (1800, 1560), WHITE)
    d = ImageDraw.Draw(im)
    d.rectangle((64, 32, 1736, 42), fill=ACCENT)
    text(d, (72, 88), "GNN   /   " + SPEC["series"].upper(), 27, ACCENT, BOLD)
    text(d, (1728, 88), "FOLLOW-UP  ·  GRID", 25, INK, MONO, anchor="rm")
    title = "Preferred action across copying and fresh-source price"
    dtext = "Three frozen decision cases · 101 copy probabilities per row (c = 0.00 to 1.00) · deterministic grid"
    text(d, (72, 166), title, 46, INK, BOLD, width=1656)
    text(d, (72, 230), dtext, 26, MUTED, width=1656)
    cases = list(ROBUST["cases"].items())
    left_label = 72
    grid_left, grid_right = 460, 1210
    block_start = 300
    block_height = 330
    row_h = 44
    for block_index, (case_key, case) in enumerate(cases):
        block_top = block_start + block_index * block_height
        case_label = case_name(case_key[3:])
        text(d, (left_label, block_top + 16), case_label, 29, INK, BOLD, width=350)
        text(
            d,
            (left_label, block_top + 52),
            f"c={case['parameters']['copy_probability']:.2f} · fresh price {case['parameters']['fresh_cost']:.3f} nats",
            21,
            MUTED,
            width=350,
        )
        rows_top = block_top + 88
        for row_index, scenario in enumerate(case["scenarios"]):
            mult = scenario["fresh_cost_multiplier"]
            price = scenario["fresh_cost_nats"]
            actions = scenario["actions"]
            counts = scenario["counts"]
            y = rows_top + row_index * row_h
            text(d, (left_label + 6, y), f"{mult}x", 24, INK, MONO_BOLD)
            text(d, (left_label + 84, y), f"{price:.3f} nats", 22, MUTED, MONO)
            cell_w = (grid_right - grid_left) / len(actions)
            for index, action in enumerate(actions):
                x0 = grid_left + index * cell_w
                x1 = x0 + cell_w + 0.5
                if action == "fresh":
                    d.rectangle((x0, y - 13, x1, y + 13), fill=ACCENT)
                elif action == "repeat":
                    d.rectangle((x0, y - 13, x1, y + 13), fill=LIGHT)
                    d.line((x0, y - 13, x1, y + 13), fill="#B8ACEB", width=2)
                else:
                    d.rectangle((x0, y - 13, x1, y + 13), fill=INK)
                    dot(d, x0 + cell_w / 2, y, 2.2, WHITE)
            text(
                d,
                (grid_right + 18, y),
                f"fresh {counts['fresh']:>3} · repeat {counts['repeat']:>3} · stop {counts['stop']:>2}",
                21,
                INK,
                MONO,
            )
        frozen = case["parameters"]["copy_probability"]
        x = grid_left + (grid_right - grid_left) * frozen
        d.line((x, rows_top - 18, x, rows_top + 4 * row_h - 14), fill=ORANGE, width=3)
        text(d, (x, rows_top - 34), f"frozen c={frozen:.2f}", 21, ORANGE, BOLD, anchor="mm")
    axis_y = 1300
    d.line((grid_left, axis_y, grid_right, axis_y), fill=INK, width=3)
    for tick in (0.0, 0.25, 0.5, 0.75, 1.0):
        x = grid_left + (grid_right - grid_left) * tick
        d.line((x, axis_y - 8, x, axis_y + 8), fill=INK, width=2)
        text(d, (x, axis_y + 32), f"{tick:.2f}", 22, MUTED, MONO, anchor="mm")
    text(d, (grid_left, axis_y + 70), "repeat copy probability c", 23, MUTED)
    legend_y = 1425
    d.rectangle((72, legend_y - 16, 132, legend_y + 16), fill=ACCENT)
    text(d, (146, legend_y), "Fresh (solid violet)", 23, INK)
    d.rectangle((500, legend_y - 16, 560, legend_y + 16), fill=LIGHT)
    d.line((500, legend_y - 16, 560, legend_y + 16), fill="#B8ACEB", width=2)
    text(d, (574, legend_y), "Repeat (light, hatched)", 23, INK)
    d.rectangle((950, legend_y - 16, 1010, legend_y + 16), fill=INK)
    dot(d, 980, legend_y, 2.2, WHITE)
    text(d, (1024, legend_y), "Stop (dark, dotted)", 23, INK)
    text(d, (1728, legend_y), "tie order: stop > repeat > fresh", 20, MUTED, MONO, anchor="rm")
    d.line((72, 1478, 1728, 1478), fill=RULE, width=2)
    paragraph(
        d,
        (72, 1512),
        "Counts are deterministic fixture sensitivities with fixed repeat cost and observation channels; they carry no sampling interval.",
        22,
        1656,
        MUTED,
    )
    save(im, "sensitivity.png")
    parts = []
    for case_key, case in cases:
        scenarios = case["scenarios"]
        parts.append(
            f"{case_name(case_key[3:])}: "
            + ", ".join(
                f"{s['fresh_cost_multiplier']}x fresh {s['counts']['fresh']}/101 repeat {s['counts']['repeat']} stop {s['counts']['stop']}"
                for s in scenarios
            )
        )
    alt = (
        "Categorical action heatmap over 101 copy probabilities and four fresh-price multipliers for three frozen decision cases. "
        + "; ".join(parts)
        + "."
    )
    return alt

def draw_filter_gap():
    im = Image.new("RGB", (1800, 1320), WHITE)
    d = ImageDraw.Draw(im)
    d.rectangle((64, 32, 1736, 42), fill=ACCENT)
    text(d, (72, 88), "GNN   /   " + SPEC["series"].upper(), 27, ACCENT, BOLD)
    text(d, (1728, 88), "PASSIVE FILTERS", 25, INK, MONO, anchor="rm")
    text(d, (72, 166), "Earlier-state vs current-state information from the next report", 44, INK, BOLD, width=1656)
    text(
        d,
        (72, 232),
        "Mutual information in nats, conditioned on an initial positive observation; paired exact enumeration over seven filters.",
        26,
        MUTED,
        width=1656,
    )
    order = [
        ("gnn-ensemble-music", "Ensemble music"),
        ("gnn-supply-chains", "Supply chains"),
        ("gnn-transients", "Transients"),
        ("gnn-ant-labor", "Ant labor"),
        ("gnn-causal-discovery", "Causal discovery"),
        ("gnn-transit", "Transit"),
        ("gnn-precedent", "Precedent"),
    ]
    vmax = max(f["direct_gain_nats"] for f in MODEL["filters"].values()) * 1.12
    left, right = 430, 1240
    top, bottom = 330, 930
    gap = (bottom - top) / len(order)
    for i, (key, label) in enumerate(order):
        row = MODEL["filters"][key]
        y = top + gap * (i + 0.5)
        earlier = row["gain_nats"]
        current = row["direct_gain_nats"]
        gap_value = row["gap_nats"]
        x1 = left + (right - left) * earlier / vmax
        x2 = left + (right - left) * current / vmax
        text(d, (72, y - 24), label, 32, INK, BOLD, width=340)
        text(d, (72, y + 20), f"reset earlier gain {row['reset_gain_nats']:.3f} nats", 21, MUTED, width=340)
        d.line((left, y, right, y), fill=SOFT_ACCENT, width=6)
        d.line((x1, y, x2, y), fill=TEAL, width=6)
        marker(d, x1, y, "circle", TEAL, 12)
        marker(d, x2, y, "diamond", ACCENT, 14)
        text(d, (1728, y - 24), f"earlier {earlier:.6f} nats", 25, INK, MONO_BOLD, anchor="rm")
        text(d, (1728, y + 18), f"current {current:.6f} · gap {gap_value:.6f}", 22, MUTED, MONO, anchor="rm")
    axis_y = 990
    step = 0.05
    ticks = [k * step for k in range(0, int(math.floor(vmax / step)) + 1)]
    d.line((left, axis_y, left + (right - left) * ticks[-1] / vmax, axis_y), fill=INK, width=3)
    for val in ticks:
        x = left + (right - left) * val / vmax
        d.line((x, axis_y - 8, x, axis_y + 8), fill=INK, width=2)
        text(d, (x, axis_y + 34), fmt(val, 2), 23, MUTED, MONO, anchor="mm")
    text(d, (72, axis_y), "nats", 23, MUTED)
    legend_y = 1062
    marker(d, left, legend_y, "circle", TEAL, 11)
    text(d, (left + 24, legend_y), "earlier state (S1)", 23, INK)
    marker(d, left + 290, legend_y, "diamond", ACCENT, 12)
    text(d, (left + 314, legend_y), "current state (S2)", 23, INK)
    d.line((72, 1108, 1728, 1108), fill=RULE, width=2)
    paragraph(
        d,
        (72, 1142),
        f"Strict gap in {MODEL['strict_gap_count']} of {MODEL['filter_count']} filters; largest gap {MODEL['filters'][MODEL['largest_gap']]['gap_nats']:.6f} nats in transit. "
        "Identity transitions coincide within tolerance, and setting both transition rows equal removes earlier-state information (0.000 nats in every filter).",
        23,
        1656,
        INK,
        leading=33,
    )
    text(
        d,
        (72, 1268),
        "Source: evidence/model-study.json · filters.*.gain_nats, direct_gain_nats, gap_nats, reset_gain_nats",
        21,
        MUTED,
        MONO,
        width=1656,
    )
    save(im, "filter-gap.png")
    alt = (
        f"Earlier-state versus current-state information in nats across {MODEL['filter_count']} passive filters, conditioned on an initial positive observation: "
        + "; ".join(
            f"{label} earlier {MODEL['filters'][key]['gain_nats']:.6f}, current {MODEL['filters'][key]['direct_gain_nats']:.6f}, gap {MODEL['filters'][key]['gap_nats']:.6f}"
            for key, label in order
        )
        + f". Strict gap in {MODEL['strict_gap_count']} of {MODEL['filter_count']} filters; largest gap {MODEL['filters'][MODEL['largest_gap']]['gap_nats']:.6f} nats in transit."
    )
    return alt


def draw_cover():
    heading = PUB["heading"]
    metrics = [v for row in PILOT["cases"].values() for v in row["metrics"].values()]
    max_deviation = max(v["deviation"] for v in metrics)
    negative = PILOT["negative_controls"]
    im = Image.new("RGB", (1800, 1280), WHITE)
    d = ImageDraw.Draw(im)
    d.rectangle((72, 48, 1728, 58), fill=ACCENT)
    text(d, (72, 102), "GNN   /   " + SPEC["series"].upper(), 28, ACCENT, BOLD)
    text(d, (1728, 102), f"EDITION {SPEC['id']}   ·   {PUB['version']}", 24, INK, MONO, anchor="rm")
    text(d, (72, 182), heading, 54, INK, BOLD, width=1656)
    text(
        d,
        (72, 250),
        "Independent arithmetic, paired replay and provenance-flag tests across twenty synthetic studies",
        28,
        MUTED,
        width=1656,
    )
    # Left mechanism card
    d.rounded_rectangle((72, 300, 830, 930), 26, fill=PALE, outline=RULE, width=2)
    text(d, (102, 342), "MECHANISM: REPEAT REPORT WITH A COPY FLAG", 22, ACCENT, BOLD)
    # schematic boxes
    boxes = [
        (104, 400, 294, 486, "hidden state X", ACCENT),
        (330, 400, 520, 486, "report Y", ACCENT),
        (556, 400, 798, 486, "observed (Y, T)", INK),
        (330, 560, 520, 646, "copy C ~ c", TEAL),
        (556, 560, 798, 646, "flag flip e", ORANGE),
    ]
    for x0, y0, x1, y1, label, color in boxes:
        d.rounded_rectangle((x0, y0, x1, y1), 16, fill=WHITE, outline=color, width=3)
        text(d, ((x0 + x1) / 2, (y0 + y1) / 2), label, 20, INK, BOLD, anchor="mm", width=x1 - x0 - 18)
    d.line((294, 443, 326, 443), fill=ACCENT, width=4)
    d.polygon(((326, 443), (310, 433), (310, 453)), fill=ACCENT)
    d.line((520, 443, 552, 443), fill=INK, width=4)
    d.polygon(((552, 443), (536, 433), (536, 453)), fill=INK)
    d.line((425, 560, 425, 490), fill=TEAL, width=4)
    d.polygon(((425, 490), (415, 506), (435, 506)), fill=TEAL)
    d.line((520, 603, 552, 603), fill=ORANGE, width=4)
    d.polygon(((552, 603), (536, 593), (536, 613)), fill=ORANGE)
    d.line((677, 560, 677, 490), fill=ORANGE, width=4)
    d.polygon(((677, 490), (667, 506), (687, 506)), fill=ORANGE)
    # headline flag numbers from evidence
    swarm = EXT["cases"]["01-swarm-choice"]["frozen"]
    rep = EXT["cases"]["02-replication"]["frozen"]
    proof = EXT["cases"]["03-proof-repair"]["frozen"]
    text(d, (102, 698), "FLAG-ONLY INFORMATION AT FROZEN COPY RATES", 21, ACCENT, BOLD)
    text(d, (102, 754), f"{swarm['tag_only_information_nats']:.6f}", 52, INK, BOLD)
    text(d, (404, 754), "nats per repeat (swarm)", 26, INK)
    text(
        d,
        (102, 816),
        f"replication {rep['tag_only_information_nats']:.6f} nats per repeat",
        24,
        MUTED,
        width=700,
    )
    text(
        d,
        (102, 852),
        f"proof repair {proof['tag_only_information_nats']:.6f} nats per repeat",
        24,
        MUTED,
        width=700,
    )
    text(
        d,
        (102, 902),
        f"action changes on {EXT['cases']['01-swarm-choice']['action_changes']} / "
        f"{EXT['cases']['02-replication']['action_changes']} / {EXT['cases']['03-proof-repair']['action_changes']} of 101 copy probabilities",
        22,
        INK,
        width=700,
    )
    # Right paired evidence card
    d.rounded_rectangle((856, 300, 1728, 930), 26, fill=WHITE, outline=RULE, width=2)
    text(d, (886, 342), "EVIDENCE: HELD-OUT READER LOSS AFTER CHANNEL SHIFT", 21, ACCENT, BOLD)
    held = GEN["phases"]["heldout"]
    scores = held["scores"]
    order = [GEN["spec"]["baseline"], GEN["spec"]["proposal"]] + [
        k for k in scores if k not in (GEN["spec"]["baseline"], GEN["spec"]["proposal"])
    ]
    display = {
        "ignore_flag": "Ignore flag",
        "transported": "Transported",
        "fresh_only": "Fresh only",
        "recalibrated": "Recalibrated",
    }
    lo, hi = 0.33, 0.54
    plot_left, plot_right = 1180, 1520

    def xloc(value):
        return plot_left + (plot_right - plot_left) * (value - lo) / (hi - lo)

    y_rows = [424, 528, 632, 736]
    for name, y in zip(order, y_rows, strict=True):
        arm = scores[name]
        color = ACCENT if name == GEN["spec"]["proposal"] else TEAL if name == GEN["spec"]["baseline"] else MUTED
        text(d, (886, y), display[name], 27, INK if color != MUTED else MUTED, BOLD if color != MUTED else REGULAR, width=280)
        x = xloc(arm["mean"])
        xl, xr = xloc(arm["mean"] - arm["se"]), xloc(arm["mean"] + arm["se"])
        d.line((xl, y, xr, y), fill=color, width=4)
        d.line((xl, y - 8, xl, y + 8), fill=color, width=3)
        d.line((xr, y - 8, xr, y + 8), fill=color, width=3)
        marker(d, x, y, "square" if name == GEN["spec"]["proposal"] else "circle" if name == GEN["spec"]["baseline"] else "diamond", color, 11)
        text(d, (1690, y), f"{arm['mean']:.5f}", 25, INK, MONO_BOLD, anchor="rm")
    axis_y = 790
    d.line((plot_left, axis_y, plot_right, axis_y), fill=INK, width=2)
    for tick in (0.34, 0.38, 0.42, 0.46, 0.50):
        x = xloc(tick)
        d.line((x, axis_y - 6, x, axis_y + 6), fill=INK, width=2)
        text(d, (x, axis_y + 26), f"{tick:.2f}", 20, MUTED, MONO, anchor="mm")
    text(d, (886, axis_y), "nats per decision", 21, MUTED)
    d.rounded_rectangle((886, 830, 1694, 922), 16, fill=PALE)
    contrast = held["contrast"]
    base_mean = scores[GEN["spec"]["baseline"]]["mean"]
    prop_mean = scores[GEN["spec"]["proposal"]]["mean"]
    text(d, (906, 850), "PAIRED CONTRAST  (transported − ignore flag)", 20, ACCENT, BOLD)
    text(
        d,
        (906, 876),
        f"+{contrast['mean']:.5f} nats/decision · SE {contrast['se']:.5f} · n={held['n']} · better {contrast['favorable']}, worse {contrast['adverse']}",
        20,
        INK,
        width=770,
    )
    text(
        d,
        (906, 902),
        f"lower loss is better; transported worse on average ({prop_mean:.5f} vs {base_mean:.5f} nats/decision)",
        17,
        MUTED,
        width=770,
    )
    # Bottom statistics cards
    cards = [
        (
            f"{SUMMARY['pairs']:,}",
            "paired mechanism + stress comparisons",
            f"{AUDIT['study_count']} studies × 512 labels · {SUMMARY['settings']} main settings",
            f"{SUMMARY['ties']:,} ties · {SUMMARY['all_tie_settings']}/{SUMMARY['settings']} settings all-tie",
        ),
        (
            f"{MODEL['strict_gap_count']} / {MODEL['filter_count']}",
            "filters with earlier-state gain below current",
            f"max gap {MODEL['filters'][MODEL['largest_gap']]['gap_nats']:.6f} nats (transit)",
            "reset rows: 0.000 nats earlier gain",
        ),
        (
            f"{len(PILOT['cases'])} / {len(PILOT['cases'])}",
            "frozen controls agree within tolerance",
            f"{len(metrics)} metrics · tolerance {PILOT['tolerance']:.0e}",
            f"max |Δ| {max_deviation:.3e} · {len(negative)} receipts rejected",
        ),
    ]
    card_w = 536
    for index, (big, label, line1, line2) in enumerate(cards):
        x0 = 72 + index * (card_w + 24)
        d.rounded_rectangle((x0, 956, x0 + card_w, 1140), 22, fill=WHITE, outline=RULE, width=2)
        d.rectangle((x0 + 24, 976, x0 + 80, 982), fill=ACCENT)
        text(d, (x0 + 24, 1018), big, 46, ACCENT, BOLD)
        text(d, (x0 + 24, 1062), label, 21, INK, BOLD, width=card_w - 48)
        text(d, (x0 + 24, 1090), line1, 20, MUTED, width=card_w - 48)
        text(d, (x0 + 24, 1116), line2, 20, MUTED, width=card_w - 48)
    d.line((72, 1162, 1728, 1162), fill=RULE, width=2)
    text(
        d,
        (72, 1196),
        "Scope: synthetic finite models and declared channels · exact enumeration over 3 × 1,001 copy-grid points · no field validation, producer attestation or peer review",
        22,
        MUTED,
        width=1656,
    )
    text(
        d,
        (72, 1240),
        "Sources: evidence/pilot.json · generative.json · public-summary.json · public-audit.json · model-study.json · extension.json",
        19,
        MUTED,
        MONO,
        width=1656,
    )
    save(im, "cover.png")
    alt = (
        "Graphical abstract. Question: when does copied evidence mislead a calibrated reader? "
        f"A repeat report copies the previous report with probability c and carries a flag that can flip with error e. "
        f"Flag-only information at frozen copy rates is {swarm['tag_only_information_nats']:.6f} nats per repeat in swarm, "
        f"{rep['tag_only_information_nats']:.6f} in replication and {proof['tag_only_information_nats']:.6f} in proof repair, "
        f"changing the preferred action on {EXT['cases']['01-swarm-choice']['action_changes']}, "
        f"{EXT['cases']['02-replication']['action_changes']} and {EXT['cases']['03-proof-repair']['action_changes']} of 101 copy probabilities. "
        f"On {held['n']} held-out worlds, reader losses in nats per decision are: "
        + "; ".join(f"{display[name]} {scores[name]['mean']:.5f}" for name in order)
        + f". The paired transported minus ignore-flag contrast is +{contrast['mean']:.5f} nats per decision (SE {contrast['se']:.5f}; better in {contrast['favorable']}, worse in {contrast['adverse']}); lower loss is better, so transported is worse on average ({scores[GEN['spec']['proposal']]['mean']:.5f} vs {scores[GEN['spec']['baseline']]['mean']:.5f} nats per decision). "
        f"Across twenty studies there are {SUMMARY['pairs']} paired comparisons with {SUMMARY['ties']} ties and {SUMMARY['all_tie_settings']} of {SUMMARY['settings']} settings all-tie; "
        f"{len(PILOT['cases'])} of {len(PILOT['cases'])} frozen controls agree on {len(metrics)} metrics within tolerance {PILOT['tolerance']:.0e} (max deviation {max_deviation:.3e}); "
        f"{MODEL['strict_gap_count']} of {MODEL['filter_count']} passive filters show a strict earlier-state gain gap (maximum {MODEL['filters'][MODEL['largest_gap']]['gap_nats']:.6f} nats). "
        "Scope: synthetic finite models only; no field validation, producer attestation or peer review."
    )
    return alt


def figure_markdown(path, label, caption, alt, width):
    safe_alt = alt.replace('"', "'")
    return f'![{caption}](figures/{path}){{#{label} width={width} fig-alt="{safe_alt}"}}'


def replace_image_line(chapter_path, filename, line):
    lines = chapter_path.read_text().splitlines()
    hits = [i for i, text_line in enumerate(lines) if f"(figures/{filename})" in text_line]
    if len(hits) != 1:
        raise ValueError(f"Expected one image line for {filename} in {chapter_path.name}, found {len(hits)}")
    lines[hits[0]] = line
    chapter_path.write_text("\n".join(lines) + "\n")


def main():
    FIG.mkdir(exist_ok=True, parents=True)
    records = []
    panel_data = PILOT["panels"] + [ROBUST["panel"], EXT["plot"], comparison(GEN)]
    drawers = [draw_panel_1, draw_panel_2, draw_panel_3, draw_panel_4, draw_panel_5, draw_panel_6, draw_panel_7]
    for index, (data, drawer) in enumerate(zip(panel_data, drawers, strict=True), 1):
        alt = drawer(data)
        caption = data["caption"].strip().replace("\n", " ")
        filename = f"panel-{index}.png"
        label = f"fig:panel{index}"
        records.append(
            dict(
                filename=filename,
                caption=caption,
                label=label,
                metadata={"alt_text": alt},
                generated_by="scripts/illustrate.py",
            )
        )
        line = figure_markdown(filename, label, caption, alt, "100%" if index < 5 else "94%")
        if index < 5:
            name = f"00{chr(96 + index)}_plate.md"
            (PAPER / name).write_text(f'# {data["title"]}\n\n{line}\n')
        else:
            replace_image_line(PAPER / "03_results.md", filename, line)

    extras = [
        (
            "protocol.png",
            "fig:protocol",
            "Audit design and information boundary: frozen arithmetic controls, prospective paired studies, decision and channel sweeps, and the held-out transport test.",
            draw_protocol,
            "02_methods.md",
            "96%",
        ),
        (
            "sensitivity.png",
            "fig:sensitivity",
            "Preferred action across 101 repeat copy probabilities and four fresh-source price multipliers for the three frozen decision cases.",
            draw_sensitivity,
            "03_results.md",
            "94%",
        ),
        (
            "filter-gap.png",
            "fig:filter-gap",
            "Earlier-state and current-state information from the second observation across seven passive filters; the gap is nonnegative and vanishes under an identity transition.",
            draw_filter_gap,
            "03_results.md",
            "94%",
        ),
    ]
    for filename, label, caption, drawer, chapter, width in extras:
        alt = drawer()
        records.append(
            dict(
                filename=filename,
                caption=caption,
                label=label,
                metadata={"alt_text": alt},
                generated_by="scripts/illustrate.py",
            )
        )
        replace_image_line(
            PAPER / chapter,
            filename,
            figure_markdown(filename, label, caption, alt, width),
        )

    cover_alt = draw_cover()
    PUB["alt"] = cover_alt
    (ROOT / "publication.json").write_text(
        json.dumps(PUB, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    )
    (FIG / "figure_registry.json").write_text(
        json.dumps(
            {
                "schema_version": "template-infrastructure-figure-registry-v1",
                "figures": records,
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n"
    )
    config_path = PAPER / "config.yaml"
    cfg = yaml.safe_load(config_path.read_text())
    cfg["paper"]["cover"]["alt"] = cover_alt
    cfg["paper"]["cover"]["image"] = "docs/manuscript/figures/cover.png"
    cfg["paper"]["title"] = PUB["title"]
    cfg["paper"]["frontmatter"] = ["00a_plate.md", "00b_plate.md", "00c_plate.md", "00d_plate.md"]
    cfg["publication"] = {"release_status": "published", "doi": PUB["doi"]}
    config_path.write_text(yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True, width=1000))

    OUT.mkdir(exist_ok=True, parents=True)
    for path in FIG.iterdir():
        if path.suffix in (".png", ".json"):
            shutil.copyfile(path, OUT / path.name)


if __name__ == "__main__":
    main()
