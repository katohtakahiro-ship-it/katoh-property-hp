"""エリアページの中扉絵（1200×400、日英）を描く。画風は記事の扉絵（blog_covers.py）と同じ紺×ゴールドの線画。

出力：public/images/area/<name>.png と <name>-en.png
川崎市の輪郭は国土数値情報（行政区域データ N03）から描く。使い方：python scripts/section_covers.py
"""
import math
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


def art_shomei(d):
    """署名した書類とペン、割り印"""
    R(d, (70, 55, 300, 345), w=5, r=8)
    for y, x in ((100, 262), (134, 262), (168, 262), (202, 200)):
        L(d, [(108, y), (x, y)], w=4)
    L(d, [(108, 300), (262, 300)], w=3)
    # 署名の筆跡
    L(d, [(114, 288), (130, 256), (142, 288), (158, 262), (170, 288), (186, 268), (200, 286), (222, 276)], w=4)
    # ペン
    L(d, [(232, 270), (246, 232), (392, 86), (418, 112), (272, 258), (232, 270)], w=5)
    L(d, [(246, 232), (272, 258)], w=4)
    L(d, [(366, 112), (392, 138)], w=4)
    # 証明の印
    E(d, (375, 215, 495, 335), w=5, fill=NAVY)
    E(d, (392, 232, 478, 318), w=3)
    L(d, [(412, 276), (429, 294), (460, 258)], w=6)


def art_zairyu(d):
    """地球儀と、海外の住まい"""
    E(d, (60, 60, 340, 340), w=5)
    E(d, (140, 60, 260, 340), w=4)
    L(d, [(200, 60), (200, 340)], w=4)
    L(d, [(60, 200), (340, 200)], w=4)
    for y, k in ((130, 121), (270, 121)):
        L(d, [(200 - k, y), (200 + k, y)], w=4)
    # 地図のピンの中に家
    d.ellipse([v * S for v in (320, 70, 500, 250)], fill=NAVY)
    d.polygon([(a * S, b * S) for a, b in ((331, 204), (489, 204), (410, 345))], fill=NAVY)
    d.arc([v * S for v in (318, 68, 502, 252)], 150, 390, fill=GOLD, width=5 * S)
    L(d, [(332, 204), (410, 345), (488, 204)], w=5)
    house(d, 372, 200, 0.48)


def art_renraku(d):
    """手紙が、国内の連絡先を通って海外の所有者へ届く"""
    R(d, (45, 150, 175, 240), w=5, r=6)
    L(d, [(48, 154), (110, 204), (172, 154)], w=5)
    E(d, (258, 92, 312, 146), w=5)
    d.arc([v * S for v in (230, 158, 340, 298)], 180, 360, fill=GOLD, width=5 * S)
    L(d, [(230, 228), (340, 228)], w=5)
    E(d, (400, 130, 520, 250), w=5)
    E(d, (434, 130, 486, 250), w=3)
    L(d, [(400, 190), (520, 190)], w=3)
    for x in (188, 354):
        L(d, [(x, 195), (x + 32, 195)], w=5)
        L(d, [(x + 19, 182), (x + 32, 195), (x + 19, 208)], w=5)
    L(d, [(110, 320), (460, 320)], w=4)
    for x in (110, 285, 460):
        E(d, (x - 11, 309, x + 11, 331), w=5, fill=NAVY)


def art_junbi(d):
    """予定を入れるカレンダーと、海を越える封筒"""
    R(d, (60, 90, 290, 320), w=5, r=10)
    L(d, [(60, 150), (290, 150)], w=5)
    for x in (120, 230):
        L(d, [(x, 68), (x, 110)], w=5)
    for y in (174, 220, 266):
        for x in (86, 136, 186, 236):
            R(d, (x, y, x + 28, y + 26), w=3, r=2)
    L(d, [(238, 278), (248, 290), (268, 262)], w=6)
    R(d, (350, 180, 510, 290), w=5, r=6)
    L(d, [(354, 185), (430, 246), (506, 185)], w=5)
    for y, x in ((205, 312), (235, 322), (265, 312)):
        L(d, [(x, y), (338, y)], w=4)
    d.arc([v * S for v in (330, 80, 520, 240)], 205, 325, fill=GOLD, width=4 * S)
    L(d, [(490, 88), (504, 112), (477, 118)], w=4)


def art_setsumei(d):
    """書類をはさんで話す2人"""
    for x in (105, 455):
        E(d, (x - 30, 150, x + 30, 210), w=5)
        d.arc([v * S for v in (x - 62, 224, x + 62, 396)], 180, 360, fill=GOLD, width=5 * S)
        L(d, [(x - 62, 310), (x + 62, 310)], w=5)
    R(d, (222, 205, 338, 345), w=5, r=6, fill=NAVY)
    for y, x in ((238, 314), (264, 314), (290, 314), (316, 282)):
        L(d, [(246, y), (x, y)], w=4)
    # 吹き出し
    R(d, (150, 50, 262, 122), w=5, r=12)
    L(d, [(172, 122), (160, 144), (196, 122)], w=4)
    for x in (182, 206, 230):
        E(d, (x - 5, 81, x + 5, 91), fill=GOLD)
    R(d, (298, 50, 410, 122), w=5, r=12)
    L(d, [(364, 122), (400, 144), (388, 122)], w=4)
    for y, x in ((76, 386), (96, 360)):
        L(d, [(322, y), (x, y)], w=4)


def art_honyaku(d):
    """日本語の書類から英訳へ"""
    R(d, (50, 70, 225, 330), w=5, r=8)
    R(d, (335, 70, 510, 330), w=5, r=8)
    for x0 in (50, 335):
        for y, x in ((205, 145), (235, 145), (265, 145), (295, 95)):
            L(d, [(x0 + 30, y), (x0 + x, y)], w=4)
    d.text((137 * S, 134 * S), '日', font=font('Bold', 72), fill=GOLD, anchor='mm')
    d.text((422 * S, 134 * S), 'EN', font=font('Bold', 62), fill=GOLD, anchor='mm')
    L(d, [(246, 200), (312, 200)])
    L(d, [(290, 178), (312, 200), (290, 222)])


def art_junban(d):
    """確認の項目に順に印を付ける"""
    R(d, (90, 60, 330, 345), w=5, r=10)
    R(d, (160, 40, 260, 82), w=5, r=8, fill=NAVY)
    for i in range(4):
        y = 122 + i * 55
        R(d, (120, y - 14, 148, y + 14), w=4, r=3)
        L(d, [(170, y), (298 if i % 2 == 0 else 268, y)], w=4)
        if i < 3:
            L(d, [(126, y), (133, y + 8), (150, y - 14)], w=5)
    house(d, 385, 330, 0.75)


def art_minato(d):
    """港の街並み：高いビル、観覧車、海"""
    R(d, (60, 60, 145, 300), w=5, r=4)
    for y in range(90, 285, 28):
        L(d, [(78, y), (127, y)], w=3)
    for x0, top in ((165, 150), (225, 195)):
        R(d, (x0, top, x0 + 48, 300), w=5, r=4)
        for y in range(top + 26, 285, 26):
            L(d, [(x0 + 12, y), (x0 + 36, y)], w=3)
    cx, cy, r = 405, 175, 105
    E(d, (cx - r, cy - r, cx + r, cy + r), w=5)
    for i in range(6):
        a = math.pi * i / 6
        L(d, [(cx - r * math.cos(a), cy - r * math.sin(a)), (cx + r * math.cos(a), cy + r * math.sin(a))], w=3)
    for i in range(12):
        a = math.pi * i / 6
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        E(d, (x - 9, y - 9, x + 9, y + 9), w=4, fill=NAVY)
    L(d, [(355, 300), (cx, cy), (455, 300)], w=5)
    L(d, [(35, 300), (530, 300)], w=5)
    for y, x0 in ((325, 60), (350, 110)):
        for k in range(5):
            x = x0 + k * 88
            d.arc([v * S for v in (x, y - 10, x + 44, y + 10)], 0, 180, fill=GOLD, width=4 * S)


def art_wariai(d):
    """手数料の書類と、小さくなる硬貨"""
    R(d, (55, 70, 235, 330), w=5, r=8)
    d.text((145 * S, 140 * S), '%', font=font('Bold', 84), fill=GOLD, anchor='mm')
    for y, x in ((215, 205), (248, 205), (281, 155)):
        L(d, [(85, y), (x, y)], w=4)
    yen(d, 330, 200, 68)
    L(d, [(412, 200), (446, 200)], w=5)
    L(d, [(432, 186), (446, 200), (432, 214)], w=5)
    yen(d, 495, 200, 38)


def art_junen(d):
    """タワーマンションと、10年を数えるカレンダー"""
    R(d, (70, 60, 175, 330), w=5, r=4)
    for y in range(92, 312, 28):
        L(d, [(92, y), (153, y)], w=3)
    L(d, [(122, 60), (122, 34)], w=4)
    R(d, (235, 95, 435, 290), w=5, r=10)
    L(d, [(235, 145), (435, 145)], w=5)
    for x in (285, 385):
        L(d, [(x, 76), (x, 112)], w=5)
    d.text((335 * S, 216 * S), '10年' if d.lang == 'ja' else '10 yrs', font=font('Bold', 62 if d.lang == 'ja' else 54), fill=GOLD, anchor='mm')
    yen(d, 465, 285, 50)
    L(d, [(40, 330), (400, 330)], w=5)


# 記事の中扉絵（出力は public/images/blog/）


def art_katachi(d):
    """道路に面した整形地・旗竿地・不整形地"""
    L(d, [(50, 80), (190, 80), (190, 270), (50, 270), (50, 80)])
    L(d, [(215, 80), (355, 80), (355, 200), (255, 200), (255, 270), (215, 270), (215, 80)])
    L(d, [(385, 125), (455, 75), (515, 150), (490, 270), (405, 270), (385, 125)])
    L(d, [(30, 290), (535, 290)], w=4)
    L(d, [(30, 350), (535, 350)], w=4)
    for x in range(50, 520, 70):
        L(d, [(x, 320), (x + 36, 320)], w=4)


def art_rosenka(d):
    """道路に価格を書いた地図と、電卓"""
    for box in ((45, 70, 165, 165), (215, 70, 335, 165), (45, 235, 165, 330), (215, 235, 335, 330)):
        R(d, box, w=5, r=3)
    d.text((190 * S, 200 * S), '300', font=font('Bold', 42), fill=CREAM, anchor='mm')
    for x0, x1 in ((45, 135), (245, 335)):
        L(d, [(x0, 200), (x1, 200)], w=4)
    L(d, [(60, 190), (45, 200), (60, 210)], w=4)
    L(d, [(320, 190), (335, 200), (320, 210)], w=4)
    R(d, (385, 85, 515, 315), w=5, r=10)
    R(d, (405, 107, 495, 147), w=4, r=3)
    for y in (172, 217, 262):
        for x in (405, 439, 473):
            R(d, (x, y, x + 22, y + 24), w=4, r=2)


def art_hikaku(d):
    """金額の違う3通の査定書"""
    for x, top in ((45, 215), (215, 165), (385, 190)):
        R(d, (x, 70, x + 140, 330), w=5, r=8)
        L(d, [(x + 25, 105), (x + 115, 105)], w=4)
        L(d, [(x + 25, 132), (x + 85, 132)], w=4)
        R(d, (x + 45, top, x + 95, 300), w=4, fill=GOLD)
        L(d, [(x + 25, 300), (x + 115, 300)], w=4)


def art_online(d):
    """画面の中の土地と、査定書"""
    R(d, (55, 80, 395, 285), r=10)
    L(d, [(25, 320), (425, 320)], w=8)
    L(d, [(150, 125), (300, 125), (330, 240), (120, 240), (150, 125)], w=5)
    L(d, [(225, 125), (225, 240)], w=4)
    L(d, [(135, 182), (315, 182)], w=4)
    R(d, (365, 145, 505, 340), w=5, r=8, fill=NAVY)
    for y, x in ((182, 478), (212, 478), (242, 440)):
        L(d, [(392, y), (x, y)], w=4)
    L(d, [(405, 290), (428, 312), (470, 268)])


def art_tesuryo(d):
    """区画された土地と、契約書と硬貨"""
    L(d, [(100, 130), (270, 130), (305, 320), (40, 320), (100, 130)])
    L(d, [(186, 130), (176, 320)], w=4)
    L(d, [(73, 215), (286, 215)], w=4)
    R(d, (340, 75, 480, 275), w=5, r=8)
    for y, x in ((115, 452), (147, 452), (179, 415)):
        L(d, [(368, y), (x, y)], w=4)
    yen(d, 470, 280, 55)


# 記事の中扉絵（出力は public/images/blog/）。英語の文字が None のものは日本語だけ描く（英訳時に足す）
BLOG = tm.ROOT / 'public' / 'images' / 'blog'
def plane(d, cx, cy, k=1.0, deg=-30):
    """上から見た飛行機。deg は進む向き（0 が右、マイナスで上向き）"""
    a = math.radians(deg)
    pts = [(48, 0), (38, -7), (14, -7), (-10, -44), (-22, -44), (-10, -7), (-32, -7), (-42, -20), (-50, -20), (-44, 0)]
    pts += [(x, -y) for x, y in pts[-2:0:-1]]
    q = [(cx + k * (x * math.cos(a) - y * math.sin(a)), cy + k * (x * math.sin(a) + y * math.cos(a))) for x, y in pts]
    d.polygon([(x * S, y * S) for x, y in q], fill=NAVY)
    L(d, q + q[:2], w=4)


def globe(d, cx, cy, r):
    E(d, (cx - r, cy - r, cx + r, cy + r), w=5)
    E(d, (cx - r * 0.45, cy - r, cx + r * 0.45, cy + r), w=4)
    L(d, [(cx, cy - r), (cx, cy + r)], w=4)
    L(d, [(cx - r, cy), (cx + r, cy)], w=4)
    for dy in (-0.5, 0.5):
        L(d, [(cx - r * 0.866, cy + r * dy), (cx + r * 0.866, cy + r * dy)], w=4)


def art_umikoe(d):
    """地球から日本の家へ、海を越える"""
    globe(d, 140, 235, 95)
    house(d, 370, 330, 0.95)
    for a in range(208, 334, 9):
        d.arc([v * S for v in (130, 70, 440, 330)], a, a + 4, fill=GOLD, width=4 * S)
    plane(d, 285, 70, 0.95, 0)
    L(d, [(345, 330), (530, 330)], w=5)


def art_kinin(d):
    """帰国の飛行機、カレンダー、家"""
    R(d, (50, 150, 240, 325), w=5, r=10)
    L(d, [(50, 202), (240, 202)], w=5)
    for x in (98, 192):
        L(d, [(x, 130), (x, 168)], w=5)
    for y in (222, 270):
        for x in (74, 130, 186):
            R(d, (x, y, x + 28, y + 26), w=3, r=2)
    L(d, [(188, 282), (198, 294), (220, 264)], w=6)
    house(d, 340, 325, 1.05)
    plane(d, 265, 80, 0.95, 20)
    for x, y in ((195, 54), (170, 45), (145, 36)):
        L(d, [(x, y), (x - 12, y - 4)], w=4)


def art_kashi(d):
    """家と鍵、借りる人"""
    house(d, 55, 330, 1.2)
    E(d, (285, 100, 355, 170), w=5)
    E(d, (308, 123, 332, 147), w=4)
    L(d, [(355, 135), (475, 135)])
    for x in (430, 465):
        L(d, [(x, 135), (x, 162)])
    for x in (345, 455):
        E(d, (x - 24, 208, x + 24, 256), w=5)
        d.arc([v * S for v in (x - 46, 268, x + 46, 392)], 180, 360, fill=GOLD, width=5 * S)
        L(d, [(x - 46, 330), (x + 46, 330)], w=5)


def art_ginkou(d):
    """銀行の建物と硬貨"""
    L(d, [(60, 155), (210, 65), (360, 155), (60, 155)], w=5)
    E(d, (196, 104, 224, 132), w=4)
    L(d, [(75, 178), (345, 178)], w=5)
    for x in (100, 166, 232, 298):
        R(d, (x, 194, x + 24, 290), w=4, r=2)
    L(d, [(75, 306), (345, 306)], w=5)
    L(d, [(55, 330), (365, 330)], w=5)
    yen(d, 445, 270, 62)


BLOG_SPECS = {
    'souzoku-akiya-kojo-2028-section-jiki': (art_zeikin, ('売る年と控除額', '亡くなった年ごとに確かめる'), ('When you sell', 'The deduction depends on the year')),
    'souzoku-akiya-kojo-2028-section-chikunen': (art_ienami, ('家の建築時期', '1981年と2001年が分かれ目'), ('When it was built', '1981 and 2001 are the key years')),
    'tochi-satei-section-katachi': (art_katachi, ('道路と土地の形', '同じ広さでも、価格が変わる'), ('Road and shape', 'Same area, different price')),
    'tochi-satei-section-rosenka': (art_rosenka, ('公的な価格', '路線価から、目安を計算する'), ('Official prices', 'Make a rough estimate')),
    'tochi-satei-section-hikaku': (art_hikaku, ('査定額の比べ方', '会社による違いと、古い家の扱い'), ('Valuations differ', 'Companies and old houses')),
    'tochi-satei-section-online': (art_online, ('査定の進め方', '簡易査定と、現地を見る本格査定'), ('How it works', 'Online, then a site visit')),
    'tochi-satei-section-tesuryo': (art_tesuryo, ('売却の仲介手数料', '料金と、適用される条件'), ('Our fee for sales', 'The rate and conditions')),
    'souzoku-jikka-baikyaku-section-nagare': (art_nagare, ('売却の進め方', '登記の前から、準備を始める'), ('Steps to a sale', 'Start before registration')),
    'souzoku-jikka-baikyaku-section-kyodai': (art_kyodai, ('兄弟での分け方', '共有の家と、古い家の扱い'), ('Sharing a house', 'Siblings and old buildings')),
    'souzokuzei-fudosan-5nen-section-haibun': (art_haibun, ('資産の組み方', '現金と不動産の割合を考える'), ('Cash or property', 'How to balance the two')),
    'souzokuzei-fudosan-5nen-section-hojin': (art_hojin, ('資産管理法人', '株式の評価と、3年のルール'), ('Family companies', 'Shares and the 3-year rule')),
    'souzoku-jikka-baikyaku-section-zeikin': (art_zeikin, ('税金の特例', '3,000万円控除と、取得費加算'), ('Tax reliefs', 'Two rules, two deadlines')),
    'souzoku-jikka-baikyaku-section-souba': (art_ienami, ('一都3県の相場', '古い戸建ての価格と、売却の相談'), ('Greater Tokyo', 'House prices and how to sell')),
    'kaigai-zaiju-touki-shorui-section-shomei': (art_shomei, ('署名証明', '印鑑証明書の代わりに使う'), ('Your signature', 'Signed before a notary')),
    'kaigai-zaiju-touki-shorui-section-zairyu': (art_zairyu, ('在留証明', '住民票の代わりに使う'), ('Your address', 'How to prove where you live')),
    'kaigai-zaiju-touki-shorui-section-renraku': (art_renraku, ('国内連絡先', '日本で連絡を受ける人を決める'), ('A contact in Japan', 'Who receives messages for you')),
    'kaigai-zaiju-touki-shorui-section-junbi': (art_junbi, ('準備の進め方', '予約・署名・郵送の順番'), ('Getting ready', 'Sign, translate and send')),
    'keiyakusho-eigo-section-setsumei': (art_setsumei, ('説明と言葉', '外国語で説明する義務はあるか'), ('Your language', 'Who explains, and how')),
    'keiyakusho-eigo-section-honyaku': (art_honyaku, ('英訳の付け方', '日本語が優先すると明記する'), ('The translation', 'What to check before signing')),
    'keiyakusho-eigo-section-junbi': (art_junban, ('契約前の準備', '通訳と英訳を先に決める'), ('Before you sign', 'Four steps to follow')),
    'keiyakusho-eigo-section-soudan': (art_trade, ('英語での仲介', '売却・購入の相談と手数料'), ('English support', 'Our service and our fee')),
}
YOKO = 'yokohama-mansion-baikyaku-tesuryo-section-'
BLOG_SPECS |= {
    YOKO + 'souba': (art_minato, ('横浜18区の相場', '成約価格と手数料をくらべる'), ('Yokohama prices', 'All 18 wards compared')),
    YOKO + 'osaeru': (art_wariai, ('手数料の抑え方', '率と条件を、先に確かめる'), ('Lowering the fee', 'Check the rate and conditions')),
    YOKO + 'zeikin': (art_zeikin, ('売却と税金', '利益が出たときに確かめる'), ('Tax on the sale', 'What to check if you gain')),
    YOKO + 'soudan': (art_trade, ('横浜の売却相談', '査定と手数料のご案内'), ('Selling with us', 'Our valuation and our fee')),
}
KA = 'kaigai-annai-section-'
# 海外のお客様向けの案内ページ（日英で読者が違うので、片方だけの絵は None にする）
BLOG_SPECS |= {
    KA + 'umikoe': (art_umikoe, ('海外から売買する', '契約も登記も、帰国せずに'), ('Open to foreigners', 'No nationality or visa limit')),
    KA + 'zeikin': (art_zeikin, ('自宅を売る', '控除の期限と、源泉徴収'), None),
    KA + 'souzoku': (art_kyodai, ('相続した実家', '売る前に、相続登記を済ませる'), None),
    KA + 'kinin': (art_kinin, ('帰任と住まい', '支払い方法を先に決める'), None),
    KA + 'kashi': (art_kashi, ('留守中に貸す', '借主の募集と、入居後の管理'), None),
    KA + 'madoguchi': (art_renraku, ('日本の窓口', '税金・総会・登記の連絡を受ける'), ('After you buy', 'Someone in Japan to receive mail')),
    KA + 'chigai': (art_zairyu, None, ('Where you live', 'Abroad or in Japan')),
    KA + 'loan': (art_ginkou, None, ('Mortgages', 'Your residence status matters')),
    KA + 'hiyou': (art_nagare, None, ('What it costs', 'Fee, registration and taxes')),
    KA + 'keiyaku': (art_honyaku, None, ('The contract', 'The Japanese original prevails')),
    KA + 'area': (art_minato, None, ('Where we work', 'Greater Tokyo and beyond')),
}
KAWA = 'kawasaki-mansion-baikyaku-tesuryo-section-'
BLOG_SPECS |= {
    KAWA + 'souba': (art_city, ('川崎7区の相場', '成約価格と手数料をくらべる'), ('Kawasaki prices', 'All seven wards compared')),
    KAWA + 'kosugi': (art_kosugi, ('小杉のタワマン', '1億円を超える部屋の手数料'), ('Kosugi towers', 'Fees above ¥100 million')),
    KAWA + 'zeikin': (art_junen, ('売却益と税金', '所有10年を、1月1日で数える'), ('Tax on your gain', 'Ten years, counted on 1 January')),
    KAWA + 'soudan': (art_trade, ('川崎の売却相談', '査定と手数料のご案内'), ('Selling with us', 'Our valuation and our fee')),
}


def art_shinsa(d):
    """在留カードと、確認の印が付いた書類"""
    R(d, (50, 110, 290, 270), w=5, r=12)
    R(d, (72, 138, 134, 218), w=4, r=4)
    for y, x1 in ((148, 266), (178, 266), (208, 226)):
        L(d, [(156, y), (x1, y)], w=4)
    L(d, [(72, 244), (266, 244)], w=4)
    R(d, (330, 60, 510, 340), w=5, r=8)
    for y in (110, 165, 220, 275):
        L(d, [(354, y), (364, y + 11), (384, y - 12)], w=5)
        L(d, [(406, y), (486, y)], w=4)


def art_kikan(d):
    """家と、年数が短くなるほど低くなる棒"""
    house(d, 60, 330, 1.25)
    for i, h in enumerate((230, 185, 158, 127)):
        R(d, (310 + i * 52, 330 - h, 346 + i * 52, 330), w=5, r=2)
    L(d, [(35, 330), (525, 330)], w=5)


def art_atamakin(d):
    """家と、積み上げた硬貨"""
    house(d, 60, 330, 1.25)
    for i, n in enumerate((3, 5, 7)):
        x = 312 + i * 72
        for j in range(n):
            R(d, (x, 330 - (j + 1) * 26, x + 60, 330 - j * 26), w=4, r=8, fill=NAVY)
    L(d, [(35, 330), (535, 330)], w=5)


def art_junbi(d):
    """かばんと、そろえた書類"""
    for x, y in ((120, 60), (185, 80), (250, 60)):
        R(d, (x, y, x + 120, y + 190), w=5, r=6, fill=NAVY)
        for i in range(3):
            L(d, [(x + 22, y + 34 + i * 26), (x + 98, y + 34 + i * 26)], w=4)
    R(d, (75, 180, 420, 345), w=5, r=14, fill=NAVY)
    L(d, [(75, 246), (420, 246)], w=5)
    R(d, (228, 230, 268, 264), w=5, r=4, fill=NAVY)


LOAN = 'eijuken-nashi-jutaku-loan-section-'
BLOG_SPECS |= {
    LOAN + 'shinsa': (art_shinsa, ('審査で見ること', '在留資格と、収入の安定'), ('What banks check', 'Residence status and stable income')),
    LOAN + 'atamakin': (art_atamakin, ('頭金の目安', '価格の2割から3割'), ('Down payment', '20 to 30% of the price')),
    LOAN + 'junbi': (art_junbi, ('申し込みの準備', '書類と、金融機関への質問'), ('Getting ready', 'Documents and questions to ask')),
    LOAN + 'soudan': (art_trade, ('家探しの相談', '仲介手数料と、進め方'), ('Buying with us', 'Our fee and how to start')),
    LOAN + 'kikan': (art_kikan, ('借入期間と年齢', '完済時の年齢から逆算する'), ('Age and loan term', 'Count back from the final payment')),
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
            if not texts:
                continue
            title, sub = texts
            img = Image.new('RGB', (W * S, H * S), NAVY)
            d = ImageDraw.Draw(img)
            d.lang = lang  # 絵の中の文字を日英で変えるため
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
