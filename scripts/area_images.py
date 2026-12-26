"""横浜市・東京23区のエリアページ（/area/yokohama/ ・ /area/tokyo-23ku/）の画像を日英で描く。

1. yokohama-condo-map / tokyo-condo-map … 区ごとの中古マンション成約価格（70㎡換算）。数値は src/lib/buy-type-pages.ts の表から読む
2. section-yokohama / section-tokyo / section-kakaku … 中扉絵（画風と出力の処理は section_covers.py と同じ）

背景は国土地理院の地理院タイル（淡色地図）、区の境界は国土数値情報（N03）。.cache/ に取得して使い回す。
川崎市の地図は kawasaki_area_maps.py。
出力: public/images/area/*.png（英語は -en.png）
使い方: python scripts/area_images.py
"""

import io
import json
import re
import sys
import zipfile

import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from PIL import Image

import kawasaki_area_maps as km
import kawasaki_tower_map as tm
import section_covers as sc
from blog_covers import NAVY, L, R
from reinfolib import ROOT
from summarize_mansion import setup_font

BG, INK = tm.BG, tm.INK
Z = 12
N03 = "https://nlftp.mlit.go.jp/ksj/gml/data/N03/N03-2025/N03-20250101_{}_GML.zip"
CREDIT = {
    "ja": "出典：国土交通省 不動産情報ライブラリ（成約価格情報）を当社集計。背景・境界は地理院タイルと国土数値情報（行政区域データ）を加工",
    "en": "Source: our analysis of MLIT Real Estate Information Library data. Base map: GSI Tiles and National Land Numerical Information, edited",
}
NOTE = {"ja": "成約㎡単価の中央値に70㎡を掛けた額。色が濃いほど高い", "en": "Median price per m² multiplied by 70 m². Darker means higher"}
AREAS = {
    "yokohama": {
        "pref": "14", "table": "WARD_ROWS_{}", "crop": (139.44, 139.74, 35.305, 35.605),  # 西, 東, 南, 北
        "ward": lambda p: p["N03_005"] if p.get("N03_004") == "横浜市" else None,
        "strip": ("横浜市", ", Yokohama"),
        "fill": [(6000, INK, "white"), (4500, "#4b4b78", "white"), (3500, "#a3a3c2", INK), (2500, "#c9c9dc", INK), (0, "#e6e6ef", INK)],
        # 重心だと文字が区の外や隣に寄る区のラベル位置（経度, 緯度）
        "label": {"西区": (139.6215, 35.4585), "中区": (139.655, 35.4275), "神奈川区": (139.627, 35.486), "鶴見区": (139.678, 35.512),
                  "磯子区": (139.619, 35.390), "金沢区": (139.625, 35.345), "南区": (139.600, 35.428)},
        "ja": ("横浜市の中古マンション、区ごとの価格", "2025年の成約価格（70㎡換算の中央値）。横浜市全体は約3,620万円"),
        "en": ("Resale condo prices by ward in Yokohama", "Closed prices in 2025 (median, per 70 m²). Whole city: about ¥36.2 million"),
    },
    "tokyo": {
        "pref": "13", "table": "TOKYO_ROWS_{}", "crop": (139.555, 139.925, 35.52, 35.822),
        "ward": lambda p: p["N03_004"] if (p.get("N03_007") or "").startswith("131") else None,
        "strip": ("", ""),
        "fill": [(10000, INK, "white"), (8000, "#4b4b78", "white"), (6500, "#a3a3c2", INK), (5000, "#c9c9dc", INK), (0, "#e6e6ef", INK)],
        "label": {"大田区": (139.722, 35.567), "江東区": (139.812, 35.668), "港区": (139.741, 35.657), "中央区": (139.7745, 35.672),
                  "目黒区": (139.680, 35.6185), "豊島区": (139.7065, 35.7325),
                  "品川区": (139.727, 35.612), "北区": (139.731, 35.768)},
        "ja": ("東京23区の中古マンション、区ごとの価格", "2025年の成約価格（70㎡換算の中央値）。23区全体は約7,000万円"),
        "en": ("Resale condo prices by ward in Tokyo", "Closed prices in 2025 (median, per 70 m²). 23 wards as a whole: about ¥70 million"),
    },
}


def prices(cfg):
    """buy-type-pages.ts の表から {区名: (万円, 英語の区名)} を作る"""
    src = (ROOT / "src" / "lib" / "buy-type-pages.ts").read_text(encoding="utf-8")

    def rows(lang):
        body = src.split(f"const {cfg['table'].format(lang)}: string[][] = [")[1].split("];")[0]
        return [re.findall(r"'([^']*)'", line) for line in body.strip().splitlines()]

    out = {}
    for ja, en in zip(rows("JA"), rows("EN")):
        if "全体" in ja[0] or not ja[0].startswith(cfg["strip"][0]):
            continue
        man = re.fullmatch(r"約(?:(\d+)億)?([\d,]+)万円", ja[2])
        yen = int(re.sub(r"\D", "", en[2]))
        v = int(man[1] or 0) * 10000 + int(man[2].replace(",", ""))
        assert v * 10000 == yen, (ja, en)
        out[ja[0].replace(cfg["strip"][0], "")] = (v, en[0].replace(cfg["strip"][1], "").replace(" Ward", ""))
    return out


def px(lon, lat):
    return km.txy(lon, lat, Z)


def rings(cfg):
    path = tm.CACHE / "n03" / f"N03-20250101_{cfg['pref']}_GML.zip"
    if not path.exists():
        tm.fetch(N03.format(cfg["pref"]), path)
    with zipfile.ZipFile(path) as z:
        g = json.load(io.TextIOWrapper(z.open(next(n for n in z.namelist() if n.endswith(".geojson"))), encoding="utf-8"))
    out = {}
    for f in g["features"]:
        name = cfg["ward"](f["properties"])
        if not name:
            continue
        geom = f["geometry"]
        for poly in [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]:
            out.setdefault(name, []).append([px(*c) for c in poly[0]])
    return out


def base(x0, y0, x1, y1):
    c0, r0, c1, r1 = (int(v // 256) for v in (x0, y0, x1, y1))
    img = Image.new("RGB", ((c1 - c0 + 1) * 256, (r1 - r0 + 1) * 256))
    for x in range(c0, c1 + 1):
        for y in range(r0, r1 + 1):
            path = tm.CACHE / f"gsi_pale_{Z}" / f"{Z}_{x}_{y}.png"
            if not path.exists():
                tm.fetch(f"https://cyberjapandata.gsi.go.jp/xyz/pale/{Z}/{x}/{y}.png", path)
            img.paste(Image.open(path).convert("RGB"), ((x - c0) * 256, (y - r0) * 256))
    return img, (c0 * 256, (c1 + 1) * 256, (r1 + 1) * 256, r0 * 256)


def ward_map(name, cfg):
    val, W = prices(cfg), rings(cfg)
    assert set(val) == set(W), set(val) ^ set(W)
    w, e, s, n = cfg["crop"]
    (x0, y0), (x1, y1) = px(w, n), px(e, s)
    img, extent = base(x0, y0, x1, y1)
    for lang in ("ja", "en"):
        title, sub = cfg[lang]
        fig, ax = km.frame({"title": title, "sub": sub, "note": NOTE[lang], "credit": CREDIT[lang]}, (y1 - y0) / (x1 - x0))
        ax.imshow(img, extent=extent, interpolation="lanczos")
        ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fc=BG, alpha=0.55))
        for ward, rs in W.items():
            v, en = val[ward]
            _, fc, tc = next(f for f in cfg["fill"] if v >= f[0])
            for r in rs:
                ax.add_patch(Polygon(r, closed=True, fc=fc, alpha=0.9, ec="white", lw=1.4))
            x, y = px(*cfg["label"][ward]) if ward in cfg["label"] else tm.centroid(max(rs, key=tm.area))
            if lang == "en":
                text = f"¥{v / 100:.1f}M"
            else:
                text = f"{v // 10000}億{v % 10000:,}万" if v >= 10000 else f"{v:,}万円"
            for t, dy, size in ((ward if lang == "ja" else en, 8, 10), (text, -7, 10 if v >= 10000 else 11)):
                ax.annotate(t, (x, y), xytext=(0, dy), textcoords="offset points", ha="center", va="center",
                            fontsize=size, fontweight="bold", color=tc, zorder=5)
        ax.set_xlim(x0, x1)
        ax.set_ylim(y1, y0)
        ax.axis("off")
        km.save(fig, f"{name}-condo-map" + ("" if lang == "ja" else "-en") + ".png")


def art_tokyo(d):
    """高いビルの並びと、手前の低い家並み"""
    for x0, top, x1 in ((50, 150, 120), (135, 80, 205), (220, 120, 280), (350, 100, 425), (440, 160, 510)):
        R(d, (x0, top, x1, 300), w=5, r=4)
        for y in range(top + 26, 290, 28):
            L(d, [(x0 + 15, y), (x1 - 15, y)], w=3)
    # 電波塔
    L(d, [(288, 300), (315, 95), (342, 300)], w=5)
    L(d, [(315, 95), (315, 45)], w=4)
    for y, k in ((160, 9), (215, 16), (262, 22)):
        L(d, [(315 - k, y), (315 + k, y)], w=4)
    for x in range(60, 480, 90):
        d.polygon([(a * sc.S, b * sc.S) for a, b in ((x, 340), (x, 300), (x + 35, 272), (x + 70, 300), (x + 70, 340))], fill=NAVY)
        L(d, [(x, 340), (x, 300), (x + 35, 272), (x + 70, 300), (x + 70, 340)], w=5)
    L(d, [(35, 340), (530, 340)], w=5)


def art_kakaku(d):
    """右へ高くなる棒と、上向きの矢印"""
    L(d, [(50, 330), (520, 330)], w=5)
    for i, top in enumerate((255, 225, 195, 160, 115)):
        x = 80 + i * 88
        R(d, (x, top, x + 52, 330), w=5, r=4)
    L(d, [(80, 205), (190, 170), (290, 135), (455, 62)], w=5)
    L(d, [(420, 58), (457, 61), (435, 92)], w=5)


SPECS = {
    "section-yokohama": (sc.art_minato, ("横浜市の相場", "18の区を、成約価格でくらべる"), ("Prices in Yokohama", "18 wards, by closed price")),
    "section-tokyo": (art_tokyo, ("東京23区の相場", "23の区を、成約価格でくらべる"), ("Prices in Tokyo", "23 wards, by closed price")),
    "section-kakaku": (art_kakaku, ("4年間の値上がり", "2021年と2025年をくらべる"), ("Four years of change", "2021 and 2025 compared")),
}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    setup_font()
    for name, cfg in AREAS.items():
        ward_map(name, cfg)
    sc.SPECS, sc.BLOG_SPECS = SPECS, {}
    sys.argv = sys.argv[:1]
    sc.main()
