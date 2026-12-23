"""川崎市エリアページ（/area/kawasaki/）の地図2種を日英で描く。

1. kosugi-2chome-map … 中原区小杉町2丁目の場所と、地価公示の標準地「川崎中原-12」の位置
2. kawasaki-condo-map … 区ごとの中古マンション成約価格（70㎡換算）。数値は src/lib/buy-type-pages.ts の表と同じ

背景は国土地理院の地理院タイル（淡色地図）。町の境界は e-Stat の国勢調査（令和2年）町丁・字等別境界データ、
区の境界は国土数値情報（N03）。標準地の座標は不動産情報ライブラリ API（XPT002、2026年）の値。
出力: public/images/area/*.png（英語は -en.png）
使い方: python scripts/kawasaki_area_maps.py
"""

import io
import math
import struct
import sys
import zipfile

import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from PIL import Image

import kawasaki_tower_map as tm
from reinfolib import ROOT
from summarize_mansion import setup_font

OUT = ROOT / "public" / "images" / "area"
CACHE = ROOT / ".cache"
BG, INK, SUB, GOLD = tm.BG, tm.INK, tm.SUB, tm.GOLD

# --- 小杉町2丁目 ---
Z = 17
VIEW = (139.6478, 139.6692, 35.5725, 35.5842)  # 西, 東, 南, 北
POINT = (139.65578377246857, 35.580402541209764)  # 川崎中原-12
STATIONS = {"武蔵小杉駅": ((139.66145, 35.57593), "Musashi-Kosugi Sta."),
            "新丸子駅": ((139.6608, 35.58066), "Shin-Maruko Sta.")}
TOWN_ZIP = CACHE / "estat" / "r2ka14133.zip"
TOWN_URL = ("https://www.e-stat.go.jp/gis/statmap-search/data?dlserveyId=A002005212020"
            "&code=14133&coordSys=1&format=shape&downloadType=5&datum=2011")
KOSUGI = {
    "ja": {
        "title": "小杉町2丁目はどこ？",
        "sub": "武蔵小杉駅の北西。標準地は駅から道のり約700mの、マンションと住宅が混在する住宅地",
        "town": "小杉町2丁目",
        "pin": "地価公示 川崎中原-12\n90.5万円/㎡（2026年）",
        "note": "2026年（令和8年）地価公示で神奈川県の住宅地の最高価格。金色の範囲が小杉町2丁目",
        "credit": "出典：国土地理院（地理院タイル 淡色地図）、e-Stat 国勢調査 町丁・字等別境界データ（令和2年）、国土交通省 地価公示を加工して作成",
    },
    "en": {
        "title": "Where is Kosugimachi 2-chome?",
        "sub": "Northwest of Musashi-Kosugi Station. The survey point is about 700 m from the station by road",
        "town": "Kosugimachi 2-chome",
        "pin": "Survey point Nakahara-12\n¥905,000/m² (2026)",
        "note": "Highest residential land price in Kanagawa in the 2026 official land price survey. Gold area: Kosugimachi 2-chome",
        "credit": "Source: GSI Tiles (pale map), e-Stat census small-area boundaries (2020) and MLIT official land prices, edited",
    },
}

# --- 区ごとの中古マンション（万円、70㎡換算） ---
# 値が区からはみ出さないラベル位置（経度, 緯度）
LABEL = {**tm.LABEL_AT, "幸区": (139.6805, 35.5477), "高津区": (139.6145, 35.6035), "中原区": (139.6535, 35.5765)}
CONDO = {"中原区": 7300, "幸区": 5520, "高津区": 4390, "川崎区": 4200, "宮前区": 3750, "多摩区": 3220, "麻生区": 2760}
FILL = [(7000, INK, "white"), (5000, "#4b4b78", "white"), (4000, "#a3a3c2", INK), (3500, "#c9c9dc", INK), (0, "#e6e6ef", INK)]
WARD = {
    "ja": {
        "title": "川崎市の中古マンション、区ごとの価格",
        "sub": "2025年の成約価格（70㎡換算の中央値）。川崎市全体は約4,530万円",
        "note": "成約㎡単価の中央値に70㎡を掛けた額。色が濃いほど高い",
        "credit": "出典：国土交通省 不動産情報ライブラリ（成約価格情報）を当社集計。背景・境界は地理院タイルと国土数値情報（行政区域データ）を加工",
    },
    "en": {
        "title": "Resale condo prices by ward in Kawasaki",
        "sub": "Closed prices in 2025 (median, per 70 m²). Whole city: about ¥45.3 million",
        "note": "Median price per m² multiplied by 70 m². Darker means higher",
        "credit": "Source: our analysis of MLIT Real Estate Information Library data. Base map: GSI Tiles and National Land Numerical Information, edited",
    },
}


def txy(lon, lat, z=Z):
    n = 2 ** z
    return (lon + 180) / 360 * n * 256, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n * 256


def town_ring(name):
    """町丁・字等別境界データ（shapefile）から、名前の一致する町の外周を返す。"""
    if not TOWN_ZIP.exists():
        tm.fetch(TOWN_URL, TOWN_ZIP)
    with zipfile.ZipFile(TOWN_ZIP) as z:
        dbf, shp = z.read("r2ka14133.dbf"), z.read("r2ka14133.shp")
    n, hl, rl = struct.unpack("<IHH", dbf[4:12])
    off, o, pos = {}, 32, 1
    while dbf[o] != 13:
        off[dbf[o:o + 11].split(b"\0")[0].decode()] = (pos, dbf[o + 16])
        pos += dbf[o + 16]
        o += 32
    a, w = off["S_NAME"]
    names = [dbf[hl + i * rl + a:hl + i * rl + a + w].decode("cp932").strip() for i in range(n)]
    target, p = names.index(name), 100
    for _ in range(target):
        p += 8 + struct.unpack(">I", shp[p + 4:p + 8])[0] * 2
    c = p + 8
    parts, pts = struct.unpack("<II", shp[c + 36:c + 44])
    idx = list(struct.unpack(f"<{parts}I", shp[c + 44:c + 44 + 4 * parts])) + [pts]
    b = c + 44 + 4 * parts
    xy = [struct.unpack("<dd", shp[b + 16 * i:b + 16 * i + 16]) for i in range(pts)]
    return xy[idx[0]:idx[1]]


def save(fig, name):
    buf = io.BytesIO()
    fig.savefig(buf, facecolor=BG, format="png")
    plt.close(fig)
    im = Image.open(buf).convert("RGB")
    OUT.mkdir(parents=True, exist_ok=True)
    im.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(OUT / name, optimize=True)
    print(name, im.size, (OUT / name).stat().st_size // 1024, "KB")


def frame(t, aspect):
    w, mh = 10, 10 * 0.96 * aspect
    H = mh + 1.9
    fig = plt.figure(figsize=(w, H), dpi=150, facecolor=BG)
    ax = fig.add_axes([0.02, 0.75 / H, 0.96, mh / H])
    fig.text(0.03, 1 - 0.55 / H, t["title"], fontsize=20, fontweight="bold", color=INK)
    fig.text(0.03, 1 - 0.93 / H, t["sub"], fontsize=11, color=SUB)
    fig.text(0.03, 0.43 / H, t["note"], fontsize=8.5, color=SUB)
    fig.text(0.03, 0.18 / H, t["credit"], fontsize=7.5, color=SUB)
    return fig, ax


def kosugi(lang):
    t = KOSUGI[lang]
    x0, y0 = txy(VIEW[0], VIEW[3])
    x1, y1 = txy(VIEW[1], VIEW[2])
    c0, r0, c1, r1 = int(x0 // 256), int(y0 // 256), int(x1 // 256), int(y1 // 256)
    img = Image.new("RGB", ((c1 - c0 + 1) * 256, (r1 - r0 + 1) * 256))
    for x in range(c0, c1 + 1):
        for y in range(r0, r1 + 1):
            path = CACHE / f"gsi_pale_{Z}" / f"{Z}_{x}_{y}.png"
            if not path.exists():
                tm.fetch(f"https://cyberjapandata.gsi.go.jp/xyz/pale/{Z}/{x}/{y}.png", path)
            img.paste(Image.open(path).convert("RGB"), ((x - c0) * 256, (y - r0) * 256))

    def p(lonlat):
        x, y = txy(*lonlat)
        return x - c0 * 256, y - r0 * 256

    fig, ax = frame(t, (y1 - y0) / (x1 - x0))
    ax.imshow(img, interpolation="lanczos")
    ring = [p(c) for c in town_ring("小杉町二丁目")]
    ax.add_patch(Polygon(ring, closed=True, fc=GOLD, alpha=0.38, ec="none"))
    ax.add_patch(Polygon(ring, closed=True, fill=False, ec="#9a7420", lw=2.4))
    halo = [pe.withStroke(linewidth=4, foreground="white")]
    ax.text(*p((139.6561, 35.5786)), t["town"], fontsize=15, fontweight="bold", color=INK, ha="center", va="center", path_effects=halo)
    px, py = p(POINT)
    ax.plot(px, py, "o", ms=13, mfc="#b3261e", mec="white", mew=2, zorder=6)
    ax.annotate(t["pin"], (px, py), xytext=(-118, 30), textcoords="offset points", fontsize=12, fontweight="bold", color="white",
                ha="center", va="center", zorder=7, linespacing=1.5,
                bbox=dict(boxstyle="round,pad=0.5", fc=INK, ec="none"), arrowprops=dict(arrowstyle="-", color=INK, lw=1.6))
    for ja, (ll, en) in STATIONS.items():
        ax.text(*p(ll), ja if lang == "ja" else en, fontsize=18 if lang == "ja" else 14, fontweight="bold", color="white", ha="center", va="center", zorder=6,
                bbox=dict(boxstyle="round,pad=0.35", fc="#2f5d8a", ec="white", lw=1.2))
    # 縮尺（200m）
    mpp = 156543.03392 * math.cos(math.radians(35.578)) / 2 ** Z
    L = 200 / mpp
    bx, by = p((VIEW[1], VIEW[2]))
    ax.plot([bx - 40 - L, bx - 40], [by - 36] * 2, color=INK, lw=3, solid_capstyle="butt")
    ax.text(bx - 40 - L / 2, by - 52, "200m", fontsize=10, ha="center", va="bottom", color=INK, path_effects=halo)
    ax.set_xlim(x0 - c0 * 256, x1 - c0 * 256)
    ax.set_ylim(y1 - r0 * 256, y0 - r0 * 256)
    ax.axis("off")
    save(fig, "kosugi-2chome-map" + ("" if lang == "ja" else "-en") + ".png")


def ward_map(lang, img, W):
    fig, ax = frame(WARD[lang], tm.map_aspect())
    ax.imshow(img)
    x0, y0 = tm.px(tm.CROP[0], tm.CROP[3])
    x1, y1 = tm.px(tm.CROP[1], tm.CROP[2])
    ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fc=BG, alpha=0.55))
    for name, rings in W.items():
        _, fc, tc = next(f for f in FILL if CONDO[name] >= f[0])
        for r in rings:
            ax.add_patch(Polygon(r, closed=True, fc=fc, alpha=0.9, ec="white", lw=1.6))
        x, y = tm.px(*LABEL[name]) if name in LABEL else tm.centroid(max(rings, key=tm.area))
        v = f"{CONDO[name]:,}万円" if lang == "ja" else f"¥{CONDO[name] / 100:.1f}M"
        ax.annotate(name if lang == "ja" else tm.WARD_EN[name], (x, y), xytext=(0, 10), textcoords="offset points",
                    ha="center", va="center", fontsize=11, fontweight="bold", color=tc)
        ax.annotate(v, (x, y), xytext=(0, -8), textcoords="offset points", ha="center", va="center", fontsize=13, fontweight="bold", color=tc)
    ax.set_xlim(x0, x1)
    ax.set_ylim(y1, y0)
    ax.axis("off")
    save(fig, "kawasaki-condo-map" + ("" if lang == "ja" else "-en") + ".png")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    setup_font()
    img, W = tm.mosaic(), tm.wards()
    for lang in ("ja", "en"):
        kosugi(lang)
        ward_map(lang, img, W)
