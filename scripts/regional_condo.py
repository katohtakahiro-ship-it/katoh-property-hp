"""中古マンション価格のリーマンショック前（2008年上期）からの伸びを、地方ブロック・都道府県・主な都市で比べる。

計算方法は scripts/shock_recovery.py と同じ（不動産取引価格情報の中古マンション等について、
築年数・専有面積・市区町村の違いをそろえたヘドニック指数、2008年上期＝100）。
ブロックの区分は国交省「不動産価格指数」に合わせる。

使い方:
  python scripts/regional_condo.py --build TORIHIKI_DIR   # data/regional_condo/*.csv を作る
  python scripts/regional_condo.py                       # CSV からグラフを描く
    TORIHIKI_DIR: pref_{01..47}.csv（scripts/shock_recovery.py と同じもの）
"""

import csv
import glob
import math
import re
import sys
from collections import defaultdict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from reinfolib import ROOT
from shock_recovery import hedonic
from summarize_mansion import BG, GRID, INK, SUB, setup_font

DATA = ROOT / "data" / "regional_condo"
OUT_DIR = ROOT / "public" / "images" / "blog"
PREFS = ["北海道", "青森県", "岩手県", "宮城県", "秋田県", "山形県", "福島県", "茨城県", "栃木県", "群馬県",
         "埼玉県", "千葉県", "東京都", "神奈川県", "新潟県", "富山県", "石川県", "福井県", "山梨県", "長野県",
         "岐阜県", "静岡県", "愛知県", "三重県", "滋賀県", "京都府", "大阪府", "兵庫県", "奈良県", "和歌山県",
         "鳥取県", "島根県", "岡山県", "広島県", "山口県", "徳島県", "香川県", "愛媛県", "高知県", "福岡県",
         "佐賀県", "長崎県", "熊本県", "大分県", "宮崎県", "鹿児島県", "沖縄県"]
BLOCKS = {  # 都道府県コードの範囲
    "北海道": (1, 1), "東北": (2, 7), "関東": (8, 14), "北陸": (15, 18), "中部": (19, 24),
    "近畿": (25, 30), "中国": (31, 35), "四国": (36, 39), "九州・沖縄": (40, 47),
}
CITIES = {  # 市区町村コードの範囲（政令指定都市は区のコード）
    "札幌市": ("01101", "01110"), "仙台市": ("04101", "04105"), "東京23区": ("13101", "13123"),
    "横浜市": ("14101", "14118"), "川崎市": ("14131", "14137"), "名古屋市": ("23101", "23116"),
    "大阪市": ("27102", "27128"), "広島市": ("34101", "34108"), "福岡市": ("40131", "40137"),
}


def load_condo(torihiki_dir):
    recs = []
    for path in sorted(glob.glob(f"{torihiki_dir}/pref_*.csv")):
        for r in csv.DictReader(open(path, encoding="utf-8")):
            m = re.match(r"(\d{4})年", r["BuildingYear"])
            year = int(r["Period"][:4])
            if r["Type"] != "中古マンション等" or not m or year > 2025:
                continue
            try:
                floor, price = float(r["Area"]), int(r["TradePrice"])
            except ValueError:
                continue  # 「2000㎡以上」など数値でない面積
            if not 15 <= floor <= 200:
                continue
            half = 1 if int(re.search(r"第(\d)", r["Period"]).group(1)) <= 2 else 2
            age = max(0, year - int(m.group(1)))
            recs.append((f"{year}H{half}", r["MunicipalityCode"].zfill(5), (age, age * age / 100, math.log(floor)),
                         math.log(price / floor)))
    return recs


def index(recs):
    level = hedonic([r[2] for r in recs], [r[3] for r in recs], [r[0] for r in recs], [r[1] for r in recs])
    base = level["2008H1"][0]
    return {p: (round(v / base * 100, 2), n) for p, (v, n) in sorted(level.items())}


def build(torihiki_dir):
    recs = load_condo(torihiki_dir)
    groups = {"全国": lambda c: True}
    groups |= {f"block:{b}": (lambda lo, hi: lambda c: lo <= int(c[:2]) <= hi)(*r) for b, r in BLOCKS.items()}
    groups |= {f"pref:{name}": (lambda code: lambda c: c[:2] == code)(f"{i + 1:02d}") for i, name in enumerate(PREFS)}
    groups |= {f"city:{name}": (lambda lo, hi: lambda c: lo <= c <= hi)(*r) for name, r in CITIES.items()}
    rows = []
    for key, fn in groups.items():
        sub = [r for r in recs if fn(r[1])]
        kind, _, name = key.rpartition(":")
        try:
            idx = index(sub)
        except KeyError:
            print("2008年上期の取引なし:", key)
            continue
        rows += [[kind or "national", name, p, v, n] for p, (v, n) in idx.items()]
        print(key, len(sub), idx.get("2025H2"))
    DATA.mkdir(parents=True, exist_ok=True)
    with (DATA / "condo_index.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["level", "area", "period", "index_2008H1", "transactions"])
        w.writerows(rows)


def load():
    series = defaultdict(dict)
    for r in csv.DictReader((DATA / "condo_index.csv").open(encoding="utf-8")):
        series[(r["level"], r["area"])][r["period"]] = (float(r["index_2008H1"]), int(r["transactions"]))
    return series


LINE_CITIES = {"福岡市": "#c9a84c", "札幌市": "#5e8c7a", "仙台市": "#9c6b4e", "大阪市": "#8a8fb8",
               "東京23区": "#1a1a2e", "川崎市": "#4a55a2"}


def draw_cities_bar():
    s = load()
    rows = sorted(((a, d["2025H2"][0]) for (lvl, a), d in s.items() if lvl == "city"), key=lambda r: r[1])
    fig, ax = plt.subplots(figsize=(12, 6.75), dpi=100)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    highlight = {"東京23区": INK, "川崎市": "#4a55a2", "横浜市": "#4a55a2"}
    colors = [highlight.get(a, "#c9a84c") for a, _ in rows]
    ax.barh([a for a, _ in rows], [v for _, v in rows], color=colors, height=0.62)
    for i, (a, v) in enumerate(rows):
        ax.text(v + 3, i, f"{v:.0f}", va="center", fontsize=12, fontweight="bold", color=INK)
    ax.axvline(100, color=SUB, linewidth=1, linestyle=(0, (4, 3)))
    ax.set_xlim(0, 330)
    for sp in ("top", "right", "bottom"):
        ax.spines[sp].set_visible(False)
    ax.spines["left"].set_color(GRID)
    ax.tick_params(axis="y", colors=INK, labelsize=12.5, length=0)
    ax.tick_params(axis="x", colors=SUB, labelsize=10, length=0)
    ax.grid(axis="x", color=GRID)
    ax.set_axisbelow(True)
    fig.text(0.05, 0.92, "主な都市の中古マンション価格：2008年上期＝100としたときの2025年下期", fontsize=17,
             fontweight="bold", color=INK)
    fig.text(0.05, 0.875, "出典：国土交通省 不動産情報ライブラリ（不動産取引価格情報）をもとに当社集計", fontsize=10, color=SUB)
    fig.text(0.05, 0.035, "中古マンション等の取引について、築年数・専有面積・区（市区町村）の違いをそろえた当社推計の指数です。\n"
             "どの都市も同じ方法で計算しています。", fontsize=9, color=SUB, linespacing=1.6)
    fig.text(0.95, 0.035, "katohpm.com", fontsize=10, color=SUB, ha="right")
    fig.subplots_adjust(left=0.13, right=0.95, top=0.82, bottom=0.15)
    path = OUT_DIR / "regional-condo-cities.png"
    fig.savefig(path, facecolor=BG)
    plt.close(fig)
    return path


def draw_cities_line():
    s = load()
    pos = lambda p: int(p[:4]) + (0.25 if p.endswith("H1") else 0.75)
    fig, ax = plt.subplots(figsize=(12, 6.75), dpi=100)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.grid(axis="y", color=GRID)
    ax.axhline(100, color=SUB, linewidth=1, linestyle=(0, (4, 3)))
    ends = []
    for name, color in LINE_CITIES.items():
        d = s[("city", name)]
        ps = sorted((p for p in d if p >= "2007"), key=pos)
        lw = 2.8 if name in ("東京23区", "川崎市") else 2.2
        ax.plot([pos(p) for p in ps], [d[p][0] for p in ps], color=color, linewidth=lw, marker="o", markersize=3)
        ends.append((name, d["2025H2"][0], color))
    lo, hi = 60, 320
    ax.set_ylim(lo, hi)
    placed = []
    for name, y, color in sorted(ends, key=lambda e: e[1]):
        ty = max([y] + [p + (hi - lo) * 0.045 for p in placed[-1:]])
        placed.append(ty)
        ax.annotate(f"{name} {y:.0f}", (2025.75, y), xytext=(2026.15, ty), textcoords="data", va="center",
                    color=color, fontsize=10.5, fontweight="bold")
    ax.set_xlim(2006.8, 2029.3)
    ax.set_xticks(range(2008, 2026, 2), [f"{y}年" for y in range(2008, 2026, 2)])
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(colors=SUB, labelsize=10, length=0)
    ax.set_ylabel("指数（2008年上期＝100）", color=SUB, fontsize=10)
    fig.text(0.05, 0.92, "中古マンション価格の推移：福岡・札幌・仙台と東京23区・大阪・川崎", fontsize=17, fontweight="bold",
             color=INK)
    fig.text(0.05, 0.875, "2007年上期〜2025年下期（半期）。出典：国土交通省 不動産情報ライブラリ（不動産取引価格情報）をもとに当社集計",
             fontsize=10, color=SUB)
    fig.text(0.05, 0.035, "築年数・専有面積・区の違いをそろえた当社推計の指数です（2008年上期＝100）。", fontsize=9, color=SUB)
    fig.text(0.95, 0.035, "katohpm.com", fontsize=10, color=SUB, ha="right")
    fig.subplots_adjust(left=0.07, right=0.93, top=0.82, bottom=0.12)
    path = OUT_DIR / "regional-condo-trend.png"
    fig.savefig(path, facecolor=BG)
    plt.close(fig)
    return path


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if "--build" in sys.argv:
        build(sys.argv[sys.argv.index("--build") + 1])
    setup_font()
    print(draw_cities_bar().relative_to(ROOT))
    print(draw_cities_line().relative_to(ROOT))


if __name__ == "__main__":
    main()
