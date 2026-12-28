"""川崎市の区別、中古マンション（専有55㎡以上）の成約価格の中央値と、築年ごとの中央値。記事「川崎市のマンション売却の手数料」で使う。

集計の方法は scripts/yokohama_mansion_ward.py と同じ（国交省 不動産情報ライブラリの成約価格情報、data/reinfolib/mansion_14_*.csv）。
出力：data/kawasaki_mansion_ward.csv　使い方：python scripts/kawasaki_mansion_ward.py [元データのフォルダ]
"""
import csv
import re
import sys
from pathlib import Path
from statistics import median, quantiles

ROOT = Path(__file__).resolve().parent.parent
LATEST = ('2025Q3', '2025Q4', '2026Q1', '2026Q2')
PREV = ('2024Q3', '2024Q4', '2025Q1', '2025Q2')
MIN_AREA = 55
BANDS = (('築10年以内', 2016, 2100), ('築11〜20年', 2006, 2015), ('築21〜30年', 1996, 2005), ('築31〜40年', 1986, 1995), ('築41年以上', 0, 1985))


def load(src, quarters):
    """[(区, 成約価格_万円, 建築年 or None)]"""
    out = []
    for q in quarters:
        with (src / f'mansion_14_{q}.csv').open(encoding='utf-8-sig') as f:
            for r in csv.DictReader(f):
                if not r['Municipality'].startswith('川崎市') or not r['TradePrice'] or not r['Area'] or float(r['Area']) < MIN_AREA:
                    continue
                y = re.match(r'(\d{4})年', r['BuildingYear'])
                out.append((r['Municipality'][3:], int(r['TradePrice']) / 1e4, int(y.group(1)) if y else None))
    return out


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'data' / 'reinfolib'
    cur, prev = load(src, LATEST), load(src, PREV)
    got, old = {'川崎市': [v for _, v, _ in cur]}, {'川崎市': [v for _, v, _ in prev]}
    for k, v, _ in cur:
        got.setdefault(k, []).append(v)
    for k, v, _ in prev:
        old.setdefault(k, []).append(v)
    rows = sorted(got.items(), key=lambda kv: (kv[0] != '川崎市', -median(kv[1])))
    rows += [(name, [v for _, v, y in cur if y and lo <= y <= hi]) for name, lo, hi in BANDS]
    old |= {name: [v for _, v, y in prev if y and lo <= y <= hi] for name, lo, hi in BANDS}
    with (ROOT / 'data' / 'kawasaki_mansion_ward.csv').open('w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['区分', '件数', '中央値_万円', '下位25%_万円', '上位25%_万円', '上限手数料_税込万円', '当社手数料_税込万円', '1年前の件数', '1年前の中央値_万円'])
        for k, v in rows:
            m = median(v)
            q1, _, q3 = quantiles(v, n=4, method='inclusive')
            fee = round((m * 3 + 600) * 110)  # 円
            row = [k, len(v), round(m), round(q1), round(q3), fee / 1e4, fee / 2e4, len(old[k]), round(median(old[k]))]
            w.writerow(row)
            print(*row)


if __name__ == '__main__':
    main()
