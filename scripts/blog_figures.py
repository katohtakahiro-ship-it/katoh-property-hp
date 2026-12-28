"""ブログ記事の図解（1200×675）を cairo で描く。

既存の図解（kaigai-kara-shiharai-wise.png など）と同じ見た目：生成りの背景、紺の見出し、
白いカードに青またはゴールドの帯、左下に注記、右下に katohpm.com。
出力：public/images/blog/<name>.png（日本語）と <name>-en.png（英語）
使い方：python3 scripts/blog_figures.py [記事の slug]（省略時は全部）
cairocffi がない環境（Windows）では、同じ図形を Pillow で描く
"""
import csv
import sys
from pathlib import Path
try:
    import cairocffi as cairo
except (ImportError, OSError):
    cairo = None
    from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent.parent / 'public' / 'images' / 'blog'
W, H = 1200, 675
BG, NAVY, BLUE, GOLD = '#faf8f3', '#1a1a2e', '#4554a6', '#a8842d'
GRAY, LIGHT, LINE, WHITE = '#7d7c85', '#a4a3a7', '#e6e2d8', '#ffffff'
FONT = 'Noto Sans CJK JP'


def rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


NO_START = set('、。，．・）」』】〕！？ーぁぃぅぇぉっゃゅょァィゥェォッャュョ%)')
NO_END = set('（「『【〔(')


def ja_units(s):
    """日本語の折り返し単位：英数字の連なりはまとめ、行頭禁則・行末禁則の文字は前後にくっつける"""
    units = []
    for ch in s:
        if units and ((ch.isascii() and ch.isalnum() and units[-1][-1].isascii() and units[-1][-1].isalnum())
                      or ch in NO_START or units[-1][-1] in NO_END):
            units[-1] += ch
        else:
            units.append(ch)
    return units


class Fig:
    def __init__(self, lang):
        self.lang = lang
        self.surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
        self.c = cairo.Context(self.surf)
        self.rect(0, 0, W, H, BG)

    # --- 基本図形 ---
    def rect(self, x, y, w, h, fill=None, stroke=None, r=0, lw=1.5):
        c = self.c
        c.new_path()
        if r:
            c.arc(x + w - r, y + r, r, -1.5708, 0)
            c.arc(x + w - r, y + h - r, r, 0, 1.5708)
            c.arc(x + r, y + h - r, r, 1.5708, 3.1416)
            c.arc(x + r, y + r, r, 3.1416, 4.7124)
            c.close_path()
        else:
            c.rectangle(x, y, w, h)
        if fill:
            c.set_source_rgb(*rgb(fill))
            c.fill_preserve() if stroke else c.fill()
        if stroke:
            c.set_source_rgb(*rgb(stroke))
            c.set_line_width(lw)
            c.stroke()

    def line(self, pts, color=LINE, lw=1.5):
        c = self.c
        c.move_to(*pts[0])
        for p in pts[1:]:
            c.line_to(*p)
        c.set_source_rgb(*rgb(color))
        c.set_line_width(lw)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.stroke()

    def circle(self, x, y, r, fill):
        self.c.arc(x, y, r, 0, 6.2832)
        self.c.set_source_rgb(*rgb(fill))
        self.c.fill()

    # --- 文字 ---
    def font(self, size, bold=False):
        self.c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
        self.c.set_font_size(size)

    def width(self, s, size, bold=False):
        self.font(size, bold)
        return self.c.text_extents(s)[4]

    def text(self, x, y, s, size=20, color=NAVY, bold=False, align='left'):
        self.font(size, bold)
        w = self.c.text_extents(s)[4]
        if align == 'center':
            x -= w / 2
        elif align == 'right':
            x -= w
        self.c.move_to(x, y)
        self.c.set_source_rgb(*rgb(color))
        self.c.show_text(s)

    def wrap(self, s, size, maxw, bold=False):
        """日本語は文字単位、英語は単語単位で折り返す。'\n' は強制改行"""
        lines = []
        for para in s.split('\n'):
            units = para.split(' ') if self.lang == 'en' else ja_units(para)
            sep = ' ' if self.lang == 'en' else ''
            cur = ''
            for u in units:
                trial = (cur + sep + u) if cur else u
                if self.width(trial, size, bold) <= maxw:
                    cur = trial
                else:
                    if cur:
                        lines.append(cur)
                    cur = u
            lines.append(cur)
        return lines

    def para(self, x, y, s, size=18, maxw=200, color=NAVY, bold=False, align='left', lh=1.5):
        for i, ln in enumerate(self.wrap(s, size, maxw, bold)):
            self.text(x, y + i * size * lh, ln, size, color, bold, align)
        return y + len(self.wrap(s, size, maxw, bold)) * size * lh

    # --- 共通の枠 ---
    def header(self, title, sub=None):
        self.text(60, 78, title, 34, NAVY, bold=True)
        if sub:
            self.text(60, 120, sub, 19, GRAY)

    def footer(self, note):
        self.text(60, 645, note, 14, GRAY)
        self.text(W - 60, 645, 'katohpm.com', 15, GRAY, align='right')

    def card(self, x, y, w, h, bar=BLUE):
        self.rect(x, y, w, h, WHITE, LINE, r=6)
        self.rect(x, y, w, 6, bar)

    def save(self, name):
        path = OUT / (f'{name}.png' if self.lang == 'ja' else f'{name}-en.png')
        self.surf.write_to_png(str(path))
        return path

    # --- 記号 ---
    def check(self, x, y, color=BLUE):
        self.line([(x - 11, y), (x - 3, y + 8), (x + 12, y - 9)], color, 4)

    def cross(self, x, y):
        self.line([(x - 8, y - 8), (x + 8, y + 8)], LIGHT, 3.5)
        self.line([(x - 8, y + 8), (x + 8, y - 8)], LIGHT, 3.5)

    def dash(self, x, y):
        self.line([(x - 9, y), (x + 9, y)], LIGHT, 3.5)


if cairo is None:
    _CairoFig = Fig

    class Fig(_CairoFig):
        """Pillow 版。3倍で描いて縮小する"""
        K = 3
        _fonts = {}

        def __init__(self, lang):
            self.lang = lang
            self.img = Image.new('RGB', (W * self.K, H * self.K), BG)
            self.d = ImageDraw.Draw(self.img)

        def rect(self, x, y, w, h, fill=None, stroke=None, r=0, lw=1.5):
            k = self.K
            self.d.rounded_rectangle((x * k, y * k, (x + w) * k, (y + h) * k), radius=r * k, fill=fill,
                                     outline=stroke, width=round(lw * k) if stroke else 0)

        def line(self, pts, color=LINE, lw=1.5):
            k, hw = self.K, lw * self.K / 2
            pts = [(x * k, y * k) for x, y in pts]
            self.d.line(pts, fill=color, width=round(lw * k), joint='curve')
            for x, y in pts:
                self.d.ellipse((x - hw, y - hw, x + hw, y + hw), fill=color)

        def circle(self, x, y, r, fill):
            k = self.K
            self.d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=fill)

        def font(self, size, bold=False):
            key = (size, bold)
            if key not in self._fonts:
                f = ImageFont.truetype('C:/Windows/Fonts/NotoSansJP-VF.ttf', size * self.K)
                f.set_variation_by_axes([700 if bold else 400])
                self._fonts[key] = f
            return self._fonts[key]

        def width(self, s, size, bold=False):
            return self.font(size, bold).getlength(s) / self.K

        def text(self, x, y, s, size=20, color=NAVY, bold=False, align='left'):
            anchor = {'left': 'ls', 'center': 'ms', 'right': 'rs'}[align]
            self.d.text((x * self.K, y * self.K), s, font=self.font(size, bold), fill=color, anchor=anchor)

        def save(self, name):
            path = OUT / (f'{name}.png' if self.lang == 'ja' else f'{name}-en.png')
            self.img.resize((W, H), Image.LANCZOS).save(path, optimize=True)
            return path


# ======================= kaitori-chukai-chigai =======================

def kaitori_uchiwake(lang='ja'):
    """買取価格の決まり方（計算例）"""
    ja = lang == 'ja'
    f = Fig(lang)
    f.header('買取価格は、再販売する価格から引き算で決まる' if ja else 'A buyout price is the resale price minus costs and profit',
             '仕組みを示すための計算例です。実際の金額は物件によって変わります。' if ja
             else 'An example to show how it works. Actual amounts depend on the property.')
    x0, scale = 330, 700 / 5200
    names = (('再販売する価格', 'リフォーム費用', '税金・登記・販売の費用', '会社の利益', '買取価格') if ja
             else ('Resale price', 'Renovation', 'Taxes, fees, selling costs', "Company's profit", 'Buyout price'))
    labels = (('5,200万円', '−500万円', '−250万円', '−450万円', '4,000万円') if ja
              else ('¥52,000,000', '−¥5,000,000', '−¥2,500,000', '−¥4,500,000', '¥40,000,000'))
    bars = ((0, 5200, NAVY), (4700, 500, LIGHT), (4450, 250, LIGHT), (4000, 450, BLUE), (0, 4000, GOLD))
    f.rect(60, 150, W - 120, 450, WHITE, LINE, r=6)
    for i, (name, label, (start, v, col)) in enumerate(zip(names, labels, bars)):
        y = 172 + i * 84
        ends = i in (0, 4)
        f.text(88, y + 43, name, 21 if ja else 18, NAVY, ends)
        f.rect(x0 + start * scale, y + 12, v * scale, 46, col, r=3)
        if ends:
            f.text(x0 + 20, y + 44, label, 25, WHITE, True)
        else:
            f.text(x0 + start * scale - 16, y + 44, label, 22, NAVY, True, 'right')
        if i < 4:
            xe = x0 + (5200 if i == 0 else start) * scale
            f.line([(xe, y + 58), (xe, y + 96)], LIGHT, 1.5)
    f.footer('税金・登記・販売の費用には、持っている間の管理費や借入れの利息なども含みます。' if ja
             else 'Taxes, fees and selling costs include management fees and loan interest while the company holds the property.')
    return f.save('kaitori-chukai-chigai-uchiwake')


def kaitori_tedori(lang='ja'):
    """買取と仲介の手取り（計算例）"""
    ja = lang == 'ja'
    f = Fig(lang)
    if ja:
        f.header('売却価格から手数料を引いた、手取りで比べる', '買取4,000万円、仲介での成約4,600万円とした計算例です。')
        lp, ln = '売却価格', '手取り'
        cards = [('買取', BLUE, '4,000万円', '仲介手数料', 'なし', '4,000万円', 4000),
                 ('仲介（当社に依頼）', GOLD, '4,600万円', '仲介手数料（税込）', '79.2万円', '4,520.8万円', 4520.8)]
    else:
        f.header('Compare what you keep after the fee', 'An example with a buyout at ¥40 million and a brokered sale at ¥46 million.')
        lp, ln = 'Sale price', 'You keep'
        cards = [('Direct buyout', BLUE, '¥40,000,000', 'Brokerage fee', 'None', '¥40,000,000', 4000),
                 ('Through a broker (us)', GOLD, '¥46,000,000', 'Brokerage fee (incl. tax)', '¥792,000', '¥45,208,000', 4520.8)]
    for k, (title, col, price, fl, fee, net, v) in enumerate(cards):
        x, w = 60 + k * 550, 530
        f.card(x, 150, w, 345, col)
        f.text(x + 28, 200, title, 25, NAVY, True)
        for j, (a, b) in enumerate(((lp, price), (fl, fee))):
            y = 246 + j * 44
            f.text(x + 28, y, a, 19, GRAY)
            f.text(x + w - 28, y, b, 21, NAVY, True, 'right')
        f.line([(x + 28, 312), (x + w - 28, 312)])
        f.text(x + 28, 366, ln, 21, NAVY, True)
        f.text(x + w - 28, 374, net, 40, col, True, 'right')
        f.rect(x + 28, 412, (w - 56) * v / 4600, 46, col, r=3)
    f.rect(60, 515, W - 120, 80, NAVY, r=6)
    f.text(W / 2, 565, 'この例では、仲介のほうが手取りが約520万円多い' if ja
           else 'In this example, you keep about ¥5.2 million more with a broker', 26, WHITE, True, 'center')
    f.footer('当社の手数料は成約価格の1.5%＋3万円（税別）。当社サイト・ご紹介からの新規のご相談が対象。800万円以下は対象外。売却価格は仮の数字。' if ja
             else 'Our fee: 1.5% + ¥30,000, plus tax, for new inquiries via our website or a referral. Not for prices of ¥8 million or less.')
    return f.save('kaitori-chukai-chigai-tedori')


# ======================= tochi-satei =======================

def tochi_rows(kind):
    with open(OUT.parents[2] / 'data' / 'tochi_satei.csv', encoding='utf-8') as fh:
        return [(r['項目'], float(r['中央値'])) for r in csv.DictReader(fh) if r['区分'] == kind]


def tochi_souba(lang='ja'):
    """一都3県の主要都市の、住宅地の㎡単価（data/tochi_satei.csv）"""
    f = Fig(lang)
    ja = lang == 'ja'
    f.header('一都3県の主要都市で、土地は1㎡いくらか' if ja else 'What land sells for per m² in Greater Tokyo',
             '住宅地の㎡単価の中央値です。' if ja else 'Median price per square meter of residential land.')
    en = {'東京23区': ["Tokyo's 23", 'wards'], '川崎市': ['Kawasaki'], '横浜市': ['Yokohama'], 'さいたま市': ['Saitama City']}
    rows = tochi_rows('都市別_万円/m2')
    vmax = max(v for _, v in rows)
    for i, (name, v) in enumerate(rows):
        y = 155 + i * 91
        f.rect(60, y, W - 120, 80, WHITE, LINE, r=6)
        names = ['千葉市・市川市', '船橋市・習志野市', '浦安市'] if name.startswith('千葉市') else [name]
        if not ja:
            names = en.get(name, ['Chiba, Ichikawa,', 'Funabashi,', 'Narashino, Urayasu'])
        size, step = {1: (22, 0), 2: (20, 25), 3: (15, 21)}[len(names)]
        for j, t in enumerate(names):
            f.text(88, y + 40 + size * 0.36 + (j - (len(names) - 1) / 2) * step, t, size, NAVY, True)
        bw = 660 * v / vmax
        f.rect(245, y + 22, bw, 36, BLUE if i else GOLD, r=3)
        f.text(245 + bw + 16, y + 49, f'{v:.1f}万円' if ja else f'¥{round(v * 10) * 1000:,}', 24, NAVY, True)
    f.footer('住居系の用途地域、50〜300㎡、前面道路4m以上、2024年7月〜2026年6月の取引。国土交通省「不動産情報ライブラリ」の取引価格情報を当社で集計。' if ja else
             'Residential zones, plots of 50–300 m², front road 4 m or wider, July 2024 to June 2026. Our calculation from MLIT transaction data.')
    return f.save('tochi-satei-souba')


def tochi_jouken(lang='ja'):
    """土地の形と前面道路の幅による㎡単価の違い（同じ市区町村の整形地＝100）"""
    f = Fig(lang)
    ja = lang == 'ja'
    f.header('土地の形と道路の幅で、㎡単価はどう変わるか' if ja else 'How shape and road width affect the price per m²',
             '同じ市区町村の、整った形で道路4m以上の土地を100としたときの中央値です。' if ja else
             'Medians, with regular plots on a road 4 m or wider in the same municipality set at 100.')
    label = {'整形': '整った形', '袋地等': '奥まった土地（袋地など）'} if ja else {
        '整形': 'Regular', '台形': 'Trapezoid', '不整形': 'Irregular', '袋地等': 'Set back from the road (landlocked, etc.)',
        '4m未満': 'Under 4 m', '4m以上6m未満': '4 m to under 6 m', '6m以上': '6 m or wider'}
    for k, (kind, title, col) in enumerate((('土地の形（道路4m以上）', '土地の形' if ja else 'Shape of the plot', BLUE),
                                           ('道路の幅（整形地）', '前面道路の幅' if ja else 'Width of the front road', GOLD))):
        x, w = 60 + k * 550, 530
        f.card(x, 155, w, 445, col)
        f.text(x + 28, 203, title, 24, NAVY, True)
        for i, (name, v) in enumerate(tochi_rows(kind)):
            y = 240 + i * 88
            f.text(x + 28, y + 18, label.get(name, name), 18, NAVY)
            bw = 380 * v / 1.05
            f.rect(x + 28, y + 30, bw, 32, col, r=3)
            f.text(x + 28 + bw + 14, y + 55, f'{v * 100:.0f}', 25, NAVY, True)
    f.footer('一都3県の住居系の用途地域、50〜300㎡、2024年7月〜2026年6月。駅距離などの違いは残る。国土交通省「不動産情報ライブラリ」を当社で集計。' if ja else
             'Tokyo, Kanagawa, Chiba, Saitama; residential zones, 50–300 m², July 2024 to June 2026. Station distance not adjusted. MLIT data.')
    return f.save('tochi-satei-jouken')


# ======================= souzoku-jikka-baikyaku =======================

def jikka_kigen(lang='ja'):
    """相続登記の期限"""
    f = Fig(lang)
    ja = lang == 'ja'
    f.header('相続登記の期限は、相続を知った時期で決まる' if ja else 'Your deadline depends on when you learned of the inheritance',
             '法改正により、相続登記は2024年4月1日から義務になりました。' if ja else 'Registering inherited property has been mandatory in Japan since April 1, 2024.')
    x0, x1 = 330, 1090
    X = lambda t: x0 + (x1 - x0) * (t - 2023.2) / (2029 - 2023.2)
    rows = [('2024年4月1日より前に', '知った場合', 2024.25, 2027.25, '2024年4月1日（施行）', '2027年3月31日', GOLD),
            ('2024年4月1日以後に', '知った場合', 2025.69, 2028.69, '2025年9月10日に知った', '2028年9月10日', BLUE)] if ja else [
            ('Learned before', 'April 1, 2024', 2024.25, 2027.25, 'April 1, 2024 (law starts)', 'March 31, 2027', GOLD),
            ('Learned on or after', 'April 1, 2024', 2025.69, 2028.69, 'Learned Sept 10, 2025', 'Sept 10, 2028', BLUE)]
    for i, (a, b, s0, e, sl, el, col) in enumerate(rows):
        y0 = 150 + i * 178
        y = y0 + 88
        f.rect(60, y0, W - 120, 162, WHITE, LINE, r=6)
        f.rect(60, y0, 6, 162, col)
        f.text(88, y0 + 78, a, 20, NAVY, True)
        f.text(88, y0 + 108, b, 20, NAVY, True)
        f.line([(X(2023.4), y), (X(2028.95), y)], LINE, 4)
        f.line([(X(s0), y), (X(e), y)], col, 12)
        for t in (s0, e):
            f.circle(X(t), y, 13, col)
            f.circle(X(t), y, 5, WHITE)
        f.text(X(s0), y - 30, sl, 17, NAVY, False, 'center')
        f.text(X(e), y - 30, el, 21, col, True, 'center')
        f.text((X(s0) + X(e)) / 2, y + 42, '3年' if ja else '3 years', 22, col, True, 'center')
    f.rect(60, 510, W - 120, 82, NAVY, r=6)
    f.text(W / 2, 560, '正当な理由なく期限を過ぎると、10万円以下の過料の対象' if ja else
           'Missing it without a valid reason: a civil fine of up to ¥100,000', 25, WHITE, True, 'center')
    f.footer('「知った」は、不動産を相続で取得したことを知った日。法務省「相続登記の申請義務化に関するQ&A」をもとに作成。' if ja else
             '"Learned" means the day you learned you had inherited the property. Based on the Ministry of Justice Q&A.')
    return f.save('souzoku-jikka-baikyaku-kigen')


def jikka_souba(lang='ja'):
    """一都3県の主要都市の、戸建ての成約価格（data/jikka_souba.csv）"""
    f = Fig(lang)
    ja = lang == 'ja'
    f.header('一都3県の主要都市で、戸建てはいくらで売れているか' if ja else 'What houses sell for in Greater Tokyo',
             '成約価格の中央値です。建てた時期で分けています。' if ja else 'Median closed prices, by when the house was built.')
    with open(OUT.parents[2] / 'data' / 'jikka_souba.csv', encoding='utf-8') as fh:
        d = {(r['都市'], r['種類']): int(r['価格中央値_万円']) for r in csv.DictReader(fh)}
    kinds = [('戸建て（2000年以前）', '2000年以前に建てた家' if ja else 'Built in 2000 or earlier', GOLD),
             ('戸建て（2001〜2015年）', '2001〜2015年に建てた家' if ja else 'Built 2001–2015', BLUE)]
    lx = 60
    for _, lab, col in kinds:
        f.rect(lx, 145, 18, 18, col)
        f.text(lx + 27, 161, lab, 17, NAVY)
        lx += 60 + f.width(lab, 17)
    # データの都市名: 図での表記（行ごと）
    cities = {'東京23区': ("Tokyo's 23", 'wards'), '川崎市': ('Kawasaki',), '横浜市': ('Yokohama',), 'さいたま市': ('Saitama City',),
              '千葉市・市川市・船橋市・習志野市・浦安市': ('Chiba, Ichikawa,', 'Funabashi,', 'Narashino, Urayasu')}
    if ja:
        cities = {k: (k,) for k in cities}
        cities['千葉市・市川市・船橋市・習志野市・浦安市'] = ('千葉市・市川市', '船橋市・習志野市', '浦安市')
    vmax = max(d[p, kinds[1][0]] for p in cities)
    for i, (p, names) in enumerate(cities.items()):
        y = 180 + i * 85
        f.rect(60, y, W - 120, 76, WHITE, LINE, r=6)
        size, step = {1: (22, 0), 2: (20, 25), 3: (15, 21)}[len(names)]
        for j, t in enumerate(names):
            f.text(88, y + 38 + size * 0.36 + (j - (len(names) - 1) / 2) * step, t, size, NAVY, True)
        for j, (kind, _, col) in enumerate(kinds):
            v = d[p, kind]
            by, bw = y + 10 + j * 30, 620 * v / vmax
            f.rect(245, by, bw, 25, col, r=3)
            f.text(245 + bw + 14, by + 20, f'{v:,}万円' if ja else f'¥{v / 100:g} million', 19, NAVY, True)
    f.footer('敷地50〜300㎡・前面道路4m以上、2024年7月〜2026年6月の取引。国土交通省「不動産情報ライブラリ」の成約価格情報を当社で集計。' if ja else
             'Plots of 50–300 m², front road 4 m or wider, July 2024 to June 2026. Our calculation from MLIT closed price data.')
    return f.save('souzoku-jikka-baikyaku-souba')


# ======================= souzokuzei-fudosan-5nen =======================

def souzoku_hikaku(lang):
    """1億円を現金・取得5年以内・5年超の賃貸住宅で持つ場合の相続税評価額"""
    land, bldg = 6000, 4000  # 万円
    within = (land + bldg - bldg * 0.022 * 3) * 0.8
    after = land * 0.8 * (1 - 0.6 * 0.3) + bldg * 0.6 * 0.7
    f = Fig(lang)
    if lang == 'ja':
        f.header('賃貸住宅の相続税評価額は、取得から5年で変わる', '1億円を現金で持つ場合と、賃貸住宅（土地6,000万円・建物4,000万円）にした場合の試算です。')
        rows = [('現金のまま', '金額どおりに評価', land + bldg, '1億円', LIGHT),
                ('取得から5年以内', '取得価額をもとに80%', within, f'約{within:,.0f}万円', BLUE),
                ('取得から5年超', '路線価などをもとに計算', after, f'約{after:,.0f}万円', GOLD)]
        note = '2027年1月以後の相続。5年以内は取得3年後で計算。地価は一定、満室、借地権割合60%、建物の固定資産税評価額は価格の60%と仮定。'
    else:
        f.header('The taxable value of rental property changes after five years', 'Example: ¥100 million held as cash, or as a rental building (land ¥60 million, building ¥40 million).')
        rows = [('Cash', 'Valued at face value', land + bldg, '¥100 million', LIGHT),
                ('Within five years', '80%, from purchase cost', within, f'About ¥{within / 100:.2f} million', BLUE),
                ('After five years', 'From road land prices, etc.', after, f'About ¥{after / 100:.2f} million', GOLD)]
        note = 'From January 2027. "Within five years" is at year 3. Assumes flat land prices, full occupancy and a 60% leasehold ratio.'
    for i, (a, b, v, lab, col) in enumerate(rows):
        y = 155 + i * 150
        f.rect(60, y, W - 120, 134, WHITE, LINE, r=6)
        f.rect(60, y, 6, 134, col)
        f.text(92, y + 62, a, 23, NAVY, True)
        f.text(92, y + 94, b, 16, GRAY)
        bw = 560 * v / (land + bldg)
        f.rect(350, y + 40, bw, 54, col, r=4)
        f.text(350 + bw + 18, y + 77, lab, 27, NAVY, True)
    f.footer(note)
    return f.save('souzokuzei-fudosan-5nen-hikaku')


def souzoku_kazoekata(lang):
    """5年は引き渡しの日から数える（時間軸）"""
    f = Fig(lang)
    T = {
        'ja': dict(
            title='5年は、契約の日ではなく引き渡しの日から数える', sub='賃貸不動産を2027年6月に引き渡しで買った場合の例です。',
            pts=[('売買契約', '2027年4月'), ('引き渡し', '2027年6月'), ('5年', '2032年6月')], skip='数えない',
            within=('5年以内', '原則は時価。条件を満たせば80%'), after=('5年を過ぎた後', '路線価などで評価'),
            box='物件探し・契約・融資の期間も見込んで、早めに始める',
            note='2027年1月以後の相続・贈与。5年を過ぎた後も、個別の事情により別の評価になることがあります。'),
        'en': dict(
            title='The five years run from the handover, not the contract', sub='Example: a rental property handed over in June 2027.',
            pts=[('Contract', 'April 2027'), ('Handover', 'June 2027'), ('Five years', 'June 2032')], skip='Not counted',
            within=('Within five years', 'Market value, or 80% if the conditions are met'), after=('After five years', 'From road land prices, etc.'),
            box='Allow time for the search, the contract and the loan',
            note='Inheritances and gifts from January 2027. Even after five years, individual cases can be valued differently.'),
    }[lang]
    f.header(T['title'], T['sub'])
    f.rect(60, 155, W - 120, 300, WHITE, LINE, r=6)
    y, xk, xh, x5, xe = 300, 130, 290, 830, 1090
    f.line([(xk, y), (xh, y)], LIGHT, 5)
    f.line([(xh, y), (x5, y)], BLUE, 14)
    f.line([(x5, y), (xe, y)], GOLD, 14)
    for x, (a, b), col in zip((xk, xh, x5), T['pts'], (LIGHT, BLUE, GOLD)):
        f.circle(x, y, 15, col)
        f.circle(x, y, 6, WHITE)
        f.text(x, y - 66, a, 21, NAVY, True, 'center')
        f.text(x, y - 38, b, 17, GRAY, False, 'center')
    f.text(xk, y + 48, T['skip'], 17, GRAY, False, 'center')
    f.text((xh + x5) / 2, y + 60, T['within'][0], 24, BLUE, True, 'center')
    f.text((xh + x5) / 2, y + 94, T['within'][1], 18, NAVY, False, 'center')
    f.text((x5 + xe) / 2, y + 60, T['after'][0], 24, GOLD, True, 'center')
    f.text((x5 + xe) / 2, y + 94, T['after'][1], 18, NAVY, False, 'center')
    f.rect(60, 485, W - 120, 100, NAVY, r=6)
    f.text(W / 2, 545, T['box'], 26, WHITE, True, 'center')
    f.footer(T['note'])
    return f.save('souzokuzei-fudosan-5nen-kazoekata')


def souzoku_mochikata(lang):
    """不動産の持ち方ごとの、新しい評価方法の扱い"""
    f = Fig(lang)
    if lang == 'ja':
        f.header('持ち方で変わる、相続税の評価のしかた', '2027年1月1日以後の相続・贈与での、原則的な扱いです。')
        rows = [('自宅', '人に貸していない家', '対象外', '路線価などで評価', LIGHT),
                ('賃貸不動産（個人）', '貸家・賃貸マンションなど', '5年以内が対象', '5年を過ぎれば路線価などで評価', BLUE),
                ('不動産小口化商品', '任意組合型・信託受益権など', 'いつ買っても対象', '5年を過ぎても原則は時価', GOLD),
                ('法人で持つ不動産', '相続するのは株式や出資持分', '直接は対象外', '株価の計算に別の「3年以内」のルール', LIGHT)]
        note = '例外や条件は本文をご覧ください。2026年12月時点の国税庁の通達にもとづきます。'
    else:
        f.header('How you hold the property changes how it is valued', 'General treatment for inheritances and gifts on or after January 1, 2027.')
        rows = [('Your own home', 'Not rented out', 'Not covered', 'From road land prices, etc.', LIGHT),
                ('Rental property', 'Owned by an individual', 'Within five years', 'Then from road land prices, etc.', BLUE),
                ('Fractional products', 'Partnership type, trust interests', 'Whenever bought', 'Market value, even after five years', GOLD),
                ('Held by a company', 'Your family inherits the shares', 'Not directly', 'A separate three-year rule for shares', LIGHT)]
        note = 'See the article for exceptions and conditions. Based on the National Tax Agency circular of December 2026.'
    for i, (a, b, c, d, col) in enumerate(rows):
        y = 148 + i * 117
        f.rect(60, y, W - 120, 103, WHITE, LINE, r=6)
        f.rect(60, y, 6, 103, col)
        f.text(92, y + 47, a, 23, NAVY, True)
        f.text(92, y + 77, b, 16, GRAY)
        hot = col != LIGHT
        f.rect(440, y + 25, 230, 53, col if hot else BG, None if hot else LINE, r=6)
        f.text(555, y + 59, c, 21, WHITE if hot else NAVY, True, 'center')
        f.text(705, y + 59, d, 20, NAVY)
    f.footer(note)
    return f.save('souzokuzei-fudosan-5nen-mochikata')


# ======================= kaigai-kara-baikyaku =======================

def baikyaku_seisan(lang):
    """源泉徴収された額と実際の税額を、翌年の確定申告で精算する例（日英で例が違う）"""
    f = Fig(lang)
    T = {
        'ja': dict(
            title='源泉徴収された税金は、翌年の確定申告で精算する',
            sub='相続した実家を4,000万円で不動産会社に売った場合の例です。',
            top=[('売却の代金', '4,000万円'), ('買主が源泉徴収（10.21%）', '408.4万円'), ('決済で受け取る額', '3,591.6万円')],
            head='翌年の確定申告での精算',
            cards=[('空き家の特別控除を使わない', '税額 約559万円', '約151万円を納める'),
                   ('空き家の特別控除を使える', '税額 約100万円', '約309万円が戻る')],
            note='買った値段が分からず代金の5%とし、費用150万円、所有5年超、売主1人で計算。仲介手数料などは別に支払います。'),
        'en': dict(
            title='The withheld tax is settled in your tax return',
            sub='Example: a flat sold to a company for ¥50 million, with a gain of ¥12 million.',
            top=[('Sale price', '¥50,000,000'), ('Withheld by buyer (10.21%)', '¥5,105,000'), ('Paid to you at closing', '¥44,895,000')],
            head='Settled in the following year',
            cards=[('Owned more than five years', 'Tax ¥1,837,800', 'Refund ¥3,267,200'),
                   ('Owned five years or less', 'Tax ¥3,675,600', 'Refund ¥1,429,400')],
            note='One seller, no special deductions. Brokerage and other selling costs are paid separately.'),
    }[lang]
    f.header(T['title'], T['sub'])
    cw, gap, y, h = 316, 66, 155, 130
    for i, (a, b) in enumerate(T['top']):
        x = 60 + i * (cw + gap)
        f.card(x, y, cw, h, GOLD if i == 1 else BLUE)
        f.text(x + cw / 2, y + 46, a, 18, GRAY, False, 'center')
        f.text(x + cw / 2, y + 95, b, 32, GOLD if i == 1 else NAVY, True, 'center')
        if i < 2:
            cx, cy = x + cw + gap / 2, y + h / 2
            f.line([(cx - 13, cy), (cx + 13, cy)], NAVY, 3.5)
            if i == 1:
                f.rect(cx - 16, cy - 4, 32, 8, BG)
                f.line([(cx - 13, cy - 6), (cx + 13, cy - 6)], NAVY, 3.5)
                f.line([(cx - 13, cy + 6), (cx + 13, cy + 6)], NAVY, 3.5)
    f.text(60, 345, T['head'], 22, NAVY, True)
    cw, gap, y, h = 527, 26, 368, 220
    for i, (a, tax, res) in enumerate(T['cards']):
        x = 60 + i * (cw + gap)
        f.rect(x, y, cw, h, WHITE, LINE, r=6)
        f.text(x + cw / 2, y + 46, a, 21, NAVY, True, 'center')
        f.text(x + cw / 2, y + 88, tax, 19, GRAY, False, 'center')
        hot = lang == 'en' or i == 1
        f.rect(x + 40, y + 118, cw - 80, 74, BLUE if hot else NAVY, r=6)
        f.text(x + cw / 2, y + 166, res, 29, WHITE, True, 'center')
    f.footer(T['note'])
    return f.save('kaigai-kara-baikyaku-seisan')


# ======================= kaigai-zaiju-touki-shorui =======================

def touki_hayami(lang):
    """買う・売る・相続するごとに、海外在住者が用意する書類の早見表"""
    f = Fig(lang)
    T = {
        'ja': dict(
            title='海外在住の日本人が、登記で用意する書類',
            sub='手続きによって、必要な書類が違います。',
            cols=['買う', '売る', '相続する'],
            rows=[('署名証明', '印鑑証明書の代わり', [(0, '通常は不要', 'ローンを使うなら必要'), (2, '必要', ''), (1, '場合により必要', '遺産分割協議書を作るとき')]),
                  ('在留証明', '住民票の代わり', [(2, '必要', ''), (1, '場合により必要', '登記の住所が古いとき'), (2, '必要', '不動産を取得する人')]),
                  ('国内連絡先', '承諾書と印鑑証明書', [(2, '必要', ''), (1, '場合により必要', '登記の住所が古いとき'), (2, '必要', '不動産を取得する人')])],
            note='このほかに司法書士への委任状などを使います。必要な書類は、登記を担当する司法書士にご確認ください。'),
        'en': dict(
            title='Registration documents for owners living abroad',
            sub='For foreign nationals. What you need depends on the transaction.',
            cols=['Buying', 'Selling', 'Inheriting'],
            rows=[('Address proof', 'Certificate or statement', [(2, 'Needed', ''), (1, 'Sometimes', 'If your address changed'), (2, 'Needed', 'If you take the property')]),
                  ('Certified signature', 'By a notary', [(0, 'Usually not needed', 'Needed with a mortgage'), (2, 'Needed', ''), (1, 'Sometimes', 'For a division agreement')]),
                  ('Contact person', 'Letter of consent', [(2, 'Needed', ''), (1, 'Sometimes', 'If your address changed'), (2, 'Needed', 'If you take the property')])],
            note='A power of attorney and other documents are also used. Please confirm with your judicial scrivener.'),
    }[lang]
    f.header(T['title'], T['sub'])
    x0, w0, cw, gap = 60, 270, 258, 12
    top, hh, rh = 150, 50, 122
    xs = [x0 + w0 + gap + i * (cw + gap) for i in range(3)]
    for x, c in zip(xs, T['cols']):
        f.rect(x, top, cw, hh, NAVY, r=6)
        f.text(x + cw / 2, top + 33, c, 21, WHITE, True, 'center')
    for r, (name, what, cells) in enumerate(T['rows']):
        y = top + hh + gap + r * (rh + gap)
        f.rect(x0, y, w0, rh, WHITE, LINE, r=6)
        f.text(x0 + 24, y + 56, name, 24 if lang == 'ja' else 21, NAVY, True)
        f.text(x0 + 24, y + 88, what, 16, GRAY)
        for x, (lv, a, b) in zip(xs, cells):
            fill = {2: BLUE, 1: WHITE, 0: BG}[lv]
            f.rect(x, y, cw, rh, fill, BLUE if lv else LINE, r=6)
            f.text(x + cw / 2, y + (56 if b else 70), a, 22 if lang == 'ja' else 21,
                   {2: WHITE, 1: BLUE, 0: GRAY}[lv], True, 'center')
            if b:
                f.text(x + cw / 2, y + 88, b, 16, WHITE if lv == 2 else GRAY, False, 'center')
    f.footer(T['note'])
    return f.save('kaigai-zaiju-touki-shorui-hayami')


def _doc(f, x, y, w, h, col, sign=True, head=None):
    """書類の絵。sign=True なら下に署名の線を入れる"""
    f.rect(x, y, w, h, WHITE, col, r=5, lw=3)
    top = y + 30
    if head:
        f.text(x + w / 2, y + 36, head, 17, col, True, 'center')
        top = y + 58
    for i in range(3):
        f.line([(x + 20, top + i * 18), (x + w - 20 - (30 if i == 2 else 0), top + i * 18)], LINE, 4)
    if sign:
        b = y + h - 24
        f.line([(x + 20, b), (x + w - 20, b)], GRAY, 1.5)
        pts = [(0, -3), (10, -26), (19, -3), (30, -20), (39, -3), (50, -16), (60, -5), (78, -10)]
        f.line([(x + 26 + a, b + c) for a, c in pts], NAVY, 2.5)


def _passport(f, x, y, w, h):
    f.rect(x, y, w, h, NAVY, r=6)
    f.circle(x + w / 2, y + h * 0.42, 25, GOLD)
    f.circle(x + w / 2, y + h * 0.42, 21, NAVY)
    f.line([(x + w / 2 - 22, y + h * 0.42), (x + w / 2 + 22, y + h * 0.42)], GOLD, 2)
    f.line([(x + w / 2, y + h * 0.42 - 22), (x + w / 2, y + h * 0.42 + 22)], GOLD, 2)
    f.line([(x + 26, y + h - 28), (x + w - 26, y + h - 28)], GOLD, 3)


def touki_keishiki(lang):
    """日本語：署名証明の2つの形式。英語：住所を証明する2つの方法"""
    f = Fig(lang)
    T = {
        'ja': dict(
            title='署名証明には、2つの形式がある',
            sub='どちらを使うかは、予約の前に司法書士へ確認します。',
            heads=['貼付型', '単独型'],
            lines=[('委任状などに領事の前で署名し、', '証明書とつづり合わせて割り印'), ('在外公館の用紙に署名し、', 'その署名を証明')],
            tags=['登記で求められることが多い', '提出先が認める場合に使う'],
            note='書類には先に署名せず、署名していない状態で窓口へ持って行きます。'),
        'en': dict(
            title='Two ways to prove your address',
            sub='For foreign nationals living abroad who become registered owners. Use one of the two.',
            heads=['Government certificate', 'Sworn statement'],
            lines=[('An address certificate issued by', 'your home or resident country'), ('Your name and address, certified', 'by a notary, plus a passport copy')],
            tags=['One document', 'Two documents together'],
            note='A Japanese translation is needed for documents in a foreign language.'),
    }[lang]
    f.header(T['title'], T['sub'])
    cw, gap, y, h = 527, 26, 150, 440
    for i in range(2):
        x = 60 + i * (cw + gap)
        cx, col = x + cw / 2, (BLUE, GOLD)[i]
        f.card(x, y, cw, h, col)
        f.text(cx, y + 54, T['heads'][i], 27, NAVY, True, 'center')
        dy = y + 84
        if lang == 'ja' and i == 0:
            _doc(f, cx - 172, dy, 165, 185, col, True, '委任状など')
            _doc(f, cx + 7, dy, 165, 185, col, False, '証明書')
            f.circle(cx, dy + 92, 28, '#b5473c')
            f.circle(cx, dy + 92, 24, WHITE)
            f.text(cx, dy + 99, '割印', 18, '#b5473c', True, 'center')
        elif lang == 'ja':
            _doc(f, cx - 82, dy, 165, 185, col, True, '証明書')
        elif i == 0:
            _doc(f, cx - 82, dy, 165, 185, col, False, 'Certificate')
            f.circle(cx + 48, dy + 148, 22, col)
            f.line([(cx + 38, dy + 148), (cx + 46, dy + 157), (cx + 59, dy + 140)], WHITE, 4)
        else:
            _doc(f, cx - 180, dy, 165, 185, col, True, 'Statement')
            f.line([(cx - 12, dy + 92), (cx + 12, dy + 92)], NAVY, 4)
            f.line([(cx, dy + 80), (cx, dy + 104)], NAVY, 4)
            _passport(f, cx + 32, dy + 8, 125, 170)
        f.text(cx, y + 309, T['lines'][i][0], 20, NAVY, False, 'center')
        f.text(cx, y + 339, T['lines'][i][1], 20, NAVY, False, 'center')
        f.rect(x + 60, y + 366, cw - 120, 48, col, r=6)
        f.text(cx, y + 397, T['tags'][i], 19, WHITE, True, 'center')
    f.footer(T['note'])
    return f.save('kaigai-zaiju-touki-shorui-keishiki')


def touki_junban(lang):
    """準備の4つの手順"""
    f = Fig(lang)
    T = {
        'ja': dict(
            title='書類の準備は、この順番で進める',
            sub='先に形式を確認しておくと、行き直しを防げます。',
            steps=[('形式を確認', '必要な書類と形式を', '司法書士に聞く'), ('文面を受け取る', '委任状や', '遺産分割協議書など'),
                   ('窓口で署名', '在外公館を予約し、', '署名せずに持って行く'), ('原本を送る', '証明を受けた書類を', '日本の司法書士へ')],
            box='予約・郵送・訳文の作成で、数週間は見ておくと安心です',
            note='必要な日数は、国や地域、手続きによって違います。'),
        'en': dict(
            title='Prepare your documents in this order',
            sub='Check the format first, so that you only visit the notary once.',
            steps=[('Check', 'Ask the scrivener', 'what is needed'), ('Get the wording', 'Receive the papers', 'to be signed'),
                   ('Sign', 'Sign in front of', 'a notary'), ('Send', 'Post the originals', 'to Japan')],
            box='Allow several weeks for the notary, the translation and the post',
            note='The time needed depends on your country and the transaction.'),
    }[lang]
    f.header(T['title'], T['sub'])
    cw, gap, y, h = 240, 40, 160, 305
    for i, (a, b, c) in enumerate(T['steps']):
        x = 60 + i * (cw + gap)
        cx, col = x + cw / 2, GOLD if i == 2 else BLUE
        f.card(x, y, cw, h, col)
        f.circle(x + 34, y + 38, 18, col)
        f.text(x + 34, y + 45, str(i + 1), 19, WHITE, True, 'center')
        iy = y + 108
        if i == 0:    # 吹き出し
            f.rect(cx - 46, iy - 38, 92, 60, None, col, r=10, lw=3.5)
            f.line([(cx - 14, iy + 22), (cx - 22, iy + 42), (cx + 6, iy + 22)], col, 3.5)
            for dx in (-20, 0, 20):
                f.circle(cx + dx, iy - 8, 4.5, col)
        elif i == 1:  # 書類
            f.rect(cx - 32, iy - 42, 64, 84, None, col, r=5, lw=3.5)
            for dy in (-20, -2, 16):
                f.line([(cx - 18, iy + dy), (cx + (18 if dy < 16 else 4), iy + dy)], col, 3.5)
        elif i == 2:  # 署名とペン
            f.line([(cx - 46, iy + 38), (cx + 46, iy + 38)], col, 3.5)
            f.line([(cx - 38, iy + 28), (cx - 28, iy + 6), (cx - 18, iy + 28), (cx - 6, iy + 12), (cx + 4, iy + 26)], col, 3.5)
            f.line([(cx + 6, iy + 24), (cx + 11, iy + 6), (cx + 45, iy - 40), (cx + 59, iy - 29), (cx + 25, iy + 16), (cx + 6, iy + 24)], col, 3.5)
        else:         # 封筒
            f.rect(cx - 42, iy - 30, 84, 60, None, col, r=5, lw=3.5)
            f.line([(cx - 40, iy - 27), (cx, iy + 6), (cx + 40, iy - 27)], col, 3.5)
        f.text(cx, y + 198, a, 23, NAVY, True, 'center')
        f.text(cx, y + 238, b, 18, GRAY, False, 'center')
        f.text(cx, y + 265, c, 18, GRAY, False, 'center')
        if i < 3:
            ax, ay = x + cw + gap / 2, y + h / 2
            f.line([(ax - 6, ay - 12), (ax + 6, ay), (ax - 6, ay + 12)], NAVY, 4)
    f.rect(60, 500, 1080, 76, NAVY, r=6)
    f.text(600, 547, T['box'], 24, WHITE, True, 'center')
    f.footer(T['note'])
    return f.save('kaigai-zaiju-touki-shorui-junban')


# ======================= keiyakusho-eigo =======================

def keiyaku_yakuwari(lang):
    """日本語の書類（正本）と英訳（参考訳）の役割の違い"""
    f = Fig(lang)
    T = {
        'ja': dict(
            title='日本語の書類と英訳は、役割が違う',
            sub='重要事項説明書や売買契約書を、外国の方に渡すときの基本の形です。',
            heads=['日本語の書類', '英訳'], tags=['正本', '参考訳'], marks=['日', 'EN'],
            rows=[['署名・電子署名をする', '食い違いがあれば、こちらが優先', '裁判でも使う'],
                  ['内容を理解するために渡す', '「参考用」と明記する', '契約の前に読んでもらう']],
            note='国土交通省のマニュアルも、日本語を正本とすることをお客様と合意するようすすめています。'),
        'en': dict(
            title='Two versions, two different roles',
            sub='How the contract and the explanation of important matters are usually prepared.',
            heads=['Japanese version', 'English version'], tags=['Original', 'Reference'], marks=['日', 'EN'],
            rows=[['The version you sign', 'Prevails if the two differ', 'Used in a Japanese court'],
                  ['Helps you understand the terms', 'Marked “for reference only”', 'Read it before you sign']],
            note='A Japanese government manual advises agreeing that the Japanese version is the original.'),
    }[lang]
    f.header(T['title'], T['sub'])
    cw, gap, y, h = 527, 26, 150, 440
    for i in range(2):
        x = 60 + i * (cw + gap)
        col = (BLUE, GOLD)[i]
        f.card(x, y, cw, h, col)
        f.rect(x + 36, y + 40, 118, 152, WHITE, col, r=6, lw=3.5)
        f.text(x + 95, y + 108, T['marks'][i], 44, col, True, 'center')
        for k in (0, 1):
            f.line([(x + 58, y + 138 + k * 22), (x + 132 - k * 26, y + 138 + k * 22)], LINE, 4)
        f.text(x + 184, y + 98, T['heads'][i], 29, NAVY, True)
        f.rect(x + 184, y + 122, 140, 44, col, r=6)
        f.text(x + 254, y + 151, T['tags'][i], 21, WHITE, True, 'center')
        for k, t in enumerate(T['rows'][i]):
            ry = y + 222 + k * 68
            f.rect(x + 30, ry, cw - 60, 56, BG, r=5)
            f.circle(x + 58, ry + 28, 6, col)
            f.text(x + 80, ry + 36, t, 21, NAVY)
    f.footer(T['note'])
    return f.save('keiyakusho-eigo-yakuwari')


def keiyaku_yougo(lang):
    """英訳で特に確認したい5つの言葉"""
    f = Fig(lang)
    T = {
        'ja': dict(
            title='英訳で特に確認したい、5つの言葉',
            sub='お金と契約の解除に関わる言葉は、訳語に短い説明を添えます。',
            rows=[('手付金', 'deposit', '契約のときに支払うお金。解除の条件にも関わる'),
                  ('契約の解除', 'cancellation', 'いつまで、どんな条件でやめられるか'),
                  ('違約金', 'penalty', '約束を守らなかったときに支払うお金'),
                  ('契約不適合責任', 'liability for non-conformity', '引き渡した家に不具合があったときの売主の責任'),
                  ('引渡し', 'handover', '鍵を渡す日。代金の支払いと同じ日が一般的')],
            note='訳語は一例です。契約書の内容に合わせて確認してください。'),
        'en': dict(
            title='Five contract terms to understand first',
            sub='Check how each one is translated, and ask what it means for you.',
            rows=[('Tetsukekin', 'Deposit', 'Paid at signing, and linked to cancellation'),
                  ('Keiyaku kaijo', 'Cancellation', 'Until when you can cancel, and at what cost'),
                  ('Iyakukin', 'Penalty', 'Paid by the party that breaks the contract'),
                  ('Futekigo sekinin', 'Liability for defects', 'What the seller must do if there is a defect'),
                  ('Hikiwatashi', 'Handover', 'When you pay the balance and get the keys')],
            note='The terms of each contract differ. Read them together with your broker before you sign.'),
    }[lang]
    f.header(T['title'], T['sub'])
    y, h, gap = 146, 82, 9
    for i, (a, b, c) in enumerate(T['rows']):
        ry = y + i * (h + gap)
        f.rect(60, ry, 1080, h, WHITE, LINE, r=6)
        f.rect(60, ry, 236, h, NAVY, r=6)
        f.text(178, ry + 50, a, 24 if lang == 'ja' else 22, WHITE, True, 'center')
        f.text(322, ry + 49, b, 21, BLUE, True)
        f.text(668, ry + 49, c, 19, GRAY)
    f.footer(T['note'])
    return f.save('keiyakusho-eigo-yougo')


def keiyaku_junbi(lang):
    """契約までの4つの準備"""
    f = Fig(lang)
    T = {
        'ja': dict(
            title='契約までに、この4つを順番に進める',
            sub='説明の当日ではなく、最初の問い合わせのときから準備します。',
            steps=[('言葉を確認', '日本語がどこまで', '通じるかを聞く'), ('分担を決める', '通訳・英訳の', '用意と費用の負担'),
                   ('先に読む', '英訳を事前に渡し、', '質問を受ける'), ('契約する', '日本語の書類に', '署名する')],
            box='内容が伝わらないまま契約すると、売主・買主の両方にとってトラブルの原因になります',
            note='重要事項説明は、契約の前に宅地建物取引士が行います。'),
        'en': dict(
            title='Four steps before you sign',
            sub='Start with your first inquiry, not on the day of the explanation.',
            steps=[('Agree', 'Settle the language', 'and the interpreter'), ('Read', 'Get the translation', 'in advance'),
                   ('Listen', 'A licensed specialist', 'explains the terms'), ('Sign', 'You sign the', 'Japanese version')],
            box='Get every question answered before you sign',
            note='The explanation of important matters is given before the contract is signed.'),
    }[lang]
    f.header(T['title'], T['sub'])
    cw, gap, y, h = 240, 40, 160, 305
    kinds = ['talk', 'share', 'read', 'sign'] if lang == 'ja' else ['talk', 'read', 'listen', 'sign']
    for i, (a, b, c) in enumerate(T['steps']):
        x = 60 + i * (cw + gap)
        cx, col, iy, k = x + cw / 2, GOLD if i == 3 else BLUE, y + 108, kinds[i]
        f.card(x, y, cw, h, col)
        f.circle(x + 34, y + 38, 18, col)
        f.text(x + 34, y + 45, str(i + 1), 19, WHITE, True, 'center')
        if k == 'talk':
            f.rect(cx - 46, iy - 38, 92, 60, None, col, r=10, lw=3.5)
            f.line([(cx - 14, iy + 22), (cx - 22, iy + 42), (cx + 6, iy + 22)], col, 3.5)
            for dx in (-20, 0, 20):
                f.circle(cx + dx, iy - 8, 4.5, col)
        elif k == 'share':   # 2人
            for dx in (-28, 28):
                f.circle(cx + dx, iy - 22, 15, col)
                f.circle(cx + dx, iy - 22, 11.5, WHITE)
                f.line([(cx + dx - 22, iy + 34), (cx + dx - 19, iy + 12), (cx + dx - 8, iy + 2), (cx + dx + 8, iy + 2),
                        (cx + dx + 19, iy + 12), (cx + dx + 22, iy + 34), (cx + dx - 22, iy + 34)], col, 3.5)
        elif k == 'read':    # 書類
            f.rect(cx - 32, iy - 42, 64, 84, None, col, r=5, lw=3.5)
            f.text(cx, iy - 8, 'EN', 22, col, True, 'center')
            for dy in (8, 24):
                f.line([(cx - 18, iy + dy), (cx + (18 if dy < 20 else 4), iy + dy)], col, 3.5)
        elif k == 'listen':  # 画面越しの説明
            f.rect(cx - 50, iy - 40, 100, 66, None, col, r=6, lw=3.5)
            f.circle(cx, iy - 16, 11, col)
            f.line([(cx - 20, iy + 18), (cx - 15, iy + 4), (cx + 15, iy + 4), (cx + 20, iy + 18)], col, 3.5)
            f.line([(cx - 26, iy + 40), (cx + 26, iy + 40)], col, 3.5)
        else:                # 署名とペン
            f.line([(cx - 46, iy + 38), (cx + 46, iy + 38)], col, 3.5)
            f.line([(cx - 38, iy + 28), (cx - 28, iy + 6), (cx - 18, iy + 28), (cx - 6, iy + 12), (cx + 4, iy + 26)], col, 3.5)
            f.line([(cx + 6, iy + 24), (cx + 11, iy + 6), (cx + 45, iy - 40), (cx + 59, iy - 29), (cx + 25, iy + 16), (cx + 6, iy + 24)], col, 3.5)
        f.text(cx, y + 198, a, 23, NAVY, True, 'center')
        f.text(cx, y + 238, b, 18, GRAY, False, 'center')
        f.text(cx, y + 265, c, 18, GRAY, False, 'center')
        if i < 3:
            ax, ay = x + cw + gap / 2, y + h / 2
            f.line([(ax - 6, ay - 12), (ax + 6, ay), (ax - 6, ay + 12)], NAVY, 4)
    f.rect(60, 500, 1080, 76, NAVY, r=6)
    f.text(600, 547, T['box'], 23, WHITE, True, 'center')
    f.footer(T['note'])
    return f.save('keiyakusho-eigo-junbi')


# ======================= kokunai-renrakusaki =======================

def renrakusaki_nagare(lang):
    """国内連絡先に届いた連絡が所有者に伝わる流れと、国内連絡先が行わないこと"""
    f = Fig(lang)
    T = {
        'ja': dict(
            title='国内連絡先は、連絡を受け取って所有者に伝える窓口',
            sub='日本に住所がない方が所有者として登記されるときに、登記簿に載せる国内の連絡先です。',
            top=[('行政・近隣の方など', '登記簿を見て連絡する'), ('国内連絡先', '日本国内の個人か法人'), ('所有者', '海外にお住まいの方')],
            arrows=['連絡・郵便', '内容を伝える'],
            head='国内連絡先が行わないこと',
            low=[('税金の納付', '納税管理人の役割'), ('マンションの総会での議決', '国内管理人の役割'), ('契約や交渉', '所有者の代理人ではありません')],
            note='登記できる国内連絡先は1人（1社）です。2026年12月時点の制度です。'),
        'en': dict(
            title='A contact person receives messages and passes them on',
            sub='Recorded in the property register when the owner has no address in Japan.',
            top=[('Authorities, neighbours', 'Find the contact in the register'), ('Contact person', 'A person or company in Japan'), ('Owner', 'Living outside Japan')],
            arrows=['Contact, mail', 'Passes it on'],
            head='What a contact person does not do',
            low=[('Pay taxes', "The tax agent's role"), ("Vote at owners' meetings", "The domestic administrator's role"), ('Sign or negotiate', "Not the owner's representative")],
            note='Only one contact person can be registered. Based on the rules as of December 2026.'),
    }[lang]
    f.header(T['title'], T['sub'])
    cw, gap, y, h = 270, 135, 160, 190
    for i, (a, b) in enumerate(T['top']):
        x = 60 + i * (cw + gap)
        cx = x + cw / 2
        if i == 1:
            f.rect(x, y, cw, h, NAVY, r=6)
            f.rect(x, y, cw, 6, GOLD)
        else:
            f.card(x, y, cw, h, BLUE)
        col = GOLD if i == 1 else BLUE
        iy = y + 62
        if i == 0:    # 封筒
            f.rect(cx - 32, iy - 22, 64, 44, None, col, r=3, lw=3)
            f.line([(cx - 31, iy - 20), (cx, iy + 4), (cx + 31, iy - 20)], col, 3)
        elif i == 1:  # 地図のピン
            for d in range(-18, 19, 3):
                f.line([(cx + d, iy), (cx, iy + 29)], col, 4)
            f.circle(cx, iy - 8, 21, col)
            f.circle(cx, iy - 8, 8, NAVY)
        else:         # 家
            f.line([(cx - 34, iy - 1), (cx, iy - 29), (cx + 34, iy - 1)], col, 3)
            f.line([(cx - 25, iy - 8), (cx - 25, iy + 24), (cx + 25, iy + 24), (cx + 25, iy - 8)], col, 3)
            f.line([(cx - 7, iy + 24), (cx - 7, iy + 6), (cx + 7, iy + 6), (cx + 7, iy + 24)], col, 3)
        f.text(cx, y + 132, a, 22 if lang == 'ja' else 20, WHITE if i == 1 else NAVY, True, 'center')
        f.text(cx, y + 163, b, 16, '#d8d6d0' if i == 1 else GRAY, False, 'center')
        if i < 2:
            ax0, ax1, ay = x + cw + 16, x + cw + gap - 16, y + h / 2
            f.line([(ax0, ay), (ax1, ay)], GOLD, 3)
            f.line([(ax1 - 14, ay - 12), (ax1, ay), (ax1 - 14, ay + 12)], GOLD, 3)
            f.text((ax0 + ax1) / 2, ay - 20, T['arrows'][i], 16, NAVY, True, 'center')
    f.text(60, 412, T['head'], 22, NAVY, True)
    cw, gap, y, h = 346, 21, 436, 140
    for i, (a, b) in enumerate(T['low']):
        x = 60 + i * (cw + gap)
        f.rect(x, y, cw, h, WHITE, LINE, r=6)
        f.cross(x + 34, y + 57)
        f.text(x + 60, y + 64, a, 20, NAVY, True)
        f.text(x + 60, y + 98, b, 16, GRAY)
    f.footer(T['note'])
    return f.save('kokunai-renrakusaki-nagare')


# ======================= tenkin-kaigai-funin-baikyaku =======================

def tenkin_kigen(lang):
    """3,000万円特別控除の期限：年末と年明けの引っ越しで1年変わる"""
    f = Fig(lang)
    T = {
        'ja': dict(
            title='3,000万円特別控除の売却期限は、引っ越した日で決まる',
            sub='住まなくなった日から3年を経過する日の属する年の、12月31日までに売ることが条件のひとつです。',
            rows=[('年末に引っ越した場合', '2026年12月20日', '3年を経過する日', '2029年12月20日', '2029年12月31日まで'),
                  ('年明けに引っ越した場合', '2027年1月10日', '3年を経過する日', '2030年1月10日', '2030年12月31日まで')],
            move='引っ越し', limit='売却の期限', year='{}年',
            box='引っ越しが21日違うだけで、期限は1年変わります',
            note='控除を使うには、このほかの条件を満たし、確定申告をする必要があります。'),
        'en': dict(
            title='Your move-out date sets the deadline for the deduction',
            sub='To use the ¥30 million deduction, sell by December 31 of the year that includes the third anniversary.',
            rows=[('Moving out at year end', 'Dec 20, 2026', 'Third anniversary', 'Dec 20, 2029', 'By Dec 31, 2029'),
                  ('Moving out in the new year', 'Jan 10, 2027', 'Third anniversary', 'Jan 10, 2030', 'By Dec 31, 2030')],
            move='Move-out', limit='Deadline to sell', year='{}',
            box='Moving out 21 days later gives you one more year to sell',
            note='Other conditions apply, and you must file a Japanese tax return to use the deduction.'),
    }[lang]
    f.header(T['title'], T['sub'])
    x0, x1 = 100, 1100
    X = lambda t: x0 + (x1 - x0) * (t - 2026.5) / (2031.15 - 2026.5)
    data = [(2026.968, 2029.968, 2030.0, BLUE), (2027.027, 2030.027, 2031.0, GOLD)]
    for k, ((name, d1, l2, d2, d3), (m, a, e, col)) in enumerate(zip(T['rows'], data)):
        y0 = 150 + k * 188
        f.rect(60, y0, W - 120, 174, WHITE, LINE, r=6)
        f.rect(60, y0, 6, 174, col)
        f.text(90, y0 + 34, name, 19, NAVY, True)
        y = y0 + 106
        f.line([(X(2026.5), y), (X(2031.15), y)], LINE, 3)
        for yr in range(2027, 2032):
            f.line([(X(yr), y - 8), (X(yr), y + 8)], LIGHT, 1.5)
            if yr < 2031:
                f.text(X(yr + 0.5), y + 25, T['year'].format(yr), 14, LIGHT, False, 'center')
        f.line([(X(m), y), (X(e), y)], col, 8)
        f.circle(X(m), y, 11, col)
        f.circle(X(m), y, 4, WHITE)
        f.text(X(m), y - 20, d1, 16, NAVY, True, 'center')
        f.text(X(m), y + 46, T['move'], 14, GRAY, False, 'center')
        f.circle(X(a), y, 7, WHITE)
        f.circle(X(a), y, 4, NAVY)
        if k == 0:
            f.text(X(a) - 16, y - 20, l2 + ('：' if lang == 'ja' else ': ') + d2, 14, GRAY, False, 'right')
        else:
            f.text(X(a) + 4, y - 20, l2 + ('：' if lang == 'ja' else ': ') + d2, 14, GRAY, False, 'center')
        f.line([(X(e), y - 22), (X(e), y + 22)], col, 4)
        ax = min(X(e) + 8, 1120)
        f.text(X(e) + (6 if k == 0 else 45), y0 + 34, d3, 21, col, True, 'left' if k == 0 else 'right')
        f.text(X(e) + (6 if k == 0 else 45), y0 + 58, T['limit'], 14, GRAY, False, 'left' if k == 0 else 'right')
    f.text(W / 2, 575, T['box'], 22, NAVY, True, 'center')
    f.footer(T['note'])
    return f.save('tenkin-kaigai-funin-baikyaku-kigen')


def tenkin_flow(lang):
    """出国と引き渡しの順番による違い"""
    f = Fig(lang)
    T = {
        'ja': dict(
            title='海外赴任では、出国と引き渡しの順番で手続きが変わる',
            sub='売り出しは、どちらの場合も出国の前に始めておくと進めやすくなります。',
            cols=[('出国の前に引き渡す', ['売り出し', '売買契約', '引き渡し', '出国']),
                  ('出国の後に引き渡す', ['売り出し', '出国', '売買契約', '引き渡し'])],
            rows=['代金からの\n源泉徴収', '登記に使う\n書類', '3,000万円\n特別控除', '売った翌年の\n確定申告'],
            cells=[['原則なし', '印鑑証明書など', '条件を満たせば使える', '出国後は納税管理人を通じて'],
                   ['10.21%（個人が住まいとして\n1億円以下で買う場合はなし）', '署名証明など', '条件を満たせば使える', '納税管理人を通じて']],
            go='出国',
            note='1年以上の予定で赴任し、日本の非居住者になる場合の一般的な例です。個別の扱いは税務署・税理士にご確認ください。'),
        'en': dict(
            title='Moving abroad: what changes with the handover date',
            sub='Either way, it helps to put the home on the market before you leave Japan.',
            cols=[('Handover before you leave', ['Listing', 'Contract', 'Handover', 'Departure']),
                  ('Handover after you leave', ['Listing', 'Departure', 'Contract', 'Handover'])],
            rows=['Withholding\nfrom the price', 'Papers for\nregistration', '¥30 million\ndeduction', 'Tax return the\nfollowing year'],
            cells=[['None, as a rule', 'Seal certificate, etc.', 'Available if you qualify', 'Through a tax agent once abroad'],
                   ['10.21% (none if an individual buys\nit to live in for up to ¥100 million)', 'Certified signature, etc.', 'Available if you qualify', 'Through a tax agent']],
            go='Departure',
            note='General example for a posting of one year or more, when you become a non-resident. Please confirm your own case.'),
    }[lang]
    f.header(T['title'], T['sub'])
    lab, gap = 150, 20
    cw = (W - 120 - lab - gap) / 2
    y0, ch = 150, 465
    ry = [y0 + 206 + i * 66 for i in range(4)]
    for r, y in zip(T['rows'], ry):
        for m, ln in enumerate(r.split('\n')):
            f.text(60, y + m * 22 - 3, ln, 16, GRAY)
    for i, (name, steps) in enumerate(T['cols']):
        x, col = 60 + lab + i * (cw + gap), (BLUE, GOLD)[i]
        f.card(x, y0, cw, ch, col)
        f.text(x + cw / 2, y0 + 46, name, 22, col if i else NAVY, True, 'center')
        sx0, sx1, sy = x + 62, x + cw - 62, y0 + 88
        f.line([(sx0, sy), (sx1, sy)], LINE, 4)
        for j, st in enumerate(steps):
            px = sx0 + (sx1 - sx0) * j / 3
            go = st == T['go']
            f.circle(px, sy, 12, NAVY if go else col)
            f.circle(px, sy, 4.5, WHITE)
            f.text(px, sy + 38, st, 16, NAVY, go, 'center')
        for cell, y in zip(T['cells'][i], ry):
            f.line([(x + 20, y - 32), (x + cw - 20, y - 32)])
            lines = cell.split('\n')
            for m, ln in enumerate(lines):
                f.text(x + cw / 2, y + (8 if len(lines) == 1 else -3) + m * 23, ln, 17, NAVY, False, 'center')
    f.footer(T['note'])
    return f.save('tenkin-kaigai-funin-baikyaku-junban')


# ======================= tenkin-jitaku-uru-kasu =======================

def urukasu_kuhaku(lang):
    """売った年ごとに、次の家で住宅ローン控除を使える入居年"""
    f = Fig(lang)
    T = {
        'ja': dict(
            title='次の家で住宅ローン控除を使えるのは、何年の入居から？',
            sub='自宅を売って3,000万円特別控除を使った年ごとに、次の家に入居する年で見た表です。',
            rows=['2026年に売る', '2027年に売る', '2028年に売る'], year='{}年',
            sale='売却', no='使えない', yes='使える', tbd='未定',
            end='今の制度は2030年12月31日の入居まで',
            box='2027年中に売れば、2030年の入居に間に合う',
            note='控除を使うには、このほかの条件も満たす必要があります。2026年12月時点の制度です。'),
        'en': dict(
            title='When can you use the mortgage tax credit on your next home?',
            sub='By the year you sell using the ¥30 million deduction, and the year you move into the next home.',
            rows=['Sell in 2026', 'Sell in 2027', 'Sell in 2028'], year='{}',
            sale='Sale', no='Not available', yes='Available', tbd='Undecided',
            end='Current system covers move-ins up to December 31, 2030',
            box='Sell by the end of 2027 to be in time for a 2030 move-in',
            note='Other conditions also apply. Based on the rules as of December 2026.'),
    }[lang]
    f.header(T['title'], T['sub'])
    lab, x0 = 170, 230
    cw, y0, rh = (W - 60 - x0) / 6, 200, 100
    f.rect(60, 150, W - 120, 50 + rh * 3, WHITE, LINE, r=6)
    for j in range(6):
        f.text(x0 + (j + .5) * cw, 183, T['year'].format(2026 + j), 18, LIGHT if j == 5 else GRAY, True, 'center')
    for i, r in enumerate(T['rows']):
        y = y0 + i * rh
        f.line([(60, y), (W - 60, y)])
        f.text(84, y + rh / 2 + 7, r, 19, NAVY, True)
        for j in range(i, 6):
            x = x0 + j * cw
            k = j - i
            cx, cy = x + cw / 2, y + rh / 2
            bx = (x + 5, y + 14, cw - 10, rh - 28)
            if k < 3:
                f.rect(*bx, fill='#eeece6', r=4)
                if k == 0:
                    f.text(cx, cy - 5, T['sale'], 18, NAVY, True, 'center')
                    f.text(cx, cy + 19, T['no'], 14, GRAY, False, 'center')
                else:
                    f.text(cx, cy + 6, T['no'], 16, GRAY, False, 'center')
            elif j < 5:
                f.rect(*bx, fill=BLUE, r=4)
                f.text(cx, cy + 7, T['yes'], 19, WHITE, True, 'center')
            else:
                f.rect(*bx, fill=WHITE, stroke=LIGHT, r=4)
                f.text(cx, cy + 6, T['tbd'], 16, GRAY, False, 'center')
    xe = x0 + 5 * cw
    f.line([(xe, 156), (xe, y0 + rh * 3 + 14)], GOLD, 3)
    f.text(xe, y0 + rh * 3 + 38, T['end'], 16, GOLD, True, 'center' if lang == 'ja' else 'right')
    f.text(W / 2, 594, T['box'], 22, NAVY, True, 'center')
    f.footer(T['note'])
    return f.save('tenkin-jitaku-uru-kasu-kuhaku')


def urukasu_hikaku(lang):
    """今売る場合と比べた、貸してから売る場合の手取りの差（万円）"""
    f = Fig(lang)
    data = [(769, 288), (409, -25), (16, -338), (-378, -652)]
    if lang == 'ja':
        f.header('貸してから売ると、今売る場合より手取りは増えるか', '8,000万円のマンションを月25万円で貸した場合の試算。売るときの価格ごとに比べています。')
        lab = ['5%上がった', '変わらない', '5%下がった', '10%下がった']
        leg = ['3年貸して、3,000万円控除の期限までに売る', '4年貸して、期限の後に売る']
        sides = ['今売るほうが多い', '貸してから売るほうが多い']
        fmt = lambda v: f'{v:+,}万円'.replace('-', '−')
        note = '国内の転勤で、今売れば利益が約2,560万円の場合の仮の試算です。詳しい条件は記事の末尾にあります。'
    else:
        f.header('Does renting first leave you with more than selling now?', 'Example: an ¥80 million condominium rented at ¥250,000 a month, by price change at the time of sale.')
        lab = ['Up 5%', 'No change', 'Down 5%', 'Down 10%']
        leg = ['Rent 3 years, sell by the deduction deadline', 'Rent 4 years, sell after the deadline']
        sides = ['Selling now leaves more', 'Renting first leaves more']
        fmt = lambda v: ('+' if v > 0 else '−') + f'¥{abs(v) * 10000:,}'
        note = 'Illustration for a transfer within Japan and a gain of about ¥25.6 million if sold now. Assumptions are in the article.'
    f.rect(60, 146, 18, 18, BLUE); f.text(86, 162, leg[0], 16, NAVY)
    lx = 86 + f.width(leg[0], 16) + 40
    f.rect(lx - 26, 146, 18, 18, GOLD); f.text(lx, 162, leg[1], 16, NAVY)
    zero, sc, top, rowh = 690, 0.42, 232, 92
    f.text(zero - 16, 206, '← ' + sides[0], 16, GRAY, False, 'right')
    f.text(zero + 16, 206, sides[1] + ' →', 16, GRAY)
    for i, (l, vals) in enumerate(zip(lab, data)):
        y = top + i * rowh
        if i:
            f.line([(60, y - 7), (W - 60, y - 7)])
        f.text(60, y + 45, l, 20, NAVY, True)
        for k, (v, col) in enumerate(zip(vals, (BLUE, GOLD))):
            by, w = y + 6 + k * 36, abs(v) * sc
            f.rect(zero if v > 0 else zero - w, by, w, 28, col)
            f.text(zero + w + 10 if v > 0 else zero - w - 10, by + 21, fmt(v), 17, NAVY, True, 'left' if v > 0 else 'right')
    f.line([(zero, top - 12), (zero, top + rowh * 4 - 10)], NAVY, 2)
    f.footer(note)
    return f.save('tenkin-jitaku-uru-kasu-hikaku')


# ======================= musashikosugi-tower-souba =======================
# 建物別の数値は scripts/musashikosugi_tower_prices.py が出す CSV から読む

KOSUGI = {
    'citytower': ('シティタワー武蔵小杉', 'City Tower'),
    'third': ('コスギ サード アヴェニュー', 'Kosugi 3rd Avenue'),
    'grandwing': ('グランドウイングタワー', 'Grand Wing Tower'),
    'eclas': ('エクラスタワー武蔵小杉', 'Eclas Tower'),
    'gte': ('ガーデンタワーズイースト', 'Garden Towers East'),
    'proud': ('プラウドタワー武蔵小杉', 'Proud Tower'),
    'gtw': ('ガーデンタワーズウエスト', 'Garden Towers West'),
    'dresser': ('ドレッセタワー武蔵小杉', 'Dresser Tower'),
    'residence': ('レジデンス・ザ・武蔵小杉', 'Residence The Musashikosugi'),
    'sft_midsky': ('ステーションフォレスト＋ミッドスカイ', 'Station Forest + Mid Sky'),
    'kosugi_rieto': ('ザ・コスギタワー＋リエトコート2棟', 'The Kosugi Tower + Lieto Court x2'),
}
KOSUGI_SRC = {'ja': '出典：国土交通省「不動産情報ライブラリ」の成約価格情報をもとに当社が集計。',
              'en': 'Compiled by us from MLIT Real Estate Information Library contract price data. '}


def kosugi_rows():
    path = Path(__file__).resolve().parent.parent / 'data' / 'musashikosugi_tower_prices.csv'
    with path.open(encoding='utf-8') as fh:
        return [r for r in csv.DictReader(fh) if r['unit_man']]


def kosugi_haba(lang):
    """建物別の成約価格の幅と平均"""
    f, ja = Fig(lang), lang == 'ja'
    if ja:
        f.header('同じ建物でも、成約価格には数千万円の幅がある', '2025年7月〜2026年6月の成約価格。帯は一番安い成約から一番高い成約まで、丸は平均です。')
    else:
        f.header('Prices vary by tens of millions of yen in one building', 'Sales closed July 2025 to June 2026. Bars run from the lowest to the highest sale; dots are averages.')
    x0, x1, y0, rh = 400, 960, 182, 39
    X = lambda v: x0 + (x1 - x0) * (v - 6000) / 14000
    rows = sorted(kosugi_rows(), key=lambda r: -float(r['price_man']))
    bottom = y0 + rh * len(rows)
    for v, l in ((8000, '8,000万円'), (10000, '1億円'), (12000, '1.2億円'), (14000, '1.4億円'), (16000, '1.6億円'), (18000, '1.8億円')):
        hot = v == 10000
        f.line([(X(v), y0), (X(v), bottom)], GOLD if hot else LINE, 2 if hot else 1.5)
        f.text(X(v), y0 - 10, l if ja else f'¥{v // 100}M', 14, GOLD if hot else GRAY, hot, 'center')
    f.text(W - 60, y0 - 10, '平均' if ja else 'Average', 14, GRAY, False, 'right')
    for i, r in enumerate(rows):
        y = y0 + rh * i + rh / 2
        lo, hi, av = (float(r[k]) for k in ('price_min_man', 'price_max_man', 'price_man'))
        f.text(60, y + 6, KOSUGI[r['key']][0 if ja else 1], 16)
        f.rect(X(lo), y - 8, X(hi) - X(lo), 16, '#b9c0e0', r=8)
        f.circle(X(av), y, 8, NAVY)
        a = round(av / 10) * 10
        s = f'{a // 10000}億{a % 10000:,}万円' if ja else f'¥{av / 100:.1f}M'
        f.text(W - 60, y + 6, s, 17, NAVY, True, 'right')
    f.footer(KOSUGI_SRC[lang] + ('30㎡以上、成約5件以上の建物。' if ja else 'Units of 30 m²+.'))
    return f.save('musashikosugi-tower-souba-haba')


def kosugi_ichioku(lang):
    """1億円未満の成約の割合（1マス＝1%）"""
    f, ja = Fig(lang), lang == 'ja'
    if ja:
        f.header('1億円未満の成約の割合は、1年で40%から16%に', '武蔵小杉のタワーマンションの成約を100マスで表しました。金色が1億円未満です。')
        cols = [('1年前', '2024年7月〜2025年6月', 40, '160件のうち64件'), ('直近1年', '2025年7月〜2026年6月', 16, '164件のうち26件')]
        cap = '1億円未満'
    else:
        f.header('Share of sales under ¥100 million: from 40% to 16%', 'Musashikosugi tower sales shown as 100 squares. Gold squares are sales under ¥100 million.')
        cols = [('A year earlier', 'July 2024 – June 2025', 40, '64 of 160 sales'), ('Latest year', 'July 2025 – June 2026', 16, '26 of 164 sales')]
        cap = 'Under ¥100M'
    cw = 520
    for i, (name, period, pct, cnt) in enumerate(cols):
        x, y = 60 + i * (cw + 40), 155
        f.card(x, y, cw, 445, BLUE if i == 0 else GOLD)
        f.text(x + 30, y + 52, name, 24, NAVY, True)
        f.text(x + cw - 30, y + 52, period, 16, GRAY, False, 'right')
        for n in range(100):  # 下の段から積み上げる
            col, row = n % 10, 9 - n // 10
            f.rect(x + 30 + col * 29, y + 100 + row * 31, 25, 27, GOLD if n < pct else '#dfe2f0', r=3)
        tx = x + 420
        f.text(tx, y + 215, cap, 17, GRAY, False, 'center')
        f.text(tx, y + 285, f'{pct}%', 62, GOLD, True, 'center')
        f.text(tx, y + 325, cnt, 17, NAVY, False, 'center')
    f.footer(KOSUGI_SRC[lang] + ('30㎡以上の成約。' if ja else 'Units of 30 m²+.'))
    return f.save('musashikosugi-tower-souba-ichioku')


def kosugi_henka(lang):
    """㎡単価の平均の1年の変化"""
    f, ja = Fig(lang), lang == 'ja'
    if ja:
        f.header('1年で、10のうち9つの建物・グループが値上がり', '成約㎡単価の平均の変化。2024年7月〜2025年6月と、2025年7月〜2026年6月の比較です。')
        leg = ['どちらの期間も成約10件以上', '成約10件未満の期間がある（参考）']
    else:
        f.header('Prices rose in 9 of 10 buildings or groups in a year', 'Change in average price per m², July 2024 – June 2025 to July 2025 – June 2026.')
        leg = ['10 or more sales in both periods', 'Fewer than 10 sales in either period (rough guide)']
    pale = '#b9c0e0'
    f.rect(60, 146, 18, 18, BLUE); f.text(86, 161, leg[0], 16)
    lx = 86 + f.width(leg[0], 16) + 40
    f.rect(lx - 26, 146, 18, 18, pale); f.text(lx, 161, leg[1], 16)
    rows = sorted((r for r in kosugi_rows() if r['change_pct']), key=lambda r: -float(r['change_pct']))
    zero, sc, y0, rh = 430, 15, 186, 42
    for i, r in enumerate(rows):
        y, v = y0 + rh * i + rh / 2, float(r['change_pct'])
        if i:
            f.line([(60, y - rh / 2), (W - 60, y - rh / 2)], LINE, 1)
        f.text(60, y + 6, KOSUGI[r['key']][0 if ja else 1], 16)
        w = abs(v) * sc
        f.rect(zero if v > 0 else zero - w, y - 12, w, 24, BLUE if min(int(r['count']), int(r['prev_count'])) >= 10 else pale)
        f.text(zero + (w if v > 0 else 0) + 10, y + 7, f'{v:+.0f}%'.replace('-', '−'), 19, NAVY, True)
        a, b = float(r['prev_unit_man']), float(r['unit_man'])
        s = f'{a:.0f}万 → {b:.0f}万円/㎡' if ja else f'¥{a / 100:.2f}M → ¥{b / 100:.2f}M'
        f.text(W - 60, y + 6, s, 16, GRAY, False, 'right')
    f.line([(zero, y0), (zero, y0 + rh * len(rows))], NAVY, 2)
    f.footer(KOSUGI_SRC[lang] + ('30㎡以上の成約。' if ja else 'Units of 30 m²+.'))
    return f.save('musashikosugi-tower-souba-henka')


def kosugi_shokai(lang):
    """個別紹介の流れ"""
    f, ja = Fig(lang), lang == 'ja'
    if ja:
        f.header('広告に載せられない物件も、個別にご紹介できます', 'ご希望を伺ってから、条件に合う物件をお一人ずつご案内します。')
        steps = [('ご希望を送る', 'フォームで、ご希望の棟・広さ・ご予算をお送りください'),
                 ('物件を探す', '不動産会社の間で共有されている物件から、条件に合うものを探します'),
                 ('個別にご紹介', '広告への掲載が認められていない物件も含めます'),
                 ('現地で内見', '気になる部屋を現地でご案内します')]
        box, items = 'お送りいただきたいこと', ['ご希望の棟（決まっていなければ「武蔵小杉のタワマン」で構いません）', '広さ・間取りと、ご予算の上限', '入居したい時期']
        note = '条件に合う物件が、すぐに見つからない場合もあります。'
    else:
        f.header('We can introduce units that cannot be advertised', 'Tell us what you are looking for, and we introduce matching units to you individually.')
        steps = [('Tell us your needs', 'Send the towers, size and budget you have in mind through the form'),
                 ('We search', 'We look through units shared among real estate companies'),
                 ('Introductions', 'We introduce matching units, including those not cleared for advertising'),
                 ('Viewing', 'We show you the units you like on site')]
        box, items = 'What to send us', ['The towers you like (or just "a tower in Musashikosugi")', 'Size, layout and maximum budget', 'When you would like to move in']
        note = 'A matching unit may not be available right away.'
    gap, y0, ch = 24, 155, 235
    cw = (W - 120 - gap * 3) / 4
    for i, (name, desc) in enumerate(steps):
        x = 60 + i * (cw + gap)
        f.card(x, y0, cw, ch, GOLD if i == 2 else BLUE)
        f.circle(x + 38, y0 + 48, 19, NAVY)
        f.text(x + 38, y0 + 55, str(i + 1), 20, WHITE, True, 'center')
        f.text(x + 20, y0 + 108, name, 22, NAVY, True)
        f.para(x + 20, y0 + 144, desc, 16, cw - 40, GRAY, lh=1.6)
        if i < 3:
            ax, ay = x + cw + gap / 2, y0 + ch / 2
            f.line([(ax - 4, ay - 8), (ax + 4, ay), (ax - 4, ay + 8)], GOLD, 3)
    by = y0 + ch + 24
    f.rect(60, by, W - 120, 180, WHITE, LINE, r=6)
    f.text(86, by + 44, box, 20, NAVY, True)
    for j, it in enumerate(items):
        f.circle(94, by + 78 + j * 36, 5, GOLD)
        f.text(112, by + 84 + j * 36, it, 17)
    f.footer(note)
    return f.save('musashikosugi-tower-souba-shokai')


# ======================= kaigai-kara-kounyu =======================

def kounyu_flow(lang):
    f = Fig(lang)
    T = {
        'ja': dict(
            title='日本に来なくても進められる購入の流れ',
            sub='契約から登記、支払いまで、海外にいながら進められます。',
            steps=[('物件の確認', '当社が現地で物件と周辺を確認し、結果をお伝えします'),
                   ('重要事項説明', '宅地建物取引士がオンラインで説明します（IT重説）'),
                   ('売買契約', '電子契約で結びます'),
                   ('登記', '司法書士が所有権移転の登記を申請します'),
                   ('代金の支払い', '海外から日本の口座へ送金します')],
            box='海外在住の方が用意するもの',
            items=['在留証明・署名証明（日本大使館・総領事館で発行）', '登記の国内連絡先（連絡先になる人の承諾書と印鑑証明書。いない場合は、その旨を記載）'],
            note='必要な書類は手続きの内容によって異なります。登記に必要な書類は司法書士が案内します。'),
        'en': dict(
            title='Buying property in Japan without travelling',
            sub='From the contract to registration and payment, each step can be handled from abroad.',
            steps=[('Checking the property', 'We visit the property and its surroundings and report in English'),
                   ('Explanation of important matters', 'Given online by a licensed specialist (takkenshi)'),
                   ('Sales contract', 'Signed electronically'),
                   ('Registration', 'A judicial scrivener files the transfer of ownership'),
                   ('Payment', 'International transfer to a Japanese account')],
            box='What you provide from abroad',
            items=['Proof of address and a notarised signature from your country',
                   'A contact person in Japan for the register, or a statement that there is none'],
            note='Required documents depend on the transaction. The judicial scrivener confirms the list.'),
    }[lang]
    f.header(T['title'], T['sub'])
    n, gap, x0, y0, ch = 5, 16, 60, 160, 250
    cw = (W - 120 - gap * (n - 1)) / n
    for i, (name, desc) in enumerate(T['steps']):
        x = x0 + i * (cw + gap)
        f.card(x, y0, cw, ch, BLUE if i % 2 == 0 else GOLD)
        f.circle(x + 34, y0 + 46, 18, NAVY)
        f.text(x + 34, y0 + 53, str(i + 1), 19, WHITE, True, 'center')
        size = 20 if lang == 'ja' else 18
        yy = f.para(x + 20, y0 + 100, name, size, cw - 40, NAVY, True, lh=1.35)
        f.para(x + 20, yy + 14, desc, 15 if lang == 'ja' else 14.5, cw - 40, GRAY, lh=1.6)
        if i < n - 1:
            ax = x + cw + gap / 2
            f.line([(ax - 4, y0 + ch / 2 - 7), (ax + 3, y0 + ch / 2), (ax - 4, y0 + ch / 2 + 7)], GOLD, 2.5)
    by = y0 + ch + 24
    f.rect(60, by, W - 120, 160, WHITE, LINE, r=6)
    f.text(86, by + 44, T['box'], 20, NAVY, True)
    for j, it in enumerate(T['items']):
        f.circle(94, by + 84 + j * 36 - 6, 5, GOLD)
        f.text(110, by + 84 + j * 36, it, 17, NAVY)
    f.footer(T['note'])
    return f.save('kaigai-kara-kounyu-flow')


def kounyu_madoguchi(lang):
    f = Fig(lang)
    T = {
        'ja': dict(
            title='海外から日本の不動産を持つときの3つの窓口',
            sub='役割はそれぞれ違います。必要かどうかも、窓口によって異なります。',
            rows=['何をするか', '必要か', '根拠'],
            cols=[('納税管理人', BLUE, ['税金の書類を受け取り、納める', '日本に住所がない所有者は、\n原則として届け出が必要', '国税通則法・地方税法']),
                  ('国内管理人', GOLD, ['マンションの総会で、\n議決権の行使などを行う', '選ぶことができる（任意）', '改正区分所有法\n（2026年4月施行）']),
                  ('国内連絡先', BLUE, ['登記簿に載り、\n届いた連絡を所有者に伝える', '登記の申請時に記載が必要\n（いない場合はその旨を記載）', '不動産登記法\n（2024年4月施行）'])],
            note='当社は3つとも日本語・英語でお引き受けしています。物件は全国に対応します。'),
        'en': dict(
            title='Three local roles for an owner living abroad',
            sub='Each role is different, and whether you need it differs too.',
            rows=['What it does', 'Needed?', 'Legal basis'],
            cols=[('Tax agent\n(nozei kanrinin)', BLUE, ['Receives tax notices and pays the tax', 'Generally required for an owner with no address in Japan', 'National Tax Act and Local Tax Act']),
                  ('Domestic administrator\n(kokunai kanrinin)', GOLD, ['Votes at condominium owners\' meetings on your instructions', 'Optional', 'Amended Unit Ownership Act (April 2026)']),
                  ('Contact person in Japan\n(kokunai renrakusaki)', BLUE, ['Recorded in the register and passes contact on to you', 'Must be stated when you register (or that there is none)', 'Real Property Registration Act (April 2024)'])],
            note='We take on all three in English and Japanese, for properties anywhere in Japan.'),
    }[lang]
    f.header(T['title'], T['sub'])
    lw_ = 150
    gap = 18
    cw = (W - 120 - lw_ - gap * 2) / 3
    y0, ch = 160, 440
    hy = 100 if lang == 'ja' else 112
    rows_y = [y0 + hy, y0 + hy + 115, y0 + hy + 230]
    for k, r in enumerate(T['rows']):
        f.text(60, rows_y[k] + 26, r, 17, GRAY)
    for i, (name, bar, cells) in enumerate(T['cols']):
        x = 60 + lw_ + i * (cw + gap)
        f.card(x, y0, cw, ch, bar)
        if lang == 'ja':
            f.text(x + cw / 2, y0 + 62, name, 25, bar if bar == GOLD else NAVY, True, 'center')
        else:
            a, b = name.split('\n')
            f.text(x + cw / 2, y0 + 52, a, 20, bar if bar == GOLD else NAVY, True, 'center')
            f.text(x + cw / 2, y0 + 80, b, 15, GRAY, False, 'center')
        for k, cell in enumerate(cells):
            f.line([(x + 18, rows_y[k] - 8), (x + cw - 18, rows_y[k] - 8)])
            lines = f.wrap(cell, 17, cw - 44)
            for m, ln in enumerate(lines):
                f.text(x + cw / 2, rows_y[k] + 26 + m * 26, ln, 17, NAVY, False, 'center')
    f.footer(T['note'])
    return f.save('kaigai-kara-kounyu-madoguchi')


def kounyu_broker_en():
    f = Fig('en')
    f.header('Who can act for you in a property purchase?',
             'Only a licensed real estate broker can negotiate and handle the contract for you.')
    cols = [('Listing platform', BLUE), ('Consultant', GOLD), ('Licensed broker', BLUE)]
    rows = [('Finds and translates listings', ['y', 'y', 'y']),
            ('Arranges viewings and documents', ['n', 'y', 'y']),
            ('Negotiates on your behalf', ['n', 'n', 'y']),
            ('Explains important matters', ['n', 'n', 'y']),
            ('Handles the sales contract', ['n', 'n', 'y']),
            ('Bound by the legal fee cap', ['-', 'n', 'y'])]
    lw_, gap = 360, 18
    cw = (W - 120 - lw_ - gap * 2) / 3
    y0, ch = 160, 440
    for i, (name, bar) in enumerate(cols):
        x = 60 + lw_ + i * (cw + gap)
        f.card(x, y0, cw, ch, bar)
        f.text(x + cw / 2, y0 + 56, name, 21, bar if bar == GOLD else NAVY, True, 'center')
    for k, (label, marks) in enumerate(rows):
        y = y0 + 110 + k * 54
        f.text(60, y + 7, label, 17, NAVY)
        for i, m in enumerate(marks):
            x = 60 + lw_ + i * (cw + gap)
            f.line([(x + 18, y - 27), (x + cw - 18, y - 27)])
            cx = x + cw / 2
            {'y': f.check, 'n': lambda a, b: f.cross(a, b), '-': lambda a, b: f.dash(a, b)}[m](cx, y)
    f.footer('A dash means not applicable. Look for the licence number, such as "Kanagawa Prefectural Governor (2) No. 30531".')
    return f.save('kaigai-kara-kounyu-broker')


def kounyu_shorui_ja():
    f = Fig('ja')
    f.header('海外在住で登記するときに使う書類', '日本に住んでいるときの書類の代わりに、次の書類を使うのが一般的です。')
    rows = [('印鑑証明書', '署名証明', '日本大使館・総領事館、または現地の公証人で作成'),
            ('住民票', '在留証明', '日本大使館・総領事館で発行'),
            ('（新たに必要）', '国内連絡先の登記（2024年4月から）', '連絡先になる人の承諾書と印鑑証明書（いない場合はその旨を記載）')]
    y0 = 165
    for k, (a, b, desc) in enumerate(rows):
        y = y0 + k * 140
        f.rect(60, y, 300, 110, WHITE, LINE, r=6)
        f.text(210, y + 64, a, 24 if k < 2 else 20, GRAY if k == 2 else NAVY, k < 2, 'center')
        f.line([(385, y + 55), (455, y + 55)], GOLD, 3)
        f.line([(442, y + 43), (456, y + 55), (442, y + 67)], GOLD, 3)
        f.card(480, y, W - 540, 110, GOLD if k == 1 else BLUE)
        f.text(510, y + 52, b, 25, NAVY, True)
        f.text(510, y + 86, desc, 17, GRAY)
    f.text(210, y0 - 14, '国内に住んでいるとき', 15, GRAY, align='center')
    f.text(510, y0 - 14, '海外に住んでいるとき', 15, GRAY)
    f.footer('必要な書類は、買う・売る・相続するなど手続きによって異なります。登記を担当する司法書士にご確認ください。')
    return f.save('kaigai-kara-kounyu-shorui')


def kounyu_ichinen(lang):
    """購入後1年の流れ（税と届出）"""
    f = Fig(lang)
    T = {
        'ja': dict(
            title='購入してから1年の間に届くもの・すること',
            sub='海外にいる間は、税金の書類を受け取る納税管理人が日本側の窓口になります。',
            steps=[('決済・引渡し', '所有権移転の登記を申請', 'Day 0'),
                   ('外為法の報告', '非居住者の取得は、\n20日以内に報告\n（2026年4月から\n自宅用も対象）', '20日以内'),
                   ('不動産取得税', '都道府県から\n納税通知書が届く', '数か月後'),
                   ('所有者の確定', 'この日の所有者に、\nその年の固定資産税がかかる', '1月1日'),
                   ('固定資産税', '市区町村から納税通知書が\n届き、年4回などで納める', '春〜初夏')],
            note='時期は自治体によって異なります。外為法上の非居住者にあたるかどうかは、事前にご確認ください。'),
        'en': dict(
            title='What arrives in the first year after you buy',
            sub='While you live abroad, your tax agent in Japan receives the tax notices for you.',
            steps=[('Closing', 'The transfer of ownership is filed for registration', 'Day 0'),
                   ('FEFTA report', 'A non-resident reports within 20 days, including for a home for own use (since April 2026)', 'Within 20 days'),
                   ('Acquisition tax', 'The prefecture sends a one-off real estate acquisition tax notice', 'Months later'),
                   ('Owner of record', 'Whoever owns the property on this date pays that year\'s fixed asset tax', '1 January'),
                   ('Fixed asset tax', 'The city sends the annual notice, usually payable in instalments', 'Spring–summer')],
            note='Timing varies by local authority. Please confirm in advance whether you count as a non-resident under FEFTA.'),
    }[lang]
    f.header(T['title'], T['sub'])
    y = 270
    x0, x1 = 160, W - 160
    f.line([(x0, y), (x1, y)], LINE, 4)
    n = len(T['steps'])
    cw = (x1 - x0) / (n - 1)
    for i, (name, desc, when) in enumerate(T['steps']):
        x = x0 + i * cw
        bar = GOLD if i == 3 else BLUE
        f.circle(x, y, 13, bar)
        f.circle(x, y, 5, WHITE)
        f.text(x, y - 40, when, 18 if lang == 'ja' else 16, bar, True, 'center')
        f.text(x, y + 56, name, 21 if lang == 'ja' else 18, NAVY, True, 'center')
        lines = f.wrap(desc, 15, 200)
        for m, ln in enumerate(lines):
            f.text(x, y + 92 + m * 24, ln, 15, GRAY, False, 'center')
    f.rect(60, 500, W - 120, 100, WHITE, LINE, r=6)
    f.rect(60, 500, 6, 100, GOLD)
    if lang == 'ja':
        f.text(90, 540, '納税管理人が受け取るもの', 18, NAVY, True)
        f.text(90, 574, '不動産取得税・固定資産税の納税通知書、そのほか税務署・市区町村・都道府県からの書類', 16, GRAY)
    else:
        f.text(90, 540, 'What your tax agent receives', 18, NAVY, True)
        f.text(90, 574, 'Acquisition tax and fixed asset tax notices, and other documents from the tax office, city and prefecture', 16, GRAY)
    f.footer(T['note'])
    return f.save('kaigai-kara-kounyu-ichinen')


def kounyu_tesuryo(lang):
    """価格帯別の仲介手数料（法定上限と当社）"""
    f = Fig(lang)
    prices = [30_000_000, 50_000_000, 100_000_000, 200_000_000]
    cap = [round((p * 0.03 + 60_000) * 1.1) for p in prices]
    ours = [round((p * 0.015 + 30_000) * 1.1) for p in prices]
    if lang == 'ja':
        f.header('物件価格ごとの仲介手数料（税込）', '法定上限と、当社の料金（法定上限の半額）の比較です。')
        plabel = ['3,000万円', '5,000万円', '1億円', '2億円']
        fmt = lambda v: f'{v:,}円'
        leg = ['法定上限（3%＋6万円＋税）', '当社（1.5%＋3万円＋税）']
        note = '当社サイト・ご紹介から新規にご相談いただいた場合。当社が預かる広告物件と、800万円以下の物件は対象外です。'
    else:
        f.header('Brokerage fee by property price (including tax)', 'The legal maximum compared with our fee, half the legal maximum.')
        plabel = ['¥30 million', '¥50 million', '¥100 million', '¥200 million']
        fmt = lambda v: f'¥{v:,}'
        leg = ['Legal maximum (3% + ¥60,000 + tax)', 'Our fee (1.5% + ¥30,000 + tax)']
        note = 'For new inquiries via this site or a referral. Our own listings and properties at ¥8 million or less are not eligible.'
    # 凡例
    f.rect(60, 146, 18, 18, BLUE); f.text(86, 162, leg[0], 16, NAVY)
    lx = 86 + f.width(leg[0], 16) + 40
    f.rect(lx - 26, 146, 18, 18, GOLD); f.text(lx, 162, leg[1], 16, NAVY)
    top, rowh = 205, 98
    labw, maxbar = 170, 700
    vmax = max(cap)
    for i, p in enumerate(plabel):
        y = top + i * rowh
        f.text(60, y + 38, p, 20, NAVY, True)
        for k, (v, col) in enumerate(((cap[i], BLUE), (ours[i], GOLD))):
            by = y + 8 + k * 38
            bw = max(4, maxbar * v / vmax)
            f.rect(60 + labw, by, bw, 26, col, r=3)
            f.text(60 + labw + bw + 14, by + 20, fmt(v), 17, NAVY, k == 1)
        if i < len(plabel) - 1:
            f.line([(60, y + rowh - 6), (W - 60, y + rowh - 6)])
    f.footer(note)
    return f.save('kaigai-kara-kounyu-tesuryo')


# ======================= yokohama-mansion-baikyaku-tesuryo =======================
YOKO = 'yokohama-mansion-baikyaku-tesuryo'
YOKO_EN = {'西区': 'Nishi', '中区': 'Naka', '神奈川区': 'Kanagawa', '都筑区': 'Tsuzuki', '港北区': 'Kohoku', '青葉区': 'Aoba',
           '鶴見区': 'Tsurumi', '戸塚区': 'Totsuka', '南区': 'Minami', '泉区': 'Izumi', '緑区': 'Midori', '瀬谷区': 'Seya',
           '磯子区': 'Isogo', '保土ケ谷区': 'Hodogaya', '栄区': 'Sakae', '金沢区': 'Kanazawa', '港南区': 'Konan', '旭区': 'Asahi'}


def yoko_hikaku(lang):
    """横浜市の3つの価格での、仲介手数料の上限と当社"""
    ja = lang == 'ja'
    f = Fig(lang)
    prices = (2500, 4100, 6000)
    cap = [round((p * 3 + 600) * 110) for p in prices]
    ours = [c // 2 for c in cap]
    if ja:
        f.header('横浜市のマンションを売るときの仲介手数料', '横浜市の成約価格の、下から4分の1・真ん中・上から4分の1で計算（税込）')
        leg = ['法定上限（3%＋6万円＋税）', '当社（1.5%＋3万円＋税）']
        tags = ('下から4分の1', '真ん中（中央値）', '上から4分の1')
        price = lambda p: f'{p:,}万円'
        fmt = lambda v: f'{v / 10000:g}万円'
        note = '当社の手数料は、当社サイト・ご紹介から新規にご相談いただいた売却が対象。800万円以下の物件は対象外。'
    else:
        f.header('Brokerage fee for selling a condo in Yokohama', 'At the lower quarter, middle and upper quarter of closed prices (incl. tax)')
        leg = ['Legal maximum (3% + ¥60,000 + tax)', 'Our fee (1.5% + ¥30,000 + tax)']
        tags = ('Lower quarter', 'Median', 'Upper quarter')
        price = lambda p: f'¥{p / 100:g} million'
        fmt = lambda v: f'¥{v:,}'
        note = 'Our fee is for new sale inquiries via our website or a referral. Not for properties at ¥8 million or less.'
    f.rect(60, 146, 20, 20, BLUE)
    f.text(90, 163, leg[0], 18, NAVY)
    lx = 90 + f.width(leg[0], 18) + 60
    f.rect(lx - 30, 146, 20, 20, GOLD)
    f.text(lx, 163, leg[1], 18, NAVY)
    for i, p in enumerate(prices):
        y = 190 + i * 138
        f.rect(60, y, W - 120, 124, WHITE, LINE, r=6)
        f.text(88, y + 56, price(p), 27, NAVY, True)
        f.text(88, y + 90, tags[i], 17, GRAY)
        for k, (v, col) in enumerate(((cap[i], BLUE), (ours[i], GOLD))):
            by = y + 18 + k * 46
            bw = 610 * v / cap[-1]
            f.rect(300, by, bw, 38, col, r=3)
            f.text(300 + bw + 16, by + 28, fmt(v), 23, NAVY, True)
    f.footer(note)
    return f.save(f'{YOKO}-hikaku')


def yoko_ku(lang):
    """横浜市18区の成約価格の中央値"""
    import csv
    ja = lang == 'ja'
    f = Fig(lang)
    with (OUT.parents[2] / 'data' / 'yokohama_mansion_ward.csv').open(encoding='utf-8') as fh:
        rows = [(r['区'], int(r['中央値_万円'])) for r in csv.DictReader(fh)]
    city = rows[0][1]
    rows = rows[1:]
    if ja:
        f.header('横浜市18区の、中古マンションの成約価格', f'成約価格の中央値（専有面積55㎡以上）。横浜市全体は{city:,}万円。')
    else:
        f.header('Closed condo prices in the 18 wards of Yokohama', f'Median closed price, 55 m² or more. Citywide median: ¥{city / 100:g} million.')
    vmax = rows[0][1]
    for i, (k, v) in enumerate(rows):
        x, y = 60 + (i // 9) * 550, 150 + (i % 9) * 51
        f.rect(x, y, 530, 45, WHITE, LINE, r=4)
        f.text(x + 16, y + 31, k if ja else YOKO_EN[k], 21, NAVY, True)
        bw = 235 * v / vmax
        f.rect(x + 145, y + 10, bw, 25, GOLD if v > city else BLUE, r=3)
        f.text(x + 145 + bw + 12, y + 31, f'{v:,}万円' if ja else f'¥{v / 100:g}M', 21, NAVY, True)
    f.footer('金色は市全体の中央値より高い区。国土交通省「不動産情報ライブラリ」2025年7月〜2026年6月の成約をもとに当社が集計。' if ja
             else 'Gold: above the citywide median. Our calculation from MLIT closed-price data, July 2025 to June 2026.')
    return f.save(f'{YOKO}-ku')


def yoko_tedori(lang):
    """4,100万円で売れたときの、手数料を引いた金額"""
    ja = lang == 'ja'
    f = Fig(lang)
    if ja:
        f.header('4,100万円で売れたとき、手数料を引くといくら残る？', '仲介手数料（税込）だけを引いた計算例です。')
        rows = ('売れた価格', '仲介手数料（税込）')
        cards = (('法定上限の場合', BLUE, '4,100万円', '−141.9万円', '3,958.1万円'), ('当社に依頼した場合', GOLD, '4,100万円', '−70.95万円', '4,029.05万円'))
        left, diff = '残る金額', '差は 70.95万円'
        note = 'ローンの残り・登記の費用・税金などは含みません。当社サイト・ご紹介からの新規のご相談が対象。800万円以下は対象外。'
    else:
        f.header('Selling at ¥41 million: what is left after the fee?', 'An example that subtracts only the brokerage fee, including tax.')
        rows = ('Sale price', 'Brokerage fee (incl. tax)')
        cards = (('At the legal maximum', BLUE, '¥41,000,000', '−¥1,419,000', '¥39,581,000'), ('With us', GOLD, '¥41,000,000', '−¥709,500', '¥40,290,500'))
        left, diff = 'Left after the fee', 'Difference: ¥709,500'
        note = 'Excludes mortgage, registration costs and tax. For new inquiries via our website or a referral; not at ¥8 million or less.'
    for i, (title, col, price, fee, net) in enumerate(cards):
        x, w = 60 + i * 550, 530
        f.card(x, 150, w, 330, col)
        f.text(x + 28, 206, title, 26, NAVY, True)
        for j, (a, b) in enumerate(zip(rows, (price, fee))):
            f.text(x + 28, 262 + j * 50, a, 21, GRAY)
            f.text(x + w - 28, 262 + j * 50, b, 24, NAVY, True, 'right')
        f.line([(x + 28, 340), (x + w - 28, 340)])
        f.text(x + 28, 384, left, 21, NAVY, True)
        f.text(x + w - 28, 446, net, 46, col, True, 'right')
    f.rect(60, 505, W - 120, 88, NAVY, r=6)
    f.text(W / 2, 561, diff, 34, WHITE, True, 'center')
    f.footer(note)
    return f.save(f'{YOKO}-tedori')


# ======================= souzoku-akiya-kojo-2028 =======================

def akiya_hayami(lang):
    """亡くなった年 × 売る年の控除額（令和9年度税制改正の大綱）"""
    f = Fig(lang)
    ja = lang == 'ja'
    lab = {3000: '3,000万円', 2000: '2,000万円', 1500: '1,500万円', None: '期限切れ', 0: '対象外'} if ja else {
        3000: '¥30M', 2000: '¥20M', 1500: '¥15M', None: 'Too late', 0: 'None'}
    f.header('相続空き家の控除額は、売る年で変わる' if ja else 'The year you sell changes the maximum deduction',
             '相続した人が1人か2人の場合の、1人あたりの上限です。2028年以後は大綱の内容（法律の成立前）。' if ja else
             'Per heir, when one or two people inherit. Figures from 2028 follow the reform outline, which is not law yet.')

    def limit(old, death, sale):
        last = death + 3
        if sale > last:
            return None
        if sale < 2028:
            return 3000 if old else 0
        return {(True, False): 3000, (True, True): 2000, (False, False): 2000, (False, True): 1500}[old, sale == last]
    style = {3000: (GOLD, WHITE), 2000: (BLUE, WHITE), 1500: ('#c9cfea', NAVY)}
    titles = ('1981年5月31日以前の家', '1981年6月〜2001年の家') if ja else ('Built by May 31, 1981', 'Built June 1981 to 2001')
    for i, (old, title) in enumerate(zip((True, False), titles)):
        x, w = 60 + i * 550, 530
        f.card(x, 145, w, 455, GOLD if old else BLUE)
        f.text(x + 24, 195, title, 25, NAVY, True)
        cx = lambda j: x + 104 + j * 104
        f.text(x + 24, 246, '死亡の年' if ja else 'Death in', 15, GRAY, True)
        for j, sale in enumerate((2027, 2028, 2029, 2030)):
            f.text(cx(j) + 49, 246, f'{sale}年売却' if ja else f'Sold {sale}', 15, GRAY, True, 'center')
        for r, death in enumerate((2024, 2025, 2026, 2027)):
            y = 264 + r * 80
            f.text(x + 24, y + 43, f'{death}年' if ja else str(death), 20, NAVY, True)
            for j, sale in enumerate((2027, 2028, 2029, 2030)):
                v = limit(old, death, sale)
                bg, fg = style.get(v, ('#f1efe9', GRAY))
                f.rect(cx(j), y, 98, 70, bg, r=5)
                f.text(cx(j) + 49, y + 42, lab[v], (18 if ja else 21) if v else 16, fg, bool(v), 'center')
    f.footer('財務省「令和9年度税制改正の大綱」をもとに作成。ほかの条件を満たす場合。相続した人が3人以上の場合は扱いが異なります。' if ja else
             'M = million. If the other conditions are met. Different limits apply to three or more heirs. Source: Ministry of Finance.')
    return f.save('souzoku-akiya-kojo-2028-hayami')


def akiya_zeigaku(lang):
    """利益3,000万円のときの控除額別の税額。日本語は国内居住（20.315%）、英語は海外在住（15.315%）"""
    f = Fig(lang)
    ja = lang == 'ja'
    rate = 0.20315 if ja else 0.15315
    f.header('控除額が変わると、税金はどのくらい違うか' if ja else 'What a smaller deduction costs a seller living abroad',
             '売却の利益が3,000万円の場合。税率20.315%（所有期間5年超）で計算。' if ja else
             'Income tax on a gain of ¥30 million, at 15.315% (property owned for more than five years).')
    for i, (ded, col) in enumerate(((3000, GOLD), (2000, BLUE), (1500, BLUE), (0, LIGHT))):
        y, tax = 150 + i * 116, (3000 - ded) * rate
        if ja:
            name, val = f'控除 {ded:,}万円' if ded else '控除なし', f'約{tax:,.0f}万円' if tax else '0円'
        else:
            name, val = f'¥{ded // 100} million off' if ded else 'No deduction', f'About ¥{tax / 100:.2f} million' if tax else '¥0'
        f.rect(60, y, W - 120, 102, WHITE, LINE, r=6)
        f.rect(60, y, 6, 102, col)
        f.text(92, y + 60, name, 23, NAVY, True)
        bw = (560 if ja else 480) * tax / (3000 * rate)
        if bw:
            f.rect(330, y + 28, bw, 46, col, r=4)
        f.text(330 + bw + (18 if bw else 0), y + 62, val, 28, NAVY, True)
    f.footer('所得税・復興特別所得税・住民税などの合計の目安。実際の税額は税理士または税務署にご確認ください。' if ja else
             'Assumes no residence tax. Tax in your country of residence is not included. Please confirm with a licensed tax accountant.')
    return f.save('souzoku-akiya-kojo-2028-zeigaku')


# ======================= kawasaki-mansion-baikyaku-tesuryo =======================
KAWA = 'kawasaki-mansion-baikyaku-tesuryo'
KAWA_NOTE = {'ja': '当社の手数料は、当社サイト・ご紹介から新規にご相談いただいた売却が対象。800万円以下の物件は対象外。',
             'en': 'Our fee is for new sale inquiries via our website or a referral. Not for properties at ¥8 million or less.'}
KAWA_EN = {'中原区': 'Nakahara', '幸区': 'Saiwai', '高津区': 'Takatsu', '川崎区': 'Kawasaki', '宮前区': 'Miyamae', '多摩区': 'Tama', '麻生区': 'Asao'}


def fee_yen(man):
    """成約価格（万円）→ 仲介手数料の法定上限（円、税込）。当社はこの半分"""
    return round((man * 3 + 600) * 110)


def oku(man):
    """12000 → 1億2,000万円"""
    a, b = divmod(man, 10000)
    return (f'{int(a)}億' if a else '') + (f'{b:,g}万円' if b else '円')


def fee_legend(f):
    x = 60
    labels = ('法定上限（3%＋6万円＋税）', '当社（1.5%＋3万円＋税）') if f.lang == 'ja' else ('Legal maximum (3% + ¥60,000 + tax)', 'Our fee (1.5% + ¥30,000 + tax)')
    for label, col in zip(labels, (BLUE, GOLD)):
        f.rect(x, 146, 20, 20, col)
        f.text(x + 30, 163, label, 18, NAVY)
        x += f.width(label, 18) + 90


def kawa_rows():
    with (OUT.parents[2] / 'data' / 'kawasaki_mansion_ward.csv').open(encoding='utf-8') as fh:
        return [(r['区分'], int(r['中央値_万円']), int(r['下位25%_万円']), int(r['上位25%_万円'])) for r in csv.DictReader(fh)]


def kawa_hikaku(lang):
    """川崎市の3つの価格での、仲介手数料の上限と当社"""
    ja = lang == 'ja'
    f = Fig(lang)
    _, mid, low, high = kawa_rows()[0]
    if ja:
        f.header('川崎市のマンションを売るときの仲介手数料', '川崎市の成約価格の、下から4分の1・真ん中・上から4分の1で計算（税込）')
        tags = ('下から4分の1', '真ん中（中央値）', '上から4分の1')
    else:
        f.header('Brokerage fee for selling a condo in Kawasaki', 'At the lower quarter, middle and upper quarter of closed prices (incl. tax)')
        tags = ('Lower quarter', 'Median', 'Upper quarter')
    fee_legend(f)
    for i, (p, tag) in enumerate(zip((low, mid, high), tags)):
        y = 190 + i * 138
        f.rect(60, y, W - 120, 124, WHITE, LINE, r=6)
        f.text(88, y + 56, oku(p) if ja else f'¥{p / 100:g} million', 27, NAVY, True)
        f.text(88, y + 90, tag, 17, GRAY)
        for k, (v, col) in enumerate(((fee_yen(p), BLUE), (fee_yen(p) / 2, GOLD))):
            by, bw = y + 18 + k * 46, 610 * v / fee_yen(high)
            f.rect(300, by, bw, 38, col, r=3)
            f.text(300 + bw + 16, by + 28, f'{v / 10000:g}万円' if ja else f'¥{v:,.0f}', 23, NAVY, True)
    f.footer(KAWA_NOTE[lang])
    return f.save(f'{KAWA}-hikaku')


def kawa_ku(lang):
    """7区の成約価格：真ん中の半分の幅と中央値"""
    ja = lang == 'ja'
    f = Fig(lang)
    rows = kawa_rows()
    city = rows[0][1]
    if ja:
        f.header('川崎市7区の、中古マンションの成約価格', f'帯は真ん中の半分の成約が入る幅、丸は中央値（専有面積55㎡以上）。市全体の中央値は{city:,}万円。')
    else:
        f.header('Closed condo prices in the seven wards of Kawasaki', f'Bar: middle half of sales. Dot: median (55 m² or more). Citywide median: ¥{city / 100:g} million.')
    x0, k = 190, 700 / 12000
    f.rect(60, 146, W - 120, 464, WHITE, LINE, r=6)
    for v in range(0, 12001, 2000):
        x = x0 + v * k
        f.line([(x, 160), (x, 570)], LINE, 1.2)
        f.text(x, 596, '0' if not v else oku(v) if ja else f'¥{v / 100:g}M', 14, GRAY, align='center')
    for i, (name, m, lo, hi) in enumerate(rows[1:8]):
        y = 188 + i * 57
        col = GOLD if m > city else BLUE
        f.text(88 if ja else 80, y + 8, name if ja else KAWA_EN[name], 22 if ja else 20, NAVY, True)
        f.rect(x0 + lo * k, y - 13, (hi - lo) * k, 26, '#e3d6b4' if m > city else '#ccd1ea', r=4)
        f.circle(x0 + m * k, y, 12, col)
        f.text(W - 88, y + 9, f'{m:,}万円' if ja else f'¥{m / 100:g} million', 25 if ja else 23, col, True, 'right')
    f.footer('金色は市全体の中央値より高い区。国土交通省「不動産情報ライブラリ」2025年7月〜2026年6月の成約をもとに当社が集計。' if ja
             else 'Gold: above the citywide median. Our calculation from MLIT closed-price data, July 2025 to June 2026.')
    return f.save(f'{KAWA}-ku')


def kawa_tower(lang):
    """武蔵小杉のタワーマンション別の手数料（成約10件以上）"""
    ja = lang == 'ja'
    f = Fig(lang)
    names = {'citytower': 'シティタワー武蔵小杉', 'gte': 'ガーデンタワーズイースト', 'gtw': 'ガーデンタワーズウエスト',
             'sft_midsky': 'ステーションフォレスト\n＋ミッドスカイ', 'kosugi_rieto': 'ザ・コスギタワー\n＋リエトコート2棟'}
    if not ja:
        names = {'citytower': 'City Tower', 'gte': 'Garden Towers East', 'gtw': 'Garden Towers West',
                 'sft_midsky': 'Station Forest Tower\n+ Mid Sky Tower', 'kosugi_rieto': 'The Kosugi Tower\n+ 2 Lieto Court towers'}
    with (OUT.parents[2] / 'data' / 'musashikosugi_tower_prices.csv').open(encoding='utf-8') as fh:
        got = {r['key']: r for r in csv.DictReader(fh)}
    rows = sorted(((n, round(float(got[k]['price_man']) / 10) * 10) for k, n in names.items()), key=lambda r: -r[1])
    if ja:
        f.header('武蔵小杉のタワーマンションを売るときの仲介手数料', '建物ごとの成約価格の平均で計算（税込）。成約が10件以上あった建物だけを載せています。')
    else:
        f.header('Brokerage fee for selling a tower condo in Musashi-Kosugi', 'At the average closed price of each building (incl. tax). Buildings with 10 or more sales.')
    fee_legend(f)
    for i, (name, p) in enumerate(rows):
        y = 184 + i * 86
        f.rect(60, y, W - 120, 78, WHITE, LINE, r=6)
        lines = name.split('\n')
        for j, ln in enumerate(lines):
            f.text(84, y + (47 if len(lines) == 1 else 34 + j * 26), ln, 20, NAVY, True)
        f.text(500, y + 47, '約' + oku(p) if ja else f'¥{p / 100:.1f} million', 20, GRAY, align='right')
        for n, (v, col) in enumerate(((fee_yen(p), BLUE), (fee_yen(p) / 2, GOLD))):
            by, bw = y + 9 + n * 32, 470 * v / fee_yen(rows[0][1])
            f.rect(525, by, bw, 27, col, r=3)
            f.text(525 + bw + 12, by + 22, f'約{v / 10000:.0f}万円' if ja else f'¥{v / 1e6:.2f}M', 20, NAVY, True)
    f.footer(KAWA_NOTE[lang])
    return f.save(f'{KAWA}-tower')


def kawa_tedori(lang):
    """5,000万円と1億2,000万円で、手数料を引いた残り"""
    ja = lang == 'ja'
    f = Fig(lang)
    if ja:
        f.header('手数料を引くと、いくら残る？', '仲介手数料（税込）だけを引いた計算例です。')
        tags, labels = ('川崎市の中央値', '武蔵小杉のタワーマンションの例'), ('法定上限の場合', '当社に依頼した場合')
    else:
        f.header('What is left after the fee?', 'Examples that subtract only the brokerage fee, including tax.')
        tags, labels = ('Citywide median in Kawasaki', 'Example: a tower condo in Musashi-Kosugi'), ('At the legal maximum', 'With us')
    for i, (p, tag) in enumerate(zip((5000, 12000), tags)):
        x, w = 60 + i * 550, 530
        f.card(x, 150, w, 345, NAVY)
        f.text(x + 28, 205, oku(p) + 'で売れたとき' if ja else f'Sold at ¥{p / 100:g} million', 27, NAVY, True)
        f.text(x + 28, 236, tag, 17, GRAY)
        for j, (label, col, fee) in enumerate(zip(labels, (BLUE, GOLD), (fee_yen(p), fee_yen(p) / 2))):
            y = 262 + j * 116
            f.line([(x + 28, y), (x + w - 28, y)])
            f.text(x + 28, y + 36, label, 20, NAVY, True)
            f.text(x + w - 28, y + 36, f'手数料 −{fee / 10000:g}万円' if ja else f'Fee −¥{fee:,.0f}', 18, GRAY, align='right')
            f.text(x + w - 28, y + 90, oku(round(p - fee / 10000, 2)) if ja else f'¥{p * 10000 - fee:,.0f}', 40, col, True, 'right')
        f.rect(x, 512, w, 84, NAVY, r=6)
        f.text(x + w / 2, 566, f'差は {fee_yen(p) / 20000:g}万円' if ja else f'Difference: ¥{fee_yen(p) / 2:,.0f}', 32, WHITE, True, 'center')
    f.footer('ローンの残り・登記の費用・税金などは含みません。当社サイト・ご紹介からの新規のご相談が対象。800万円以下は対象外。' if ja
             else 'Excludes mortgage, registration costs and tax. For new inquiries via our website or a referral; not at ¥8 million or less.')
    return f.save(f'{KAWA}-tedori')


def kawa_zeikin(lang):
    """自宅を1億2,000万円で売ったときの税金：所有10年以下と10年超"""
    ja = lang == 'ja'
    f = Fig(lang)
    price, cost, fee = 12000, 6500, fee_yen(12000) / 20000
    gain = round(price - cost - fee, 2)
    rest = round(gain - 3000, 2)
    if ja:
        f.header('自宅を1億2,000万円で売ったときの、税金の計算例', '所有期間は、売った年の1月1日時点で数えます。')
    else:
        f.header('Tax on a home sold for ¥120 million: an example', 'The time owned is counted as of 1 January of the year of sale.')
    f.rect(60, 146, W - 120, 176, WHITE, LINE, r=6)
    cells = (('売れた価格', oku(price)), ('買ったときの費用', f'−{cost:,}万円'), ('仲介手数料', f'−{fee:g}万円'), ('自宅の特例', '−3,000万円'), ('税金がかかる利益', f'{rest:,}万円'))
    if not ja:
        cells = (('Sale price', '¥120,000,000'), ('Purchase cost', f'−¥{cost * 10000:,}'), ('Brokerage fee', f'−¥{fee * 10000:,.0f}'),
                 ('Home deduction', '−¥30,000,000'), ('Taxable gain', f'¥{rest * 10000:,.0f}'))
    for i, (a, b) in enumerate(cells):
        x = 60 + 216 * i + 108
        last = i == 4
        f.text(x, 212, a, 18, NAVY if last else GRAY, last, 'center')
        f.text(x, 262, b, (26 if last else 24) if ja else 23, GOLD if last else NAVY, True, 'center')
        if i:
            f.line([(x - 108, 180), (x - 108, 288)])
    tax = [round(rest * r) for r in (0.20315, 0.1421)]
    for i, (t, rate, v, col) in enumerate((('所有10年以下（5年超）' if ja else 'Owned over 5, up to 10 years', '税率 20.315%' if ja else 'Rate: 20.315%', tax[0], BLUE),
                                             ('所有10年超' if ja else 'Owned over 10 years', '税率 14.21%' if ja else 'Rate: 14.21%', tax[1], GOLD))):
        x, w = 60 + i * 550, 530
        f.card(x, 342, w, 160, col)
        f.text(x + 28, 396, t, 25, NAVY, True)
        f.text(x + 28, 432, rate, 19, GRAY)
        f.text(x + w - 28, 470, f'約{v}万円' if ja else f'about ¥{v / 100:.2f} million', 46 if ja else 34, col, True, 'right')
    f.rect(60, 518, W - 120, 80, NAVY, r=6)
    f.text(W / 2, 569, f'差は 約{tax[0] - tax[1]}万円' if ja else f'Difference: about ¥{(tax[0] - tax[1]) / 100:.1f} million', 32, WHITE, True, 'center')
    f.footer('買ったときの費用は、建物の価値の減少を引いた後の額と仮定。手数料は当社の料金。税額は税理士または税務署にご確認ください。' if ja
             else 'Purchase cost is assumed, after depreciation of the building. The fee is ours. Ask a tax accountant or the tax office.')
    return f.save(f'{KAWA}-zeikin')


# ======================= eijuken-nashi-jutaku-loan =======================

LOAN = 'eijuken-nashi-jutaku-loan'


def loan_kikan(lang):
    """年収500万円・返済負担率35％・金利3％で、借入期間ごとに借りられる額"""
    ja = lang == 'ja'
    f = Fig(lang)
    if ja:
        f.header('借入期間が短いと、借りられる額は小さくなる', '年収500万円、年間の返済を年収の35％（175万円）までとした計算例。金利3％。')
    else:
        f.header('A shorter loan term means a smaller loan', 'Example: income ¥5 million, repayments up to 35% of income (¥1.75 million a year), 3% interest.')
    rate, month = 0.03 / 12, 5_000_000 * 0.35 / 12
    top = None
    for i, years in enumerate((35, 25, 20, 15)):
        amount = month * (1 - (1 + rate) ** (-12 * years)) / rate
        top = top or amount
        man = round(amount / 100000) * 10
        y, col = 146 + i * 116, GOLD if i == 0 else BLUE
        f.rect(60, y, W - 120, 104, WHITE, LINE, r=6)
        f.text(92, y + 65, f'{years}年' if ja else f'{years} years', 32 if ja else 28, NAVY, True)
        f.rect(240, y + 28, 500 * amount / top, 48, col, r=4)
        f.text(1112, y + 50, f'約{man:,}万円' if ja else f'about ¥{man / 100:.1f} million', 32 if ja else 27, col, True, 'right')
        times = amount / 5_000_000
        f.text(1112, y + 82, f'年収の約{times:.1f}倍' if ja else f'about {times:.1f} times income', 18, GRAY, align='right')
    f.footer('元利均等返済、ほかの借り入れなしと仮定した当社の試算。審査で使う金利と割合は、金融機関によって違います。' if ja
             else 'Our estimate: level payments, no other debts. Each lender uses its own rate and ratio.')
    return f.save(f'{LOAN}-kikan')


if __name__ == '__main__':
    only = sys.argv[1:]
    if not only or LOAN in only:
        for lang in ('ja', 'en'):
            print(loan_kikan(lang))
    if not only or KAWA in only:
        for lang in ('ja', 'en'):
            for draw in (kawa_hikaku, kawa_ku, kawa_tower, kawa_tedori, kawa_zeikin):
                print(draw(lang))
    if not only or 'souzoku-akiya-kojo-2028' in only:
        for lang in ('ja', 'en'):
            print(akiya_hayami(lang))
            print(akiya_zeigaku(lang))
    if not only or YOKO in only:
        for lang in ('ja', 'en'):
            for draw in (yoko_hikaku, yoko_ku, yoko_tedori):
                print(draw(lang))
    if not only or 'kaitori-chukai-chigai' in only:
        for lang in ('ja', 'en'):
            print(kaitori_uchiwake(lang))
            print(kaitori_tedori(lang))
    if not only or 'tochi-satei' in only:
        for lang in ('ja', 'en'):
            print(tochi_souba(lang))
            print(tochi_jouken(lang))
    if not only or 'souzoku-jikka-baikyaku' in only:
        for lang in ('ja', 'en'):
            print(jikka_kigen(lang))
            print(jikka_souba(lang))
    if not only or 'souzokuzei-fudosan-5nen' in only:
        for lang in ('ja', 'en'):
            print(souzoku_hikaku(lang))
            print(souzoku_kazoekata(lang))
            print(souzoku_mochikata(lang))
    if not only or 'kaigai-kara-baikyaku' in only:
        for lang in ('ja', 'en'):
            print(baikyaku_seisan(lang))
    if not only or 'kaigai-zaiju-touki-shorui' in only:
        for lang in ('ja', 'en'):
            print(touki_hayami(lang))
            print(touki_keishiki(lang))
            print(touki_junban(lang))
    if not only or 'keiyakusho-eigo' in only:
        for lang in ('ja', 'en'):
            print(keiyaku_yakuwari(lang))
            print(keiyaku_yougo(lang))
            print(keiyaku_junbi(lang))
    if not only or 'kokunai-renrakusaki' in only:
        for lang in ('ja', 'en'):
            print(renrakusaki_nagare(lang))
    if not only or 'tenkin-kaigai-funin-baikyaku' in only:
        for lang in ('ja', 'en'):
            print(tenkin_kigen(lang))
            print(tenkin_flow(lang))
    if not only or 'tenkin-jitaku-uru-kasu' in only:
        for lang in ('ja', 'en'):
            print(urukasu_kuhaku(lang))
            print(urukasu_hikaku(lang))
    if not only or 'musashikosugi-tower-souba' in only:
        for lang in ('ja', 'en'):
            for draw in (kosugi_haba, kosugi_ichioku, kosugi_henka, kosugi_shokai):
                print(draw(lang))
    if only and 'kaigai-kara-kounyu' not in only:
        sys.exit()
    for lang in ('ja', 'en'):
        print(kounyu_flow(lang))
        print(kounyu_madoguchi(lang))
        print(kounyu_ichinen(lang))
        print(kounyu_tesuryo(lang))
    print(kounyu_broker_en())
    print(kounyu_shorui_ja())
