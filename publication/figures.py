"""Render static, downloadable charts from the audited timing tables (Pillow 13)."""
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

from audit import HERE, compute, emit, record_csv
import json

PAPER, INK, MUTED = "#F7F7EE", "#102F31", "#486461"
MINT, COOL, GREEN = "#86EDBE", "#A7C7C4", "#006B53"
GOLD, AMBER = "#FFBC65", "#A7431A"
LIGHT_RULE, DARK_RULE = "#CBD9D2", "#37605C"
FONT_DIR = Path("/System/Library/Fonts")
OUT = HERE / "figures"
W = 1600
L, R = 74, W-74


@lru_cache(maxsize=80)
def font(size, face):
    family, index = {"book": ("Avenir Next", 5), "demi": ("Avenir Next", 2),
                     "bold": ("Avenir Next", 0), "numbers": ("HelveticaNeue", 1),
                     "mono": ("Menlo", 0)}[face]
    if FONT_DIR.is_dir():
        return ImageFont.truetype(FONT_DIR / f"{family}.ttc", size, index=index)
    alt = "DejaVuSans" + ("Mono" if face == "mono" else "-Bold" if face != "book" else "")
    return ImageFont.truetype(alt + ".ttf", round(size*.87))


class Page:
    def __init__(self, height, section, dark=False, *, sql=False):
        self.out = OUT / "sql" if sql else OUT
        self.h = height
        self.fg, self.dim, self.key, self.rule, self.bg = (
            (PAPER, COOL, MINT, DARK_RULE, INK) if dark else (INK, MUTED, GREEN, LIGHT_RULE, PAPER))
        self.image = Image.new("RGB", (W, height), self.bg)
        self.draw = ImageDraw.Draw(self.image)
        # Pixel-size duck mark, drawn entirely from rectangles.
        for y, row in enumerate(["      xxx  ", "     xx.x  ", "     xxxxoo", "x    xxx   ",
                                 "xxxxxxxxx  ", " xxxxxxx   ", "  xxxxx    "]):
            for x, pixel in enumerate(row):
                if pixel in ("x", "o"):
                    a, b = L+x*7, 32+y*7
                    self.draw.rectangle((a, b, a+6, b+6), fill=GOLD if pixel == "o" else self.key)
        self.label(L+96, 58, "ZeroDuck", 42, "bold")
        self.label(L+333, 59, "SQL  /  ZeroLang" if sql else "v47  /  ZeroLang", 28, "mono", self.dim)
        self.label(R, 59, section, 27, "mono", self.dim, "r")
        self.line(107)
        self.line(height-83)
        self.label(L, height-43, "DuckDB 2.0.1    /    Local Parquet    /    Linux ARM64 VM    /    8 vCPUs    /    One Apple Silicon Mac",
                   26, "demi", self.dim, limit=R-L)

    def label(self, x, y, value, size=32, face="book", fill=None, align="l", limit=None):
        # Constrain all labels to the plot area even with a different system font.
        while limit and self.draw.textlength(value, font(size, face)) > limit:
            size -= 1
        f = font(size, face)
        box = self.draw.textbbox((x, y), value, font=f, anchor=align+"m")
        assert box[0] >= 0 and box[2] < W and box[1] >= 0 and box[3] < self.h, (value, box)
        self.draw.text((x, y), value, font=f, fill=fill or self.fg, anchor=align+"m")

    def line(self, y):
        self.draw.line((L, y, R, y), fill=self.rule, width=2)

    def title(self, value):
        self.label(L-2, 180, value, 66, "bold", limit=R-L)

    def rect(self, left, right, y, height, color):
        self.draw.rectangle((round(left), y-height//2, round(right)-1, y+(height-1)//2), fill=color)

    def save(self, name):
        self.out.mkdir(exist_ok=True, parents=True)
        self.image.save(self.out / (name+".png"), optimize=True)


def headline(m, *, sql=False):
    a = Page(1000, "REPEATED QUERIES     01 / 04", dark=True, sql=sql)
    p = m["repeated"]
    a.title("ZeroDuck vs DuckDB on 18 selected queries")
    subtitle = ("Identical SQL after warmup. All 864 pairs include parsing, planning and output." if sql else
                "Local Parquet after warmup. Each query ran 48 times per engine in alternating order.")
    a.label(L, 255, subtitle, 34, "book", a.dim, limit=R-L)
    for x, value, title in [(L, p["summed"], "by summed median time"),
                             (844, p["geometric"], "by geometric mean")]:
        a.label(x-3, 395, f"{value:.2f}×", 164, "numbers", a.key)
        a.label(x, 519, title, 40, "demi", limit=650)
    a.line(580)
    for row, (label, key, color) in enumerate([("DuckDB", "duckdb_ms", COOL), ("ZeroDuck", "zeroduck_ms", MINT)]):
        y = 648 + row*80
        a.label(L, y, label, 37, "demi")
        a.rect(325, 325+940*p[key]/p["duckdb_ms"], y, 38, color)
        a.label(R, y, f"{p[key]/1000:.3f} s", 43, "numbers", color, "r")
    a.label(L, 792, "Bars sum each engine’s 18 individual medians.", 30, "book", a.dim)
    both = m["back_to_back"]
    a.label(L, 862, f'Back to back, the same 18 reached {both["expanded"]["median"]:.2f}×. '
            f'The other 14 reached {both["other"]["median"]:.2f}×.', 36, "demi", GOLD, limit=R-L)
    a.save("01-headline")


def all_queries(rows, *, sql=False):
    a = Page(1600, "PAIRED MEDIANS     02 / 04", sql=sql)
    n = sum(r["median_paired"] >= 2 for r in rows)
    a.title(f"{n} of 18 queries reached 2×")
    a.label(L, 254, "Each dot is the median of 48 paired speedups (DuckDB time ÷ ZeroDuck time).", 33, "book", MUTED, limit=R-L)
    x0, x1 = 685, 1332
    def scale(value):
        return x0 + (x1-x0) * (value-1)/8
    for tick in [1, 2, 4, 6, 8, 9]:
        x = round(scale(tick))
        color = GREEN if tick == 2 else MUTED
        a.label(x, 345, f"{tick}×", 28, "demi", color, "m")
        a.draw.line((x, 382, x, 1475), fill=GREEN if tick == 2 else LIGHT_RULE, width=3 if tick == 2 else 2)
    a.label(L, 345, "QUERY", 26, "mono", MUTED)
    a.label(R, 345, "SPEEDUP", 26, "mono", MUTED, "r")
    a.line(382)
    for i, r in enumerate(sorted(rows, key=lambda x: -x["median_paired"])):
        y = 419 + 61*i
        ratio = r["median_paired"]
        assert 1 < ratio <= 9
        color = GREEN if ratio >= 2 else AMBER
        if i == n:
            a.line(y-32)
        a.label(L, y, r["label"], 33, "demi", limit=570)
        x = round(scale(ratio))
        a.rect(x0, x, y, 6, color)
        a.draw.ellipse((x-11, y-11, x+11, y+11), fill=color)
        a.label(R, y, f"{ratio:.2f}×", 37, "numbers", color, "r")
    a.save("02-all-queries")


def influence(rows, m, *, sql=False):
    a = Page(1000, "TIME SAVED     03 / 04", sql=sql)
    q = {r["case"]: r for r in rows}
    url = q["google100"]
    a.title(f'{url["share_saved_pct"]:.1f}% of the time saved came from URL search')
    a.label(L, 254, "Difference between each engine’s median time, in milliseconds. Four of 18 queries shown.",
            32, "book", MUTED, limit=R-L)
    a.label(L, 347, "QUERY", 26, "mono", MUTED)
    a.label(1285, 347, "TIME SAVED", 26, "mono", MUTED, "r")
    a.label(R, 347, "SPEEDUP", 26, "mono", MUTED, "r")
    a.line(382)
    for i, (key, label) in enumerate([("google100", "Q21  URL search"),
                                     ("report-Q14-100", "Q14  Users by phrase"),
                                     ("report-Q15-100", "Q15  Engine + phrase"),
                                     ("adgroups", "Q8  Grouped count")]):
        r = q[key]
        y = 437 + i*94
        a.label(L, y, label, 34, "demi", limit=384)
        a.rect(490, 490 + 581*r["saved_ms"]/url["saved_ms"], y, 39, GREEN)
        a.label(1285, y, f'{r["saved_ms"]:,.1f} ms', 35, "numbers", GREEN, "r")
        a.label(R, y, f'{r["median_paired"]:.2f}×', 36, "numbers", INK, "r")
    a.line(783)
    a.label(L, 848, f'Summed medians across all 18 give {m["repeated"]["summed"]:.2f}×. '
            f'Leaving out Q21 gives {url["summed_without"]:.2f}×.', 39, "demi", INK, limit=R-L)
    a.save("03-time-saved")


def passes_chart(passes, m, *, sql=False):
    a = Page(1000, "COMPLETE PASSES     04 / 04", sql=sql)
    a.title("What changes back to back?")
    a.label(L, 253, "Each engine finishes the whole list before the next starts. Every timed pass counts.",
            33, "book", MUTED, limit=R-L)
    colors = (AMBER, "#415D7A", GREEN)
    for i, group in enumerate(["expanded", "other"]):
        summary = m["back_to_back"][group]
        rows = [r for r in passes if r["workload"] == group]
        slow = sum(r["duckdb_us"] < r["zeroduck_us"] for r in rows)
        fast = summary["at_least_2x"]
        mid = len(rows)-slow-fast
        y = 366+213*i
        title = "Same 18 queries" if i == 0 else "Other 14 queries"
        a.label(L, y, title, 43, "bold")
        a.label(582, y, f"{len(rows)} passes", 33, "book", MUTED)
        a.label(R, y, f'{summary["median"]:.2f}× median', 49, "numbers", GREEN, "r")
        pos = L
        for j, n in enumerate((slow, mid, fast)):
            if n == 0:
                continue
            end = pos+(R-L)*n/len(rows)
            a.rect(pos, end, y+87, 88, colors[j])
            a.label((pos+end)/2, y+87, str(n), 42, "numbers", PAPER, "m")
            pos = end
    for x, color, label in zip([L, 550, 1086], colors,
                               ["Below 1×", "1× to under 2×", "At least 2×"]):
        a.rect(x, x+30, 803, 30, color)
        a.label(x+53, 803, label, 35, "demi")
    a.label(L, 869, "Speedup = total DuckDB time divided by total ZeroDuck time in the same pass.",
            30, "book", MUTED, limit=R-L)
    a.save("04-complete-passes")


if __name__ == "__main__":
    metrics, queries, pairs, passes = compute()
    emit("metrics.json", json.dumps(metrics, indent=2) + "\n", False)
    emit("queries.csv", record_csv(queries), False)
    emit("pairs.csv", record_csv(pairs), False)
    emit("passes.csv", record_csv(passes), False)
    OUT.mkdir(exist_ok=True)
    headline(metrics)
    all_queries(queries)
    influence(queries, metrics)
    passes_chart(passes, metrics)
