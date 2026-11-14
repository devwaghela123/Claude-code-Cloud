"""Charts for the AVITOR UK market entry PDF.

All data is copied from reports/AVITOR UK market entry.md (Sections 7, 9, 10, 12 and 14).
Output: SVG files in ./charts (text converted to paths, so they render the same offline).
Run: python3 make_charts.py
"""
from pathlib import Path
from datetime import date

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.patches import Patch

OUT = Path(__file__).parent / "charts"
OUT.mkdir(exist_ok=True)

NAVY = "#1F3A68"
ACCENT = "#2B9BD8"
GREY = "#A9B2C2"
LIGHT = "#D7DEE8"
INK = "#1A2233"
MUTED = "#5B6577"
GRID = "#E3E7EE"
GREEN, AMBER, RED = "#2E7D4F", "#D9961A", "#C0392B"

plt.rcParams.update({
    "font.family": ["Inter", "DejaVu Sans"],
    "font.size": 8.5,
    "text.color": INK,
    "axes.labelcolor": MUTED,
    "axes.edgecolor": GRID,
    "axes.linewidth": 0.8,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.titlesize": 9.5,
    "axes.titleweight": "semibold",
    "axes.titlecolor": INK,
    "axes.titlelocation": "left",
    "axes.titlepad": 10,
    "svg.fonttype": "path",
    "hatch.color": NAVY,
    "hatch.linewidth": 0.6,
})


def save(fig, name):
    fig.savefig(OUT / f"{name}.svg", bbox_inches="tight", pad_inches=0.04, transparent=True)
    plt.close(fig)


def kfmt(v):
    return f"{v/1000:,.0f}k"


# ---------------------------------------------------------------- Chart 1
def chart_heat_pumps():
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(7.1, 2.9), gridspec_kw={"width_ratios": [1.7, 1], "wspace": 0.35})

    years = ["2023", "2024", "2025", "2030\ntarget"]
    vals = [63000, 98345, 125037, 450000]
    x = range(len(years))
    styles = [
        dict(color="white", edgecolor=NAVY, hatch="////", linewidth=0.9),  # estimate
        dict(color=NAVY),
        dict(color=NAVY),
        dict(color="white", edgecolor=ACCENT, linewidth=1.2, linestyle=(0, (3, 2))),  # proposed target
    ]
    for i, (v, st) in enumerate(zip(vals, styles)):
        ax.bar(i, v, width=0.62, **st, zorder=3)
    # hydronic share 2025
    ax.bar(2, 110353, width=0.62, color=ACCENT, zorder=4)
    ax.text(2, 110353 / 2, "110,353\nhydronic", ha="center", va="center", color="white", fontsize=7, zorder=5)
    labels = ["~63k\n[ESTIMATE]", "98,345", "125,037\n(+27%)", "450,000+\n[PROPOSED]"]
    for i, (v, lab) in enumerate(zip(vals, labels)):
        ax.text(i, v + 9000, lab, ha="center", va="bottom", fontsize=7.5, color=INK, linespacing=1.1)
    ax.annotate("BSRIA counts ~110k\n(definitions differ)", xy=(1.2, 99000), xytext=(0.55, 330000),
                fontsize=7, color=MUTED, ha="center",
                arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.6))
    ax.set_xticks(list(x), years)
    ax.set_ylim(0, 540000)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: kfmt(v) if v else "0"))
    ax.grid(axis="y", color=GRID, lw=0.6, zorder=0)
    ax.tick_params(axis="x", length=0)
    ax.set_title("Heat pumps sold per year (units)")

    # MCS installs
    lab2 = ["2024", "2025", "H1 2025", "H1 2026"]
    v2 = [58000, 60000, 30000, 25000]
    cols = [GREY, GREY, NAVY, NAVY]
    for i, (v, c) in enumerate(zip(v2, cols)):
        ax2.bar(i, v, width=0.62, color=c, zorder=3)
    for i, lab in enumerate(["~58k", ">60k", ">30k", "~25k\n(−17%)"]):
        ax2.text(i, v2[i] + 1500, lab, ha="center", va="bottom", fontsize=7.5, linespacing=1.1)
    ax2.set_xticks(range(4), lab2)
    ax2.set_ylim(0, 75000)
    ax2.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: kfmt(v) if v else "0"))
    ax2.grid(axis="y", color=GRID, lw=0.6, zorder=0)
    ax2.tick_params(axis="x", length=0, labelsize=7.5)
    ax2.set_title("MCS-certified installs (units)")
    ax2.axvline(1.5, color=GRID, lw=0.8)
    ax2.text(0.5, 70500, "full year", ha="center", fontsize=7, color=MUTED)
    ax2.text(2.5, 70500, "half year", ha="center", fontsize=7, color=MUTED)
    save(fig, "c1_heat_pumps")


# ---------------------------------------------------------------- Chart 2
def chart_ac():
    fig, ax = plt.subplots(figsize=(7.1, 2.35))
    prods = ["Single split", "Multi-split", "VRF", "Chillers (≤250 kW)"]
    sold = [175000, 19000, 18000, 2500]
    base = ["~2,600,000", "~143,000", "~306,000", "~48,000"]
    size = ["small rooms", "20–50 kW", "10–150 kW+", "50 kW+"]
    cols = [GREY, GREY, NAVY, NAVY]
    y = list(range(len(prods)))[::-1]
    ax.barh(y, sold, height=0.58, color=cols, zorder=3)
    for yi, s, b, z in zip(y, sold, base, size):
        ax.text(s + 2500, yi, f"~{s:,}", va="center", fontsize=8, fontweight="semibold", color=INK)
        ax.text(s + 2500, yi - 0.36, f"installed base {b} · {z}", va="center", fontsize=6.8, color=MUTED)
    ax.set_yticks(y, prods)
    ax.set_xlim(0, 230000)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: kfmt(v) if v else "0"))
    ax.grid(axis="x", color=GRID, lw=0.6, zorder=0)
    ax.tick_params(axis="y", length=0, labelsize=8.5, labelcolor=INK)
    ax.set_title("Non-domestic AC units sold in the UK, 2024")
    ax.legend(handles=[Patch(color=NAVY, label="AVITOR's arena (VRF + chillers)"), Patch(color=GREY, label="Other")],
              loc="lower right", frameon=False, fontsize=7.5)
    save(fig, "c2_ac_market")


# ---------------------------------------------------------------- Chart 3
def chart_running_cost():
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(7.1, 3.05), gridspec_kw={"width_ratios": [1.35, 1], "wspace": 0.55})

    cases = ["A. 55 °C,\nno top-up", "B. Gas top-up\nto 60 °C", "C. Electric\ntop-up to 60 °C"]
    sep = [42.2, 44.6, 44.6]
    av = [24.5, 26.9, 34.0]
    sav = ["−42%", "−40%", "−24%"]
    h = 0.34
    y = [2, 1, 0]
    ax.barh([v + h / 2 + 0.02 for v in y], sep, height=h, color=GREY, zorder=3, label="Separate: chiller EER 3.0 + gas heater 85%")
    ax.barh([v - h / 2 - 0.02 for v in y], av, height=h, color=NAVY, zorder=3, label="AVITOR heat recovery (TER 6.0 assumed)")
    for yi, s, a, sv in zip(y, sep, av, sav):
        ax.text(s + 0.8, yi + h / 2 + 0.02, f"{s:.1f}p", va="center", fontsize=7.5, color=MUTED)
        ax.text(a + 0.8, yi - h / 2 - 0.02, f"{a:.1f}p", va="center", fontsize=7.5, color=INK)
        ax.text(57, yi, sv, va="center", ha="right", fontsize=10, fontweight="bold",
                color=NAVY if sv != "−24%" else AMBER)
    ax.set_yticks(y, cases)
    ax.set_xlim(0, 58)
    ax.set_xlabel("pence per 2.5 kWh cooling + 3.5 kWh hot water")
    ax.grid(axis="x", color=GRID, lw=0.6, zorder=0)
    ax.tick_params(axis="y", length=0, labelcolor=INK, labelsize=7.8)
    ax.set_title("Cooling + hot water at the same time")
    ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.24), frameon=False, fontsize=7, ncol=1)

    bases = ["Non-domestic\n24.51p / 5.28p", "Small business\n38.36p / 8.80p", "Domestic cap\n26.32p / 7.97p"]
    hp = [8.8, 13.7, 9.4]
    gas = [6.2, 10.4, 9.4]
    win = ["Gas wins\nby 41%", "Gas\nwins", "Parity"]
    for yi, a, g, w in zip(y, hp, gas, win):
        ax2.barh(yi + h / 2 + 0.02, g, height=h, color=GREY, zorder=3)
        ax2.barh(yi - h / 2 - 0.02, a, height=h, color=ACCENT, zorder=3)
        ax2.text(g + 0.25, yi + h / 2 + 0.02, f"{g:.1f}p", va="center", fontsize=7.5, color=MUTED)
        ax2.text(a + 0.25, yi - h / 2 - 0.02, f"{a:.1f}p", va="center", fontsize=7.5, color=INK)
        ax2.text(22, yi, w, va="center", ha="right", fontsize=7.5, fontweight="semibold",
                 color=RED if w.startswith("Gas") else MUTED)
    ax2.set_yticks(y, bases)
    ax2.set_xlim(0, 22)
    ax2.set_xticks([0, 5, 10, 15])
    ax2.set_xlabel("pence per kWh of heat")
    ax2.grid(axis="x", color=GRID, lw=0.6, zorder=0)
    ax2.tick_params(axis="y", length=0, labelcolor=INK, labelsize=7.5)
    ax2.set_title("Hot water only (no cooling)")
    ax2.legend(handles=[Patch(color=GREY, label="Gas heater 85%"), Patch(color=ACCENT, label="Heat pump COP 2.8")],
               loc="upper center", bbox_to_anchor=(0.4, -0.24), frameon=False, fontsize=7, ncol=2)
    save(fig, "c3_running_cost")


# ---------------------------------------------------------------- Chart 4
def chart_segments():
    fig, ax = plt.subplots(figsize=(7.1, 2.25))
    segs = ["Gyms / health clubs", "Hotels (businesses)", "Care homes (England, CQC)", "Hair and beauty (SIC 96.02)"]
    vals = [7463, 9821, 14795, 50400]
    fit = ["Highest fit", "High fit", "High fit", "Low fit (small units)"]
    dates = ["2026", "2026", "1 Oct 2026 · 487,305 beds", "Mar 2025"]
    cols = [NAVY, NAVY, NAVY, GREY]
    y = [3, 2, 1, 0]
    ax.barh(y, vals, height=0.58, color=cols, zorder=3)
    ax.barh(3, vals[0], height=0.58, color=ACCENT, zorder=4)
    for yi, v, f, d in zip(y, vals, fit, dates):
        ax.text(v + 600, yi + 0.1, f"{v:,}", va="center", fontsize=8.5, fontweight="semibold")
        ax.text(v + 600, yi - 0.26, f"{f} · {d}", va="center", fontsize=6.8, color=MUTED)
    ax.set_yticks(y, segs)
    ax.set_xlim(0, 66000)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: kfmt(v) if v else "0"))
    ax.grid(axis="x", color=GRID, lw=0.6, zorder=0)
    ax.tick_params(axis="y", length=0, labelcolor=INK, labelsize=8.3)
    ax.set_title("Target segments: number of UK sites / businesses")
    save(fig, "c4_segments")


# ---------------------------------------------------------------- Chart 5 (Gantt)
def chart_gantt():
    fig, ax = plt.subplots(figsize=(7.1, 3.4))
    D = lambda y, m, d=1: date(y, m, d)
    phases = [
        ("0. Decide and protect", D(2026, 11), D(2027, 4), NAVY, "IP, lab quotes, DBT, distributor shortlist"),
        ("1. Prove and certify", D(2027, 4), D(2028, 3), NAVY, "EN tests, CE, MCS, distributor, UK hire, 3–5 pilots"),
        ("2. Show results, get specified", D(2028, 3), D(2028, 12, 31), NAVY, "Summer + winter data, CPD, ETL, first orders"),
        ("3. Scale", D(2029, 1), D(2030, 9), ACCENT, "Low-GWP variant, regional distributors"),
    ]
    rows = [3.6, 2.6, 1.6, 0.6]
    for (name, s, e, c, note), r in zip(phases, rows):
        ax.barh(r, mdates.date2num(e) - mdates.date2num(s), left=mdates.date2num(s), height=0.5,
                color=c, zorder=3)
        ax.text(mdates.date2num(s), r + 0.42, name, fontsize=8, fontweight="semibold", va="center", color=INK)
        if c == ACCENT:
            ax.text(mdates.date2num(s) + 8, r, note, fontsize=6.8, va="center", color="white", zorder=4)
        else:
            ax.text(mdates.date2num(e) + 48, r, note, fontsize=6.8, va="center", color=MUTED, zorder=4)
    # arrow for "2029 ->"
    ax.annotate("", xy=(mdates.date2num(D(2030, 12, 20)), 0.6), xytext=(mdates.date2num(D(2030, 9)), 0.6),
                arrowprops=dict(arrowstyle="-|>", color=ACCENT, lw=1.6))

    gates = [("G1", D(2027, 4, 15), 3.6), ("G2", D(2028, 3, 15), 2.6), ("G3", D(2028, 12, 20), 1.6)]
    for g, d, r in gates:
        x = mdates.date2num(d)
        ax.plot(x, r, marker="D", ms=10, color="white", mec=AMBER, mew=1.8, zorder=6)
        ax.axvline(x, ymin=0.23, ymax=0.97, color=AMBER, lw=0.8, ls=(0, (2, 2)), zorder=1)
        ax.text(x, 4.55, g, ha="center", fontsize=8, fontweight="bold", color=AMBER)

    events = [
        (D(2027, 1, 1), "1 Jan 2027: NI R134a ban;\nGB HFC quota −22.6%"),
        (D(2027, 3, 31), "31 Mar 2027: BUS uplift\n+ 0% VAT end"),
        (D(2029, 3, 31), "Mar 2029: last CHMM\nyear ends"),
        (D(2030, 1, 1), "2030: GB quota\nfurther −12.5%"),
    ]
    yev = [-0.35, -0.95, -0.35, -0.95]
    has = ["left", "left", "center", "center"]
    for (d, lab), yy, ha in zip(events, yev, has):
        x = mdates.date2num(d)
        ax.plot(x, 0.08, marker="v", ms=6, color=RED if "NI" in lab else MUTED, zorder=5)
        ax.text(x - (12 if ha == "left" else 0), yy, lab, ha=ha, fontsize=6.6, color=MUTED, va="center", linespacing=1.1)
    ax.axhline(0.08, color=GRID, lw=0.8)

    ax.set_ylim(-1.35, 4.8)
    ax.set_xlim(mdates.date2num(D(2026, 10, 15)), mdates.date2num(D(2031, 1, 1)))
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_minor_locator(mdates.MonthLocator(bymonth=[4, 7, 10]))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.xaxis.tick_top()
    ax.tick_params(axis="x", which="major", labelsize=8.5, labelcolor=INK, length=5)
    ax.tick_params(axis="x", which="minor", length=2.5)
    ax.grid(axis="x", which="major", color=GRID, lw=0.8, zorder=0)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_visible(False)
    ax.spines["top"].set_visible(True)
    save(fig, "c5_gantt")


# ---------------------------------------------------------------- Chart 6 (voices themes)
def chart_themes():
    fig, ax = plt.subplots(figsize=(3.4, 2.9))
    themes = [("Refrigerant moving away\nfrom high-GWP HFCs", 6), ("Legionella vs low\nstorage temperature", 6),
              ("Paperwork burden", 5), ("Known-brand default", 4), ("Heat recovery pays only\nwhere loads coincide", 4),
              ("After-sales support\ndecides trust", 3), ("Warranty tied to\npaid service", 3)]
    y = list(range(len(themes)))[::-1]
    ax.barh(y, [t[1] for t in themes], height=0.6, color=NAVY, zorder=3)
    for yi, (_, v) in zip(y, themes):
        ax.text(v + 0.12, yi, str(v), va="center", fontsize=7.5)
    ax.set_yticks(y, [t[0] for t in themes])
    ax.tick_params(axis="y", length=0, labelsize=7.6, labelcolor=INK)
    ax.set_xlim(0, 7)
    ax.set_xticks([0, 2, 4, 6])
    ax.grid(axis="x", color=GRID, lw=0.6, zorder=0)
    ax.set_xlabel("sources mentioning it (of ~25)", fontsize=7)
    ax.set_title("Themes across ~25 sources", fontsize=8.5)
    save(fig, "c6_themes")


if __name__ == "__main__":
    chart_heat_pumps()
    chart_ac()
    chart_running_cost()
    chart_segments()
    chart_gantt()
    chart_themes()
    print("charts written to", OUT)
