/**
 * エリアページ（/area/ の下）の内容。日英。2026-12-13 に川崎市を追加。
 * ルール（CLAUDE.md）: 見出しは質問文、直後に結論。売買を先、賃貸を後。範囲は「〜が中心」と書く。「無料」は使わない。
 * 相場の数値は buy-type-pages.ts の区別の表から作る（二重に持たない）。街の評価は書かず、データから言えることだけを書く。
 * 地価公示の順位は毎年変わるので、3月の公示のあとに LAND_ROWS と本文の年・金額を更新する（地図は scripts/kawasaki_area_maps.py）。
 */
import { siteFor } from '../config/site';
import type { Locale } from '../i18n';
import { API_NOTICE_HOUSE, BUY_TYPE_PATH, WARD_PRICES, type BuyTypeKey, type TypeSection } from './buy-type-pages';

export type AreaKey = 'kawasaki';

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
            body: ['戸建てと土地は、フォームで所在地をお送りください。国の成約データと周辺の事例をもとに、根拠を示して価格の目安をご説明します。'],
            links: [
              { label: '川崎市のマンション簡易査定', href: '/sell/satei/' },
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
        relatedSlugs: ['musashikosugi-mansion-2021-2025', 'kawasaki-tower-mansion-ku-betsu', 'kawasaki-mansion-seiyaku-202608'],
        notes: [API_NOTICE_HOUSE.ja],
        seeAlso: ['shinchiku-kodate', 'chuko-mansion', 'chuko-kodate'],
        ctaTitle: '川崎市の売買のご相談',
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
          body: ['For houses and land, send us the location via the form. We explain an estimated price with the government transaction data and nearby sales behind it.'],
          links: [
            { label: 'Instant condo valuation for Kawasaki', href: '/en/sell/valuation/' },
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
      relatedSlugs: ['musashikosugi-mansion-2021-2025', 'kawasaki-tower-mansion-ku-betsu', 'kawasaki-mansion-seiyaku-202608'],
      notes: [API_NOTICE_HOUSE.en],
      seeAlso: ['shinchiku-kodate', 'chuko-mansion', 'chuko-kodate'],
      ctaTitle: 'Ask about buying or selling in Kawasaki',
    },
  };
}
