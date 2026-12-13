"""ブログ記事の図解（1200×675）を cairo で描く。

既存の図解（kaigai-kara-shiharai-wise.png など）と同じ見た目：生成りの背景、紺の見出し、
白いカードに青またはゴールドの帯、左下に注記、右下に katohpm.com。
出力：public/images/blog/<name>.png（日本語）と <name>-en.png（英語）
使い方：python3 scripts/blog_figures.py
"""
from pathlib import Path
import cairocffi as cairo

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
            items=['在留証明・署名証明（日本大使館・総領事館で発行）', '登記の国内連絡先（連絡先になる人の承諾書と印鑑証明書）'],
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
                   'A contact person in Japan for the property register (consent and seal certificate)'],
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
                  ('国内連絡先', BLUE, ['登記簿に載り、\n届いた連絡を所有者に伝える', '取得や住所変更の\n登記のときに登記する', '不動産登記法\n（2024年4月施行）'])],
            note='当社は3つとも日本語・英語でお引き受けしています。物件は全国に対応します。'),
        'en': dict(
            title='Three local roles for an owner living abroad',
            sub='Each role is different, and whether you need it differs too.',
            rows=['What it does', 'Needed?', 'Legal basis'],
            cols=[('Tax agent\n(nozei kanrinin)', BLUE, ['Receives tax notices and pays the tax', 'Generally required for an owner with no address in Japan', 'National Tax Act and Local Tax Act']),
                  ('Domestic administrator\n(kokunai kanrinin)', GOLD, ['Votes at condominium owners\' meetings on your instructions', 'Optional', 'Amended Unit Ownership Act (April 2026)']),
                  ('Contact person in Japan\n(kokunai renrakusaki)', BLUE, ['Recorded in the register and passes contact on to you', 'Registered when you acquire or update your address', 'Real Property Registration Act (April 2024)'])],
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
            ('（新たに必要）', '国内連絡先の登記', '連絡先になる人の承諾書と印鑑証明書（2024年4月から）')]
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


if __name__ == '__main__':
    for lang in ('ja', 'en'):
        print(kounyu_flow(lang))
        print(kounyu_madoguchi(lang))
    print(kounyu_broker_en())
    print(kounyu_shorui_ja())
