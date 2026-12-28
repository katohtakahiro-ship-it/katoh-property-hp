/**
 * エリアページ（/area/ の下）の内容。日英。2026-12-13 に川崎市、2026-12-27 に横浜市と東京23区を追加。
 * ルール（CLAUDE.md）: 見出しは質問文、直後に結論。売買を先、賃貸を後。範囲は「〜が中心」と書く。「無料」は使わない。
 * 相場の数値は buy-type-pages.ts の区別の表から作る（二重に持たない）。街の評価は書かず、データから言えることだけを書く。
 * 地価公示の順位は毎年変わるので、3月の公示のあとに LAND_ROWS と本文の年・金額を更新する（川崎の地図は scripts/kawasaki_area_maps.py、横浜・東京の地図と中扉絵は scripts/area_images.py）。横浜市のページの地価の表も同じ公示の値なので、あわせて更新する。
 */
import { siteFor } from '../config/site';
import type { Locale } from '../i18n';
import { API_NOTICE_HOUSE, BUY_TYPE_PATH, TOKYO_PRICES, WARD_PRICES, type BuyTypeKey, type TypeSection } from './buy-type-pages';

export type AreaKey = 'kawasaki' | 'yokohama' | 'tokyo';

export interface AreaContent {
  key: AreaKey;
  path: string;
  /** パンくず・フッターで使う短い名前 */
  label: string;
  /** <title> と h1（｜の前が h1） */
  title: string;
  description: string;
  eyebrow: string;
  lead: string;
  city: string;
  /** Service JSON-LD の areaServed の型（省略時は City） */
  areaType?: 'City' | 'AdministrativeArea';
  serviceType: string;
  sections: TypeSection[];
  faq: { q: string; a: string }[];
  relatedSlugs: string[];
  notes: string[];
  /** 「あわせて見る」に出す物件種別ページ */
  seeAlso: BuyTypeKey[];
  ctaTitle: string;
}

export const AREA_PATH: Record<AreaKey, Record<Locale, string>> = {
  kawasaki: { ja: '/area/kawasaki/', en: '/en/area/kawasaki/' },
  yokohama: { ja: '/area/yokohama/', en: '/en/area/yokohama/' },
  tokyo: { ja: '/area/tokyo-23ku/', en: '/en/area/tokyo/' },
};

/** 中古マンション（70㎡換算）・中古戸建て・新築戸建ての3つの表を、区名で1つにまとめる。中古マンションの高い順 */
function cityRows(locale: Locale, city: string): string[][] {
  const { condo, house, newHouse } = WARD_PRICES[locale];
  const short = (name: string) =>
    locale === 'ja' ? (name.includes('全体') ? name : name.replace(city, '')) : name.replace(`, ${city}`, '');
  return condo
    .filter((r) => r[0].includes(city))
    .map((r) => {
      const find = (rows: string[][]) => rows.find((x) => x[0] === r[0])?.[1] ?? '—';
      return [short(r[0]), r[2], find(house), find(newHouse)];
    });
}

/** 東京23区の3つの表を1つにまとめる。英語の戸建ての表は区名に Ward が付かないので、外してから照合する */
function tokyoRows(locale: Locale): string[][] {
  const { condo, house, newHouse } = TOKYO_PRICES[locale];
  const key = (name: string) => name.replace(' Ward', '');
  const find = (rows: string[][], name: string) => rows.find((x) => key(x[0]) === key(name))?.[1] ?? '—';
  return condo.map((r) => [key(r[0]), r[2], find(house, r[0]), find(newHouse, r[0])]);
}

/**
 * 2005年以降に建ったマンションの成約㎡単価の中央値（万円）。[日本語名, 英語名, 2021年, 2025年, 変化%, 2025年の件数]
 * data/area_mansion_change.csv（scripts/area_mansion_change.py）の値。どちらかの年が30件に満たない区は載せない。
 */
const CHANGE: Record<'yokohama' | 'tokyo', [string, string, number, number, number, number][]> = {
  yokohama: [
    ['横浜市（全体）', 'Yokohama (whole city)', 61.4, 82.9, 35, 1926],
    ['西区', 'Nishi Ward', 101.5, 121.6, 20, 234],
    ['神奈川区', 'Kanagawa Ward', 68.6, 100.0, 46, 202],
    ['中区', 'Naka Ward', 82.5, 100.0, 21, 199],
    ['青葉区', 'Aoba Ward', 68.0, 89.7, 32, 154],
    ['港北区', 'Kohoku Ward', 66.7, 88.6, 33, 249],
    ['都筑区', 'Tsuzuki Ward', 63.8, 78.4, 23, 150],
    ['港南区', 'Konan Ward', 49.3, 77.3, 57, 55],
    ['南区', 'Minami Ward', 57.1, 76.0, 33, 101],
    ['緑区', 'Midori Ward', 53.9, 73.8, 37, 59],
    ['鶴見区', 'Tsurumi Ward', 55.9, 71.4, 28, 141],
    ['保土ケ谷区', 'Hodogaya Ward', 55.0, 70.8, 29, 57],
    ['磯子区', 'Isogo Ward', 53.3, 65.9, 24, 82],
    ['戸塚区', 'Totsuka Ward', 51.6, 61.9, 20, 134],
    ['金沢区', 'Kanazawa Ward', 39.4, 52.9, 34, 39],
  ],
  tokyo: [
    ['東京23区（全体）', 'Tokyo 23 wards (all)', 100.0, 137.5, 38, 10136],
    ['港区', 'Minato Ward', 145.0, 244.4, 69, 823],
    ['渋谷区', 'Shibuya Ward', 147.3, 220.0, 49, 345],
    ['千代田区', 'Chiyoda Ward', 132.5, 200.0, 51, 188],
    ['中央区', 'Chuo Ward', 114.4, 200.0, 75, 976],
    ['目黒区', 'Meguro Ward', 126.7, 184.6, 46, 243],
    ['新宿区', 'Shinjuku Ward', 122.7, 171.4, 40, 558],
    ['品川区', 'Shinagawa Ward', 114.1, 171.4, 50, 598],
    ['文京区', 'Bunkyo Ward', 120.0, 165.7, 38, 327],
    ['江東区', 'Koto Ward', 93.3, 150.0, 61, 1083],
    ['豊島区', 'Toshima Ward', 106.9, 144.0, 35, 303],
    ['世田谷区', 'Setagaya Ward', 95.7, 128.6, 34, 613],
    ['中野区', 'Nakano Ward', 97.1, 126.7, 30, 260],
    ['台東区', 'Taito Ward', 95.7, 121.8, 27, 414],
    ['杉並区', 'Suginami Ward', 91.4, 117.1, 28, 301],
    ['荒川区', 'Arakawa Ward', 72.7, 103.6, 42, 272],
    ['墨田区', 'Sumida Ward', 86.7, 103.5, 19, 366],
    ['北区', 'Kita Ward', 81.3, 102.0, 25, 326],
    ['大田区', 'Ota Ward', 80.0, 100.0, 25, 463],
    ['練馬区', 'Nerima Ward', 71.4, 92.0, 29, 325],
    ['板橋区', 'Itabashi Ward', 69.3, 90.0, 30, 386],
    ['葛飾区', 'Katsushika Ward', 58.7, 83.0, 41, 256],
    ['江戸川区', 'Edogawa Ward', 64.8, 82.9, 28, 314],
    ['足立区', 'Adachi Ward', 53.5, 78.6, 47, 396],
  ],
};
const CHANGE_HEAD: Record<Locale, string[]> = {
  ja: ['区', '変化', '2021年', '2025年', '2025年の件数'],
  en: ['Ward', 'Change', '2021', '2025', 'Deals in 2025'],
};
function changeRows(locale: Locale, area: keyof typeof CHANGE): string[][] {
  const ja = locale === 'ja';
  const price = (man: number) => (ja ? `${man.toFixed(1)}万円` : `¥${Math.round(man * 10000).toLocaleString('en-US')}`);
  return CHANGE[area].map(([nameJa, nameEn, before, after, pct, count]) => [
    ja ? nameJa : nameEn,
    // スマホでは右の列が隠れるので、変化を先に出す
    `${ja ? '＋' : '+'}${pct}%`,
    price(before),
    price(after),
    `${count.toLocaleString('en-US')}${ja ? '件' : ''}`,
  ]);
}

/** 令和8年（2026年）地価公示、神奈川県の住宅地の上位5地点（県公表の公示価格一覧を当社で並べ替え） */
const LAND_ROWS_JA: string[][] = [
  ['川崎市中原区小杉町2丁目', '90.5万円', '＋7.0%'],
  ['横浜市中区山手町', '82.0万円', '＋2.5%'],
  ['横浜市西区中央1丁目', '77.8万円', '＋14.4%'],
  ['川崎市高津区久本3丁目', '71.2万円', '＋8.9%'],
  ['横浜市港北区日吉本町1丁目', '67.8万円', '＋3.0%'],
];
const LAND_ROWS_EN: string[][] = [
  ['Kosugimachi 2-chome, Nakahara Ward, Kawasaki', '¥905,000', '+7.0%'],
  ['Yamatecho, Naka Ward, Yokohama', '¥820,000', '+2.5%'],
  ['Chuo 1-chome, Nishi Ward, Yokohama', '¥778,000', '+14.4%'],
  ['Hisamoto 3-chome, Takatsu Ward, Kawasaki', '¥712,000', '+8.9%'],
  ['Hiyoshihoncho 1-chome, Kohoku Ward, Yokohama', '¥678,000', '+3.0%'],
];

export function getAreaPages(locale: Locale): Record<AreaKey, AreaContent> {
  const S = siteFor(locale);
  if (locale === 'ja') {
    return {
      kawasaki: {
        key: 'kawasaki',
        path: AREA_PATH.kawasaki.ja,
        label: '川崎市の不動産',
        title: '川崎市で不動産を買う・売る方へ｜区ごとの成約価格と仲介手数料半額',
        description: `川崎市7区の中古マンション・中古戸建て・新築戸建ての成約価格（2025年、国の成約データ）を1つの表にまとめました。2026年の地価公示で神奈川県の住宅地の最高価格となった武蔵小杉・小杉町2丁目の場所も地図で紹介。売買の仲介手数料は${S.fees.sale}です。`,
        eyebrow: 'Kawasaki',
        lead: `川崎市中原区の不動産会社です。武蔵小杉を中心に川崎市の全7区で、マンションと戸建ての購入・売却を仲介手数料${S.fees.sale}で仲介します。`,
        city: '川崎市',
        serviceType: '川崎市の不動産売買仲介',
        sections: [
          {
            q: '川崎市の不動産、区ごとの相場はどれくらいですか？',
            divider: { src: '/images/area/section-souba.png', alt: '川崎市の相場' },
            a: '2025年に成約した中古マンションの中央値は、川崎市全体で約4,530万円（70㎡換算）です。一番高い中原区は約7,300万円、一番低い麻生区は約2,760万円で、区によって2.6倍の差があります。',
            figure: {
              src: '/images/area/kawasaki-condo-map.png',
              alt: '川崎市の区ごとの中古マンション成約価格（2025年、70㎡換算の中央値）を色の濃さで示した地図。中原区7,300万円、幸区5,520万円、高津区4,390万円、川崎区4,200万円、宮前区3,750万円、多摩区3,220万円、麻生区2,760万円。',
              width: 1500,
              height: 1106,
            },
            table: {
              caption: '川崎市の区ごとの成約価格（2025年、中央値。中古マンションは70㎡換算）',
              head: ['区', '中古マンション', '中古戸建て', '新築・築浅'],
              rows: cityRows('ja', '川崎市'),
              note: '出典：国土交通省 不動産情報ライブラリ（成約価格情報）をもとに当社集計。2025年1〜12月。中古マンションは成約㎡単価の中央値に70㎡を掛けた額。中古戸建ては2023年以前、新築・築浅戸建ては2024年以降に建った建物の付いた土地の成約価格。件数の少ない区は数字のぶれが大きくなります。',
            },
            body: ['戸建ては、マンションほど区の差が大きくありません。マンションが一番安い麻生区でも、中古戸建ての中央値は市全体と同じ4,400万円です。土地が広い（中央値160㎡）ためで、1㎡あたりの価格が低くても1軒の価格は下がりにくくなっています。'],
          },
          {
            q: '川崎市の7区には、それぞれどんな特徴がありますか？',
            a: '駅前にマンションが多い中原区・幸区は、マンションが高く戸建ての土地が狭めです。北西側の宮前区・多摩区・麻生区は、マンションの価格が抑えめで、戸建ての土地が広くなります。',
            list: [
              '中原区（武蔵小杉・元住吉・武蔵新城）：3種類とも市内で一番高い区です。戸建ての土地は中古65㎡、新築60㎡と狭めです。40階以上のタワーマンション11棟のうち9棟があります',
              '幸区（川崎駅西口・新川崎・鹿島田）：中古マンションは中原区に次ぐ約5,520万円です。20階以上のタワーマンションは20棟で市内最多。新築戸建ての土地は55㎡で、市内で一番狭くなっています',
              '高津区（溝の口・二子新地）：戸建ては中古4,500万円、新築5,800万円で、どちらも中原区に次ぐ2番目です',
              '川崎区（川崎駅東口・大師）：中古マンションは約4,200万円、中古戸建ては4,100万円で、どちらも市全体の中央値を少し下回ります',
              '宮前区（鷺沼・宮前平）：戸建ては中古3,800万円、新築4,800万円で、市内で一番抑えめです。中古戸建ての土地は125㎡あります',
              '多摩区（登戸・向ヶ丘遊園）：中古マンションは約3,220万円。新築戸建ては5,300万円で、市全体（5,100万円）を上回ります',
              '麻生区（新百合ヶ丘）：中古マンションは約2,760万円で市内で一番抑えめです。戸建ての土地は中古160㎡、新築125㎡で、市内で一番広くなっています',
            ],
            links: [{ label: '川崎市のタワーマンション、区ごとの棟数と物件一覧（記事）', href: '/blog/kawasaki-tower-mansion-ku-betsu/' }, { label: '川崎市内最大のマンション、パークシティ新川崎の売却・購入（記事）', href: '/blog/park-city-shinkawasaki/' }],
          },
          {
            q: '神奈川県で一番地価の高い住宅地は、武蔵小杉ですか？',
            divider: { src: '/images/area/section-kosugi.png', alt: '武蔵小杉' },
            a: 'はい。2026年（令和8年）の地価公示で、神奈川県の住宅地の最高価格は川崎市中原区小杉町2丁目の1㎡あたり90.5万円でした。武蔵小杉駅から道のり約700mの地点で、2025年（84.6万円）に続く県内1位です。',
            figure: {
              src: '/images/area/kosugi-2chome-map.png',
              alt: '小杉町2丁目の場所を示した地図。武蔵小杉駅の北西、JR南武線の北側にある南北に細長い町で、地価公示の標準地「川崎中原-12」（2026年、1㎡あたり90.5万円）はその北寄りにある。東側に新丸子駅。',
              width: 1500,
              height: 1252,
            },
            table: {
              caption: '神奈川県の住宅地、地価公示の上位5地点（2026年1月1日時点）',
              head: ['所在地', '1㎡あたり', '前年比'],
              rows: LAND_ROWS_JA,
              note: '出典：国土交通省 地価公示、神奈川県「令和8年地価公示（神奈川県分）」の公示価格一覧を当社で並べ替え。小杉町2丁目の地点は標準地「川崎中原-12」で、マンション・一般住宅・事業所の多い住宅地（第一種住居地域）にある共同住宅の敷地です。',
            },
            body: [
              'これは国が選んだ標準地どうしを比べた順位で、武蔵小杉周辺の住宅地がすべて県内一高いという意味ではありません。7月1日時点で別の地点を調べる神奈川県の地価調査（2026年）では、1位は横浜市中区山手町の78.1万円で、中原区小杉御殿町2丁目の65.5万円は3位でした。',
              '4位の高津区久本3丁目は溝の口の近くで、県内の上位5地点のうち2つが川崎市です。',
            ],
            links: [
              { label: '神奈川県 令和8年地価公示（神奈川県分）', href: 'https://www.pref.kanagawa.jp/docs/h4k/cnt/f4920/r08kouji.html', external: true },
              { label: '神奈川県 令和8年地価調査', href: 'https://www.pref.kanagawa.jp/docs/h4k/cnt/f4920/r08chousa.html', external: true },
            ],
          },
          {
            q: '武蔵小杉の中古マンションはいくらで売れていますか？',
            a: '武蔵小杉駅周辺の2005年以降に建ったマンションは、2025年の成約㎡単価の中央値が150.0万円でした。70㎡に換算すると約1億500万円で、2021年（97.3万円）から4年で54%上がっています。',
            body: ['同じ条件の川崎市全体は90.0万円、東京23区は137.5万円です。武蔵小杉は2024年に23区の中央値を上回りました。'],
            links: [{ label: '武蔵小杉の中古マンションは東京23区を超えたのか？（記事）', href: '/blog/musashikosugi-mansion-2021-2025/' }],
          },
          {
            q: '川崎市で家を買う・売るときの仲介手数料はいくらですか？',
            divider: { src: '/images/area/section-soudan.png', alt: '買う・売る・借りる' },
            a: `${S.fees.sale}です。中原区の中古マンションの目安7,300万円なら1,237,500円（税込）で、法定上限（2,475,000円）との差は1,237,500円になります。`,
            body: [S.fees.condition, '購入でも売却でも同じ率です。費用が発生するのは成約時のみです。'],
          },
          {
            q: '川崎市のマンションや家を売るときは、何から始めればよいですか？',
            a: '川崎市7区の中古マンションは、当社サイトの簡易査定で価格の目安をその場で確かめられます。お名前やご連絡先の入力はいりません。',
            body: ['戸建てと土地は、フォームで所在地をお送りください。国の成約データと周辺の事例をもとに、根拠を示して価格の目安をご説明します。', 'マンションの売却は、7区ごとの手数料と、武蔵小杉のタワーマンションの手取りや税金の計算例を記事にまとめています。記事の成約価格は、専有面積55㎡以上の部屋を2025年7月〜2026年6月で集計したものなので、このページの表とは金額が異なります。'],
            links: [
              { label: '川崎市のマンション簡易査定', href: '/sell/satei/' },
              { label: '川崎市のマンション売却、仲介手数料と手取りの目安（記事）', href: '/blog/kawasaki-mansion-baikyaku-tesuryo/' },
              { label: '川崎・横浜で住まいを売りたい方へ', href: '/sell/' },
            ],
          },
          {
            q: '川崎市で物件を探すときは、どのページを見ればよいですか？',
            a: '物件の種類ごとに、区別の相場と購入前の確認点をまとめています。SUUMO などで見つけた物件の URL を送っていただければ、当社で仲介できるかを確認します。',
            links: [
              { label: '川崎・横浜の新築戸建て', href: BUY_TYPE_PATH['shinchiku-kodate'].ja },
              { label: '川崎・横浜の中古マンション', href: BUY_TYPE_PATH['chuko-mansion'].ja },
              { label: '川崎・横浜の中古戸建て', href: BUY_TYPE_PATH['chuko-kodate'].ja },
            ],
          },
          {
            q: '川崎市の賃貸も相談できますか？',
            a: `はい。お部屋探しの仲介手数料は${S.fees.rent}です。`,
            body: [S.fees.conditionRent, '貸主様からお預かりする借主募集と入居後の管理は、川崎市・横浜市・東京23区の物件が中心です。'],
            links: [{ label: '借りたい方へ', href: '/rent/' }, { label: '貸したい方へ', href: '/rent-out/' }],
          },
        ],
        faq: [
          { q: '川崎市で不動産が一番高い区はどこですか？', a: '中原区です。2025年の成約価格の中央値は、中古マンションが約7,300万円（70㎡換算）、中古戸建てが5,700万円、新築・築浅戸建てが6,800万円で、3種類とも市内で一番高くなっています（国土交通省の成約価格情報を当社集計）。' },
          { q: '川崎市で土地の広い戸建てが多いのはどの区ですか？', a: '麻生区です。2025年に成約した戸建ての土地面積の中央値は、中古が160㎡、新築・築浅が125㎡で、どちらも市内で一番広くなっています。中古では宮前区と多摩区も125㎡あります。' },
          { q: '神奈川県で一番地価の高い住宅地はどこですか？', a: '2026年（令和8年）の地価公示では、川崎市中原区小杉町2丁目の1㎡あたり90.5万円が県内の住宅地で最高でした。武蔵小杉駅から道のり約700mの地点です。地点の異なる神奈川県の地価調査（2026年7月1日時点）では、横浜市中区山手町の78.1万円が1位です。' },
          { q: '購入の仲介手数料が半額になる条件はありますか？', a: S.fees.conditionFaq.buy },
          { q: '売却の仲介手数料が半額になる条件はありますか？', a: S.fees.conditionFaq.sell },
          { q: '来店は必要ですか？', a: '不要です。ご相談と契約手続きはフォーム・LINE・オンラインで進め、内見は現地でご案内します。' },
        ],
        relatedSlugs: ['kawasaki-mansion-baikyaku-tesuryo', 'musashikosugi-mansion-2021-2025', 'kawasaki-tower-mansion-ku-betsu'],
        notes: [API_NOTICE_HOUSE.ja],
        seeAlso: ['shinchiku-kodate', 'chuko-mansion', 'chuko-kodate'],
        ctaTitle: '川崎市の売買のご相談',
      },
      yokohama: {
        key: 'yokohama',
        path: AREA_PATH.yokohama.ja,
        label: '横浜市の不動産',
        title: '横浜市で不動産を買う・売る方へ｜区ごとの成約価格と仲介手数料半額',
        description: `横浜市18区の中古マンション・中古戸建て・新築戸建ての成約価格（2025年、国の成約データ）を1つの表にまとめました。2021年からの区ごとの値上がりと、2026年の地価公示で市内の住宅地が高い地点も紹介。売買の仲介手数料は${S.fees.sale}です。`,
        eyebrow: 'Yokohama',
        lead: `横浜市の全18区で、マンションと戸建ての購入・売却を仲介手数料${S.fees.sale}で仲介します。代表の加藤隆寛は、横浜生まれ横浜育ちの宅地建物取引士です。`,
        city: '横浜市',
        serviceType: '横浜市の不動産売買仲介',
        sections: [
          {
            q: '横浜市の不動産、区ごとの相場はどれくらいですか？',
            divider: { src: '/images/area/section-yokohama.png', alt: '横浜市の相場' },
            a: '2025年に成約した中古マンションの中央値は、横浜市全体で約3,620万円（70㎡換算）です。一番高い西区は約6,800万円、一番低い旭区は約1,820万円で、区によって3.7倍の差があります。',
            figure: {
              src: '/images/area/yokohama-condo-map.png',
              alt: '横浜市の区ごとの中古マンション成約価格（2025年、70㎡換算の中央値）を色の濃さで示した地図。西区6,800万円、中区5,250万円、神奈川区4,710万円、港北区4,390万円、都筑区4,300万円が高く、金沢区1,970万円、旭区1,820万円が低い。全18区の金額は下の表に掲載。',
              width: 1500,
              height: 2052,
            },
            table: {
              caption: '横浜市の区ごとの成約価格（2025年、中央値。中古マンションは70㎡換算）',
              head: ['区', '中古マンション', '中古戸建て', '新築・築浅'],
              rows: cityRows('ja', '横浜市'),
              note: '出典：国土交通省 不動産情報ライブラリ（成約価格情報）をもとに当社集計。2025年1〜12月。中古マンションは成約㎡単価の中央値に70㎡を掛けた額。中古戸建ては2023年以前、新築・築浅戸建ては2024年以降に建った建物の付いた土地の成約価格。件数の少ない区（マンションは瀬谷区、戸建ては西区・中区、新築は都筑区など）は数字のぶれが大きくなります。',
            },
            body: ['戸建ては順番が変わります。中古も新築も一番高いのは都筑区で、青葉区・港北区が続きます。マンションが市内で一番高い西区は、中古戸建てでは4番目です。'],
          },
          {
            q: '横浜市の18区には、それぞれどんな特徴がありますか？',
            a: '海側の西区・中区はマンションが高く、北部の都筑区・青葉区・港北区は戸建てが高くなっています。西部と南部の区は、マンションも戸建ても価格がおおむね抑えめです。',
            list: [
              '西区・中区（横浜駅・みなとみらい・山手）：中古マンションは約6,800万円と約5,250万円で、市内の1位と2位です。中区の新築戸建ては4,400万円で、戸塚区と並んで市内で一番抑えめです',
              '都筑区・青葉区・港北区（港北ニュータウン・たまプラーザ・日吉）：中古戸建ては6,450万円・5,850万円・5,500万円で、市内の上位3区です。中古戸建ての土地は都筑区170㎡、青葉区165㎡と広く、港北区は110㎡です',
              '神奈川区・鶴見区（東神奈川・鶴見）：中古マンションは約4,710万円と約3,500万円。新築戸建てはどちらも5,200万円です',
              '緑区・旭区・瀬谷区・泉区（長津田・二俣川・瀬谷・いずみ中央）：中古マンションは約1,820万〜2,990万円。中古戸建ての土地は125〜150㎡あります。新築戸建ては緑区が5,400万円で、市全体（5,000万円）を上回ります',
              '戸塚区・栄区・港南区（戸塚・本郷台・上大岡）：中古マンションは約2,330万〜2,960万円、中古戸建ては3,300万〜3,800万円です。栄区は戸建ての土地が広く、中古170㎡、新築165㎡です',
              '南区・保土ケ谷区・磯子区・金沢区（弘明寺・保土ケ谷・磯子・金沢文庫）：中古戸建ては3,200万〜3,600万円で、市全体（4,000万円）を下回ります。金沢区は中古戸建ての土地が165㎡と広めです',
            ],
          },
          {
            q: '横浜市のマンションは、4年でどれくらい値上がりしましたか？',
            divider: { src: '/images/area/section-kakaku.png', alt: '4年間の値上がり' },
            a: '2005年以降に建ったマンションの成約㎡単価（中央値）は、横浜市全体で2021年の61.4万円から2025年の82.9万円へ、4年で35%上がりました。上昇率は港南区（57%）と神奈川区（46%）が大きく、西区と戸塚区（20%）が小さめです。',
            table: {
              caption: '2005年以降に建ったマンションの成約㎡単価（中央値）の変化',
              head: CHANGE_HEAD.ja,
              rows: changeRows('ja', 'yokohama'),
              note: '出典：国土交通省 不動産情報ライブラリ（成約価格情報）をもとに当社集計。各年1〜12月。どちらかの年の件数が30件に満たない瀬谷区・泉区・栄区・旭区は載せていません。同じ部屋の値上がりではなく、その年に売れた物件どうしの比較です。売れた物件の築年や場所の違いも含みます。',
            },
            body: [
              '区の相場を見るときは、築年にも注意が必要です。中古マンションの中央値が低い旭区・金沢区・港南区・磯子区では、成約した物件の築年の中央値が1986〜1991年で、市全体（1998年）より古くなっています。',
              '港南区は、すべての築年を合わせると1㎡33.3万円ですが、2005年以降の建物に絞ると77.3万円です。区の中央値だけで、新しめのマンションの価格は判断できません。',
            ],
          },
          {
            q: '横浜市で地価の高い住宅地はどこですか？',
            a: '2026年（令和8年）の地価公示では、中区山手町の1㎡あたり82.0万円が横浜市の住宅地で一番高く、神奈川県全体でも2位でした。市内2位の西区中央1丁目は、1年で14.4%上がっています。',
            table: {
              caption: '横浜市の住宅地、地価公示の上位3地点（2026年1月1日時点）',
              head: ['所在地', '1㎡あたり', '前年比', '県内順位'],
              rows: [
                ['中区山手町', '82.0万円', '＋2.5%', '2位'],
                ['西区中央1丁目', '77.8万円', '＋14.4%', '3位'],
                ['港北区日吉本町1丁目', '67.8万円', '＋3.0%', '5位'],
              ],
              note: '出典：国土交通省 地価公示、神奈川県「令和8年地価公示（神奈川県分）」の公示価格一覧を当社で並べ替え。国が選んだ標準地どうしを比べた順位で、周辺の土地すべての価格を表すものではありません。',
            },
            body: ['県内1位は川崎市中原区小杉町2丁目（90.5万円）です。7月1日時点で別の地点を調べる神奈川県の地価調査（2026年）では、中区山手町の78.1万円が1位でした。'],
            links: [
              { label: '武蔵小杉・小杉町2丁目の地価と場所（川崎市のページ）', href: AREA_PATH.kawasaki.ja },
              { label: '神奈川県 令和8年地価公示（神奈川県分）', href: 'https://www.pref.kanagawa.jp/docs/h4k/cnt/f4920/r08kouji.html', external: true },
              { label: '神奈川県 令和8年地価調査', href: 'https://www.pref.kanagawa.jp/docs/h4k/cnt/f4920/r08chousa.html', external: true },
            ],
          },
          {
            q: '横浜市で家を買う・売るときの仲介手数料はいくらですか？',
            divider: { src: '/images/area/section-soudan.png', alt: '買う・売る・借りる' },
            a: `${S.fees.sale}です。横浜市の中古戸建ての中央値4,000万円なら693,000円（税込）で、法定上限（1,386,000円）との差は693,000円になります。`,
            body: [S.fees.condition, '購入でも売却でも同じ率です。西区の中古マンションの目安6,800万円なら、1,155,000円（税込）です。費用が発生するのは成約時のみです。'],
          },
          {
            q: '横浜市のマンションや家を売るときは、何から始めればよいですか？',
            a: 'フォームで所在地と物件の種類をお送りください。国の成約データと周辺の事例をもとに、根拠を示して価格の目安をご説明します。',
            body: ['マンションの売却は、18区ごとの手数料と手取りの計算例を記事にまとめています。記事の成約価格は、専有面積55㎡以上の部屋を2025年7月〜2026年6月で集計したものなので、このページの表とは金額が異なります。'],
            links: [
              { label: '横浜市のマンション売却、仲介手数料と手取りの目安（記事）', href: '/blog/yokohama-mansion-baikyaku-tesuryo/' },
              { label: '川崎・横浜で住まいを売りたい方へ', href: '/sell/' },
            ],
          },
          {
            q: '横浜市で物件を探すときは、どのページを見ればよいですか？',
            a: '物件の種類ごとに、土地の広さや築年数を含む区別の相場と、購入前の確認点をまとめています。SUUMO などで見つけた物件の URL を送っていただければ、当社で仲介できるかを確認します。',
            links: [
              { label: '川崎・横浜の新築戸建て', href: BUY_TYPE_PATH['shinchiku-kodate'].ja },
              { label: '川崎・横浜の中古マンション', href: BUY_TYPE_PATH['chuko-mansion'].ja },
              { label: '川崎・横浜の中古戸建て（坂や崖の近くの家の注意点も）', href: BUY_TYPE_PATH['chuko-kodate'].ja },
            ],
          },
          {
            q: '横浜市の賃貸も相談できますか？',
            a: `はい。お部屋探しの仲介手数料は${S.fees.rent}です。`,
            body: [S.fees.conditionRent, '貸主様からお預かりする借主募集と入居後の管理は、川崎市・横浜市・東京23区の物件が中心です。'],
            links: [{ label: '借りたい方へ', href: '/rent/' }, { label: '貸したい方へ', href: '/rent-out/' }],
          },
        ],
        faq: [
          { q: '横浜市で中古マンションが一番高い区はどこですか？', a: '西区です。2025年の成約価格の中央値は約6,800万円（70㎡換算）で、中区の約5,250万円、神奈川区の約4,710万円が続きます（国土交通省の成約価格情報を当社集計）。' },
          { q: '横浜市で戸建てが一番高い区はどこですか？', a: '都筑区です。2025年の成約価格の中央値は、中古戸建てが6,450万円、新築・築浅戸建てが6,700万円で、どちらも市内で一番高くなっています。中古戸建ての土地面積の中央値は170㎡です。' },
          { q: '横浜市のマンションは値上がりしていますか？', a: '2005年以降に建ったマンションの成約㎡単価（中央値）は、2021年の61.4万円から2025年の82.9万円へ35%上がりました。その年に売れた物件どうしの比較で、上がり方は区によって20〜57%の幅があります（件数の少ない4区を除く）。' },
          { q: '購入の仲介手数料が半額になる条件はありますか？', a: S.fees.conditionFaq.buy },
          { q: '売却の仲介手数料が半額になる条件はありますか？', a: S.fees.conditionFaq.sell },
          { q: '来店は必要ですか？', a: '不要です。ご相談と契約手続きはフォーム・LINE・オンラインで進め、内見は現地でご案内します。' },
        ],
        relatedSlugs: ['yokohama-mansion-baikyaku-tesuryo', 'kaitori-chukai-chigai', 'lehman-corona-mansion-kodate-tochi'],
        notes: [API_NOTICE_HOUSE.ja],
        seeAlso: ['shinchiku-kodate', 'chuko-mansion', 'chuko-kodate'],
        ctaTitle: '横浜市の売買のご相談',
      },
      tokyo: {
        key: 'tokyo',
        path: AREA_PATH.tokyo.ja,
        label: '東京23区の不動産',
        title: '東京23区で不動産を買う・売る方へ｜区ごとの成約価格と仲介手数料半額',
        description: `東京23区の中古マンション・中古戸建て・新築戸建ての成約価格（2025年、国の成約データ）を1つの表で比べられます。2021年からの区ごとの値上がりと、予算7,000万円で候補になる区も紹介。売買の仲介手数料は${S.fees.sale}です。`,
        eyebrow: 'Tokyo 23 Wards',
        lead: `東京23区のマンションと戸建ての購入・売却を、仲介手数料${S.fees.sale}で仲介します。多摩川を挟んで隣り合う川崎市中原区の不動産会社です。`,
        city: '東京23区',
        areaType: 'AdministrativeArea',
        serviceType: '東京23区の不動産売買仲介',
        sections: [
          {
            q: '東京23区の不動産、区ごとの相場はどれくらいですか？',
            divider: { src: '/images/area/section-tokyo.png', alt: '東京23区の相場' },
            a: '2025年の成約価格の中央値は、23区全体で中古マンションが約7,000万円（70㎡換算）、中古戸建てが6,000万円、新築・築浅の戸建てが6,600万円です。中古マンションは、一番高い港区（約1億3,180万円）と一番低い足立区（約3,800万円）で3.5倍の差があります。',
            figure: {
              src: '/images/area/tokyo-condo-map.png',
              alt: '東京23区の区ごとの中古マンション成約価格（2025年、70㎡換算の中央値）を色の濃さで示した地図。港区1億3,180万円、中央区1億2,730万円、千代田区1億2,000万円、渋谷区1億1,000万円が高く、葛飾区4,090万円、足立区3,800万円が低い。23区すべての金額は下の表に掲載。',
              width: 1500,
              height: 1731,
            },
            table: {
              caption: '東京23区の区ごとの成約価格（2025年、中央値。中古マンションは70㎡換算）',
              head: ['区', '中古マンション', '中古戸建て', '新築・築浅'],
              rows: tokyoRows('ja'),
              note: '出典：国土交通省 不動産情報ライブラリ（成約価格情報）をもとに当社集計。2025年1〜12月。中古マンションは成約㎡単価の中央値に70㎡を掛けた額。中古戸建ては2023年以前、新築・築浅戸建ては2024年以降に建った建物の付いた土地の成約価格。「—」は成約がないか、ごく少ない区です。中央区の中古戸建ては4件、港区は20件で、件数の少ない区は数字のぶれが大きくなります。',
            },
          },
          {
            q: '東京23区では、マンションと戸建てのどちらが高いですか？',
            a: '23区全体では、70㎡に換算した中古マンション（約7,000万円）のほうが、中古戸建て（6,000万円）より高くなっています。ただし区によって逆になります。',
            list: [
              'マンションのほうが高い9区：品川区・江東区・台東区・中野区・墨田区・北区・荒川区・江戸川区・葛飾区。差が一番大きいのは江東区で、マンション約7,800万円、戸建て5,900万円です',
              '戸建てのほうが高い13区：港区・中央区・渋谷区・目黒区・文京区・新宿区・豊島区・世田谷区・杉並区・大田区・練馬区・板橋区・足立区。世田谷区と杉並区は土地が95㎡と広めで、戸建てが1,000万円以上高くなっています',
              '千代田区は、2025年の戸建ての成約がデータにありません',
            ],
            body: ['広さの違いにも注意が必要です。マンションは70㎡、中古戸建ては延床面積の中央値が95㎡で比べています。土地の広さと築年数は、中古戸建てのページに区ごとの表があります。'],
            links: [{ label: '東京23区の中古戸建て（土地面積・築年数の区別の表）', href: BUY_TYPE_PATH['chuko-kodate-tokyo'].ja }],
          },
          {
            q: '予算7,000万円なら、東京23区のどの区が候補になりますか？',
            a: '2025年の中央値が7,000万円以下の区は、中古マンション（70㎡換算）で12区、中古戸建てで11区、新築・築浅の戸建てで8区あります。城東・城北の区と、大田区・練馬区などが候補です。',
            list: [
              '中古マンション（12区）：世田谷区・中野区・墨田区・杉並区・北区・荒川区・大田区・練馬区・板橋区・江戸川区・葛飾区・足立区',
              '中古戸建て（11区）：中野区・大田区・江東区・北区・荒川区・練馬区・板橋区・墨田区・江戸川区・足立区・葛飾区',
              '新築・築浅の戸建て（8区）：北区・荒川区・江東区・墨田区・練馬区・江戸川区・葛飾区・足立区',
            ],
            body: ['中央値は、売れた物件の真ん中の価格です。ほかの区でも、広さや築年、駅からの距離を調整すれば候補は見つかります。多摩川を渡った川崎市・横浜市も同じ形の表で比べられます。'],
            links: [
              { label: '川崎市の区ごとの相場', href: AREA_PATH.kawasaki.ja },
              { label: '横浜市の区ごとの相場', href: AREA_PATH.yokohama.ja },
            ],
          },
          {
            q: '東京23区のマンションは、4年でどれくらい値上がりしましたか？',
            divider: { src: '/images/area/section-kakaku.png', alt: '4年間の値上がり' },
            a: '2005年以降に建ったマンションの成約㎡単価（中央値）は、23区全体で2021年の100.0万円から2025年の137.5万円へ、4年で38%上がりました。中央区（75%）・港区（69%）・江東区（61%）の上昇が大きく、墨田区（19%）が一番小さくなっています。',
            table: {
              caption: '2005年以降に建ったマンションの成約㎡単価（中央値）の変化',
              head: CHANGE_HEAD.ja,
              rows: changeRows('ja', 'tokyo'),
              note: '出典：国土交通省 不動産情報ライブラリ（成約価格情報）をもとに当社集計。各年1〜12月。同じ部屋の値上がりではなく、その年に売れた物件どうしの比較です。売れた物件の築年や場所の違いも含みます。',
            },
            body: ['価格の高い港区・渋谷区・千代田区・中央区は49〜75%上がり、23区全体を上回りました。一番高い区と一番低い区の差は、2021年の2.8倍（渋谷区と足立区）から、2025年は3.1倍（港区と足立区）に広がっています。'],
            links: [{ label: '東京23区の中古マンションは値下がりしたのか？（記事）', href: '/blog/tokyo23ku-mansion-seiyaku-202609/' }],
          },
          {
            q: '川崎市の不動産会社に、東京23区の売買を頼めますか？',
            a: 'はい。売買は川崎市・横浜市を中心に一都3県で仲介しており、東京23区の物件も同じ料金でお受けします。',
            body: ['当社のある川崎市中原区は、多摩川を挟んで大田区・世田谷区の向かいにあります。2026年11月には、大田区千鳥町の区分マンションの売買を仲介しました。内見は現地でご案内します。'],
            links: [{ label: '千鳥町駅（大田区）の中古マンション相場（記事）', href: '/blog/chidoricho-mansion-baibai/' }],
          },
          {
            q: '東京23区で家を買う・売るときの仲介手数料はいくらですか？',
            divider: { src: '/images/area/section-soudan.png', alt: '買う・売る・借りる' },
            a: `${S.fees.sale}です。23区の中古マンションの目安7,000万円なら1,188,000円（税込）で、法定上限（2,376,000円）との差は1,188,000円になります。`,
            body: [S.fees.condition, '購入でも売却でも同じ率です。費用が発生するのは成約時のみです。'],
          },
          {
            q: '東京23区のマンションや家を売るときは、何から始めればよいですか？',
            a: 'フォームで所在地と物件の種類をお送りください。国の成約データと周辺の事例をもとに、根拠を示して価格の目安をご説明します。',
            body: ['海外にお住まいの方が、相続した家を売る手続きも記事にまとめています。'],
            links: [
              { label: '住まいを売りたい方へ（査定・媒介契約・売却の流れ）', href: '/sell/' },
              { label: '海外在住のまま、相続した日本の実家を売るには？（記事）', href: '/blog/kaigai-kara-baikyaku/' },
            ],
          },
          {
            q: '東京23区で物件を探すときは、どのページを見ればよいですか？',
            a: '物件の種類ごとに、件数を含む区別の相場と、購入前の確認点をまとめています。SUUMO などで見つけた物件の URL を送っていただければ、当社で仲介できるかを確認します。',
            links: [
              { label: '東京23区の新築戸建て（値下げ交渉・建築中の物件の確認点）', href: BUY_TYPE_PATH['shinchiku-kodate-tokyo'].ja },
              { label: '東京23区の中古マンション（川崎・横浜との比較）', href: BUY_TYPE_PATH['chuko-mansion-tokyo'].ja },
              { label: '東京23区の中古戸建て（接道・旗竿地の確認点）', href: BUY_TYPE_PATH['chuko-kodate-tokyo'].ja },
            ],
          },
          {
            q: '東京23区の賃貸も相談できますか？',
            a: `はい。お部屋探しの仲介手数料は${S.fees.rent}です。`,
            body: [S.fees.conditionRent, '貸主様からお預かりする借主募集と入居後の管理は、川崎市・横浜市・東京23区の物件が中心です。'],
            links: [{ label: '借りたい方へ', href: '/rent/' }, { label: '貸したい方へ', href: '/rent-out/' }],
          },
        ],
        faq: [
          { q: '東京23区で4年間の値上がりが一番大きい区はどこですか？', a: '中央区です。2005年以降に建ったマンションの成約㎡単価（中央値）は、2021年の114.4万円から2025年の200.0万円へ75%上がりました。港区（69%）と江東区（61%）が続きます（国土交通省の成約価格情報を当社集計。その年に売れた物件どうしの比較）。' },
          { q: '東京23区で、マンションより戸建てのほうが安い区はありますか？', a: 'あります。2025年の中央値で、70㎡に換算した中古マンションより中古戸建てのほうが安いのは、品川区・江東区・台東区・中野区・墨田区・北区・荒川区・江戸川区・葛飾区の9区です。' },
          { q: '東京23区以外の東京都の物件も相談できますか？', a: 'はい。売買は川崎市・横浜市を中心に一都3県で仲介しており、それ以外の地域も全国でご相談をお受けします。' },
          { q: '購入の仲介手数料が半額になる条件はありますか？', a: S.fees.conditionFaq.buy },
          { q: '売却の仲介手数料が半額になる条件はありますか？', a: S.fees.conditionFaq.sell },
          { q: '来店は必要ですか？', a: '不要です。ご相談と契約手続きはフォーム・LINE・オンラインで進め、内見は現地でご案内します。' },
        ],
        relatedSlugs: ['tokyo23ku-mansion-seiyaku-202609', 'chidoricho-mansion-baibai', 'lehman-corona-mansion-kodate-tochi'],
        notes: [API_NOTICE_HOUSE.ja],
        seeAlso: ['shinchiku-kodate-tokyo', 'chuko-mansion-tokyo', 'chuko-kodate-tokyo'],
        ctaTitle: '東京23区の売買のご相談',
      },
    };
  }
  return {
    kawasaki: {
      key: 'kawasaki',
      path: AREA_PATH.kawasaki.en,
      label: 'Kawasaki real estate',
      title: 'Buying or selling a home in Kawasaki | Prices by ward, brokerage fee at half the legal maximum',
      description: `2025 closed prices for resale condos, resale houses and new houses in all 7 wards of Kawasaki in one table (government data). Includes a map of Kosugimachi 2-chome near Musashi-Kosugi Station, the highest residential land price in Kanagawa in 2026. Sales brokerage fee: ${S.fees.sale}.`,
      eyebrow: 'Kawasaki',
      lead: `We are a real estate agency in Nakahara Ward, Kawasaki. Centered on Musashi-Kosugi, we broker purchases and sales of condos and houses in all 7 wards for ${S.fees.sale}.`,
      city: 'Kawasaki',
      serviceType: 'Real estate sales brokerage in Kawasaki',
      sections: [
        {
          q: 'How much do homes cost in each ward of Kawasaki?',
          divider: { src: '/images/area/section-souba-en.png', alt: 'Prices in Kawasaki' },
          a: 'The median resale condo that closed in 2025 was about ¥45,300,000 (per 70 m²) across Kawasaki. Nakahara Ward was the highest at about ¥73,000,000 and Asao Ward the lowest at about ¥27,600,000, a 2.6-fold difference.',
          figure: {
            src: '/images/area/kawasaki-condo-map-en.png',
            alt: 'Map of Kawasaki shaded by resale condo price (2025 median per 70 m²). Nakahara ¥73.0M, Saiwai ¥55.2M, Takatsu ¥43.9M, Kawasaki Ward ¥42.0M, Miyamae ¥37.5M, Tama ¥32.2M, Asao ¥27.6M.',
            width: 1500,
            height: 1106,
          },
          table: {
            caption: 'Closed prices by ward in Kawasaki (2025, median; condos per 70 m²)',
            head: ['Ward', 'Resale condo', 'Resale house', 'New house'],
            rows: cityRows('en', 'Kawasaki'),
            note: 'Source: our analysis of the Real Estate Information Library (transaction prices), Ministry of Land, Infrastructure, Transport and Tourism. January–December 2025. Condos: median price per m² multiplied by 70 m². Resale houses were built in 2023 or earlier, “New house” means built in 2024 or later, including nearly new houses. Wards with few deals vary more.',
          },
          body: ['House prices differ less between wards than condo prices. Even in Asao, where condos are cheapest, the median resale house costs the same as the city as a whole (¥44,000,000), because plots are large (160 m² median).'],
        },
        {
          q: 'What is each of the 7 wards like?',
          a: 'Nakahara and Saiwai have many condos near the stations: condos are expensive and house plots are small. In Miyamae, Tama and Asao to the northwest, condos cost less and house plots are larger.',
          list: [
            'Nakahara (Musashi-Kosugi, Motosumiyoshi, Musashi-Shinjo): the highest prices in the city for all three types. House plots are small, 65 m² for resale and 60 m² for new houses. It has 9 of the city’s 11 towers of 40 or more floors',
            'Saiwai (west side of Kawasaki Station, Shin-Kawasaki, Kashimada): resale condos are second to Nakahara at about ¥55,200,000. It has the most towers of 20 or more floors (20). New-house plots are the smallest in the city at 55 m²',
            'Takatsu (Mizonokuchi, Futako-Shinchi): houses are second to Nakahara, at ¥45,000,000 for resale and ¥58,000,000 for new',
            'Kawasaki Ward (east side of Kawasaki Station, Daishi): resale condos at about ¥42,000,000 and resale houses at ¥41,000,000 are both slightly below the city median',
            'Miyamae (Saginuma, Miyamaedaira): the lowest house prices in the city, ¥38,000,000 for resale and ¥48,000,000 for new. Resale plots are 125 m²',
            'Tama (Noborito, Mukogaoka-Yuen): resale condos are about ¥32,200,000. New houses at ¥53,000,000 are above the city median (¥51,000,000)',
            'Asao (Shin-Yurigaoka): the lowest condo prices in the city at about ¥27,600,000, and the largest house plots, 160 m² for resale and 125 m² for new',
          ],
          links: [{ label: 'Tower condominiums in Kawasaki: count and list by ward (article)', href: '/en/blog/kawasaki-tower-mansion-ku-betsu/' }, { label: 'Park City Shin-Kawasaki, the largest condominium in Kawasaki: buying and selling (article)', href: '/en/blog/park-city-shin-kawasaki/' }],
        },
        {
          q: 'Is Musashi-Kosugi the most expensive residential land in Kanagawa?',
          divider: { src: '/images/area/section-kosugi-en.png', alt: 'Musashi-Kosugi' },
          a: 'Yes, in the official land price survey of January 2026. The highest residential price in Kanagawa was ¥905,000 per m² at Kosugimachi 2-chome, Nakahara Ward, about 700 m by road from Musashi-Kosugi Station. It also ranked first in 2025 (¥846,000).',
          figure: {
            src: '/images/area/kosugi-2chome-map-en.png',
            alt: 'Map showing Kosugimachi 2-chome, a narrow north–south district northwest of Musashi-Kosugi Station and north of the JR Nambu Line. The survey point Nakahara-12 (¥905,000 per m² in 2026) is in its northern half. Shin-Maruko Station is to the east.',
            width: 1500,
            height: 1252,
          },
          table: {
            caption: 'Top 5 residential survey points in Kanagawa (January 1, 2026)',
            head: ['Location', 'Per m²', 'Change'],
            rows: LAND_ROWS_EN,
            note: 'Source: MLIT official land prices (Chika Koji); Kanagawa Prefecture’s 2026 price list, sorted by us. The Kosugimachi point (Kawasaki Nakahara-12) is an apartment building site in a residential area with many condos, houses and offices.',
          },
          body: [
            'This ranking compares survey points chosen by the government. It does not mean that all residential land around Musashi-Kosugi is the most expensive in the prefecture. In Kanagawa’s own survey of different points (July 1, 2026), Yamatecho in Naka Ward, Yokohama was first at ¥781,000, and Kosugi-Gotencho 2-chome in Nakahara Ward was third at ¥655,000.',
            'Hisamoto 3-chome in Takatsu Ward, in fourth place, is near Mizonokuchi. Two of the top five points are in Kawasaki.',
          ],
          links: [
            { label: 'Kanagawa Prefecture: 2026 official land prices (Japanese)', href: 'https://www.pref.kanagawa.jp/docs/h4k/cnt/f4920/r08kouji.html', external: true },
            { label: 'Kanagawa Prefecture: 2026 prefectural land price survey (Japanese)', href: 'https://www.pref.kanagawa.jp/docs/h4k/cnt/f4920/r08chousa.html', external: true },
          ],
        },
        {
          q: 'What do resale condos around Musashi-Kosugi sell for?',
          a: 'For condos built in 2005 or later around Musashi-Kosugi Station, the median closed price in 2025 was ¥1,500,000 per m². That is about ¥105,000,000 for 70 m², up 54% in four years from 2021 (¥973,000).',
          body: ['On the same basis, Kawasaki as a whole was ¥900,000 and Tokyo’s 23 wards ¥1,375,000. Musashi-Kosugi passed the 23-ward median in 2024.'],
          links: [{ label: 'Have Musashikosugi resale condos overtaken Tokyo’s 23 wards? (article)', href: '/en/blog/musashikosugi-mansion-2021-2025/' }],
        },
        {
          q: 'How much is the brokerage fee in Kawasaki?',
          divider: { src: '/images/area/section-soudan-en.png', alt: 'Buy, sell or rent' },
          a: `${S.fees.sale}. On a ¥73 million condo, typical for Nakahara Ward, the fee is ¥1,237,500 including tax, ¥1,237,500 less than the legal maximum (¥2,475,000).`,
          body: [S.fees.condition, 'The rate is the same for buying and selling. You pay only when a deal closes.'],
        },
        {
          q: 'Where do I start if I want to sell a home in Kawasaki?',
          a: 'For resale condos in all 7 wards, our online valuation gives you an estimated price on the spot. No name or contact details needed.',
          body: ['For houses and land, send us the location via the form. We explain an estimated price with the government transaction data and nearby sales behind it.', 'Our article on selling a condo shows the fee in all seven wards, with examples of what you keep and the tax for a Musashi-Kosugi tower condo. Its prices cover units of 55 m² or more sold from July 2025 to June 2026, so they differ from the tables on this page.'],
          links: [
            { label: 'Instant condo valuation for Kawasaki', href: '/en/sell/valuation/' },
            { label: 'Selling a condo in Kawasaki: fees and what you keep (article)', href: '/en/blog/selling-a-condo-in-kawasaki/' },
            { label: 'Selling a home in Kawasaki or Yokohama', href: '/en/sell/' },
          ],
        },
        {
          q: 'Where can I read more about buying in Kawasaki?',
          a: 'We have a page for each property type with prices by ward and what to check before buying. If you found a property on SUUMO or another portal, send us the link and we will check whether we can broker it.',
          links: [
            { label: 'New houses in Kawasaki and Yokohama', href: BUY_TYPE_PATH['shinchiku-kodate'].en },
            { label: 'Resale condos in Kawasaki and Yokohama', href: BUY_TYPE_PATH['chuko-mansion'].en },
            { label: 'Resale houses in Kawasaki and Yokohama', href: BUY_TYPE_PATH['chuko-kodate'].en },
          ],
        },
        {
          q: 'Can you also help with rentals in Kawasaki?',
          a: `Yes. The brokerage fee for a rental search is ${S.fees.rent}.`,
          body: [S.fees.conditionRent, 'Tenant recruitment and management for landlords are mainly for properties in Kawasaki, Yokohama and the 23 wards of Tokyo.'],
          links: [{ label: 'Renting a home', href: '/en/rent/' }, { label: 'Renting out your home', href: '/en/rent-out/' }],
        },
      ],
      faq: [
        { q: 'Which ward of Kawasaki is the most expensive?', a: 'Nakahara Ward. In 2025 the median closed prices were about ¥73,000,000 for resale condos (per 70 m²), ¥57,000,000 for resale houses and ¥68,000,000 for new or nearly new houses, the highest in the city for all three (our analysis of government transaction data).' },
        { q: 'Which ward of Kawasaki has houses with large plots?', a: 'Asao Ward. For houses that closed in 2025, the median plot was 160 m² for resale and 125 m² for new or nearly new houses, both the largest in the city. Resale houses in Miyamae and Tama also have 125 m² plots.' },
        { q: 'Where is the most expensive residential land in Kanagawa?', a: 'In the official land price survey of January 2026, it was Kosugimachi 2-chome in Nakahara Ward, Kawasaki, at ¥905,000 per m², about 700 m by road from Musashi-Kosugi Station. In the prefecture’s own survey of different points (July 1, 2026), Yamatecho in Naka Ward, Yokohama was first at ¥781,000.' },
        { q: 'Are there conditions for the half-price fee when buying?', a: S.fees.conditionFaq.buy },
        { q: 'Are there conditions for the half-price fee when selling?', a: S.fees.conditionFaq.sell },
        { q: 'Do I need to visit an office?', a: 'No. Consultations and paperwork are handled via form, LINE and online meetings. Viewings take place on site.' },
      ],
      relatedSlugs: ['selling-a-condo-in-kawasaki', 'musashikosugi-mansion-2021-2025', 'kawasaki-tower-mansion-ku-betsu'],
      notes: [API_NOTICE_HOUSE.en],
      seeAlso: ['shinchiku-kodate', 'chuko-mansion', 'chuko-kodate'],
      ctaTitle: 'Ask about buying or selling in Kawasaki',
    },
    yokohama: {
      key: 'yokohama',
      path: AREA_PATH.yokohama.en,
      label: 'Yokohama real estate',
      title: 'Buying or selling a home in Yokohama | Prices by ward, brokerage fee at half the legal maximum',
      description: `2025 closed prices for resale condos, resale houses and new houses in all 18 wards of Yokohama in one table (government data), how much condo prices rose in each ward since 2021, and the city’s highest residential land prices in 2026. Sales brokerage fee: ${S.fees.sale}.`,
      eyebrow: 'Yokohama',
      lead: `We broker purchases and sales of condos and houses in all 18 wards of Yokohama for ${S.fees.sale}. Takahiro Katoh, one of our two representatives, is a licensed real estate agent born and raised in Yokohama.`,
      city: 'Yokohama',
      serviceType: 'Real estate sales brokerage in Yokohama',
      sections: [
        {
          q: 'How much do homes cost in each ward of Yokohama?',
          divider: { src: '/images/area/section-yokohama-en.png', alt: 'Prices in Yokohama' },
          a: 'The median resale condo that closed in 2025 was about ¥36,200,000 (per 70 m²) across Yokohama. Nishi Ward was the highest at about ¥68,000,000 and Asahi Ward the lowest at about ¥18,200,000, a 3.7-fold difference.',
          figure: {
            src: '/images/area/yokohama-condo-map-en.png',
            alt: 'Map of Yokohama shaded by resale condo price (2025 median per 70 m²). Highest: Nishi ¥68.0M, Naka ¥52.5M, Kanagawa Ward ¥47.1M, Kohoku ¥43.9M, Tsuzuki ¥43.0M. Lowest: Kanazawa ¥19.7M, Asahi ¥18.2M. All 18 wards are in the table below.',
            width: 1500,
            height: 2052,
          },
          table: {
            caption: 'Closed prices by ward in Yokohama (2025, median; condos per 70 m²)',
            head: ['Ward', 'Resale condo', 'Resale house', 'New house'],
            rows: cityRows('en', 'Yokohama'),
            note: 'Source: our analysis of the Real Estate Information Library (transaction prices), Ministry of Land, Infrastructure, Transport and Tourism. January–December 2025. Condos: median price per m² multiplied by 70 m². Resale houses were built in 2023 or earlier; “New house” means built in 2024 or later, including nearly new houses. Wards with few deals vary more (condos in Seya, houses in Nishi and Naka, new houses in Tsuzuki).',
          },
          body: ['The order changes for houses. Tsuzuki is the most expensive ward for both resale and new houses, followed by Aoba and Kohoku. Nishi, the most expensive for condos, is fourth for resale houses.'],
        },
        {
          q: 'What is each of the 18 wards like?',
          a: 'Nishi and Naka on the waterfront have the most expensive condos. Tsuzuki, Aoba and Kohoku in the north have the most expensive houses. In the west and south, prices are generally lower for both.',
          list: [
            'Nishi and Naka (Yokohama Station, Minato Mirai, Yamate): resale condos are first and second in the city at about ¥68,000,000 and ¥52,500,000. New houses in Naka are ¥44,000,000, tied with Totsuka for the lowest in the city',
            'Tsuzuki, Aoba and Kohoku (Kohoku New Town, Tama-Plaza, Hiyoshi): the top three wards for resale houses at ¥64,500,000, ¥58,500,000 and ¥55,000,000. Resale plots are large in Tsuzuki (170 m²) and Aoba (165 m²), and 110 m² in Kohoku',
            'Kanagawa Ward and Tsurumi (Higashi-Kanagawa, Tsurumi): resale condos are about ¥47,100,000 and ¥35,000,000. New houses are ¥52,000,000 in both',
            'Midori, Asahi, Seya and Izumi (Nagatsuta, Futamatagawa, Seya, Izumi-chuo): resale condos range from about ¥18,200,000 to ¥29,900,000, and resale house plots from 125 to 150 m². New houses in Midori are ¥54,000,000, above the city median (¥50,000,000)',
            'Totsuka, Sakae and Konan (Totsuka, Hongodai, Kamiooka): resale condos are about ¥23,300,000 to ¥29,600,000 and resale houses ¥33,000,000 to ¥38,000,000. House plots in Sakae are large, 170 m² for resale and 165 m² for new',
            'Minami, Hodogaya, Isogo and Kanazawa (Gumyoji, Hodogaya, Isogo, Kanazawa-Bunko): resale houses are ¥32,000,000 to ¥36,000,000, below the city median (¥40,000,000). Resale plots in Kanazawa are 165 m²',
          ],
        },
        {
          q: 'How much have condo prices in Yokohama risen in four years?',
          divider: { src: '/images/area/section-kakaku-en.png', alt: 'Four years of change' },
          a: 'For condos built in 2005 or later, the median closed price per m² across Yokohama rose 35% in four years, from ¥614,000 in 2021 to ¥829,000 in 2025. Konan (57%) and Kanagawa Ward (46%) rose the most; Nishi and Totsuka (20%) the least.',
          table: {
            caption: 'Median closed price per m², condos built in 2005 or later',
            head: CHANGE_HEAD.en,
            rows: changeRows('en', 'yokohama'),
            note: 'Source: our analysis of the Real Estate Information Library (transaction prices), MLIT. January–December of each year. Seya, Izumi, Sakae and Asahi are left out because they had fewer than 30 deals in one of the years. This compares the homes sold in each year, not the same homes over time, so differences in age and location are included.',
          },
          body: [
            'Building age matters when you read ward prices. In Asahi, Kanazawa, Konan and Isogo, where the median condo is cheapest, the median condo sold was built between 1986 and 1991, older than in the city as a whole (1998).',
            'Konan is ¥333,000 per m² for condos of all ages, but ¥773,000 for those built in 2005 or later. The ward median alone does not tell you what a newer condo costs.',
          ],
        },
        {
          q: 'Where is the most expensive residential land in Yokohama?',
          a: 'In the official land price survey of January 2026, it was Yamatecho in Naka Ward at ¥820,000 per m², second in Kanagawa Prefecture. Chuo 1-chome in Nishi Ward, second in the city, rose 14.4% in a year.',
          table: {
            caption: 'Top 3 residential survey points in Yokohama (January 1, 2026)',
            head: ['Location', 'Per m²', 'Change', 'Rank in Kanagawa'],
            rows: [
              ['Yamatecho, Naka Ward', '¥820,000', '+2.5%', '2nd'],
              ['Chuo 1-chome, Nishi Ward', '¥778,000', '+14.4%', '3rd'],
              ['Hiyoshihoncho 1-chome, Kohoku Ward', '¥678,000', '+3.0%', '5th'],
            ],
            note: 'Source: MLIT official land prices (Chika Koji); Kanagawa Prefecture’s 2026 price list, sorted by us. The ranking compares survey points chosen by the government and does not show the price of all land nearby.',
          },
          body: ['First in the prefecture was Kosugimachi 2-chome in Nakahara Ward, Kawasaki (¥905,000). In Kanagawa’s own survey of different points (July 1, 2026), Yamatecho was first at ¥781,000.'],
          links: [
            { label: 'Land prices in Kosugimachi 2-chome, Musashi-Kosugi (Kawasaki page)', href: AREA_PATH.kawasaki.en },
            { label: 'Kanagawa Prefecture: 2026 official land prices (Japanese)', href: 'https://www.pref.kanagawa.jp/docs/h4k/cnt/f4920/r08kouji.html', external: true },
            { label: 'Kanagawa Prefecture: 2026 prefectural land price survey (Japanese)', href: 'https://www.pref.kanagawa.jp/docs/h4k/cnt/f4920/r08chousa.html', external: true },
          ],
        },
        {
          q: 'How much is the brokerage fee in Yokohama?',
          divider: { src: '/images/area/section-soudan-en.png', alt: 'Buy, sell or rent' },
          a: `${S.fees.sale}. On a ¥40 million house, the median resale house in Yokohama, the fee is ¥693,000 including tax, ¥693,000 less than the legal maximum (¥1,386,000).`,
          body: [S.fees.condition, 'The rate is the same for buying and selling. On a ¥68 million condo, typical for Nishi Ward, it is ¥1,155,000 including tax. You pay only when a deal closes.'],
        },
        {
          q: 'Where do I start if I want to sell a home in Yokohama?',
          a: 'Send us the location and type of property via the form. We explain an estimated price with the government transaction data and nearby sales behind it.',
          body: ['Our article on selling a condo works out the fee in all 18 wards. Its prices cover condos of 55 m² or more that closed between July 2025 and June 2026, so they differ from the table on this page.'],
          links: [
            { label: 'Selling a condo in Yokohama: fees by ward (article)', href: '/en/blog/selling-a-condo-in-yokohama/' },
            { label: 'Selling a home in Kawasaki or Yokohama', href: '/en/sell/' },
          ],
        },
        {
          q: 'Where can I read more about buying in Yokohama?',
          a: 'We have a page for each property type with prices by ward, including plot size and building age for houses, and what to check before buying. If you found a property on SUUMO or another portal, send us the link and we will check whether we can broker it.',
          links: [
            { label: 'New houses in Kawasaki and Yokohama', href: BUY_TYPE_PATH['shinchiku-kodate'].en },
            { label: 'Resale condos in Kawasaki and Yokohama', href: BUY_TYPE_PATH['chuko-mansion'].en },
            { label: 'Resale houses in Kawasaki and Yokohama (including houses on slopes)', href: BUY_TYPE_PATH['chuko-kodate'].en },
          ],
        },
        {
          q: 'Can you also help with rentals in Yokohama?',
          a: `Yes. The brokerage fee for a rental search is ${S.fees.rent}.`,
          body: [S.fees.conditionRent, 'Tenant recruitment and management for landlords are mainly for properties in Kawasaki, Yokohama and the 23 wards of Tokyo.'],
          links: [{ label: 'Renting a home', href: '/en/rent/' }, { label: 'Renting out your home', href: '/en/rent-out/' }],
        },
      ],
      faq: [
        { q: 'Which ward of Yokohama has the most expensive condos?', a: 'Nishi Ward. In 2025 the median closed price for resale condos was about ¥68,000,000 (per 70 m²), followed by Naka at about ¥52,500,000 and Kanagawa Ward at about ¥47,100,000 (our analysis of government transaction data).' },
        { q: 'Which ward of Yokohama has the most expensive houses?', a: 'Tsuzuki Ward. In 2025 the median closed prices were ¥64,500,000 for resale houses and ¥67,000,000 for new or nearly new houses, both the highest in the city. The median resale plot was 170 m².' },
        { q: 'Are condo prices in Yokohama rising?', a: 'For condos built in 2005 or later, the median closed price per m² rose 35%, from ¥614,000 in 2021 to ¥829,000 in 2025. This compares the homes sold in each year. By ward, the rise ranged from 20% to 57%, leaving out four wards with few deals.' },
        { q: 'Are there conditions for the half-price fee when buying?', a: S.fees.conditionFaq.buy },
        { q: 'Are there conditions for the half-price fee when selling?', a: S.fees.conditionFaq.sell },
        { q: 'Do I need to visit an office?', a: 'No. Consultations and paperwork are handled via form, LINE and online meetings. Viewings take place on site.' },
      ],
      relatedSlugs: ['selling-a-condo-in-yokohama', 'direct-buyout-or-broker-japan', 'lehman-corona-mansion-kodate-tochi'],
      notes: [API_NOTICE_HOUSE.en],
      seeAlso: ['shinchiku-kodate', 'chuko-mansion', 'chuko-kodate'],
      ctaTitle: 'Ask about buying or selling in Yokohama',
    },
    tokyo: {
      key: 'tokyo',
      path: AREA_PATH.tokyo.en,
      label: 'Tokyo real estate',
      title: 'Buying or selling a home in Tokyo’s 23 wards | Prices by ward, brokerage fee at half the legal maximum',
      description: `Compare 2025 closed prices for resale condos, resale houses and new houses across Tokyo’s 23 wards in one table (government data). See how much each ward rose since 2021 and which wards fit a ¥70 million budget. Sales brokerage fee: ${S.fees.sale}.`,
      eyebrow: 'Tokyo 23 Wards',
      lead: `We broker purchases and sales of condos and houses in Tokyo’s 23 wards for ${S.fees.sale}. Our agency is in Nakahara Ward, Kawasaki, just across the Tama River from Tokyo.`,
      city: 'Tokyo 23 wards',
      areaType: 'AdministrativeArea',
      serviceType: 'Real estate sales brokerage in Tokyo’s 23 wards',
      sections: [
        {
          q: 'How much do homes cost in each of Tokyo’s 23 wards?',
          divider: { src: '/images/area/section-tokyo-en.png', alt: 'Prices in Tokyo' },
          a: 'Across the 23 wards, the 2025 median closed price was about ¥70,000,000 for resale condos (per 70 m²), ¥60,000,000 for resale houses and ¥66,000,000 for new or nearly new houses. For condos, Minato is the highest (about ¥131,800,000) and Adachi the lowest (about ¥38,000,000), a 3.5-fold difference.',
          figure: {
            src: '/images/area/tokyo-condo-map-en.png',
            alt: 'Map of Tokyo’s 23 wards shaded by resale condo price (2025 median per 70 m²). Highest: Minato ¥131.8M, Chuo ¥127.3M, Chiyoda ¥120.0M, Shibuya ¥110.0M. Lowest: Katsushika ¥40.9M, Adachi ¥38.0M. All 23 wards are in the table below.',
            width: 1500,
            height: 1731,
          },
          table: {
            caption: 'Closed prices by ward in Tokyo (2025, median; condos per 70 m²)',
            head: ['Ward', 'Resale condo', 'Resale house', 'New house'],
            rows: tokyoRows('en'),
            note: 'Source: our analysis of the Real Estate Information Library (transaction prices), Ministry of Land, Infrastructure, Transport and Tourism. January–December 2025. Condos: median price per m² multiplied by 70 m². Resale houses were built in 2023 or earlier; “New house” means built in 2024 or later, including nearly new houses. “—” means no deals or very few. Chuo had only 4 resale house deals and Minato 20; wards with few deals vary more.',
          },
        },
        {
          q: 'Are condos or houses more expensive in Tokyo?',
          a: 'Across the 23 wards, a resale condo converted to 70 m² (about ¥70,000,000) costs more than a resale house (¥60,000,000). In some wards it is the other way round.',
          list: [
            'Condos cost more in 9 wards: Shinagawa, Koto, Taito, Nakano, Sumida, Kita, Arakawa, Edogawa and Katsushika. The gap is widest in Koto, with condos at about ¥78,000,000 and houses at ¥59,000,000',
            'Houses cost more in 13 wards: Minato, Chuo, Shibuya, Meguro, Bunkyo, Shinjuku, Toshima, Setagaya, Suginami, Ota, Nerima, Itabashi and Adachi. In Setagaya and Suginami, where plots are 95 m², houses cost over ¥10,000,000 more',
            'The data has no resale house deals in Chiyoda for 2025',
          ],
          body: ['Keep the difference in size in mind: condos are compared at 70 m², while the median resale house has 95 m² of floor space. Our resale house page has a table of plot size and building age by ward.'],
          links: [{ label: 'Resale houses in Tokyo’s 23 wards (plot size and age by ward)', href: BUY_TYPE_PATH['chuko-kodate-tokyo'].en }],
        },
        {
          q: 'Which Tokyo wards fit a ¥70 million budget?',
          a: 'By 2025 median, 12 wards are at or below ¥70,000,000 for resale condos (per 70 m²), 11 for resale houses and 8 for new or nearly new houses. They are mostly in the east and north, plus wards such as Ota and Nerima.',
          list: [
            'Resale condos (12 wards): Setagaya, Nakano, Sumida, Suginami, Kita, Arakawa, Ota, Nerima, Itabashi, Edogawa, Katsushika and Adachi',
            'Resale houses (11 wards): Nakano, Ota, Koto, Kita, Arakawa, Nerima, Itabashi, Sumida, Edogawa, Adachi and Katsushika',
            'New or nearly new houses (8 wards): Kita, Arakawa, Koto, Sumida, Nerima, Edogawa, Katsushika and Adachi',
          ],
          body: ['The median is the middle price of the homes sold. In other wards you can still find options by adjusting size, age or distance from the station. Kawasaki and Yokohama, across the Tama River, have tables in the same format.'],
          links: [
            { label: 'Prices by ward in Kawasaki', href: AREA_PATH.kawasaki.en },
            { label: 'Prices by ward in Yokohama', href: AREA_PATH.yokohama.en },
          ],
        },
        {
          q: 'How much have Tokyo condo prices risen in four years?',
          divider: { src: '/images/area/section-kakaku-en.png', alt: 'Four years of change' },
          a: 'For condos built in 2005 or later, the median closed price per m² across the 23 wards rose 38% in four years, from ¥1,000,000 in 2021 to ¥1,375,000 in 2025. Chuo (75%), Minato (69%) and Koto (61%) rose the most, and Sumida (19%) the least.',
          table: {
            caption: 'Median closed price per m², condos built in 2005 or later',
            head: CHANGE_HEAD.en,
            rows: changeRows('en', 'tokyo'),
            note: 'Source: our analysis of the Real Estate Information Library (transaction prices), MLIT. January–December of each year. This compares the homes sold in each year, not the same homes over time, so differences in age and location are included.',
          },
          body: ['The four most expensive wards (Minato, Shibuya, Chiyoda and Chuo) rose 49% to 75%, more than the 23 wards as a whole. The gap between the highest and lowest wards widened from 2.8 times in 2021 (Shibuya and Adachi) to 3.1 times in 2025 (Minato and Adachi).'],
          links: [{ label: 'Have Tokyo 23-ward resale condo prices fallen? (article)', href: '/en/blog/tokyo23ku-mansion-seiyaku-202609/' }],
        },
        {
          q: 'Can a Kawasaki agency handle a purchase or sale in Tokyo?',
          a: 'Yes. We broker sales across Tokyo, Kanagawa, Chiba and Saitama, centered on Kawasaki and Yokohama, and the rate for Tokyo’s 23 wards is the same.',
          body: ['Nakahara Ward, where we are based, faces Ota and Setagaya across the Tama River. In November 2026 we brokered the sale of a condo unit in Chidoricho, Ota Ward. Viewings take place on site.'],
          links: [{ label: 'Resale condo prices near Chidoricho Station, Ota (article)', href: '/en/blog/chidoricho-mansion-baibai/' }],
        },
        {
          q: 'How much is the brokerage fee in Tokyo?',
          divider: { src: '/images/area/section-soudan-en.png', alt: 'Buy, sell or rent' },
          a: `${S.fees.sale}. On a ¥70 million condo, typical for the 23 wards, the fee is ¥1,188,000 including tax, ¥1,188,000 less than the legal maximum (¥2,376,000).`,
          body: [S.fees.condition, 'The rate is the same for buying and selling. You pay only when a deal closes.'],
        },
        {
          q: 'Where do I start if I want to sell a home in Tokyo?',
          a: 'Send us the location and type of property via the form. We explain an estimated price with the government transaction data and nearby sales behind it.',
          body: ['If you live outside Japan, our article explains how to sell from abroad.'],
          links: [
            { label: 'Selling a home (valuation, listing agreements and steps)', href: '/en/sell/' },
            { label: 'Selling property in Japan while living abroad (article)', href: '/en/blog/selling-property-in-japan-from-abroad/' },
          ],
        },
        {
          q: 'Where can I read more about buying in Tokyo?',
          a: 'We have a page for each property type with prices and number of deals by ward, and what to check before buying. If you found a property on SUUMO or another portal, send us the link and we will check whether we can broker it.',
          links: [
            { label: 'New houses in Tokyo’s 23 wards (price negotiation, houses under construction)', href: BUY_TYPE_PATH['shinchiku-kodate-tokyo'].en },
            { label: 'Resale condos in Tokyo’s 23 wards (compared with Kawasaki and Yokohama)', href: BUY_TYPE_PATH['chuko-mansion-tokyo'].en },
            { label: 'Resale houses in Tokyo’s 23 wards (road access and flag-shaped lots)', href: BUY_TYPE_PATH['chuko-kodate-tokyo'].en },
          ],
        },
        {
          q: 'Can you also help with rentals in Tokyo?',
          a: `Yes. The brokerage fee for a rental search is ${S.fees.rent}.`,
          body: [S.fees.conditionRent, 'Tenant recruitment and management for landlords are mainly for properties in Kawasaki, Yokohama and the 23 wards of Tokyo.'],
          links: [{ label: 'Renting a home', href: '/en/rent/' }, { label: 'Renting out your home', href: '/en/rent-out/' }],
        },
      ],
      faq: [
        { q: 'Which Tokyo ward has risen the most in four years?', a: 'Chuo Ward. For condos built in 2005 or later, the median closed price per m² rose 75%, from ¥1,144,000 in 2021 to ¥2,000,000 in 2025, followed by Minato (69%) and Koto (61%). This is our analysis of government transaction data and compares the homes sold in each year.' },
        { q: 'Are there Tokyo wards where houses are cheaper than condos?', a: 'Yes. By 2025 median, resale houses cost less than resale condos converted to 70 m² in 9 wards: Shinagawa, Koto, Taito, Nakano, Sumida, Kita, Arakawa, Edogawa and Katsushika.' },
        { q: 'Can you help with property in Tokyo outside the 23 wards?', a: 'Yes. We broker sales across Tokyo, Kanagawa, Chiba and Saitama, centered on Kawasaki and Yokohama, and we also take inquiries about other parts of Japan.' },
        { q: 'Are there conditions for the half-price fee when buying?', a: S.fees.conditionFaq.buy },
        { q: 'Are there conditions for the half-price fee when selling?', a: S.fees.conditionFaq.sell },
        { q: 'Do I need to visit an office?', a: 'No. Consultations and paperwork are handled via form, LINE and online meetings. Viewings take place on site.' },
      ],
      relatedSlugs: ['tokyo23ku-mansion-seiyaku-202609', 'chidoricho-mansion-baibai', 'lehman-corona-mansion-kodate-tochi'],
      notes: [API_NOTICE_HOUSE.en],
      seeAlso: ['shinchiku-kodate-tokyo', 'chuko-mansion-tokyo', 'chuko-kodate-tokyo'],
      ctaTitle: 'Ask about buying or selling in Tokyo',
    },
  };
}
