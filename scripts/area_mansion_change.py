"""横浜市・東京23区の区別、中古マンション（2005年以降に建築）の成約㎡単価の中央値を、2021年と2025年で比べる。
エリアページ（/area/yokohama/ ・ /area/tokyo-23ku/）の「4年間の値上がり」の表に使う。

元データは scripts/fetch_transactions.py で取得した国交省 不動産情報ライブラリの成約価格情報（data/reinfolib/mansion_*.csv）。
築年の条件と数え方は summarize_mansion.py と同じ。
出力：data/area_mansion_change.csv　使い方：python scripts/area_mansion_change.py [元データのフォルダ]
"""
import csv
import re
import sys
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent.parent
BUILT_FROM = 2005
AREAS = (('横浜市', '14', lambda r: r['Municipality'].startswith('横浜市')),
         ('東京23区', '13', lambda r: r['MunicipalityCode'].startswith('131')))


def load(src, pref, year):
    for q in range(1, 5):
        with (src / f'mansion_{pref}_{year}Q{q}.csv').open(encoding='utf-8-sig') as f:
            yield from csv.DictReader(f)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'data' / 'reinfolib'
    out = []
    for area, pref, cond in AREAS:
        units, built_all = {2021: {}, 2025: {}}, {}
        for year, by in units.items():
            for r in load(src, pref, year):
                if not cond(r) or not (r['TradePrice'].isdigit() and r['Area'].isdigit()):
                    continue
                m = re.match(r'(\d{4})年', r['BuildingYear'])
                if not m:
                    continue
                for k in (area, r['Municipality'].replace('横浜市', '')):
                    if year == 2025:
                        built_all.setdefault(k, []).append(int(m[1]))
                    if int(m[1]) >= BUILT_FROM:
                        by.setdefault(k, []).append(int(r['TradePrice']) / int(r['Area']) / 1e4)
        rows = []
        for k, b in units[2025].items():
            a = units[2021].get(k, [])
            rows.append([area, k, f'{median(a):.1f}', len(a), f'{median(b):.1f}', len(b),
                         int((median(b) / median(a) - 1) * 100 + 0.5), int(median(built_all[k]))])
        out += sorted(rows, key=lambda r: (r[1] != area, -float(r[4])))
    with (ROOT / 'data' / 'area_mansion_change.csv').open('w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['エリア', '区', '2021年_万円/㎡', '2021年_件数', '2025年_万円/㎡', '2025年_件数', '変化_%', '2025年成約の築年中央値（全築年）'])
        w.writerows(out)
    for r in out:
        print(*r)


if __name__ == '__main__':
    main()
