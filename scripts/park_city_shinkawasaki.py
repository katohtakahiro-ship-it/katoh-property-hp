"""パークシティ新川崎の取引価格の推移（2006〜2025年）を、川崎市内の同年代築マンションと比べるグラフを描く。

API には建物名がないため、幸区小倉・築1985〜1988年の中古マンション取引をパークシティ新川崎とみなす
（同じ町・同じ築年の別の建物が含まれる可能性がある）。
比較対象は、それ以外の川崎市内の築1983〜1990年の中古マンション取引。
取引価格情報（priceClassification=01、2005年第3四半期から）を使う。成約価格情報（02）は2021年からしかないため使わない。

入力: data/reinfolib/kawasaki_torihiki.csv（--fetch で API から取得。川崎市7区の中古マンション等）
出力: public/images/blog/park-city-shinkawasaki-kakaku.png / -en.png

あわせて、近くの地価公示地点（幸区古川町、川崎幸-8。1983年から継続）の価格推移を描く。
入力: data/chika_koji_saiwai_8.csv（--l01 <L01-26_14.geojson> で国土数値情報の地価公示データから作る）
出力: public/images/blog/park-city-shinkawasaki-chika.png / -en.png

使い方: python scripts/park_city_shinkawasaki.py [--fetch] [--l01 path/to/L01-26_14.geojson]
"""

import csv
import re
import statistics
import sys
from collections import defaultdict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from reinfolib import ROOT, get
from summarize_mansion import BG, GRID, INK, SUB, setup_font

SRC = ROOT / "data" / "reinfolib" / "kawasaki_torihiki.csv"
OUT_DIR = ROOT / "public" / "images" / "blog"
WARDS = ("14131", "14132", "14133", "14134", "14135", "14136", "14137")
FIELDS = ["PriceCategory", "Period", "MunicipalityCode", "Municipality", "DistrictName",
          "TradePrice", "Area", "FloorPlan", "BuildingYear", "Structure", "Renovation"]
FIRST, LAST = (2005, 3), (2026, 1)
YEARS = range(2006, 2026)  # 通年でそろう年
PARK, ERA = "#a07d22", "#4a55a2"
CHIKA = ROOT / "data" / "chika_koji_saiwai_8.csv"
CHIKA_POINT = ("14132", "000", "008")  # 川崎幸-8（幸区古川町42番2）
L01_FIRST_YEAR = 1983  # L01_062 が1983年、以降1年ずつ L01_105（2026年）まで


def fetch():
    rows = []
    y, q = FIRST
    while (y, q) <= LAST:
        for code in WARDS:
            data = get("XIT001", year=y, quarter=q, city=code, priceClassification="01").get("data", [])
            rows += [{k: r.get(k, "") for k in FIELDS} for r in data if r.get("Type") == "中古マンション等"]
        print(f"{y}Q{q}: 累計 {len(rows)} 件")
        y, q = (y + 1, 1) if q == 4 else (y, q + 1)
    with SRC.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)


def summarize():
    park, era = defaultdict(list), defaultdict(list)
    for r in csv.DictReader(SRC.open(encoding="utf-8")):
        m = re.match(r"(\d{4})年", r["BuildingYear"])
        try:
            unit = int(r["TradePrice"]) / float(r["Area"]) / 1e4  # 万円/㎡
        except ValueError:
            continue  # 「2000㎡以上」など数値でない面積
        if not m:
            continue
        built, year = int(m.group(1)), int(r["Period"][:4])
        if r["MunicipalityCode"] == "14132" and r["DistrictName"] == "小倉" and 1985 <= built <= 1988:
            park[year].append(unit)
        elif 1983 <= built <= 1990:
            era[year].append(unit)
    return [
        {"year": y, "park_n": len(park[y]), "park": statistics.median(park[y]),
         "era_n": len(era[y]), "era": statistics.median(era[y])}
        for y in YEARS
    ]


def draw(rows, lang):
    ja = lang == "ja"
    fig, ax = plt.subplots(figsize=(12, 6.75), dpi=100)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    x = [r["year"] for r in rows]
    series = [
        ("era", ERA, 2, "川崎市内の同年代マンション（築1983〜1990年）" if ja else "Other Kawasaki condos built 1983–1990"),
        ("park", PARK, 2.8, "パークシティ新川崎" if ja else "Park City Shin-Kawasaki"),
    ]
    for key, color, lw, label in series:
        ys = [r[key] for r in rows]
        ax.plot(x, ys, color=color, linewidth=lw, marker="o", markersize=5, label=label)
        for i in (0, len(ys) - 1):
            text = f"{ys[i]:.0f}万円" if ja else f"¥{round(ys[i] * 1e4, -3):,.0f}"
            ax.annotate(text, (x[i], ys[i]), xytext=(-8 if i == 0 else 8, 0), textcoords="offset points",
                        va="center", ha="right" if i == 0 else "left", color=INK, fontsize=11, fontweight="bold")
    ax.set_xticks([y for y in x if y % 2 == 0], [f"{y}年" if ja else str(y) for y in x if y % 2 == 0])
    ax.set_xlim(x[0] - 2.2, x[-1] + 2.4)
    ax.set_ylim(0, 80)
    if not ja:
        ax.yaxis.set_major_formatter(lambda v, _: f"¥{v * 10:.0f}k")  # 万円 → 千円
    ax.grid(axis="y", color=GRID)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(colors=SUB, labelsize=10, length=0)
    handles, labels = ax.get_legend_handles_labels()
    ax.legend(handles[::-1], labels[::-1], loc="upper left", frameon=False, fontsize=11.5, labelcolor=INK)

    if ja:
        title = "パークシティ新川崎と、川崎市内の同年代マンションの取引㎡単価（万円）"
        sub = (f"各年の中央値。{x[0]}〜{x[-1]}年。出典：国土交通省 不動産情報ライブラリ（不動産取引価格情報）をもとに当社集計")
        note = ("パークシティ新川崎＝幸区小倉・築1985〜1988年の中古マンション取引（同じ町・同じ築年の別の建物を含む可能性があります）。\n"
                "同年代マンション＝それ以外の川崎市内（7区）の築1983〜1990年の中古マンション取引。立地・広さの違いは調整していません。\n"
                "取引価格・面積は公表時に丸められています（㎡単価＝取引価格÷面積）。")
    else:
        title = "Price per ㎡: Park City Shin-Kawasaki vs other Kawasaki condos of the same era"
        sub = (f"Median for each year, {x[0]}–{x[-1]}. Source: MLIT Real Estate Information Library "
               "(transaction prices), compiled by Katoh Property Management")
        note = ("Park City Shin-Kawasaki = resale condo transactions in Ogura, Saiwai Ward, built 1985–1988 "
                "(may include other buildings in the same district and years).\n"
                "Same-era condos = all other resale condo transactions in Kawasaki City (7 wards), built 1983–1990. "
                "Not adjusted for location or size.\n"
                "Prices and areas are rounded in the published data (price per ㎡ = price ÷ area).")
    fig.text(0.04, 0.93, title, fontsize=17 if ja else 15.5, fontweight="bold", color=INK)
    fig.text(0.04, 0.885, sub, fontsize=10 if ja else 9.5, color=SUB)
    fig.text(0.04, 0.035, note, fontsize=8.8 if ja else 8.3, color=SUB, linespacing=1.6)
    fig.text(0.96, 0.215, "katohpm.com", fontsize=10, color=SUB, ha="right")
    fig.subplots_adjust(left=0.06, right=0.95, top=0.83, bottom=0.2)
    path = OUT_DIR / ("park-city-shinkawasaki-kakaku.png" if ja else "park-city-shinkawasaki-kakaku-en.png")
    fig.savefig(path, facecolor=BG)
    plt.close(fig)
    return path


def extract_chika(geojson):
    """国土数値情報 L01（地価公示）から対象地点の1983年以降の価格を CSV に書き出す。"""
    import json

    for feat in json.loads(open(geojson, encoding="utf-8").read())["features"]:
        p = feat["properties"]
        if (p["L01_001"], p["L01_002"], p["L01_003"]) != CHIKA_POINT:
            continue
        with CHIKA.open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["year", "price_yen_per_m2", "point", "address"])
            for i in range(p["L01_007"] - L01_FIRST_YEAR + 1):
                price = p[f"L01_{62 + i:03d}"]
                if price:
                    w.writerow([L01_FIRST_YEAR + i, price, "川崎幸-8", p["L01_025"].replace("　", " ")])
        return
    sys.exit("地価公示地点が見つかりません")


def draw_chika(lang):
    ja = lang == "ja"
    rows = [(int(r["year"]), int(r["price_yen_per_m2"]) / 1e4) for r in csv.DictReader(CHIKA.open(encoding="utf-8"))]
    x = [y for y, _ in rows]
    ys = [v for _, v in rows]
    fig, ax = plt.subplots(figsize=(12, 6.75), dpi=100)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.axvspan(1984.6, 1988.4, color=GRID, alpha=0.7, lw=0)
    ax.text(1986.5, 3, "パークシティ新川崎\nの竣工（1985〜88年）" if ja else "Park City\nShin-Kawasaki built\n(1985–88)",
            ha="center", va="bottom", fontsize=10, color=SUB)
    ax.plot(x, ys, color=PARK, linewidth=2.8, marker="o", markersize=4)
    marks = {1986: (8, -14, "left"), 1988: (10, 0, "left"), 2005: (0, -18, "center"), x[-1]: (10, 0, "left")}
    for year, (dx, dy, ha) in marks.items():
        v = dict(rows)[year]
        text = f"{year}年 {v:.1f}万円" if ja else f"{year}: ¥{v * 1e4:,.0f}"
        ax.annotate(text, (year, v), xytext=(dx, dy), textcoords="offset points",
                    ha=ha, va="center", color=INK, fontsize=10.5, fontweight="bold")
    ax.set_xticks(range(1985, x[-1] + 1, 5), [f"{y}年" if ja else str(y) for y in range(1985, x[-1] + 1, 5)])
    ax.set_xlim(x[0] - 1, x[-1] + 5.5)
    ax.set_ylim(0, 72)
    if not ja:
        ax.yaxis.set_major_formatter(lambda v, _: f"¥{v * 10:.0f}k")
    ax.grid(axis="y", color=GRID)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(colors=SUB, labelsize=10, length=0)
    if ja:
        title = "パークシティ新川崎の近くの地価公示（幸区古川町、1㎡あたり・万円）"
        sub = f"{x[0]}〜{x[-1]}年の各年1月1日時点。出典：国土交通省 地価公示（国土数値情報）をもとに当社作成"
        note = ("地点：川崎幸-8（川崎市幸区古川町42番2、住宅地、鹿島田駅から約850m）。1983年から同じ地点で調査が続いています。\n"
                "土地の価格で、マンションの価格ではありません。")
    else:
        title = "Official land price near Park City Shin-Kawasaki (Furukawa-cho, Saiwai Ward, per ㎡)"
        sub = f"As of January 1 each year, {x[0]}–{x[-1]}. Source: MLIT Land Price Publication (National Land Numerical Information), chart by Katoh Property Management"
        note = ("Point: Kawasaki Saiwai-8 (42-2 Furukawa-cho, Saiwai Ward; residential; about 850 m from Kashimada Station), surveyed at the same point since 1983.\n"
                "This is a land price, not a condominium price.")
    fig.text(0.04, 0.93, title, fontsize=17 if ja else 15.5, fontweight="bold", color=INK)
    fig.text(0.04, 0.885, sub, fontsize=10 if ja else 9, color=SUB)
    fig.text(0.04, 0.05, note, fontsize=8.8 if ja else 8.3, color=SUB, linespacing=1.6)
    fig.text(0.96, 0.17, "katohpm.com", fontsize=10, color=SUB, ha="right")
    fig.subplots_adjust(left=0.06, right=0.95, top=0.83, bottom=0.16)
    path = OUT_DIR / ("park-city-shinkawasaki-chika.png" if ja else "park-city-shinkawasaki-chika-en.png")
    fig.savefig(path, facecolor=BG)
    plt.close(fig)
    return path


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if "--fetch" in sys.argv or not SRC.exists():
        fetch()
    rows = summarize()
    for r in rows:
        print(r["year"], r["park_n"], f"{r['park']:.1f}", r["era_n"], f"{r['era']:.1f}", f"{r['park'] / r['era'] - 1:+.0%}")
    if "--l01" in sys.argv:
        extract_chika(sys.argv[sys.argv.index("--l01") + 1])
    setup_font()
    for lang in ("ja", "en"):
        print(draw(rows, lang).relative_to(ROOT))
        print(draw_chika(lang).relative_to(ROOT))


if __name__ == "__main__":
    main()
