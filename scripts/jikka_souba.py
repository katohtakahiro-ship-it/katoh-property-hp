"""一都3県の主要都市の、古い戸建てと土地の価格（中央値）。記事「相続した実家を売るには」で使う。

国交省 不動産情報ライブラリ XIT001 の直近8四半期。戸建ては成約価格情報（priceClassification=02）、
土地は取引価格情報（01。成約価格情報には土地だけの取引が含まれない）。
対象：宅地で面積50〜300㎡、前面道路の幅が4m以上（建て替えにくい土地などの安い取引を除くため）。
比較用に、道路の条件を付けない件数と中央値も出す。
出力：data/jikka_souba.csv　使い方：python scripts/jikka_souba.py
"""
import csv
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from statistics import median, quantiles

from reinfolib import ROOT, get

# 都市名: 市区町村コード。千葉県は5市をまとめる（千葉市だけでは件数が少なく、花見川区に偏るため）
CITIES = {'東京23区': range(13101, 13124), '川崎市': range(14131, 14138), '横浜市': range(14101, 14119),
          'さいたま市': range(11101, 11111), '千葉市・市川市・船橋市・習志野市・浦安市': (*range(12101, 12107), 12203, 12204, 12216, 12227)}
QUARTERS = [(2024, 3), (2024, 4), (2025, 1), (2025, 2), (2025, 3), (2025, 4), (2026, 1), (2026, 2)]
# 戸建ての築年の範囲。1981年以前は「2000年以前」の内数（本文の補足用）
BANDS = {'戸建て（2000年以前）': (0, 2000), '戸建て（2001〜2015年）': (2001, 2015), '戸建て（1981年以前）': (0, 1981)}
LAND = '土地のみ'
KINDS = (*BANDS, LAND)
TYPES = {'01': '宅地(土地)', '02': '宅地(土地と建物)'}


def num(v):
    m = re.search(r'\d+(\.\d+)?', str(v or ''))
    return float(m[0]) if m else None


def fetch(job):
    pref, (y, q), pc = job
    rows = get('XIT001', year=y, quarter=q, area=pref, priceClassification=pc).get('data', [])
    return pc, [r for r in rows if r.get('Type') == TYPES[pc]]


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    got = {(c, k): [] for c in CITIES for k in KINDS}
    jobs = [(p, q, c) for p in ('11', '12', '13', '14') for q in QUARTERS for c in TYPES]
    with ThreadPoolExecutor(4) as ex:
        for pc, rows in ex.map(fetch, jobs):
            for r in rows:
                code = int(r['MunicipalityCode'])
                city = next((c for c, codes in CITIES.items() if code in codes), None)
                price, area, year = num(r.get('TradePrice')), num(r.get('Area')), num(r.get('BuildingYear'))
                if not city or not price or not area or not 50 <= area <= 300:
                    continue
                if pc == '01':
                    kinds = [LAND]
                else:
                    kinds = [k for k, (a, b) in BANDS.items() if year and a <= year <= b]
                for kind in kinds:
                    got[city, kind].append((price / 1e4, area, (num(r.get('Breadth')) or 0) >= 4))
    with (ROOT / 'data' / 'jikka_souba.csv').open('w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['都市', '種類', '件数', '価格中央値_万円', '下位25%_万円', '上位25%_万円', '面積中央値_m2',
                    '道路条件なし_件数', '道路条件なし_中央値_万円'])
        for (c, k), every in got.items():
            v = [x for x in every if x[2]]
            q1, q2, q3 = quantiles([x[0] for x in v], n=4, method='inclusive')
            row = [c, k, len(v), round(q2), round(q1), round(q3), round(median(x[1] for x in v)),
                   len(every), round(median(x[0] for x in every))]
            w.writerow(row)
            print(*row)


if __name__ == '__main__':
    main()
