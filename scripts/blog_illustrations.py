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


# ======================= eijuken-nashi-jutaku-loan =======================
LOAN = 'eijuken-nashi-jutaku-loan'


def bank(p, x, y, k=1.0, fill=WHITE, c=NAVY):
    """銀行。中心 (x, y)、幅 約140*k"""
    p.P([(x - 66 * k, y - 28 * k), (x, y - 74 * k), (x + 66 * k, y - 28 * k)], fill, c=c)
    for dx in (-42, 0, 42):
        p.L([(x + dx * k, y - 12 * k), (x + dx * k, y + 46 * k)], max(4, round(8 * k)), c)
    p.L([(x - 66 * k, y + 64 * k), (x + 66 * k, y + 64 * k)], max(4, round(8 * k)), c)


def home(p, x, base, k=1.0, fill=WHITE):
    """家。中心 x、下端 base、幅 約150*k"""
    p.P([(x - 60 * k, base), (x - 60 * k, base - 80 * k), (x + 60 * k, base - 80 * k), (x + 60 * k, base)], fill)
    p.P([(x - 80 * k, base - 78 * k), (x, base - 144 * k), (x + 80 * k, base - 78 * k)], fill)
    p.R((x - 14 * k, base - 44 * k, x + 14 * k, base), r=2)


def idcard(p, x, y, k=1.0, fill=WHITE, c=NAVY):
    """在留カード。中心 (x, y)、170×110"""
    p.R((x - 85 * k, y - 55 * k, x + 85 * k, y + 55 * k), r=10, fill=fill, c=c)
    p.R((x - 68 * k, y - 36 * k, x - 22 * k, y + 22 * k), w=4, r=3, c=c)
    p.C(x - 45 * k, y - 16 * k, 9 * k, w=4, c=c)
    p.L([(x - 58 * k, y + 14 * k), (x - 45 * k, y + 3 * k), (x - 32 * k, y + 14 * k)], 4, c)
    for dy, e in ((-28, 66), (-8, 66), (12, 36)):
        p.L([(x - 4 * k, y + dy * k), (x + e * k, y + dy * k)], 4, c)
    p.L([(x - 68 * k, y + 38 * k), (x + 66 * k, y + 38 * k)], 4, c)


def bubble(p, x0, y0, x1, y1, tail):
    p.R((x0, y0, x1, y1), r=14, fill=PALE, c=GOLD)
    p.P([(tail, y1 - 2), (tail - 12, y1 + 24), (tail + 26, y1 - 2)], PALE, c=GOLD)
    p.L([(tail + 2, y1 - 1), (tail + 22, y1 - 1)], 8, PALE)


def loan_sentaku(p):
    """永住権があるとき・ないときの選択肢の広さ"""
    for x0, gold in ((40, True), (620, False)):
        p.R((x0, 36, x0 + 540, 484), w=2, r=12, c='#e6e2d8')
        p.T(x0 + 270, 82, p.t('永住権がある', 'With permanent residency') if gold else p.t('永住権がない', 'Without permanent residency'), p.t(34, 29), GOLD if gold else NAVY)
        idcard(p, x0 + 125, 240, 1.0, PALE if gold else WHITE)
        p.arrow(x0 + 222, x0 + 252, 240)
    for i in range(6):
        bank(p, 352 + i % 3 * 86, 190 + i // 3 * 104, 0.5, PALE)
    bank(p, 965, 240, 0.68)
    bank(p, 1080, 240, 0.68)
    p.T(310, 392, p.t('通常の住宅ローンに申し込める', 'Regular home loans'), 27)
    p.T(310, 436, p.t('フラット35も対象', 'Flat 35 is open to you'), 25, GRAY, 'Medium')
    p.T(890, 392, p.t('一部の金融機関の、専用の審査', 'A few lenders, own screening'), 27)
    p.T(890, 436, p.t('フラット35は使えない', 'Flat 35 is not available'), 25, GRAY, 'Medium')


def loan_nenshu(p):
    """年収の下限を階段で見せる（高さは金額に比例しない）"""
    base = 440
    steps = ((100, 70, p.t('イオン銀行', 'AEON Bank')),
             (300, 140, p.t('東京スター銀行※\n交通銀行\n中国銀行', 'Tokyo Star Bank*\nBank of\nCommunications\nBank of China')),
             (400, 210, p.t('東京スター銀行\nスルガ銀行', 'Tokyo Star Bank\nSuruga Bank')),
             (1000, 290, p.t('プレスティア', 'SMBC Trust\nBank PRESTIA')))
    for i, (v, h, names) in enumerate(steps):
        x0 = 60 + i * 270
        p.R((x0, base - h, x0 + 270, base), r=3, fill=PALE if i % 2 == 0 else WHITE)
        p.T(x0 + 135, base - h - 34, p.t(f'{v:,}万円', f'¥{v / 100:g} million'), p.t(36, 32), GOLD)
        n = names.count('\n')
        size = p.t(25, 21)
        p.T(x0 + 135, base - h / 2 - n * size * 0.675, names, size)
    p.L([(40, base), (1160, base)])
    p.person(130, base - 134, 0.72, PALE)
    p.T(600, 484, p.t('※300万円は正社員で40歳以下の場合。中国銀行は Bank of China 東京支店。', '* ¥3 million applies to permanent employees aged 40 or under.'), 22, GRAY, 'Medium')


def loan_miru(p):
    """審査で見られる6つのこと"""
    items = p.t((('在留資格', '就労の制限・期間'), ('年収', '前年の額・平均'), ('勤続年数', '6か月〜3年'), ('年齢', '借入時と完済時'), ('日本語', '読み書き・説明の理解'), ('頭金', '価格の2〜3割')),
                (('Residence status', 'Work limits, period'), ('Income', 'Last year or average'), ('Time in your job', '6 months to 3 years'), ('Age', 'At start and at payoff'), ('Japanese', 'Reading, explanations'), ('Down payment', '20–30% of the price')))
    for i, (a, b) in enumerate(items):
        cx, cy = 210 + i % 3 * 390, 140 + i // 3 * 246
        p.R((cx - 180, cy - 112, cx + 180, cy + 116), w=2, r=12, c='#e6e2d8')
        y = cy - 38
        if i == 0:
            idcard(p, cx, y, 0.86, PALE)
        elif i == 1:
            p.paper(cx - 24, y, 84, 108)
            p.yen(cx + 36, y + 20, 34)
        elif i == 2:
            p.R((cx - 58, y - 24, cx + 58, y + 48), r=8, fill=PALE)
            p.L([(cx - 22, y - 26), (cx - 22, y - 46), (cx + 22, y - 46), (cx + 22, y - 26)])
            p.L([(cx - 56, y + 8), (cx + 56, y + 8)], 4)
            p.R((cx - 10, y - 2, cx + 10, y + 18), w=4, r=2)
        elif i == 3:
            p.R((cx - 56, y - 38, cx + 56, y + 50), r=8)
            p.L([(cx - 56, y - 10), (cx + 56, y - 10)])
            for dx in (-28, 28):
                p.L([(cx + dx, y - 50), (cx + dx, y - 26)])
            p.T(cx, y + 20, p.t('75歳', '75'), 32, GOLD)
        elif i == 4:
            bubble(p, cx - 66, y - 46, cx + 66, y + 30, cx - 34)
            p.T(cx, y - 9, 'あ A', 38, GOLD)
        else:
            home(p, cx - 34, y + 52, 0.68)
            p.yen(cx + 48, y + 16, 34)
        p.T(cx, cy + 42, a, 28)
        p.T(cx, cy + 84, b, p.t(23, 21), GRAY, 'Medium')


def loan_atamakin(p):
    """4,000万円の家の頭金。帯の長さは価格に比例"""
    p.T(60, 58, p.t('4,000万円の家を買うときの、頭金と借りる額', 'Down payment and loan for a ¥40 million home'), p.t(33, 30), anchor='lm')
    rows = ((20, p.t('イオン銀行・あすか信用組合', 'AEON Bank, Asuka Credit Union')), (25, p.t('交通銀行 東京支店', 'Bank of Communications')), (30, p.t('中国銀行 東京支店', 'Bank of China')))
    x0, x1 = 190, 1140
    for i, (r, name) in enumerate(rows):
        y = 118 + i * 130
        home(p, 106, y + 84, 0.62, PALE)
        p.T(x0, y + 4, name, 25, GRAY, 'Medium', 'lm')
        xm = x0 + (x1 - x0) * r / 100
        p.R((x0, y + 26, x1, y + 88), r=4)
        p.R((x0, y + 26, xm, y + 88), r=4, fill=GOLD, c=GOLD)
        down = 4000 * r // 100
        p.T((x0 + xm) / 2, y + 56, p.t(f'{down:,}万円', f'¥{down / 100:g}M'), p.t(29, 28), WHITE)
        p.T((xm + x1) / 2, y + 56, p.t(f'借りる額 {4000 - down:,}万円まで', f'Loan: up to ¥{(4000 - down) / 100:g} million'), 28)
    p.T(60, 494, p.t('このほかに、仲介手数料・登記・税金などの諸費用がかかります。', 'Brokerage fee, registration, taxes and other costs come on top.'), 22, GRAY, 'Medium', 'lm')


def loan_nenrei(p):
    """50歳で借りるときの、完済年齢の上限と借入期間"""
    y, X = 300, lambda a: 150 + (a - 50) * 34
    p.L([(60, y), (1140, y)], 6)
    p.person(X(50), y - 26, 1.0, PALE)
    p.C(X(50), y, 14, fill=GOLD, c=GOLD)
    p.T(X(50), y + 46, p.t('50歳で借りる', 'Borrow at 50'), 28)
    for a in range(51, 77):
        if a not in (65, 75):
            p.L([(X(a), y - (12 if a % 5 == 0 else 7)), (X(a), y + (12 if a % 5 == 0 else 7))], 3)
    for a, h, c in ((65, 150, NAVY), (75, 218, GOLD)):
        p.L([(X(a), y), (X(a), y - h)], 6, c)
        p.P([(X(a), y - h), (X(a) + 128, y - h), (X(a) + 112, y - h + 29), (X(a) + 128, y - h + 58), (X(a), y - h + 58)], PALE if c == GOLD else WHITE, c=c)
        p.T(X(a) + 57, y - h + 28, p.t(f'{a}歳', f'Age {a}'), 27, c)
        p.C(X(a), y, 14, fill=c, c=c)
        p.T(X(a), y + 46, p.t('完済', 'Paid off'), 28, c)
    for a, yy, c, s in ((65, 398, NAVY, p.t('最長 約15年', 'Up to about 15 years')), (75, 462, GOLD, p.t('最長 約25年', 'Up to about 25 years'))):
        p.L([(X(50), yy), (X(a), yy)], 5, c)
        for q, sgn in ((X(50), 1), (X(a), -1)):
            p.L([(q + sgn * 14, yy - 12), (q, yy), (q + sgn * 14, yy + 12)], 5, c)
        w = p.t(110, 165)
        m = (X(50) + X(a)) / 2
        p.d.rectangle([v * S for v in (m - w, yy - 22, m + w, yy + 22)], fill=CREAM)
        p.T(m, yy - 1, s, 29, c)


def loan_yachin(p):
    """家賃の総額から経費を引いて、不動産所得になる"""
    y = 200
    x = 200
    p.tower(x - 62, 90, x + 32, 300, PALE)
    p.yen(x + 56, 262, 46)
    x = 600
    for i, dx in enumerate((-48, 0, 48)):
        p.paper(x + dx, y - 14 + i * 14, 88, 122)
    p.C(x + 92, 262, 32, c=GOLD, fill=PALE)
    p.T(x + 92, 260, p.t('税', 'TAX'), p.t(32, 22), GOLD)
    p.yen(1000, y, 88)
    p.L([(382, y), (418, y)], 9, GOLD)
    for dy in (-11, 11):
        p.L([(796, y + dy), (836, y + dy)], 9, GOLD)
    for x, a, b, c in ((200, p.t('家賃の総額', 'Total rent'), p.t('年120万円', '¥1.2 million'), NAVY), (600, p.t('管理費・税金などの経費', 'Fees, taxes, expenses'), p.t('年70万円', '¥0.7 million'), NAVY),
                       (1000, p.t('不動産所得', 'Net rental income'), p.t('年50万円', '¥0.5 million'), GOLD)):
        p.T(x, 356, a, 28, c)
        p.T(x, 410, b, 38, c)
    p.T(600, 478, p.t('審査では、この50万円で見られる場合があります', 'A lender may count only this ¥0.5 million'), 26, GRAY, 'Medium')


def loan_eiju(p):
    """今借りる・許可を待つ、の比較"""
    # 天びん
    p.L([(600, 96), (600, 420)], 7)
    p.L([(530, 422), (670, 422)], 9)
    p.L([(300, 130), (900, 130)], 7)
    p.C(600, 122, 18, fill=PALE, c=GOLD)
    for x in (300, 900):
        p.L([(x, 130), (x - 110, 286)], 4)
        p.L([(x, 130), (x + 110, 286)], 4)
        p.L([(x - 130, 288), (x + 130, 288)], 8)
    home(p, 300, 284, 0.82, PALE)
    idcard(p, 900, 236, 0.78, PALE, GOLD)
    p.T(300, 336, p.t('今借りる', 'Borrow now'), 33)
    p.T(300, 388, p.t('早く住める\n候補は少なく、金利は高め', 'Move in sooner\nFewer lenders, higher rates'), 25, GRAY, 'Medium')
    p.T(900, 336, p.t('永住許可を待つ', 'Wait for residency'), 33, GOLD)
    p.T(900, 388, p.t('候補が増える\n年齢・価格・金利は変わる', 'More lenders\nAge, prices, rates may change'), 25, GRAY, 'Medium')


def loan_junbi(p):
    """先にそろえる6つのもの"""
    names = p.t(('在留カード', '源泉徴収票・\n課税証明書', '在職証明書', '預金の残高', '住民票・\n印鑑証明書', '借り入れの一覧'),
                ('Residence card', 'Income and\ntax certificates', 'Certificate of\nemployment', 'Bank balance', 'Residence and\nseal certificates', 'List of debts'))
    for i, n in enumerate(names):
        x, y = 200 + i % 3 * 400, 108 + i // 3 * 250
        if i == 0:
            idcard(p, x, y, 1.0, PALE)
        elif i == 1:
            p.paper(x + 18, y - 8, 92, 118)
            p.paper(x - 18, y + 6, 92, 118)
            p.yen(x + 46, y + 40, 28)
        elif i == 2:
            p.paper(x, y, 100, 128, 3)
            p.person(x + 58, y + 64, 0.6, PALE)
        elif i == 3:
            p.R((x - 72, y - 44, x + 72, y + 52), r=8, fill=PALE)
            p.L([(x, y - 42), (x, y + 50)], 4)
            for dy in (-16, 6, 28):
                p.L([(x + 16, y + dy), (x + 56, y + dy)], 4)
            p.T(x - 36, y + 3, '¥', 42, GOLD)
        elif i == 4:
            p.paper(x, y, 100, 128, 4)
            p.C(x + 40, y + 40, 26, fill=PALE, c=GOLD)
            p.T(x + 40, y + 39, p.t('印', 'OK'), p.t(27, 20), GOLD)
        else:
            p.R((x - 88, y - 14, x + 4, y + 30), r=10, fill=PALE)
            p.P([(x - 70, y - 14), (x - 54, y - 42), (x - 24, y - 42), (x - 8, y - 14)], PALE)
            for dx in (-64, -20):
                p.C(x + dx, y + 32, 14)
            p.R((x + 24, y - 32, x + 108, y + 26), r=8)
            p.L([(x + 26, y - 10), (x + 106, y - 10)], 10)
            p.L([(x + 38, y + 10), (x + 68, y + 10)], 4)
        p.T(x, y + (102 if '\n' not in n else 92), n, 27)


def loan_nagare(p):
    """条件の確認から引き渡しまで"""
    xs = [130 + i * 235 for i in range(5)]
    y = 210
    for a, b in zip(xs, xs[1:]):
        p.arrow(a + 98, b - 98, y)
    x = xs[0]  # 質問する
    p.person(x - 34, y + 78, 0.92)
    bubble(p, x - 10, y - 96, x + 74, y - 34, x + 6)
    p.T(x + 32, y - 66, '?', 40, GOLD)
    bank(p, xs[1], y + 4, 1.0, PALE)
    x = xs[2]  # 売買契約：特約の印
    p.paper(x - 6, y, 116, 152, 5)
    p.C(x + 48, y + 52, 32, fill=PALE, c=GOLD)
    p.L([(x + 33, y + 52), (x + 44, y + 64), (x + 64, y + 40)], 6, GOLD)
    x = xs[3]  # 本審査
    p.R((x - 58, y - 72, x + 58, y + 78), r=8)
    p.R((x - 24, y - 86, x + 24, y - 60), r=5, fill=PALE)
    for dy in (-28, 8, 44):
        p.L([(x - 40, y + dy), (x - 32, y + dy + 9), (x - 16, y + dy - 11)], 5, GOLD)
        p.L([(x + 2, y + dy), (x + 40, y + dy)], 4)
    x = xs[4]
    home(p, x, y + 78, 0.95, PALE)
    p.key(x - 36, y - 84)
    names = p.t(('条件を聞く', '事前審査', '売買契約\n（ローン特約）', '本審査・\nローン契約', '融資・\n引き渡し'),
                ('Ask about\nconditions', 'Pre-\nscreening', 'Sales contract\n(loan clause)', 'Full screening,\nloan contract', 'Loan paid,\nhandover'))
    for i, (x, t) in enumerate(zip(xs, names)):
        p.C(x, 338, 19, fill=GOLD, c=GOLD)
        p.T(x, 337, str(i + 1), 24, WHITE)
        p.T(x, 388, t, p.t(28, 25))


ILLUST = {KAWA: {'chikunen': kawa_chikunen, 'hiyou': kawa_hiyou, 'junen': kawa_junen, 'kakunin': kawa_kakunin, 'nagare': kawa_nagare},
          LOAN: {'sentaku': loan_sentaku, 'nenshu': loan_nenshu, 'miru': loan_miru, 'atamakin': loan_atamakin, 'nenrei': loan_nenrei,
                 'yachin': loan_yachin, 'eiju': loan_eiju, 'junbi': loan_junbi, 'nagare': loan_nagare}}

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
