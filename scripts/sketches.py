"""Dashboard framework sketches (wireframes) and the data flow diagram for Week 2."""
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle, FancyArrowPatch
import pandas as pd

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
CLEAN = Path(sys.argv[2])
plt.rcParams.update({"font.family": "Carlito", "font.size": 10})
INK, GREY, LINE = "#1F2937", "#6B7280", "#9CA3AF"
NAVY, PURPLE = "#1F3864", "#54278F"
FILL = {"sheet": "#FFFFFF", "text": "#FFF8E1", "filter": "#E3F2FD", "legend": "#F3E5F5", "ban": "#EEF2F7"}
EDGE = {"sheet": "#6B7280", "text": "#C9A227", "filter": "#1E88E5", "legend": "#8E24AA", "ban": "#1F3864"}


def canvas(title, sub):
    fig = plt.figure(figsize=(12, 9.2), dpi=150)
    ax = fig.add_axes([0.03, 0.1, 0.94, 0.8])
    ax.set_xlim(-5, 1205); ax.set_ylim(805, -5); ax.axis("off")
    ax.add_patch(Rectangle((0, 0), 1200, 800, fc="#FAFAFA", ec=INK, lw=1.6))
    fig.text(0.03, 0.965, title, fontsize=16, fontweight="bold", color=NAVY, va="top")
    fig.text(0.03, 0.928, sub, fontsize=10, color=GREY, va="top")
    # key
    kx = 0.03
    for k, lab in [("sheet", "Chart (worksheet)"), ("ban", "Big number (BAN)"), ("text", "Title / text"),
                   ("filter", "Filter or parameter"), ("legend", "Legend")]:
        fig.patches.append(Rectangle((kx, 0.04), 0.018, 0.022, transform=fig.transFigure, fc=FILL[k], ec=EDGE[k], lw=1.2))
        fig.text(kx + 0.024, 0.051, lab, fontsize=9.5, color=INK, va="center")
        kx += 0.15
    fig.text(kx + 0.005, 0.051, "→  Interactive action", fontsize=9.5, color=PURPLE, va="center", fontweight="bold")
    return fig, ax


def zone(ax, x, y, w, h, kind, n, label, note=None, dashed=None):
    ls = "--" if (dashed if dashed is not None else kind == "sheet") else "-"
    ax.add_patch(FancyBboxPatch((x + 4, y + 4), w - 8, h - 8, boxstyle="round,pad=0,rounding_size=6",
                                fc=FILL[kind], ec=EDGE[kind], lw=1.3, ls=ls))
    if n != "":
        ax.add_patch(Circle((x + 20, y + 20), 11, fc=NAVY, ec="none", zorder=5))
        ax.text(x + 20, y + 20.5, str(n), color="white", ha="center", va="center", fontsize=9, fontweight="bold", zorder=6)
    ax.text(x + (38 if n != "" else 16), y + 21, label, fontsize=10.5, fontweight="bold", color=INK, va="center")
    if note:
        ax.text(x + 14, y + 40, note, fontsize=8.8, color=GREY, va="top", linespacing=1.35)


def bars(ax, x, y, w, h, vals, horiz=False, color="#D1D5DB", hi=None):
    n = len(vals); mx = max(vals)
    for i, v in enumerate(vals):
        c = "#7E57C2" if hi == i else color
        if horiz:
            bh = h / n * 0.7
            ax.add_patch(Rectangle((x, y + i * h / n), w * v / mx, bh, fc=c, ec="none"))
        else:
            bw = w / n * 0.6
            ax.add_patch(Rectangle((x + i * w / n + bw * 0.3, y + h - h * v / mx), bw, h * v / mx, fc=c, ec="none"))


def arrow(ax, p1, p2, text, rad=0.25, tx=None):
    ax.add_patch(FancyArrowPatch(p1, p2, connectionstyle=f"arc3,rad={rad}", arrowstyle="-|>", mutation_scale=14,
                                 color=PURPLE, lw=1.8, zorder=8))
    if text:
        mx, my = tx if tx else ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2)
        ax.text(mx, my, text, fontsize=8.8, color=PURPLE, fontweight="bold", ha="center", va="center", zorder=9,
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=PURPLE, lw=0.8))


# =============================================================== Dashboard 1
fig, ax = canvas("Dashboard 1 framework: National picture (1200 x 800 px, fixed size)",
                 "Layout: one vertical container (header, BAN row, chart row, footer) beside a right-hand control panel. Reading order: left to right, top to bottom.")
zone(ax, 0, 0, 1200, 92, "text", 1, "Title + subtitle",
     "“National picture: where India’s students leave school”  |  UDISE+ 2025-26, Existing Structure, All-India")
for i, (lab, v) in enumerate([("Secondary dropout", "9.5%"), ("Reach Class 12", "51.9%"),
                              ("Boys vs girls", "10.9 / 8.0"), ("Change since 2022-23", "-6.9 pts")]):
    x = i * 245
    zone(ax, x, 92, 245, 115, "ban", 2 if i == 0 else "", lab if i else "BAN row: " + lab)
    ax.text(x + 22, 175, v, fontsize=17, fontweight="bold", color=NAVY)
for c in ax.patches[-8:]:
    pass
zone(ax, 0, 207, 330, 548, "sheet", 3, "The Class 9 cliff", "Bar chart: dropout by level\nColumns: Level | Rows: Dropout_Rate\nFilter: Gender (from panel)")
bars(ax, 40, 380, 250, 330, [0.3, 3.6, 9.5], hi=2)
zone(ax, 330, 207, 325, 548, "sheet", 4, "The leaky pipeline", "Waffle chart: 100 children\nData: Waffle + Retention\nParameter: class reached")
for k in range(100):
    r, c = divmod(k, 10)
    ax.add_patch(Rectangle((372 + c * 24, 400 + r * 24), 19, 19, fc="#7E57C2" if k < 52 else "#E5E7EB", ec="none"))
zone(ax, 655, 207, 325, 548, "sheet", 5, "Is it getting better?", "Line chart: 2022-23 to 2025-26\nColumns: Year | Rows: Dropout_Rate\nColour: Level")
xs = [690, 780, 870, 950]
for ys, col in [([420, 470, 530, 580], "#7E57C2"), ([600, 640, 670, 668], "#B39DDB"), ([610, 700, 715, 716], "#D1C4E9")]:
    ax.plot(xs, ys, color=col, lw=2.2, marker="o", ms=4)
zone(ax, 980, 92, 220, 663, "filter", 6, "Control panel")
for j, (lab, val) in enumerate([("Year", "2025-26  ↓"), ("Gender", "All / Boys / Girls"), ("Class reached", "Class 12  ↓")]):
    y = 150 + j * 80
    ax.text(998, y, lab, fontsize=9.5, fontweight="bold", color=INK)
    ax.add_patch(Rectangle((996, y + 10), 186, 32, fc="white", ec="#1E88E5", lw=1))
    ax.text(1004, y + 27, val, fontsize=9.5, color=INK, va="center")
zone(ax, 988, 400, 204, 150, "legend", 7, "Legend: level colours")
for j, (lab, c) in enumerate([("Primary", "#D1C4E9"), ("Upper Primary", "#B39DDB"), ("Secondary", "#7E57C2")]):
    ax.add_patch(Rectangle((1004, 452 + j * 28), 16, 16, fc=c, ec="none"))
    ax.text(1028, 461 + j * 28, lab, fontsize=9.5, va="center")
zone(ax, 988, 560, 204, 190, "text", 8, "How to use",
     "Click a level bar to filter\nthe other charts.\nHover any mark for a\nplain-English tooltip.\nIndia row only; no map here.")
zone(ax, 0, 755, 1200, 45, "text", 9, "Footer: source and data notes")
ax.text(260, 778, "UDISE+ 2025-26 (Existing Structure), Tables 6.13-6.15 | Trend starts 2022-23 (student-level data)", fontsize=8.8, color=GREY, va="center")
arrow(ax, (240, 520), (470, 330), "Filter action:\nclick a level", rad=-0.3, tx=(330, 330))
ax.text(998, 286, "filters all three charts", fontsize=8.5, color=PURPLE, style="italic")
ax.text(998, 366, "drives the waffle (4)", fontsize=8.5, color=PURPLE, style="italic")
ax.text(998, 393, "", fontsize=8.5)
fig.savefig(OUT / "sketch_dashboard1.png", facecolor="white"); plt.close(fig)

# =============================================================== Dashboard 2
fig, ax = canvas("Dashboard 2 framework: State explorer (1200 x 800 px, fixed size)",
                 "Layout: map and ranking side by side so a reader can find a state two ways; the profile card answers “how is my state doing?”.")
zone(ax, 0, 0, 1200, 92, "text", 1, "Title + subtitle",
     "“State explorer: [Level] dropout by State/UT” (title updates with the Level parameter)  |  Click a state to update the card")
zone(ax, 0, 92, 420, 663, "sheet", 2, "Filled map of India", "Geographic role: State/Province\nColour: Dropout_Rate (purple, light to dark)\nTooltip: rate, boys, girls, rank, flags")
import itertools
lk = pd.read_csv(CLEAN / "state_lookup.csv").dropna(subset=["Tile_Col"])
for _, r in lk.iterrows():
    ax.add_patch(Rectangle((60 + r.Tile_Col * 36, 250 + r.Tile_Row * 36), 32, 32, fc="#D1C4E9", ec="white"))
zone(ax, 420, 92, 270, 663, "sheet", 3, "Ranked bars", "Sorted by Dropout_Rate\nReference line: India\nHighlights the selected state")
bars(ax, 450, 200, 210, 520, sorted([18, 16.8, 16, 15.7, 14.3, 13.7, 13.3, 13.1, 13, 13, 12.4, 11.6, 10.4, 9.7, 9.3, 9, 9, 8.8, 8.4, 7.1, 6.7, 6.6, 6.4, 6.2, 6.1, 5.8, 5.6, 5.6, 5.5, 5.4, 4.1, 3.6, 2.9, 2.6, 1.3], reverse=True), horiz=True, hi=16)
ax.plot([450 + 210 * 9.5 / 18] * 2, [195, 725], color=GREY, ls="--", lw=1)
zone(ax, 690, 92, 290, 300, "ban", 4, "State profile card", "State name, secondary dropout\n(big number), gap vs India,\nboys and girls, rank, data flags,\nsparkline 2022-23 to 2025-26")
ax.text(712, 300, "9.0%", fontsize=24, fontweight="bold", color=NAVY)
ax.text(800, 298, "-0.5 vs India", fontsize=10, color="#2F7D32")
ax.plot([712, 760, 810, 860], [372, 355, 340, 345], color="#7E57C2", lw=2)
zone(ax, 690, 392, 290, 363, "sheet", 5, "Boys vs girls", "Dumbbell chart (dual axis)\nTop 5 states + selected state\nSorted by gender gap")
for j, (a, b) in enumerate([(14, 22), (15.6, 18.2), (11.8, 20.6), (13.3, 17.6), (13.9, 14.7), (8.0, 9.8)]):
    y = 500 + j * 38
    ax.plot([720 + a * 10, 720 + b * 10], [y, y], color="#CBD5E1", lw=3)
    ax.add_patch(Circle((720 + a * 10, y), 6, fc="#C85200", ec="none", zorder=4))
    ax.add_patch(Circle((720 + b * 10, y), 6, fc="#1170AA", ec="none", zorder=4))
zone(ax, 980, 92, 220, 663, "filter", 6, "Control panel")
for j, (lab, val) in enumerate([("Level (parameter)", "Secondary  ↓"), ("Gender (parameter)", "Total  ↓"),
                                ("Region (filter)", "All regions  ↓"), ("Highlight state", "Maharashtra  ↓")]):
    y = 145 + j * 72
    ax.text(998, y, lab, fontsize=9.5, fontweight="bold", color=INK)
    ax.add_patch(Rectangle((996, y + 10), 186, 30, fc="white", ec="#1E88E5", lw=1))
    ax.text(1004, y + 26, val, fontsize=9.5, color=INK, va="center")
zone(ax, 988, 440, 204, 120, "legend", 7, "Legends")
ax.add_patch(Rectangle((1004, 488), 160, 14, fc="#B39DDB", ec="none"))
ax.text(1004, 520, "0%          dropout          20%", fontsize=8.5, color=GREY)
ax.add_patch(Circle((1010, 545), 6, fc="#1170AA")); ax.text(1022, 545, "Boys", fontsize=9, va="center")
ax.add_patch(Circle((1075, 545), 6, fc="#C85200")); ax.text(1087, 545, "Girls", fontsize=9, va="center")
zone(ax, 988, 568, 204, 182, "text", 8, "How to use",
     "Click a state on the map\nor a bar to update the card.\nGrey = value flagged for care\n(exact zero, small UT).")
zone(ax, 0, 755, 1200, 45, "text", 9, "Footer: source and data notes")
ax.text(260, 778, "UDISE+ 2025-26 Table 6.13; Table 2.2 and 2.5 for school facilities | India row excluded from map and ranking", fontsize=8.8, color=GREY, va="center")
arrow(ax, (330, 420), (520, 300), "Highlight\naction", rad=-0.3, tx=(420, 330))
arrow(ax, (640, 505), (735, 395), "Parameter action:\nclick a state (map or bar)\nsets [Selected State]", rad=0.25, tx=(585, 560))
ax.text(998, 198, "changes map, bars, title", fontsize=8.5, color=PURPLE, style="italic")
fig.savefig(OUT / "sketch_dashboard2.png", facecolor="white"); plt.close(fig)

# =============================================================== Story layout
fig = plt.figure(figsize=(12, 5.6), dpi=150)
ax = fig.add_axes([0.03, 0.04, 0.94, 0.8]); ax.set_xlim(-5, 1205); ax.set_ylim(505, -5); ax.axis("off")
fig.text(0.03, 0.95, "Story framework: six story points (Tableau Story, 1200 x 500 px shown)", fontsize=16,
         fontweight="bold", color=NAVY, va="top")
fig.text(0.03, 0.895, "Caption boxes run across the top; each one opens a sheet or dashboard. The same storyboard as Week 1.",
         fontsize=10, color=GREY, va="top")
ax.add_patch(Rectangle((0, 0), 1200, 500, fc="#FAFAFA", ec=INK, lw=1.6))
caps = [("1", "The Class 9 cliff", "Sheet: cliff bars + BANs"), ("2", "Half reach Class 12", "Sheet: waffle"),
        ("3", "Where it happens", "Dashboard 2"), ("4", "Who leaves", "Sheets: dumbbell + SC/ST bars"),
        ("5", "Is it getting better?", "Sheet: trend lines"), ("6", "Where to act first", "Sheet: scatter + quadrants")]
for i, (n, t, s) in enumerate(caps):
    x = 8 + i * 198
    ax.add_patch(FancyBboxPatch((x, 10), 188, 74, boxstyle="round,pad=0,rounding_size=6",
                                fc=NAVY if i == 2 else "white", ec=NAVY, lw=1.3))
    ax.text(x + 12, 34, n + "  " + t, fontsize=10, fontweight="bold", color="white" if i == 2 else NAVY, va="center")
    ax.text(x + 12, 62, s, fontsize=8.8, color="#D1D5DB" if i == 2 else GREY, va="center")
ax.add_patch(FancyBboxPatch((8, 100), 1184, 330, boxstyle="round,pad=0,rounding_size=6", fc="white", ec=LINE, lw=1.2, ls="--"))
ax.text(600, 250, "Story point content area\n(here: Dashboard 2, State explorer, scaled to fit)", ha="center",
        va="center", fontsize=12, color=GREY)
ax.add_patch(FancyBboxPatch((8, 440), 1184, 52, boxstyle="round,pad=0,rounding_size=6", fc=FILL["text"], ec=EDGE["text"], lw=1.2))
ax.text(22, 466, "Annotation / takeaway line, e.g. “Karnataka loses 18.1% of secondary students a year, nearly twice the national rate.”",
        fontsize=10, color=INK, va="center")
fig.savefig(OUT / "sketch_story.png", facecolor="white"); plt.close(fig)

# =============================================================== Data flow diagram
fig = plt.figure(figsize=(12, 5.4), dpi=150)
ax = fig.add_axes([0.01, 0.02, 0.98, 0.86]); ax.set_xlim(0, 1200); ax.set_ylim(520, 0); ax.axis("off")
fig.text(0.02, 0.96, "From raw tables to the Tableau data model", fontsize=16, fontweight="bold", color=NAVY, va="top")
def node(x, y, w, h, title, lines, fc, ec):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=8", fc=fc, ec=ec, lw=1.3))
    ax.text(x + 10, y + 18, title, fontsize=10.5, fontweight="bold", color=INK, va="center")
    for k, l in enumerate(lines):
        ax.text(x + 10, y + 40 + k * 17, l, fontsize=8.8, color=GREY, va="center")
srcs = [("Table 6.13 dropout 2025-26", "37 rows x 10 cols"), ("Table 6.15 retention", "37 x 5"),
        ("Table 2.2 schools, teachers", "37 x 6"), ("Table 2.5 facilities", "37 x 7"),
        ("RS Q1131 dropout 2022-25", "37 x 10"), ("LS Q5964 SC/ST 2024-25", "37 x 5"),
        ("Tables 6.14/6.15 India", "7 x 5")]
for i, (t, s) in enumerate(srcs):
    node(10, 40 + i * 66, 250, 56, t, [s], "#F3F4F6", LINE)
ax.text(135, 28, "RAW (7 tables)", ha="center", fontsize=10, fontweight="bold", color=NAVY)
steps = ["1  Standardise State/UT names", "2  Check blanks, ranges, duplicates", "3  Cross-check sources",
         "4  Reshape wide to long", "5  Add lookup fields", "6  Compute % and flags", "7  Validate and export"]
ax.add_patch(FancyBboxPatch((320, 40), 270, 450, boxstyle="round,pad=0,rounding_size=8", fc="#FFF8E1", ec="#C9A227", lw=1.3))
ax.text(455, 28, "CLEAN AND TRANSFORM (Python)", ha="center", fontsize=10, fontweight="bold", color=NAVY)
for k, s in enumerate(steps):
    ax.text(338, 80 + k * 58, s, fontsize=10.5, color=INK, va="center")
outs = [("Dropout", "666 rows: state x year x level x gender"), ("Retention", "148 rows: state x class reached"),
        ("Social_Groups", "148 rows: state x group (2024-25)"), ("National", "39 rows: all-India indicators"),
        ("Waffle", "100 rows: helper grid")]
for i, (t, s) in enumerate(outs):
    node(660, 40 + i * 92, 250, 70, t, [s], "white", "#6B7280")
node(950, 190, 240, 110, "State_Lookup / State_Profile", ["37 rows, one per State/UT", "name, code, region, tile x/y,", "schools, PTR, facilities %"], "#E3F2FD", "#1E88E5")
ax.text(925, 28, "TABLEAU DATA MODEL", ha="center", fontsize=10, fontweight="bold", color=NAVY)
for i in range(4):
    y = 75 + i * 92
    ax.add_patch(FancyArrowPatch((910, y), (950, 245), arrowstyle="-", color="#1E88E5", lw=1.4, connectionstyle="arc3,rad=0.0"))
ax.text(1070, 335, "Relationships on [State].\nWaffle relates to Retention\nwith a 1 = 1 relationship,\nfiltered to India.", ha="center", fontsize=9, color="#1E88E5", va="top")
for y in (200, 330):
    ax.add_patch(FancyArrowPatch((262, y), (318, y), arrowstyle="-|>", mutation_scale=16, color=INK, lw=1.4))
    ax.add_patch(FancyArrowPatch((592, y), (658, y), arrowstyle="-|>", mutation_scale=16, color=INK, lw=1.4))
fig.savefig(OUT / "data_flow.png", facecolor="white"); plt.close(fig)

# =============================================================== Example: big swings
d = pd.read_csv(CLEAN / "dropout_long.csv")
s = d[(d.Level == "Secondary") & (d.Gender == "Total")]
fig, ax = plt.subplots(figsize=(9, 4.2), dpi=150)
yrs = ["2022-23", "2023-24", "2024-25", "2025-26"]
for st, col, lw in [("India", NAVY, 3.2), ("Bihar", "#C85200", 2), ("West Bengal", "#1170AA", 2),
                    ("Jharkhand", "#2E7D32", 2), ("Meghalaya", "#8E24AA", 2)]:
    v = s[s.State == st].set_index("Year").loc[yrs, "Dropout_Rate"]
    ax.plot(yrs, v.values, color=col, lw=lw, marker="o", ms=5)
    ypos = {"India": 10.6, "Bihar": 8.7, "Meghalaya": 7.0, "Jharkhand": 5.4, "West Bengal": 3.8}[st]
    ax.text(3.12, ypos, f"{st} {v.values[-1]}", color=col, fontsize=10, va="center",
            fontweight="bold" if st == "India" else "normal")
ax.set_xlim(-0.2, 3.9); ax.set_ylim(0, 32)
for sd in ("top", "right", "left"):
    ax.spines[sd].set_visible(False)
ax.spines["bottom"].set_color(LINE); ax.tick_params(colors=GREY, length=0)
ax.grid(axis="y", color="#EEF0F3"); ax.set_ylabel("Secondary dropout %", color=GREY)
ax.set_title("States whose secondary dropout moved more than 10 points in one year", loc="left",
             fontsize=13, fontweight="bold", color=INK)
fig.tight_layout(); fig.savefig(OUT / "big_swings.png", facecolor="white"); plt.close(fig)
print("done")
