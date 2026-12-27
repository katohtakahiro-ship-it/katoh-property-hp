"""一都3県の土地の㎡単価と、道路の幅・土地の形による差。記事「土地の査定」で使う。

国交省 不動産情報ライブラリ XIT001 の取引価格情報（priceClassification=01。成約価格情報には土地だけの取引がない）、
直近8四半期。対象：宅地(土地)、50〜300㎡、住居系の用途地域。
1. 都市別の㎡単価（前面道路の幅が4m以上）の中央値と真ん中の半分の幅
2. 条件別の水準：各取引の㎡単価 ÷ 同じ市区町村の基準（整形・道路4m以上の中央値）の中央値。
   場所の違いをならすための比べ方で、駅からの距離などの違いは残る
出力：data/tochi_satei.csv　使い方：python scripts/tochi_satei.py
"""
import csv
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from statistics import median, quantiles

from jikka_souba import CITIES, QUARTERS, fetch, num
from reinfolib import ROOT

REGULAR = {'長方形', 'ほぼ長方形', '正方形', 'ほぼ正方形', 'ほぼ整形'}
MIN_BASE = 20  # 基準の取引がこれより少ない市区町村は、条件別の比較に使わない


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    jobs = [(p, q, '01') for p in ('11', '12', '13', '14') for q in QUARTERS]
    rows = []
    with ThreadPoolExecutor(4) as ex:
        for _, got in ex.map(fetch, jobs):
            for r in got:
                price, area = num(r.get('TradePrice')), num(r.get('Area'))
                if price and area and 50 <= area <= 300 and '住居' in (r.get('CityPlanning') or ''):
                    rows.append((int(r['MunicipalityCode']), price / area / 1e4, num(r.get('Breadth')),
                                 r.get('LandShape') or '', area))
    print('取引', len(rows))
    out = [['区分', '項目', '件数', '中央値', '下位25%', '上位25%']]

    def add(kind, name, v, nd):
        a, b, c = quantiles(v, n=4, method='inclusive')
        out.append([kind, name, len(v), round(b, nd), round(a, nd), round(c, nd)])

    for city, codes in CITIES.items():
        v = [x for x in rows if x[0] in codes and (x[2] or 0) >= 4]
        add('都市別_万円/m2', city, [x[1] for x in v], 1)
        print(city, '面積中央値', median(x[4] for x in v))

    base = defaultdict(list)
    for code, unit, road, shape, _ in rows:
        if shape in REGULAR and (road or 0) >= 4:
            base[code].append(unit)
    base = {c: median(v) for c, v in base.items() if len(v) >= MIN_BASE}
    print('比較に使う市区町村', len(base))
    rel = [(unit / base[c], road, shape) for c, unit, road, shape, _ in rows if c in base]
    for name, ok in (('4m未満', lambda b: b < 4), ('4m以上6m未満', lambda b: 4 <= b < 6), ('6m以上', lambda b: b >= 6)):
        add('道路の幅（整形地）', name, [x for x, b, s in rel if b and s in REGULAR and ok(b)], 3)
    for name, ok in (('整形', lambda s: s in REGULAR), ('台形', lambda s: '台形' in s),
                     ('不整形', lambda s: s == '不整形'), ('袋地等', lambda s: s == '袋地等')):
        add('土地の形（道路4m以上）', name, [x for x, b, s in rel if (b or 0) >= 4 and ok(s)], 3)
    print('形の種類', sorted({s for *_, s in rel}))
    with (ROOT / 'data' / 'tochi_satei.csv').open('w', encoding='utf-8', newline='') as f:
        csv.writer(f).writerows(out)
    for r in out:
        print(*r)


if __name__ == '__main__':
    main()
