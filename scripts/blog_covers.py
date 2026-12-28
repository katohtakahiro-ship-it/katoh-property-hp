"""ブログ記事の扉絵（1200×630、日英）を描く。

出力：public/images/blog/covers/<slug>.png と <slug>-en.png
フォント：Noto Sans CJK JP（Noto Sans JP と同じ字形）
使い方：python3 scripts/blog_covers.py [slug ...]（省略時は全部）
        Windows では C:/Windows/Fonts/NotoSansJP-VF.ttf を使う
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent.parent / 'public' / 'images' / 'blog' / 'covers'
NAVY, GOLD, CREAM, GRAY = '#1a1a2e', '#c9a84c', '#faf8f3', '#5a5a6e'
W, H, PANEL = 1200, 630, 470
FONT_DIR = '/usr/share/fonts/opentype/noto'
JP_INDEX = 0  # .ttc 内の JP フェイス（下で名前から探す）
S = 2  # 描画倍率（縮小してなめらかにする）


WIN_FONT = Path('C:/Windows/Fonts/NotoSansJP-VF.ttf')
WGHT = {'Regular': 400, 'Medium': 500, 'Bold': 700}


def font(weight: str, size: int) -> ImageFont.FreeTypeFont:
    if WIN_FONT.exists():
        f = ImageFont.truetype(str(WIN_FONT), size * S)
        f.set_variation_by_axes([WGHT[weight]])
        return f
    path = f'{FONT_DIR}/NotoSansCJK-{weight}.ttc'
    for i in range(10):
        f = ImageFont.truetype(path, size * S, index=i)
        if f.getname()[0].endswith('JP'):
            return f
    raise RuntimeError('Noto Sans CJK JP not found')


# ---- アイコン（パネル内、中心 cx, cy。座標は等倍で書き、S 倍して描く） ----
def L(d, pts, w=6, fill=None):
    pts = [(x * S, y * S) for x, y in pts]
    d.line(pts, fill=fill or GOLD, width=w * S, joint='curve')


def R(d, box, w=6, r=0, fill=None):
    x0, y0, x1, y1 = (v * S for v in box)
    d.rounded_rectangle((x0, y0, x1, y1), radius=r * S, outline=GOLD, width=w * S, fill=fill)


def E(d, box, w=6, fill=None):
    d.ellipse([v * S for v in box], outline=GOLD, width=w * S, fill=fill)


def house(d, x, y, s=1.0):
    """左下 (x, y) 起点の家。幅 160*s"""
    w, h, roof = 160 * s, 110 * s, 80 * s
    L(d, [(x - 15 * s, y - h), (x + w / 2, y - h - roof), (x + w + 15 * s, y - h)])
    L(d, [(x, y - h), (x, y), (x + w, y), (x + w, y - h)])
    R(d, (x + w * 0.4, y - 60 * s, x + w * 0.6, y), w=5)


def dashed_arc(d, box, start, end, step=9):
    a = start
    while a < end:
        d.arc([v * S for v in box], a, min(a + step * 0.55, end), fill=GOLD, width=5 * S)
        a += step


def dashed_curve(d, p0, c, p1, n=22):
    """2次ベジェ曲線を破線で描く"""
    pts = []
    for i in range(n * 2 + 1):
        t = i / (n * 2)
        pts.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * c[0] + t * t * p1[0],
                    (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * c[1] + t * t * p1[1]))
    for i in range(0, len(pts) - 1, 2):
        L(d, [pts[i], pts[i + 1]], w=5)


def globe(d, cx, cy, r):
    E(d, (cx - r, cy - r, cx + r, cy + r))
    E(d, (cx - r * 0.45, cy - r, cx + r * 0.45, cy + r), w=4)
    L(d, [(cx - r, cy), (cx + r, cy)], w=4)
    for k in (-0.5, 0.5):
        half = r * (1 - k * k) ** 0.5
        L(d, [(cx - half, cy + k * r), (cx + half, cy + k * r)], w=4)


def doc(d, x0, y0, x1, y1, lines=4, fill=None):
    R(d, (x0, y0, x1, y1), r=8, fill=fill)
    for i in range(lines):
        yy = y0 + 50 + i * 32
        L(d, [(x0 + 28, yy), (x1 - 28 - (40 if i == lines - 1 else 0), yy)], w=4)


def icon_kounyu(d):
    globe(d, 150, 210, 85)
    dashed_curve(d, (245, 185), (400, 140), (320, 300))
    house(d, 220, 500, 1.0)


def icon_baikyaku(d):
    house(d, 70, 470, 1.15)
    # 鍵
    E(d, (300, 300, 370, 370))
    L(d, [(370, 335), (440, 335)])
    L(d, [(415, 335), (415, 360)])
    L(d, [(435, 335), (435, 355)])
    # 外へ出ていく矢印
    L(d, [(270, 470), (420, 470)])
    L(d, [(395, 448), (420, 470), (395, 492)])


def icon_renrakusaki(d):
    # 封筒
    R(d, (60, 300, 300, 460), r=6)
    L(d, [(60, 302), (180, 395), (300, 302)])
    # ピン（しずく形）
    cx, cy, r = 345, 220, 58
    d.arc([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], 145, 395, fill=GOLD, width=6 * S)
    import math
    a1, a2 = math.radians(145), math.radians(35)
    L(d, [(cx + r * math.cos(a1), cy + r * math.sin(a1)), (cx, cy + 115), (cx + r * math.cos(a2), cy + r * math.sin(a2))])
    E(d, (cx - 20, cy - 20, cx + 20, cy + 20))


def icon_keiyakusho(d, fnt):
    doc(d, 60, 150, 260, 430, fill=NAVY)
    doc(d, 190, 210, 390, 490, fill=NAVY)
    d.text((125 * S, 455 * S), '日', font=fnt, fill=GOLD, anchor='mm')
    d.text((340 * S, 520 * S), 'EN', font=fnt, fill=GOLD, anchor='mm')


def icon_touki(d):
    # パスポート
    R(d, (70, 170, 250, 420), r=10)
    globe(d, 160, 270, 45)
    L(d, [(115, 370), (205, 370)], w=4)
    # 書類と署名
    doc(d, 230, 230, 410, 490, lines=3, fill=NAVY)
    d.line([(255 * S, 440 * S), (280 * S, 420 * S), (300 * S, 450 * S), (325 * S, 418 * S), (350 * S, 445 * S), (380 * S, 430 * S)],
           fill=GOLD, width=5 * S, joint='curve')


def icon_tenkin(d):
    """家と、飛び立つ飛行機"""
    house(d, 70, 490, 1.15)
    dashed_curve(d, (285, 420), (345, 400), (368, 262), n=10)
    # 飛行機（上から見た形。右上向きに45度回す）
    import math
    body = [(0, -62), (9, -48), (9, -16), (62, 18), (62, 32), (9, 16), (7, 46), (24, 60), (24, 70), (0, 63),
            (-24, 70), (-24, 60), (-7, 46), (-9, 16), (-62, 32), (-62, 18), (-9, -16), (-9, -48), (0, -62)]
    a = math.radians(35)
    cx, cy = 385, 190
    L(d, [(cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)) for x, y in body], w=5)


def icon_urukasu(d):
    """家から2つに分かれる道：売る（円の硬貨）と貸す（鍵）"""
    house(d, 155, 310, 1.0)
    L(d, [(235, 335), (235, 375)], w=5)
    L(d, [(125, 415), (125, 375), (345, 375), (345, 415)], w=5)
    for x in (125, 345):
        L(d, [(x - 12, 403), (x, 417), (x + 12, 403)], w=5)
    # 硬貨
    E(d, (77, 437, 173, 533))
    L(d, [(105, 459), (125, 485), (145, 459)], w=5)
    L(d, [(125, 485), (125, 514)], w=5)
    L(d, [(107, 489), (143, 489)], w=4)
    L(d, [(107, 501), (143, 501)], w=4)
    # 鍵
    E(d, (285, 458, 339, 512))
    L(d, [(339, 485), (412, 485)])
    L(d, [(387, 485), (387, 508)])
    L(d, [(408, 485), (408, 504)])


def icon_towers(d):
    """高さの違う3棟のタワーマンション"""
    for x0, top, x1 in ((75, 270, 165), (190, 150, 290), (315, 220, 405)):
        R(d, (x0, top, x1, 500), r=4)
        for y in range(top + 34, 470, 32):
            L(d, [(x0 + 20, y), (x1 - 20, y)], w=4)
    L(d, [(240, 150), (240, 112)], w=5)
    L(d, [(50, 500), (430, 500)])


def icon_souzoku(d, lang):
    """賃貸住宅とカレンダー"""
    R(d, (65, 150, 265, 490), r=4)
    for y in (185, 260, 335):
        for x in (95, 185):
            R(d, (x, y, x + 50, y + 42), w=4)
    R(d, (143, 415, 187, 490), w=5)
    L(d, [(45, 490), (290, 490)])
    R(d, (235, 330, 415, 500), r=10, fill=NAVY)
    L(d, [(235, 380), (415, 380)], w=5)
    for x in (280, 370):
        L(d, [(x, 312), (x, 346)])
    d.text((325 * S, 440 * S), '5' if lang == 'en' else '5年', font=font('Bold', 50), fill=GOLD, anchor='mm')


def icon_jikka(d):
    """実家と、登記の書類"""
    house(d, 65, 490, 1.35)
    doc(d, 265, 150, 420, 350, lines=3, fill=NAVY)
    E(d, (360, 290, 440, 370), fill=NAVY)
    L(d, [(382, 330), (396, 345), (420, 315)], w=5)


def icon_akiya(d):
    """空き家と、期限のカレンダー"""
    house(d, 60, 490, 1.35)
    R(d, (245, 130, 425, 300), r=10, fill=NAVY)
    L(d, [(245, 180), (425, 180)], w=5)
    for x in (290, 380):
        L(d, [(x, 110), (x, 146)], w=6)
    L(d, [(300, 240), (325, 265), (372, 212)], w=8)
    L(d, [(40, 490), (440, 490)], w=5)


def icon_tochi(d):
    """区画された土地と虫めがね"""
    L(d, [(130, 190), (400, 190), (430, 440), (50, 440), (130, 190)])
    L(d, [(265, 190), (240, 440)], w=5)
    L(d, [(98, 295), (412, 295)], w=5)
    L(d, [(40, 490), (440, 490)], w=5)
    E(d, (255, 270, 375, 390), fill=NAVY)
    L(d, [(358, 373), (415, 430)], w=12)
    d.text((315 * S, 328 * S), '㎡', font=font('Bold', 48), fill=GOLD, anchor='mm')


def icon_kaitori(d):
    """家と、高さの違う2本の棒（買取と仲介）"""
    house(d, 155, 300, 1.0)
    L(d, [(50, 510), (430, 510)])
    R(d, (110, 420, 200, 510), r=4)
    R(d, (280, 350, 370, 510), r=4, fill=GOLD)


def icon_yokohama(d):
    """マンションと、手数料の硬貨"""
    R(d, (80, 150, 270, 500), r=6)
    for y in range(190, 440, 50):
        for x in (108, 160, 212):
            R(d, (x, y, x + 30, y + 28), w=4, r=2)
    R(d, (152, 450, 198, 500), w=5)
    for cx, cy, r in ((365, 435, 62), (365, 280, 46)):
        E(d, (cx - r, cy - r, cx + r, cy + r), fill=NAVY)
        k = r / 55
        L(d, [(cx - 22 * k, cy - 28 * k), (cx, cy), (cx + 22 * k, cy - 28 * k)], w=5)
        L(d, [(cx, cy), (cx, cy + 32 * k)], w=5)
        for dy in (4, 18):
            L(d, [(cx - 18 * k, cy + dy * k), (cx + 18 * k, cy + dy * k)], w=4)
    L(d, [(50, 500), (430, 500)])


def icon_kawasaki(d):
    """高さの違うタワーマンションと、手数料の硬貨"""
    for x0, top, x1 in ((62, 250, 142), (160, 130, 262)):
        R(d, (x0, top, x1, 500), r=6)
        for y in range(top + 36, 470, 36):
            L(d, [(x0 + 20, y), (x1 - 20, y)], w=4)
    L(d, [(211, 130), (211, 92)], w=5)
    for cx, cy, r in ((358, 432, 66), (358, 268, 48)):
        E(d, (cx - r, cy - r, cx + r, cy + r), fill=NAVY)
        k = r / 55
        L(d, [(cx - 22 * k, cy - 28 * k), (cx, cy), (cx + 22 * k, cy - 28 * k)], w=5)
        L(d, [(cx, cy), (cx, cy + 32 * k)], w=5)
        for dy in (4, 18):
            L(d, [(cx - 18 * k, cy + dy * k), (cx + 18 * k, cy + dy * k)], w=4)
    L(d, [(45, 500), (430, 500)])



def icon_loan(d):
    """在留カードと家、返済の年数を表す目盛り"""
    R(d, (60, 130, 330, 300), r=14)
    R(d, (84, 160, 154, 250), w=5, r=4)
    E(d, (106, 174, 132, 200), w=4)
    d.arc([v * S for v in (94, 208, 144, 280)], 180, 360, fill=GOLD, width=4 * S)
    for y, x1 in ((172, 304), (204, 304), (236, 260)):
        L(d, [(178, y), (x1, y)], w=4)
    L(d, [(84, 276), (304, 276)], w=4)
    house(d, 235, 500, 1.0)
    L(d, [(45, 500), (430, 500)])
    for i, h in enumerate((110, 80, 50)):
        R(d, (70 + i * 45, 500 - h, 98 + i * 45, 500), w=5)


COVERS = {
    'eijuken-nashi-jutaku-loan': dict(
        icon=icon_loan,
        ja=('日本に住む外国籍の方へ', '永住権がなくても\n住宅ローンは\n借りられる？', '年収・年齢・頭金の条件と準備'),
        en=('For foreign residents of Japan', 'A mortgage\nwithout permanent\nresidency?', 'Income, age and down payment'),
    ),
    'kawasaki-mansion-baikyaku-tesuryo': dict(
        icon=icon_kawasaki,
        ja=('川崎市7区と武蔵小杉の成約価格で計算', '川崎のマンション\n売却、手数料は\nいくら？', '区別の相場・手取り・所有10年の税金'),
        en=('Closed prices in all seven wards', 'Selling a condo\nin Kawasaki:\nwhat is the fee?', 'Prices, what you keep, and tax'),
    ),
    'souzoku-akiya-kojo-2028': dict(
        icon=icon_akiya,
        ja=('令和9年度 税制改正の大綱', '相続空き家の\n3,000万円控除は\nどう変わる？', '2001年築まで拡大・最後の年は減額'),
        en=('For heirs living outside Japan', 'Inherited a house\nin Japan? Sell in\n2027 or 2028?', 'The year of sale can change your tax'),
    ),
    'yokohama-mansion-baikyaku-tesuryo': dict(
        icon=icon_yokohama,
        ja=('横浜市18区の成約価格で計算', '横浜のマンション\n売却、手数料は\nいくら？', '区別の相場・手取り・手数料の抑え方'),
        en=('Closed prices in all 18 wards', 'Selling a condo\nin Yokohama:\nwhat is the fee?', 'Prices by ward and what you keep'),
    ),
    'kaitori-chukai-chigai': dict(
        icon=icon_kaitori,
        ja=('買取の話が来ている方へ', '不動産会社の\n買取価格は妥当？', '急がないなら仲介が高く売れやすい理由'),
        en=('Received a buyout offer?', 'Is a direct\nbuyout price fair\nin Japan?', 'Why listing with a broker often pays more'),
    ),
    'tochi-satei': dict(
        icon=icon_tochi,
        ja=('一都3県の土地を売る方へ', '土地の査定額は\nどう決まる？', '㎡単価の目安・道路と形・査定の進め方'),
        en=('Selling land in Greater Tokyo', 'How is land\nvalued in Japan?', 'Prices per square meter and how valuation works'),
    ),
    'souzoku-jikka-baikyaku': dict(
        icon=icon_jikka,
        ja=('相続登記は法改正で義務に', '相続した実家を\n売るには？', '2027年3月末の期限・売却の流れ・税金の特例'),
        en=('Registration is now mandatory', 'Selling an\ninherited house\nin Japan', 'The March 2027 deadline and tax reliefs'),
    ),
    'souzokuzei-fudosan-5nen': dict(
        icon=icon_souzoku,
        ja=('2027年1月から評価が変わる', '相続税対策の\n不動産は\n「5年以上前」に', '80%評価の条件・5年後との差・注意点'),
        en=('New valuation from January 2027', 'Inheritance tax\nand the\nfive-year rule', 'Rental property in Japan: what changes'),
    ),
    'musashikosugi-tower-souba': dict(
        icon=icon_towers,
        ja=('成約価格データで見る', '武蔵小杉のタワマン\nいくらで売れている？', '建物別の㎡単価・70㎡換算・1年の変化'),
        en=('Closed prices by building', 'What do\nMusashikosugi\ntowers sell for?', 'Price per square meter and one-year change'),
    ),
    'tenkin-jitaku-uru-kasu': dict(
        icon=icon_urukasu,
        ja=('転勤・海外駐在が決まった方へ', '自宅は売る？\n貸す？', '社宅・3,000万円控除・住宅ローン控除で比べる'),
        en=('Transferred or posted overseas', 'Sell your home\nor rent it out?', 'Company housing and two tax breaks compared'),
    ),
    'tenkin-kaigai-funin-baikyaku': dict(
        icon=icon_tenkin,
        ja=('転勤・海外赴任が決まった方へ', '自宅を売るのは\n赴任の前？ 赴任中？', '3,000万円控除の期限・源泉徴収・手続き'),
        en=('Leaving Japan or relocating', 'Sell your home\nbefore or after\nyou move?', 'Tax deadline, withholding and paperwork'),
    ),
    'kaigai-kara-kounyu': dict(
        icon=icon_kounyu,
        ja=('海外在住の方へ', '海外から日本の\n不動産を買う', '署名証明・国内連絡先・外為法・納税管理人'),
        en=('Living outside Japan', 'Buying property\nin Japan from abroad', 'Why a licensed broker matters'),
    ),
    'kaigai-kara-baikyaku': dict(
        icon=icon_baikyaku,
        ja=('海外在住の方へ', '海外在住のまま\n日本の実家を売る', '相続登記・源泉徴収・空き家の控除'),
        en=('Living outside Japan', 'Selling property\nin Japan from abroad', 'Withholding tax, signatures, tax return'),
    ),
    'kokunai-renrakusaki': dict(
        icon=icon_renrakusaki,
        ja=('海外在住の方へ', '登記の\n「国内連絡先」とは', '海外在住オーナーの国内の窓口'),
        en=('Living outside Japan', 'Your contact person\nin Japan', 'In the property register since April 2024'),
    ),
    'keiyakusho-eigo': dict(
        icon='keiyakusho',
        ja=('外国人との取引', '契約書・重説は\n英語で作れる？', '日本語が正本、英訳は参考訳'),
        en=('English support', 'Are contracts\navailable in English?', 'The Japanese version is binding'),
    ),
    'kaigai-zaiju-touki-shorui': dict(
        icon=icon_touki,
        ja=('海外在住の方へ', '海外在住で登記する\nときの書類', '署名証明・在留証明・国内連絡先'),
        en=('Living outside Japan', 'Registration documents\nfrom abroad', 'Address proof, signatures, translations'),
    ),
}


def draw(slug: str, spec: dict, lang: str) -> Path:
    label, title, sub = spec[lang]
    img = Image.new('RGB', (W * S, H * S), CREAM)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, PANEL * S, H * S), fill=NAVY)
    if spec['icon'] == 'keiyakusho':
        icon_keiyakusho(d, font('Bold', 44))
    elif spec['icon'] is icon_souzoku:
        icon_souzoku(d, lang)
    else:
        spec['icon'](d)

    x = PANEL + 70
    d.rectangle((x * S, 150 * S, (x + 48) * S, 155 * S), fill=GOLD)
    d.text((x * S, 170 * S), label, font=font('Medium', 26), fill=GOLD)
    size = 58 if lang == 'ja' else 54
    tf = font('Bold', size)
    y = 225
    for line in title.split('\n'):
        d.text((x * S, y * S), line, font=tf, fill=NAVY)
        y += int(size * 1.4)
    d.text((x * S, (y + 18) * S), sub, font=font('Regular', 24), fill=GRAY)
    brand = '合同会社加藤プロパティマネジメント' if lang == 'ja' else 'Katoh Property Management LLC'
    d.text((x * S, 555 * S), brand, font=font('Medium', 22), fill=NAVY)

    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / (f'{slug}.png' if lang == 'ja' else f'{slug}-en.png')
    img.resize((W, H), Image.LANCZOS).save(path, optimize=True)
    return path


if __name__ == '__main__':
    only = sys.argv[1:]
    for slug, spec in COVERS.items():
        if only and slug not in only:
            continue
        for lang in ('ja', 'en'):
            print(draw(slug, spec, lang))
