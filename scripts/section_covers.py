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


def art_zeikin(d):
    """家と、期限のカレンダーと硬貨"""
    house(d, 60, 330, 1.25)
    R(d, (310, 90, 490, 250), w=5, r=10)
    L(d, [(310, 138), (490, 138)], w=5)
    for x in (355, 445):
        L(d, [(x, 72), (x, 106)], w=5)
    for y in (166, 206):
        for x in (340, 385, 430):
            R(d, (x, y, x + 24, y + 20), w=3, r=2)
    E(d, (400, 235, 510, 345), w=5, fill=NAVY)
    L(d, [(432, 262), (455, 290), (478, 262)], w=5)
    L(d, [(455, 290), (455, 322)], w=5)
    for y in (294, 308):
        L(d, [(436, y), (474, y)], w=4)


def art_ienami(d):
    """大きさの違う家並み"""
    house(d, 55, 330, 0.85)
    house(d, 220, 330, 1.2)
    house(d, 435, 330, 0.62)
    L(d, [(30, 330), (545, 330)], w=5)


def yen(d, x, y, r, fill=NAVY):
    """中心 (x, y)・半径 r の円硬貨"""
    E(d, (x - r, y - r, x + r, y + r), w=5, fill=fill)
    k = r / 55
    L(d, [(x - 23 * k, y - 28 * k), (x, y), (x + 23 * k, y - 28 * k)], w=5)
    L(d, [(x, y), (x, y + 32 * k)], w=5)
    for dy in (4, 18):
        L(d, [(x - 19 * k, y + dy * k), (x + 19 * k, y + dy * k)], w=4)


def art_nagare(d):
    """書類 → 家 → 代金"""
    R(d, (45, 130, 155, 275), w=5, r=8)
    for y, x in ((168, 128), (198, 128), (228, 105)):
        L(d, [(72, y), (x, y)], w=4)
    house(d, 233, 275, 0.72)
    yen(d, 475, 210, 52)
    for x in (172, 372):
        L(d, [(x, 210), (x + 34, 210)], w=5)
        L(d, [(x + 20, 196), (x + 34, 210), (x + 20, 224)], w=5)
    # 下に3つの段階
    L(d, [(100, 325), (475, 325)], w=4)
    for x in (100, 290, 475):
        E(d, (x - 11, 314, x + 11, 336), w=5, fill=NAVY)


def art_kyodai(d):
    """1軒の家と、3人の相続人"""
    house(d, 217, 212, 0.85)
    L(d, [(285, 212), (285, 240)], w=4)
    L(d, [(110, 262), (110, 240), (460, 240), (460, 262)], w=4)
    L(d, [(285, 240), (285, 262)], w=4)
    for x in (110, 285, 460):
        E(d, (x - 19, 268, x + 19, 306), w=5)
        d.arc([v * S for v in (x - 38, 314, x + 38, 390)], 180, 360, fill=GOLD, width=5 * S)
        L(d, [(x - 38, 352), (x + 38, 352)], w=5)


def art_haibun(d):
    """現金と不動産をのせた天びん"""
    L(d, [(285, 80), (285, 335)])
    L(d, [(215, 335), (355, 335)])
    L(d, [(120, 110), (450, 110)])
    E(d, (273, 68, 297, 92), w=5, fill=NAVY)
    for x in (120, 450):
        L(d, [(x - 70, 270), (x, 110), (x + 70, 270)], w=3)
        L(d, [(x - 85, 270), (x + 85, 270)])
    yen(d, 120, 224, 40)
    house(d, 410, 267, 0.5)


def art_hojin(d):
    """会社の建物と、株式の書類"""
    R(d, (70, 80, 270, 330), r=4)
    for y in (110, 165, 220):
        for x in (98, 152, 206):
            R(d, (x, y, x + 36, y + 32), w=4)
    R(d, (147, 275, 193, 330), w=5)
    L(d, [(40, 330), (530, 330)], w=5)
    R(d, (320, 110, 480, 290), w=5, r=8)
    for y, x in ((150, 450), (182, 450), (214, 410)):
        L(d, [(348, y), (x, y)], w=4)
    yen(d, 475, 275, 42)


# 記事の中扉絵（出力は public/images/blog/）
BLOG = tm.ROOT / 'public' / 'images' / 'blog'
BLOG_SPECS = {
    'souzoku-jikka-baikyaku-section-nagare': (art_nagare, ('売却の進め方', '登記の前から、準備を始める'), ('Steps to a sale', 'Start before registration')),
    'souzoku-jikka-baikyaku-section-kyodai': (art_kyodai, ('兄弟での分け方', '共有の家と、古い家の扱い'), ('Sharing a house', 'Siblings and old buildings')),
    'souzokuzei-fudosan-5nen-section-haibun': (art_haibun, ('資産の組み方', '現金と不動産の割合を考える'), ('Cash or property', 'How to balance the two')),
    'souzokuzei-fudosan-5nen-section-hojin': (art_hojin, ('資産管理法人', '株式の評価と、3年のルール'), ('Family companies', 'Shares and the 3-year rule')),
    'souzoku-jikka-baikyaku-section-zeikin': (art_zeikin, ('税金の特例', '3,000万円控除と、取得費加算'), ('Tax reliefs', 'Two rules, two deadlines')),
    'souzoku-jikka-baikyaku-section-souba': (art_ienami, ('一都3県の相場', '古い戸建ての価格と、売却の相談'), ('Greater Tokyo', 'House prices and how to sell')),
}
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
    only = sys.argv[1:]
    for name, (art, ja, en) in {**SPECS, **BLOG_SPECS}.items():
        if only and name not in only:
            continue
        for lang, texts in (('ja', ja), ('en', en)):
            title, sub = texts
            img = Image.new('RGB', (W * S, H * S), NAVY)
            d = ImageDraw.Draw(img)
            art(d)
            x, width = ART + 40, W - ART - 90
            d.text((x * S, 170 * S), title, font=fit(d, title, 'Bold', 74, width), fill=CREAM, anchor='lm')
            L(d, [(x, 235), (x + 90, 235)], w=5)
            d.text((x * S, 285 * S), sub, font=fit(d, sub, 'Medium', 36, width), fill='#d9d6cc', anchor='lm')
            path = (BLOG if name in BLOG_SPECS else OUT) / f"{name}{'' if lang == 'ja' else '-en'}.png"
            img.resize((W, H), Image.LANCZOS).quantize(colors=64, dither=Image.Dither.NONE).save(path, optimize=True)
            print(path.name, path.stat().st_size // 1024, 'KB')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
