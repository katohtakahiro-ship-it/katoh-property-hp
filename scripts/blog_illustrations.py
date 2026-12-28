"""記事の挿絵（1200×520）を描く。扉絵・中扉絵と同じ線画を、生成りの背景に紺とゴールドで描いたもの。

出力：public/images/blog/<slug>-sashie-<name>.png（日本語）と -en.png（英語）
文字は t('日本語', 'English') で書き分ける
使い方：python scripts/blog_illustrations.py [slug ...]（省略時は全部）
"""
import csv
import sys

from PIL import Image, ImageDraw

from blog_covers import CREAM, NAVY, S, font

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'public' / 'images' / 'blog'
GOLD, PALE, GRAY, WHITE = '#a8842d', '#f1e6c8', '#6b6b78', '#ffffff'
W, H = 1200, 520


class Pen:
    def __init__(self, lang='ja'):
        self.lang = lang
        self.img = Image.new('RGB', (W * S, H * S), CREAM)
        self.d = ImageDraw.Draw(self.img)

    def L(self, pts, w=5, c=NAVY):
        q = [(x * S, y * S) for x, y in pts]
        self.d.line(q, fill=c, width=w * S, joint='curve')
        r = w * S / 2
        for x, y in (q[0], q[-1]):
            self.d.ellipse((x - r, y - r, x + r, y + r), fill=c)

    def R(self, box, w=5, r=6, fill=WHITE, c=NAVY):
        self.d.rounded_rectangle([v * S for v in box], radius=r * S, outline=c, width=w * S, fill=fill)

    def C(self, x, y, r, w=5, fill=WHITE, c=NAVY):
        self.d.ellipse([v * S for v in (x - r, y - r, x + r, y + r)], outline=c, width=w * S, fill=fill)

    def P(self, pts, fill=WHITE, w=5, c=NAVY):
        self.d.polygon([(x * S, y * S) for x, y in pts], fill=fill)
        self.L(list(pts) + [pts[0]], w, c)

    def T(self, x, y, s, size=28, c=NAVY, weight='Bold', anchor='mm'):
        for i, ln in enumerate(s.split('\n')):
            self.d.text((x * S, (y + i * size * 1.35) * S), ln, font=font(weight, size), fill=c, anchor=anchor)

    def t(self, ja, en):
        return ja if self.lang == 'ja' else en

    # --- 部品（中心 x, y） ---
    def yen(self, x, y, r):
        self.C(x, y, r, fill=PALE, c=GOLD)
        k = r / 55
        self.L([(x - 22 * k, y - 28 * k), (x, y), (x + 22 * k, y - 28 * k)], 5, GOLD)
        self.L([(x, y), (x, y + 32 * k)], 5, GOLD)
        for dy in (4, 18):
            self.L([(x - 18 * k, y + dy * k), (x + 18 * k, y + dy * k)], 4, GOLD)

    def tower(self, x0, top, x1, base, fill=WHITE, antenna=False):
        self.R((x0, top, x1, base), r=4, fill=fill)
        for y in range(int(top) + 26, int(base) - 14, 26):
            self.L([(x0 + 16, y), (x1 - 16, y)], 3)
        if antenna:
            self.L([((x0 + x1) / 2, top), ((x0 + x1) / 2, top - 26)], 4)

    def paper(self, x, y, w=96, h=124, lines=4):
        self.R((x - w / 2, y - h / 2, x + w / 2, y + h / 2))
        for i in range(lines):
            yy = y - h / 2 + 28 + i * 22
            self.L([(x - w / 2 + 18, yy), (x + w / 2 - (18 if i < lines - 1 else 42), yy)], 3)

    def arrow(self, x0, x1, y, c=GOLD):
        self.L([(x0, y), (x1, y)], 5, c)
        self.L([(x1 - 14, y - 13), (x1, y), (x1 - 14, y + 13)], 5, c)

    def person(self, x, base, s=1.0, fill=WHITE):
        """上半身。base は胸の下の線"""
        self.d.pieslice([v * S for v in (x - 44 * s, base - 62 * s, x + 44 * s, base + 62 * s)], 180, 360, fill=fill, outline=NAVY, width=5 * S)
        self.C(x, base - 88 * s, 25 * s)

    def key(self, x, y):
        self.C(x, y, 20, c=GOLD, fill=PALE)
        self.L([(x + 20, y), (x + 72, y)], 6, GOLD)
        for dx in (52, 70):
            self.L([(x + dx, y), (x + dx, y + 16)], 6, GOLD)

    def save(self, name):
        path = OUT / f'{name}.png'
        self.img.resize((W, H), Image.LANCZOS).quantize(colors=96, dither=Image.Dither.NONE).save(path, optimize=True)
        print(path.name, path.stat().st_size // 1024, 'KB')


# ======================= kawasaki-mansion-baikyaku-tesuryo =======================
KAWA = 'kawasaki-mansion-baikyaku-tesuryo'


def kawa_chikunen(p):
    """築年ごとの中央値を、建物の高さで見せる"""
    with (ROOT / 'data' / 'kawasaki_mansion_ward.csv').open(encoding='utf-8') as f:
        rows = [(r['区分'], int(r['中央値_万円'])) for r in csv.DictReader(f) if r['区分'].startswith('築')]
    base = 420
    ages = ('0–10 years', '11–20 years', '21–30 years', '31–40 years', '41+ years')
    for i, (name, v) in enumerate(rows):
        x = 140 + i * 230
        top = base - v / 7000 * 300
        p.tower(x - 56, top, x + 56, base, PALE if i < 2 else WHITE)
        p.T(x, top - 32, p.t(f'{v:,}万円', f'¥{v / 100:g} million'), 30, GOLD if i < 2 else NAVY)
        p.T(x, 462, p.t(name, ages[i]), 27, NAVY)
    p.L([(40, base), (W - 40, base)])


def kawa_hiyou(p):
    """売れた代金から、費用を引いて手取りになる"""
    y = 220
    p.tower(60, 110, 150, 320, PALE, True)
    p.yen(172, 290, 42)
    p.T(115, 385, p.t('売れた\n代金', 'Sale\nprice'), 29)
    # ローン：銀行
    x = 330
    p.P([(x - 62, 178), (x, 130), (x + 62, 178)])
    for dx in (-42, 0, 42):
        p.L([(x + dx, 192), (x + dx, 268)], 9)
    p.L([(x - 66, 288), (x + 66, 288)], 9)
    p.T(x, 385, p.t('ローンの\n残り', 'Remaining\nmortgage'), p.t(29, 25))
    # 登記：書類と印
    x = 500
    p.paper(x, y - 8)
    p.C(x + 42, 266, 23, c=GOLD, fill=PALE)
    p.T(x + 42, 265, p.t('印', '¥'), 24, GOLD)
    p.T(x, 385, p.t('手数料・\n登記', 'Fee and\nregistration'), p.t(29, 25))
    # 引っ越し：トラック
    x = 680
    p.R((x - 74, 160, x + 22, 266))
    p.P([(x + 22, 196), (x + 56, 196), (x + 76, 230), (x + 76, 266), (x + 22, 266)])
    for dx in (-42, 46):
        p.C(x + dx, 270, 19)
    p.T(x, 385, p.t('引っ越し・\n片付け', 'Moving and\nclearing out'), p.t(29, 25))
    # 税金
    x = 882
    p.R((x - 62, 150, x + 62, 282))
    p.L([(x - 62, 186), (x + 62, 186)])
    for dx in (-30, 30):
        p.L([(x + dx, 134), (x + dx, 164)])
    p.T(x, 234, p.t('税', 'TAX'), p.t(52, 36), GOLD)
    p.T(x, 385, p.t('税金\n（利益が出たとき）', 'Tax\n(if you gain)'), 25)
    for x in (240, 424, 586, 788):
        p.L([(x - 11, y), (x + 11, y)], 7, GOLD)
    for dy in (-9, 9):
        p.L([(978, y + dy), (1004, y + dy)], 7, GOLD)
    p.yen(1098, y, 74)
    p.T(1098, 385, p.t('手取り', 'You keep'), p.t(36, 34), GOLD)


def kawa_junen(p):
    """2016年に買った部屋の、所有期間の数え方"""
    y = 372
    p.tower(60, 90, 150, y, PALE, True)
    p.key(178, 306)
    p.L([(40, y), (1160, y)], 6)
    x0, x1 = 220, 830  # 2016年の引き渡し、2026年の終わり＝2027年1月1日
    p.C(x0, y, 14, fill=GOLD, c=GOLD)
    p.T(x0, 418, p.t('2016年', '2016'), 30)
    p.T(x0, 456, p.t('新築を買う', 'Bought new'), 25, GRAY, 'Medium')
    for i in range(1, 10):
        x = x0 + (x1 - x0) * i / 10
        p.L([(x, y - 9), (x, y + 9)], 4)
    # 旗：2027年1月1日
    p.L([(x1, y), (x1, 110)], 6, GOLD)
    p.P([(x1, 110), (x1 + 190, 110), (x1 + 168, 142), (x1 + 190, 174), (x1, 174)], PALE, c=GOLD)
    p.T(x1 + 84, 141, p.t('1月1日', '1 January'), p.t(33, 30), GOLD)
    p.C(x1, y, 14, fill=GOLD, c=GOLD)
    p.T(x1, 418, p.t('2027年', '2027'), 30, GOLD)
    p.T(560, 238, p.t('2026年中に売る', 'Sell during 2026'), 30)
    p.T(560, 284, p.t('所有10年以下 → 20.315%', '10 years or less → 20.315%'), 29, NAVY)
    p.T(1010, 238, p.t('2027年に売る', 'Sell in 2027'), 30, GOLD)
    p.T(1010, 284, p.t('10年超 → 14.21%', 'Over 10 years → 14.21%'), p.t(29, 26), GOLD)
    p.T(1010, 418, p.t('低い税率の対象', 'Lower rate applies'), 27, GOLD)


def kawa_kakunin(p):
    """会社に確かめる4つのこと"""
    xs = (150, 450, 750, 1050)
    for x in xs:
        p.R((x - 135, 40, x + 135, 480), w=2, r=12, c='#e6e2d8')
    x = xs[0]
    p.paper(x - 22, 175, 116, 150, 5)
    p.C(x + 46, 226, 40, c=GOLD, fill=PALE)
    p.T(x + 46, 225, '%', 42, GOLD)
    x = xs[1]
    for i, h in enumerate((52, 88, 122)):
        p.R((x - 88 + i * 44, 250 - h, x - 56 + i * 44, 250), r=3, fill=PALE if i == 2 else WHITE)
    p.L([(x - 100, 250), (x + 50, 250)])
    p.L([(x + 74, 204), (x + 102, 240)], 10, GOLD)
    p.C(x + 48, 172, 40, c=GOLD, w=6, fill=None)
    x = xs[2]
    nodes = ((x, 112), (x - 86, 178), (x + 86, 178), (x - 52, 252), (x + 52, 252))
    for a in nodes[1:]:
        p.L([(x, 188), a], 4, GOLD)
    p.L([(x, 188), nodes[0]], 4, GOLD)
    for a, b in nodes:
        p.P([(a - 21, b - 2), (a, b - 23), (a + 21, b - 2), (a + 21, b + 19), (a - 21, b + 19)], w=4)
    p.C(x, 188, 26, c=GOLD, fill=PALE)
    x = xs[3]
    p.person(x - 40, 264, 1.0)
    p.R((x - 4, 96, x + 104, 170), r=14, fill=PALE, c=GOLD)
    p.P([(x + 14, 168), (x + 4, 192), (x + 40, 168)], PALE, c=GOLD)
    p.L([(x + 16, 169), (x + 36, 169)], 8, PALE)
    for yy, e in ((120, 82), (144, 58)):
        p.L([(x + 18, yy), (x + e, yy)], 4, GOLD)
    for x, t, s in zip(xs, p.t(('手数料の条件', '査定の根拠', 'レインズへの登録', '活動の報告'), ('Fee conditions', 'Valuation basis', 'REINS listing', 'Reports to you')),
                       p.t(('対象になる物件か\n別の費用はないか', '近くの成約事例を\n見せてくれるか', '専任媒介は\n7日以内が義務', '専任媒介は\n2週間に1回以上'),
                           ('Do you qualify?\nAny other charges?', 'Closed sales\nnearby', 'Within 7 days\nif exclusive', 'Every 2 weeks\nif exclusive'))):
        p.T(x, 326, t, 28)
        p.T(x, 384, s, 25, GRAY, 'Medium')


def kawa_nagare(p):
    """相談から契約まで"""
    xs = [130 + i * 235 for i in range(5)]
    y = 210
    for a, b in zip(xs, xs[1:]):
        p.arrow(a + 94, b - 106, y)
    x = xs[0]  # 簡易査定：スマホ
    p.R((x - 46, y - 88, x + 46, y + 88), r=14)
    p.L([(x - 10, y - 72), (x + 10, y - 72)], 4)
    p.tower(x - 24, y - 50, x + 24, y + 28, PALE)
    p.T(x, y + 54, '¥', 34, GOLD)
    x = xs[1]  # フォーム：封筒
    p.R((x - 70, y - 48, x + 70, y + 52), r=6)
    p.L([(x - 68, y - 44), (x, y + 10), (x + 68, y - 44)])
    x = xs[2]  # 査定書
    p.paper(x - 8, y, 112, 150, 2)
    for i, h in enumerate((22, 38, 56)):
        p.R((x - 48 + i * 28, y + 56 - h, x - 28 + i * 28, y + 56), w=3, r=2, fill=PALE, c=GOLD)
    p.yen(x + 54, y - 52, 30)
    x = xs[3]  # 売り出し：画面に載った部屋
    p.R((x - 80, y - 64, x + 80, y + 40), r=8)
    p.L([(x, y + 42), (x, y + 70)])
    p.L([(x - 40, y + 72), (x + 40, y + 72)], 6)
    p.tower(x - 58, y - 46, x - 10, y + 24, PALE)
    for yy, e in ((-34, 58), (-10, 58), (14, 36)):
        p.L([(x + 10, y + yy), (x + e, y + yy)], 4)
    x = xs[4]  # 契約：2人と鍵
    p.person(x - 48, y + 78, 0.92)
    p.person(x + 48, y + 78, 0.92, PALE)
    p.key(x - 34, y - 78)
    for i, (x, t) in enumerate(zip(xs, p.t(('簡易査定で\n目安を知る', 'フォームで\n相談する', '根拠つきの\n査定を受ける', '売り出す', '内見・契約'),
                                      ('Online\nvaluation', 'Contact us\nby form', 'Valuation\nwith basis', 'List the\nproperty', 'Viewings,\ncontract')))):
        p.C(x, 338, 19, fill=GOLD, c=GOLD)
        p.T(x, 337, str(i + 1), 24, WHITE)
        p.T(x, 388, t, 28)


ILLUST = {KAWA: {'chikunen': kawa_chikunen, 'hiyou': kawa_hiyou, 'junen': kawa_junen, 'kakunin': kawa_kakunin, 'nagare': kawa_nagare}}

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    for slug, arts in ILLUST.items():
        if sys.argv[1:] and slug not in sys.argv[1:]:
            continue
        for name, art in arts.items():
            for lang in ('ja', 'en'):
                pen = Pen(lang)
                art(pen)
                pen.save(f"{slug}-sashie-{name}{'' if lang == 'ja' else '-en'}")
