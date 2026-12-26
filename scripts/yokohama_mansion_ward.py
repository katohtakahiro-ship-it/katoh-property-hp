"""横浜市の区別、中古マンション（専有55㎡以上）の成約価格の中央値。記事「横浜市のマンション売却の手数料」で使う。

元データは scripts/fetch_transactions.py で取得した国交省 不動産情報ライブラリの成約価格情報（data/reinfolib/mansion_14_*.csv）。
出力：data/yokohama_mansion_ward.csv　使い方：python scripts/yokohama_mansion_ward.py [元データのフォルダ]
"""
import csv
import sys
from pathlib import Path
from statistics import median, quantiles

ROOT = Path(__file__).resolve().parent.parent
QUARTERS = ('2025Q3', '2025Q4', '2026Q1', '2026Q2')
MIN_AREA = 55


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'data' / 'reinfolib'
    got = {'横浜市': []}
    for q in QUARTERS:
        with (src / f'mansion_14_{q}.csv').open(encoding='utf-8-sig') as f:
            for r in csv.DictReader(f):
                if not r['Municipality'].startswith('横浜市') or not r['TradePrice'] or not r['Area']:
                    continue
                if float(r['Area']) < MIN_AREA:
                    continue
                v = int(r['TradePrice']) / 1e4
                got['横浜市'].append(v)
                got.setdefault(r['Municipality'][3:], []).append(v)
    with (ROOT / 'data' / 'yokohama_mansion_ward.csv').open('w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['区', '件数', '中央値_万円', '下位25%_万円', '上位25%_万円', '上限手数料_税込万円', '当社手数料_税込万円'])
        for k, v in sorted(got.items(), key=lambda kv: (kv[0] != '横浜市', -median(kv[1]))):
            m = median(v)
            q1, _, q3 = quantiles(v, n=4, method='inclusive')
            # 整数演算で誤差を避ける：上限 (3%+6万)×1.1、当社 (1.5%+3万)×1.1
            row = [k, len(v), round(m), round(q1), round(q3), round((m * 3 + 600) * 11) / 1000, round((m * 3 + 600) * 11 / 2) / 1000]
            w.writerow(row)
            print(*row)


if __name__ == '__main__':
    main()
