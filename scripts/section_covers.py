"""エリアページの中扉絵（1200×400、日英）を描く。画風は記事の扉絵（blog_covers.py）と同じ紺×ゴールドの線画。

出力：public/images/area/<name>.png と <name>-en.png
川崎市の輪郭は国土数値情報（行政区域データ N03）から描く。使い方：python scripts/section_covers.py
"""
import sys

from PIL import Image, ImageDraw

import kawasaki_tower_map as tm
from blog_covers import CREAM, E, GOLD, L, NAVY, R, S, font, house

OUT = tm.ROOT / 'public' / 'images' / 'area'
W, H, ART = 1200, 400, 560


def art_city(d):
    """川崎市7区の輪郭。中原区だけ塗る"""
    # 沖合の小さな島は、縮小すると点のごみに見えるので省く
    wards = {k: [r for r in v if tm.area(r) > 200] for k, v in tm.wards().items()}
    pts = [p for rings in wards.values() for r in rings for p in r]
    x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
    y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
    k = min(480 / (x1 - x0), 300 / (y1 - y0))
    ox, oy = 45 + (480 - (x1 - x0) * k) / 2, 50 + (300 - (y1 - y0) * k) / 2
    for name, rings in sorted(wards.items(), key=lambda i: i[0] == '中原区'):
        for r in rings:
            q = [((ox + (x - x0) * k) * S, (oy + (y - y0) * k) * S) for x, y in r]
            if name == '中原区':
                d.polygon(q, fill=GOLD)
            d.line(q + q[:1], fill=GOLD, width=3 * S, joint='curve')


def art_kosugi(d):
    """タワーマンションの街並みと電車"""
    for x0, top, x1 in ((60, 170, 125), (145, 95, 220), (240, 55, 320), (340, 120, 410), (430, 185, 500)):
        R(d, (x0, top, x1, 300), w=5, r=4)
        for y in range(top + 26, 284, 26):
            L(d, [(x0 + 16, y), (x1 - 16, y)], w=3)
    L(d, [(280, 55), (280, 30)], w=4)
    # 2両編成の電車（窓と扉）
    for x0 in (75, 285):
        R(d, (x0, 268, x0 + 200, 338), w=5, r=8, fill=NAVY)
        for x in (x0 + 16, x0 + 82, x0 + 148):
            R(d, (x, 284, x + 36, 308), w=3, r=3)
        for x in (x0 + 67, x0 + 133):
            L(d, [(x, 284), (x, 336)], w=3)
    L(d, [(275, 318), (285, 318)], w=5)
    L(d, [(40, 350), (520, 350)], w=5)


def art_trade(d):
    """家と鍵と書類"""
    house(d, 65, 330, 1.25)
    R(d, (315, 85, 455, 285), w=5, r=8)
    for i, x in enumerate((425, 425, 425, 385)):
        L(d, [(345, 125 + i * 32), (x, 125 + i * 32)], w=4)
    E(d, (375, 275, 435, 335), fill=NAVY)
    L(d, [(435, 305), (515, 305)])
    L(d, [(488, 305), (488, 330)])
    L(d, [(510, 305), (510, 326)])


SPECS = {
    'section-souba': (art_city, ('川崎市の相場', '7つの区を、成約価格でくらべる'), ('Prices in Kawasaki', 'Seven wards, by closed price')),
    'section-kosugi': (art_kosugi, ('武蔵小杉', '住宅地の地価と、マンションの価格'), ('Musashi-Kosugi', 'Land prices and condo prices')),
    'section-soudan': (art_trade, ('買う・売る・借りる', '仲介手数料と、相談の進め方'), ('Buy, sell or rent', 'Our fee and how to start')),
}


def fit(d, text, weight, size, width):
    while d.textlength(text, font=font(weight, size)) > width * S:
        size -= 2
    return font(weight, size)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, (art, ja, en) in SPECS.items():
        for lang, (title, sub) in (('ja', ja), ('en', en)):
            img = Image.new('RGB', (W * S, H * S), NAVY)
            d = ImageDraw.Draw(img)
            art(d)
            x, width = ART + 40, W - ART - 90
            d.text((x * S, 170 * S), title, font=fit(d, title, 'Bold', 74, width), fill=CREAM, anchor='lm')
            L(d, [(x, 235), (x + 90, 235)], w=5)
            d.text((x * S, 285 * S), sub, font=fit(d, sub, 'Medium', 36, width), fill='#d9d6cc', anchor='lm')
            path = OUT / f"{name}{'' if lang == 'ja' else '-en'}.png"
            img.resize((W, H), Image.LANCZOS).quantize(colors=64, dither=Image.Dither.NONE).save(path, optimize=True)
            print(path.name, path.stat().st_size // 1024, 'KB')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
