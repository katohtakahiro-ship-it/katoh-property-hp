"""武蔵小杉のタワーマンション別の成約価格（国交省 不動産情報ライブラリ）を集計し、グラフを描く。

国のデータには建物名がないため、「町名＋築年（国のデータ上の値）」で建物に当てはめる。
同じ町名・築年の建物は分けられないので、グループとして扱う。
築年は竣工年とずれることがある（例：シティタワー武蔵小杉は2016年1月竣工だが国のデータでは2015年）。
当てはめは 2021〜2026年の取引件数の分布から決めた（各町名で2005年以降築の件数が集中する年）。

出力:
  data/musashikosugi_tower_prices.csv
  public/images/blog/musashikosugi-tower-prices.png / -en.png
使い方: python scripts/musashikosugi_tower_prices.py
"""

import csv
import re
import statistics
from collections import defaultdict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from reinfolib import ROOT
from summarize_mansion import setup_font

DATA_DIR = ROOT / "data" / "reinfolib"
OUT_CSV = ROOT / "data" / "musashikosugi_tower_prices.csv"
OUT_IMG = ROOT / "public" / "images" / "blog"
NAKAHARA = "14133"
TSUBO = 3.30579
MIN_COUNT = 5  # 直近1年でこれ未満の建物は平均を出さない
MIN_AREA = 30  # ㎡。同じ町名・築年の単身者向けマンション（20㎡台の1K）を除く

# 期間（四半期の範囲、両端を含む）
LATEST = ("2025Q3", "2026Q2")
PREV = ("2024Q3", "2025Q2")

# (キー, 日本語名, 英語名, 町名, 国のデータ上の築年, 階数の表記, 竣工年の表記)
BUILDINGS = [
    ("citytower", "シティタワー武蔵小杉", "City Tower Musashikosugi", "市ノ坪", 2015, "53階", "2016年"),
    ("third", "コスギ サード アヴェニュー ザ・レジデンス", "Kosugi 3rd Avenue The Residence", "小杉町", 2020, "38階", "2020年"),
    ("eclas", "エクラスタワー武蔵小杉", "Eclas Tower Musashikosugi", "小杉町", 2013, "39階", "2013年"),
    ("gte", "パークシティ武蔵小杉 ザ ガーデン タワーズイースト", "Park City Musashikosugi The Garden Towers East", "小杉町", 2017, "53階", "2017年"),
    ("gtw", "パークシティ武蔵小杉 ザ ガーデン タワーズウエスト", "Park City Musashikosugi The Garden Towers West", "小杉町", 2018, "53階", "2018年"),
    ("dresser", "ドレッセタワー武蔵小杉", "Dresser Tower Musashikosugi", "小杉町", 2024, "23階", "2024年"),
    ("proud", "プラウドタワー武蔵小杉", "Proud Tower Musashikosugi", "小杉町", 2014, "45階", "2015年"),
    ("grandwing", "パークシティ武蔵小杉 ザ・グランドウイングタワー", "Park City Musashikosugi The Grand Wing Tower", "新丸子東", 2014, "38階", "2013年"),
    ("sft_midsky", "パークシティ武蔵小杉 ステーションフォレストタワー＋ミッドスカイタワー（2棟の合算）",
     "Park City Musashikosugi Station Forest Tower + Mid Sky Tower (two buildings combined)", "新丸子東", 2008, "47階・59階", "2008・2009年"),
    ("kosugi_rieto", "ザ・コスギタワー＋リエトコート武蔵小杉2棟（3棟の合算）",
     "The Kosugi Tower + Lieto Court Musashikosugi, two towers (three buildings combined)", "中丸子", 2008, "49階・45階", "2008年"),
    ("residence", "レジデンス・ザ・武蔵小杉", "Residence The Musashikosugi", "新丸子東", 2007, "24階", "2007年"),
    ("cityhouse", "シティハウス武蔵小杉", "City House Musashikosugi", "下沼部", 2009, "22階", "2009年"),
    ("brillia", "Brillia 武蔵小杉", "Brillia Musashikosugi", "新丸子東", 2011, "20階", "2011年"),
]

BG, INK, SUB, GOLD, GRID = "#faf8f3", "#1a1a2e", "#6b6b6b", "#c9a84c", "#e6e1d6"


def quarter_of(path):
    return path.stem.rsplit("_", 1)[1]


def load():
    """(町名, 築年) → 期間 → [(価格, 面積)]"""
    keys = {(b[3], b[4]): b[0] for b in BUILDINGS}
    out = defaultdict(lambda: defaultdict(list))
    for path in sorted(DATA_DIR.glob("mansion_14_*.csv")):
        q = quarter_of(path)
        period = "latest" if LATEST[0] <= q <= LATEST[1] else "prev" if PREV[0] <= q <= PREV[1] else None
        if not period:
            continue
        with path.open(encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["MunicipalityCode"] != NAKAHARA:
                    continue
                if not (r["TradePrice"].isdigit() and r["Area"].isdigit()):
                    continue
                m = re.match(r"(\d{4})年", r["BuildingYear"])
                if not m:
                    continue
                if int(r["Area"]) < MIN_AREA:
                    continue
                key = keys.get((r["DistrictName"], int(m.group(1))))
                if key:
                    out[key][period].append((int(r["TradePrice"]), int(r["Area"])))
    return out


def stats(deals):
    if not deals:
        return {"count": 0}
    unit = [p / a for p, a in deals]
    price = [p for p, _ in deals]
    area = [a for _, a in deals]
    return {
        "count": len(deals),
        "unit_man": statistics.mean(unit) / 1e4,
        "tsubo_man": statistics.mean(unit) * TSUBO / 1e4,
        "price_man": statistics.mean(price) / 1e4,
        "price_min_man": min(price) / 1e4,
        "price_max_man": max(price) / 1e4,
        "area": statistics.mean(area),
        "price70_man": statistics.mean(unit) * 70 / 1e4,
    }


def summarize(data):
    rows = []
    for key, ja, en, town, year, floors, built in BUILDINGS:
        cur, prev = stats(data[key]["latest"]), stats(data[key]["prev"])
        row = {"key": key, "name": ja, "name_en": en, "town": town, "data_year": year,
               "floors": floors, "built": built,
               "count": cur["count"], "prev_count": prev["count"]}
        if cur["count"] >= MIN_COUNT:
            row.update({k: round(v, 1) for k, v in cur.items() if k != "count"})
            if prev["count"] >= MIN_COUNT:
                row["prev_unit_man"] = round(prev["unit_man"], 1)
                row["change_pct"] = round((cur["unit_man"] / prev["unit_man"] - 1) * 100, 1)
        rows.append(row)
    rows.sort(key=lambda r: -r.get("unit_man", 0))
    return rows


def write_csv(rows):
    fields = ["key", "name", "name_en", "town", "data_year", "floors", "built", "count", "unit_man", "tsubo_man",
              "price_man", "price_min_man", "price_max_man", "area", "price70_man", "prev_count", "prev_unit_man",
              "change_pct"]
    with OUT_CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


SHORT = {
    "citytower": ("シティタワー武蔵小杉", "City Tower"),
    "third": ("コスギ サード アヴェニュー", "Kosugi 3rd Avenue"),
    "eclas": ("エクラスタワー武蔵小杉", "Eclas Tower"),
    "gte": ("ガーデンタワーズイースト", "Garden Towers East"),
    "gtw": ("ガーデンタワーズウエスト", "Garden Towers West"),
    "dresser": ("ドレッセタワー武蔵小杉", "Dresser Tower"),
    "proud": ("プラウドタワー武蔵小杉", "Proud Tower"),
    "grandwing": ("グランドウイングタワー", "Grand Wing Tower"),
    "sft_midsky": ("ステーションフォレスト＋ミッドスカイ", "Station Forest + Mid Sky"),
    "kosugi_rieto": ("ザ・コスギタワー＋リエトコート2棟", "The Kosugi Tower + Lieto Court x2"),
    "residence": ("レジデンス・ザ・武蔵小杉", "Residence The Musashikosugi"),
    "cityhouse": ("シティハウス武蔵小杉", "City House"),
    "brillia": ("Brillia 武蔵小杉", "Brillia"),
}

TEXT = {
    "ja": {
        "title": "武蔵小杉のタワーマンション別　成約㎡単価（平均）",
        "sub": "2025年7月〜2026年6月の成約　○は1年前（2024年7月〜2025年6月）",
        "label": "{:.0f}万円（{}件）",
        "note": "国のデータに建物名はないため、町名と築年で当てはめた。同じ町名・築年の建物は合算（金色）。30㎡以上、成約5件以上の建物のみ",
        "src": "出典：国土交通省「不動産情報ライブラリ」の成約価格情報をもとに加藤プロパティマネジメントが集計",
    },
    "en": {
        "title": "Musashikosugi tower condominiums: average closed price per m²",
        "sub": "Sales closed July 2025 to June 2026. ○ = a year earlier (July 2024 to June 2025)",
        "label": "¥{:.2f}M ({} sales)",
        "note": "The data has no building names, so buildings are matched by district and year built; buildings sharing both are combined (gold). Units of 30 m²+, buildings with 5+ sales",
        "src": "Source: compiled by Katoh Property Management from MLIT Real Estate Information Library contract price data",
    },
}


def chart(rows, lang):
    t = TEXT[lang]
    rows = [r for r in rows if "unit_man" in r]
    fig = plt.figure(figsize=(10, 1.9 + 0.52 * len(rows)), dpi=150, facecolor=BG)
    H = fig.get_figheight()
    ax = fig.add_axes([0.36, 0.95 / H, 0.58, (H - 2.05) / H])
    ax.set_facecolor(BG)
    ys = range(len(rows))[::-1]
    for y, r in zip(ys, rows):
        ax.barh(y, r["unit_man"], height=0.62, color=GOLD if r["key"] in ("sft_midsky", "kosugi_rieto") else INK, zorder=2)
        if "prev_unit_man" in r:
            ax.plot(r["prev_unit_man"], y, "o", ms=7, mfc=BG, mec=SUB, mew=1.5, zorder=3)
        val = r["unit_man"] if lang == "ja" else r["unit_man"] / 100
        ax.text(max(r["unit_man"], r.get("prev_unit_man", 0) + 2) + 3, y, t["label"].format(val, r["count"]), va="center", fontsize=9.5, color=INK)
        name = SHORT[r["key"]][0 if lang == "ja" else 1]
        ax.text(-4, y, name, va="center", ha="right", fontsize=10, color=INK)
    ax.set_yticks([])
    ax.set_xlim(0, max(r["unit_man"] for r in rows) * 1.32)
    ax.set_ylim(-0.6, len(rows) - 0.4)
    ax.tick_params(axis="x", colors=SUB, labelsize=9)
    if lang == "en":
        ax.xaxis.set_major_formatter(lambda v, _: f"¥{v / 100:.1f}M")
    else:
        ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0f}万円")
    ax.grid(axis="x", color=GRID, zorder=0)
    for s in ax.spines.values():
        s.set_visible(False)
    fig.text(0.04, 1 - 0.5 / H, t["title"], fontsize=16, fontweight="bold", color=INK)
    fig.text(0.04, 1 - 0.85 / H, t["sub"], fontsize=10, color=SUB)
    fig.text(0.04, 0.42 / H, t["note"], fontsize=7.5, color=SUB)
    fig.text(0.04, 0.18 / H, t["src"], fontsize=7.5, color=SUB)
    suffix = "" if lang == "ja" else "-en"
    fig.savefig(OUT_IMG / f"musashikosugi-tower-prices{suffix}.png", facecolor=BG)
    plt.close(fig)


def main():
    setup_font()
    rows = summarize(load())
    write_csv(rows)
    for lang in ("ja", "en"):
        chart(rows, lang)
    for r in rows:
        print(r["name"], r["count"], r.get("unit_man"), r.get("price_man"), r.get("area"), r.get("prev_unit_man"), r.get("change_pct"))


if __name__ == "__main__":
    main()
