/**
 * 物件種別ページ（/buy/ の下。新築戸建て・中古マンション・中古戸建て）の内容。日英。
 * ルール（CLAUDE.md）: 見出しは質問文、直後に結論。料金・会社情報は site.ts の値を使う。「無料」は使わない。法令は要確認と書く。
 * 2026-11-13: 中古マンションから公開。新築戸建て・中古戸建ては順に追加する。
 */
import { siteFor } from '../config/site';
import type { Locale } from '../i18n';

export type BuyTypeKey = 'chuko-mansion' | 'chuko-mansion-tokyo';

export interface TypeSection {
  /** 質問文の見出し */
  q: string;
  /** 結論（太字で先頭に出す） */
  a: string;
  body?: string[];
  list?: string[];
  /** 表（任意）。横に長い場合はスクロール */
  table?: { caption: string; head: string[]; rows: string[][]; note?: string };
  /** 本文の下に置くリンク（任意） */
  links?: { label: string; href: string; external?: boolean }[];
}

export interface BuyTypeContent {
  key: BuyTypeKey;
  path: string;
  /** パンくず・カードで使う短い名前 */
  label: string;
  /** <title> と h1（｜の前が h1） */
  title: string;
  description: string;
  eyebrow: string;
  lead: string;
  /** Service JSON-LD の serviceType */
  serviceType: string;
  sections: TypeSection[];
  steps: { title: string; body: string }[];
  faq: { q: string; a: string }[];
  /** 関連記事のスラッグ（日英共通） */
  relatedSlugs: string[];
  /** 本文末の注記（出典など） */
  notes: string[];
  /** パンくずで「買いたい」と自分の間に入る親ページ（任意） */
  parent?: BuyTypeKey;
  /** Service JSON-LD の対応エリア（省略時は site の主力の市） */
  areaServed?: { type: 'City' | 'State'; name: string }[];
  /** 「あわせて見る」に出すページ（省略時は /buy/ と /sell/） */
  seeAlso?: BuyTypeKey[];
  ctaTitle: string;
}

/** 日英で対になるパス */
export const BUY_TYPE_PATH: Record<BuyTypeKey, Record<Locale, string>> = {
  'chuko-mansion': { ja: '/buy/chuko-mansion/', en: '/en/buy/resale-condo/' },
  'chuko-mansion-tokyo': { ja: '/buy/chuko-mansion/tokyo-23ku/', en: '/en/buy/resale-condo/tokyo/' },
};

/** 国土交通省 不動産情報ライブラリ（成約価格情報）2025年1〜12月、中古マンション等の成約㎡単価の中央値（当社集計） */
const WARD_ROWS_JA: string[][] = [
  ['川崎市（全体）', '64.7万円', '約4,530万円', '2,527件'],
  ['川崎市中原区', '104.3万円', '約7,300万円', '543件'],
  ['川崎市幸区', '78.8万円', '約5,520万円', '301件'],
  ['川崎市高津区', '62.7万円', '約4,390万円', '378件'],
  ['川崎市川崎区', '60.0万円', '約4,200万円', '395件'],
  ['川崎市宮前区', '53.5万円', '約3,750万円', '458件'],
  ['川崎市多摩区', '45.9万円', '約3,220万円', '224件'],
  ['川崎市麻生区', '39.4万円', '約2,760万円', '228件'],
  ['横浜市（全体）', '51.7万円', '約3,620万円', '5,786件'],
  ['横浜市西区', '97.1万円', '約6,800万円', '400件'],
  ['横浜市中区', '75.0万円', '約5,250万円', '471件'],
  ['横浜市神奈川区', '67.3万円', '約4,710万円', '495件'],
  ['横浜市港北区', '62.8万円', '約4,390万円', '710件'],
  ['横浜市都筑区', '61.4万円', '約4,300万円', '340件'],
  ['横浜市青葉区', '55.0万円', '約3,850万円', '435件'],
  ['横浜市鶴見区', '50.0万円', '約3,500万円', '460件'],
  ['横浜市南区', '47.3万円', '約3,310万円', '369件'],
  ['横浜市泉区', '42.7万円', '約2,990万円', '83件'],
  ['横浜市戸塚区', '42.3万円', '約2,960万円', '392件'],
  ['横浜市緑区', '41.9万円', '約2,930万円', '216件'],
  ['横浜市瀬谷区', '38.8万円', '約2,710万円', '42件'],
  ['横浜市保土ケ谷区', '35.3万円', '約2,470万円', '255件'],
  ['横浜市栄区', '35.2万円', '約2,460万円', '132件'],
  ['横浜市磯子区', '35.0万円', '約2,450万円', '283件'],
  ['横浜市港南区', '33.3万円', '約2,330万円', '243件'],
  ['横浜市金沢区', '28.1万円', '約1,970万円', '276件'],
  ['横浜市旭区', '26.0万円', '約1,820万円', '184件'],
];

const WARD_ROWS_EN: string[][] = [
  ['Kawasaki (whole city)', '¥647,000', '≈ ¥45,300,000', '2,527'],
  ['Nakahara Ward, Kawasaki', '¥1,043,000', '≈ ¥73,000,000', '543'],
  ['Saiwai Ward, Kawasaki', '¥788,000', '≈ ¥55,200,000', '301'],
  ['Takatsu Ward, Kawasaki', '¥627,000', '≈ ¥43,900,000', '378'],
  ['Kawasaki Ward, Kawasaki', '¥600,000', '≈ ¥42,000,000', '395'],
  ['Miyamae Ward, Kawasaki', '¥535,000', '≈ ¥37,500,000', '458'],
  ['Tama Ward, Kawasaki', '¥459,000', '≈ ¥32,200,000', '224'],
  ['Asao Ward, Kawasaki', '¥394,000', '≈ ¥27,600,000', '228'],
  ['Yokohama (whole city)', '¥517,000', '≈ ¥36,200,000', '5,786'],
  ['Nishi Ward, Yokohama', '¥971,000', '≈ ¥68,000,000', '400'],
  ['Naka Ward, Yokohama', '¥750,000', '≈ ¥52,500,000', '471'],
  ['Kanagawa Ward, Yokohama', '¥673,000', '≈ ¥47,100,000', '495'],
  ['Kohoku Ward, Yokohama', '¥628,000', '≈ ¥43,900,000', '710'],
  ['Tsuzuki Ward, Yokohama', '¥614,000', '≈ ¥43,000,000', '340'],
  ['Aoba Ward, Yokohama', '¥550,000', '≈ ¥38,500,000', '435'],
  ['Tsurumi Ward, Yokohama', '¥500,000', '≈ ¥35,000,000', '460'],
  ['Minami Ward, Yokohama', '¥473,000', '≈ ¥33,100,000', '369'],
  ['Izumi Ward, Yokohama', '¥427,000', '≈ ¥29,900,000', '83'],
  ['Totsuka Ward, Yokohama', '¥423,000', '≈ ¥29,600,000', '392'],
  ['Midori Ward, Yokohama', '¥419,000', '≈ ¥29,300,000', '216'],
  ['Seya Ward, Yokohama', '¥388,000', '≈ ¥27,100,000', '42'],
  ['Hodogaya Ward, Yokohama', '¥353,000', '≈ ¥24,700,000', '255'],
  ['Sakae Ward, Yokohama', '¥352,000', '≈ ¥24,600,000', '132'],
  ['Isogo Ward, Yokohama', '¥350,000', '≈ ¥24,500,000', '283'],
  ['Konan Ward, Yokohama', '¥333,000', '≈ ¥23,300,000', '243'],
  ['Kanazawa Ward, Yokohama', '¥281,000', '≈ ¥19,700,000', '276'],
  ['Asahi Ward, Yokohama', '¥260,000', '≈ ¥18,200,000', '184'],
];

/** 同じ出典・期間（2025年1〜12月）の東京23区 */
const TOKYO_ROWS_JA: string[][] = [
  ['東京23区（全体）', '100.0万円', '約7,000万円', '22,048件'],
  ['港区', '188.2万円', '約1億3,180万円', '1,557件'],
  ['中央区', '181.8万円', '約1億2,730万円', '1,421件'],
  ['千代田区', '171.4万円', '約1億2,000万円', '357件'],
  ['渋谷区', '157.1万円', '約1億1,000万円', '907件'],
  ['目黒区', '131.2万円', '約9,180万円', '676件'],
  ['文京区', '125.0万円', '約8,750万円', '808件'],
  ['新宿区', '122.5万円', '約8,580万円', '1,298件'],
  ['品川区', '122.2万円', '約8,560万円', '1,223件'],
  ['江東区', '111.4万円', '約7,800万円', '1,952件'],
  ['台東区', '106.7万円', '約7,470万円', '729件'],
  ['豊島区', '105.7万円', '約7,400万円', '744件'],
  ['世田谷区', '98.5万円', '約6,890万円', '1,734件'],
  ['中野区', '97.1万円', '約6,800万円', '619件'],
  ['墨田区', '90.0万円', '約6,300万円', '719件'],
  ['杉並区', '88.8万円', '約6,220万円', '854件'],
  ['北区', '86.7万円', '約6,070万円', '585件'],
  ['荒川区', '82.3万円', '約5,760万円', '510件'],
  ['大田区', '80.0万円', '約5,600万円', '1,218件'],
  ['練馬区', '70.8万円', '約4,950万円', '895件'],
  ['板橋区', '69.4万円', '約4,860万円', '1,030件'],
  ['江戸川区', '62.9万円', '約4,400万円', '710件'],
  ['葛飾区', '58.5万円', '約4,090万円', '582件'],
  ['足立区', '54.3万円', '約3,800万円', '920件'],
];

const TOKYO_ROWS_EN: string[][] = [
  ['Tokyo 23 wards (all)', '¥1,000,000', '≈ ¥70,000,000', '22,048'],
  ['Minato Ward', '¥1,882,000', '≈ ¥131,800,000', '1,557'],
  ['Chuo Ward', '¥1,818,000', '≈ ¥127,300,000', '1,421'],
  ['Chiyoda Ward', '¥1,714,000', '≈ ¥120,000,000', '357'],
  ['Shibuya Ward', '¥1,571,000', '≈ ¥110,000,000', '907'],
  ['Meguro Ward', '¥1,312,000', '≈ ¥91,800,000', '676'],
  ['Bunkyo Ward', '¥1,250,000', '≈ ¥87,500,000', '808'],
  ['Shinjuku Ward', '¥1,225,000', '≈ ¥85,800,000', '1,298'],
  ['Shinagawa Ward', '¥1,222,000', '≈ ¥85,600,000', '1,223'],
  ['Koto Ward', '¥1,114,000', '≈ ¥78,000,000', '1,952'],
  ['Taito Ward', '¥1,067,000', '≈ ¥74,700,000', '729'],
  ['Toshima Ward', '¥1,057,000', '≈ ¥74,000,000', '744'],
  ['Setagaya Ward', '¥985,000', '≈ ¥68,900,000', '1,734'],
  ['Nakano Ward', '¥971,000', '≈ ¥68,000,000', '619'],
  ['Sumida Ward', '¥900,000', '≈ ¥63,000,000', '719'],
  ['Suginami Ward', '¥888,000', '≈ ¥62,200,000', '854'],
  ['Kita Ward', '¥867,000', '≈ ¥60,700,000', '585'],
  ['Arakawa Ward', '¥823,000', '≈ ¥57,600,000', '510'],
  ['Ota Ward', '¥800,000', '≈ ¥56,000,000', '1,218'],
  ['Nerima Ward', '¥708,000', '≈ ¥49,500,000', '895'],
  ['Itabashi Ward', '¥694,000', '≈ ¥48,600,000', '1,030'],
  ['Edogawa Ward', '¥629,000', '≈ ¥44,000,000', '710'],
  ['Katsushika Ward', '¥585,000', '≈ ¥40,900,000', '582'],
  ['Adachi Ward', '¥543,000', '≈ ¥38,000,000', '920'],
];

/** 多摩川を挟んだ比較（同じ出典・期間） */
const COMPARE_ROWS_JA: string[][] = [
  ['東京23区（全体）', '100.0万円', '約7,000万円'],
  ['川崎市中原区（武蔵小杉）', '104.3万円', '約7,300万円'],
  ['横浜市西区（みなとみらい）', '97.1万円', '約6,800万円'],
  ['東京都世田谷区', '98.5万円', '約6,890万円'],
  ['東京都大田区', '80.0万円', '約5,600万円'],
  ['川崎市幸区', '78.8万円', '約5,520万円'],
  ['川崎市高津区', '62.7万円', '約4,390万円'],
  ['川崎市（全体）', '64.7万円', '約4,530万円'],
  ['横浜市（全体）', '51.7万円', '約3,620万円'],
];

const COMPARE_ROWS_EN: string[][] = [
  ['Tokyo 23 wards (all)', '¥1,000,000', '≈ ¥70,000,000'],
  ['Nakahara Ward, Kawasaki (Musashikosugi)', '¥1,043,000', '≈ ¥73,000,000'],
  ['Nishi Ward, Yokohama (Minato Mirai)', '¥971,000', '≈ ¥68,000,000'],
  ['Setagaya Ward, Tokyo', '¥985,000', '≈ ¥68,900,000'],
  ['Ota Ward, Tokyo', '¥800,000', '≈ ¥56,000,000'],
  ['Saiwai Ward, Kawasaki', '¥788,000', '≈ ¥55,200,000'],
  ['Takatsu Ward, Kawasaki', '¥627,000', '≈ ¥43,900,000'],
  ['Kawasaki (whole city)', '¥647,000', '≈ ¥45,300,000'],
  ['Yokohama (whole city)', '¥517,000', '≈ ¥36,200,000'],
];

/** 購入ページ用の「半額の条件」FAQ の答え。サイト共通の fees.conditionDetail から、購入に関係する部分だけを読みやすくまとめたもの */
const BUY_CONDITION_FAQ_JA =
  'はい。当社サイトのフォーム・LINE、またはご紹介から新規にご相談いただいた購入が対象です。次の2つは対象外です。①当社が売主様からお預かりして広告掲載している物件（当社サイトからのお問い合わせを含む）は、各広告と媒介契約書に表示する額（法定上限の範囲内）になります。②売買価格800万円以下（税抜）の物件は、国土交通省告示の特例（報酬の上限30万円＋税）の対象となるため、媒介契約の前に報酬額をご説明し、合意のうえで決めます。適用の有無は最初のお問い合わせの時点で決まり、媒介契約書に明記します。';
const BUY_CONDITION_FAQ_EN =
  'Yes. The half-price fee applies to new purchase inquiries made through the form on this site, LINE, or a referral. Two cases are not eligible. (1) Properties we list ourselves on behalf of a seller (even if you contact us through this site): the fee stated in the listing and the brokerage agreement applies, within the legal maximum. (2) Properties priced at ¥8 million or less (before tax): a government notice allows a fee of up to ¥300,000 plus tax for this price band, so we explain and agree the fee with you before the brokerage agreement. Eligibility is fixed at your first inquiry and written into the brokerage agreement.';

const API_NOTICE_JA =
  '成約単価は、国土交通省「不動産情報ライブラリ」の成約価格情報（API）を用いて当社が集計・加工したものです。このサービスは、国土交通省の不動産情報ライブラリのAPI機能を使用していますが、提供情報の最新性、正確性、完全性等が保証されたものではありません。';
const API_NOTICE_EN =
  'Unit prices were compiled and processed by us from the transaction-price data (API) of the Real Estate Information Library of Japan’s Ministry of Land, Infrastructure, Transport and Tourism. This service uses the Library’s API, but the timeliness, accuracy and completeness of the information are not guaranteed.';

export function getBuyTypePages(locale: Locale): Record<BuyTypeKey, BuyTypeContent> {
  const S = siteFor(locale);
  const ja = locale === 'ja';

  if (ja) {
    return {
      'chuko-mansion': {
        key: 'chuko-mansion',
        path: BUY_TYPE_PATH['chuko-mansion'].ja,
        label: '中古マンション',
        title: '川崎・横浜で中古マンションを買う方へ｜仲介手数料は法定上限の半額',
        description: `川崎市・横浜市の中古マンション購入を、仲介手数料${S.fees.sale}で仲介します。価格は国土交通省の成約価格データで、管理の状態は重要事項調査報告書などの書類で確かめます。区別の成約㎡単価（2025年）も掲載。来店不要、内見は現地でご案内します。`,
        eyebrow: 'Resale Condominiums',
        lead: `価格は国の成約データで、管理の状態は書類で確かめてから判断します。川崎市・横浜市を中心に、中古マンションの購入を仲介手数料${S.fees.sale}で仲介します。`,
        serviceType: '中古マンションの購入仲介',
        sections: [
          {
            q: '中古マンションの仲介手数料はいくらですか？',
            a: `${S.fees.sale}です。7,000万円の中古マンションなら 1,188,000円（税込）で、法定上限（2,376,000円）との差は 1,188,000円になります。`,
            body: ['率は物件によらず同じです。ローン事務代行手数料などの名目の費用はいただきません。費用が発生するのは成約時のみです。'],
          },
          {
            q: '川崎市・横浜市の中古マンション相場はどのくらいですか？',
            a: '国土交通省の成約価格データを当社で集計すると、2025年の中古マンションの成約㎡単価（中央値）は川崎市全体で64.7万円、横浜市全体で51.7万円でした。区別では、武蔵小杉のある川崎市中原区（104.3万円）と、みなとみらいのある横浜市西区（97.1万円）が高くなっています。',
            table: {
              caption: '川崎市・横浜市の中古マンション成約㎡単価（2025年、区別の中央値）',
              head: ['市区', '成約㎡単価（中央値）', '70㎡に換算', '件数'],
              rows: WARD_ROWS_JA,
              note: '出典：国土交通省 不動産情報ライブラリ（成約価格情報）をもとに当社集計。2025年1〜12月、中古マンション等。築年数・広さの違いは調整していないため、区ごとの水準をつかむための目安です。',
            },
            body: ['同じ区でも、駅からの距離や築年数で価格は大きく変わります。気になる物件があれば、同じマンションと周辺の成約事例をお調べしてご説明します。'],
            links: [
              { label: '武蔵小杉の中古マンションは東京23区を超えたのか？（記事）', href: '/blog/musashikosugi-mansion-2021-2025/' },
              { label: '川崎市のマンション価格の目安をその場で調べる（簡易査定）', href: '/sell/satei/' },
              { label: '東京23区の中古マンション相場と、川崎・横浜との比較', href: '/buy/chuko-mansion/tokyo-23ku/' },
            ],
          },
          {
            q: '価格が適正かどうか、どう判断しますか？',
            a: '国土交通省の成約価格データと、同じマンション・周辺の最近の成約事例を照らし合わせて判断します。売り出し価格ではなく「実際に売れた価格」と比べるのがポイントです。',
            body: ['築年数、階数、向き、リフォームの有無で価格は変わりますので、比べる事例の条件をそろえてご説明します。相場より高いと判断した場合は、価格交渉の材料としてもお使いいただけます。'],
          },
          {
            q: '管理の状態は何で確認しますか？',
            a: '管理会社が作成する「重要事項調査報告書」と、長期修繕計画・管理規約などの書類で確認します。マンションは「管理を買う」と言われるほど、管理の状態が住み心地と資産価値を左右します。',
            list: [
              '修繕積立金の積立額と残高、今後の値上げの予定',
              '管理費・修繕積立金の滞納の有無（マンション全体）',
              '大規模修繕工事の実施履歴と次回の予定',
              '管理組合の総会議事録（揉め事や大きな出費の予定がないか）',
              '管理規約・使用細則（ペット、リフォーム、民泊などの制限）',
            ],
          },
          {
            q: '修繕積立金が安いマンションは得ですか？',
            a: '必ずしも得ではありません。積立金が少ないと、将来の大幅な値上げや、大規模修繕のときの一時金の負担につながることがあります。',
            body: ['長期修繕計画の金額と現在の積立額を比べ、不足がないかを確認します。国土交通省の「マンションの修繕積立金に関するガイドライン」の目安と比べる方法もあります（目安の数値は要確認）。'],
          },
          {
            q: '築年数と耐震基準はどう見ればよいですか？',
            a: '1981年6月1日以降に建築確認を受けた「新耐震基準」の建物かどうかが一つの目安です。築年数だけでなく、建築確認の日付を確認します。',
            body: ['住宅ローン減税は、1982年以降に建築された住宅であれば新耐震基準に適合しているものとして扱われます。それより前の建物でも、耐震基準適合証明書などで対象になる場合があります（要件は要確認）。'],
          },
          {
            q: '武蔵小杉などのタワーマンションを買うときの注意点は？',
            a: '眺望や共用施設だけでなく、管理費・修繕積立金の水準と、災害への備えを確認します。',
            body: ['2019年の台風19号では、武蔵小杉の一部のタワーマンションで地下の電気設備が浸水し、停電や断水が起きました。電気設備の位置と浸水対策、非常用電源の有無を確認します。多摩川沿いの浸水想定はハザードマップで確かめられます。'],
            list: [
              '管理費・修繕積立金の水準と、超高層ならではの修繕費（外壁・エレベーターなど）の見込み',
              '電気設備の位置、浸水対策、非常用発電機と停電時のエレベーター',
              '同じ建物内の階数・向きによる価格差',
            ],
            links: [
              { label: '川崎市でタワマンが多い区は？（記事）', href: '/blog/kawasaki-tower-mansion-ku-betsu/' },
              { label: 'ハザードマップポータルサイト（国土交通省）', href: 'https://disaportal.gsi.go.jp/', external: true },
            ],
          },
          {
            q: 'リフォームを前提に買うときは何を確認しますか？',
            a: '管理規約で工事の内容に制限がないか（床材の遮音等級、水回りの移動など）を先に確認し、内見のときに工事費の見込みを立てます。',
            body: ['購入価格とリフォーム費用の合計で予算を組み、住宅ローンにリフォーム費用を含められるかも金融機関に確認します。'],
          },
          {
            q: 'SUUMO などで見つけた中古マンションも仲介してもらえますか？',
            a: 'はい。物件の URL をお送りください。売買物件の多くは不動産会社どうしの情報網（レインズ）で共有されていますので、原則として当社から購入の申込ができます。',
            body: ['売主側の会社だけで扱う物件もありますので、その場合は確認のうえお伝えします。'],
            links: [{ label: 'SUUMOで見つけた物件、別の不動産会社で買える？（記事）', href: '/blog/portal-bukken-url-chukai/' }],
          },
        ],
        steps: [
          { title: 'お問い合わせ', body: '希望エリア・予算・時期や、気になる物件の URL を、下のフォームか LINE でお送りください。' },
          { title: '相場と資金計画', body: '成約価格データで相場をご説明し、住宅ローンの事前審査のタイミングをご案内します。' },
          { title: '内見と書類の確認', body: '現地で物件をご案内し、重要事項調査報告書や長期修繕計画で管理の状態を確認します。' },
          { title: '購入申込・契約', body: '価格や条件の交渉、重要事項説明、売買契約を進めます。' },
          { title: '決済・お引渡し', body: `仲介手数料は${S.fees.sale}。ローン実行と登記手続きまでサポートします。` },
        ],
        faq: [
          { q: '中古マンションの仲介手数料はいくらですか？', a: `${S.fees.sale}です。7,000万円の物件なら1,188,000円（税込）で、法定上限との差は1,188,000円です。` },
          { q: '仲介手数料が半額になる条件はありますか？', a: BUY_CONDITION_FAQ_JA },
          { q: '川崎市と横浜市の中古マンション相場は？', a: '国土交通省の成約価格データを当社で集計すると、2025年の成約㎡単価（中央値）は川崎市全体で64.7万円、横浜市全体で51.7万円です。区別では川崎市中原区が104.3万円、横浜市西区が97.1万円と高くなっています。' },
          { q: '管理の状態はどう確認しますか？', a: '管理会社が作成する重要事項調査報告書、長期修繕計画、管理規約、総会議事録で、修繕積立金の残高と値上げの予定、滞納、大規模修繕の履歴と予定を確認します。' },
          { q: '旧耐震のマンションは避けたほうがよいですか？', a: '一概には言えませんが、1981年6月1日より前に建築確認を受けた建物は、耐震診断・改修の状況や住宅ローン減税の要件を確認する必要があります（要件は要確認）。' },
          { q: '来店は必要ですか？', a: '不要です。ご相談から契約手続きまでフォーム・LINE・オンラインで進めます。内見は現地でご案内します。' },
        ],
        relatedSlugs: ['musashikosugi-mansion-2021-2025', 'kawasaki-mansion-seiyaku-202608', 'kawasaki-tower-mansion-ku-betsu'],
        notes: [API_NOTICE_JA],
        ctaTitle: '中古マンション購入のご相談',
        seeAlso: ['chuko-mansion-tokyo'],
      },
      'chuko-mansion-tokyo': {
        key: 'chuko-mansion-tokyo',
        path: BUY_TYPE_PATH['chuko-mansion-tokyo'].ja,
        label: '東京23区',
        title: '東京23区で中古マンションを買う方へ｜仲介手数料は法定上限の半額',
        description: `東京23区の中古マンション購入を、仲介手数料${S.fees.sale}で仲介します。23区の区別の成約㎡単価（2025年、国土交通省データ）と、多摩川を挟んだ川崎市・横浜市との比較を掲載。SUUMOなどで見つけた物件も URL を送るだけ。来店不要、内見は現地でご案内します。`,
        eyebrow: 'Resale Condominiums in Tokyo',
        lead: `東京23区の中古マンションも、川崎・横浜と同じく仲介手数料${S.fees.sale}で仲介します。価格は国の成約データで確かめ、多摩川を渡った川崎・横浜の選択肢もあわせてご提案できます。`,
        serviceType: '中古マンションの購入仲介（東京23区）',
        areaServed: [{ type: 'State', name: '東京都' }],
        parent: 'chuko-mansion',
        seeAlso: ['chuko-mansion'],
        sections: [
          {
            q: '東京23区の中古マンションの仲介手数料はいくらですか？',
            a: `${S.fees.sale}です。1億円の中古マンションなら 1,683,000円（税込）で、法定上限（3,366,000円）との差は 1,683,000円になります。`,
            body: ['23区は価格が高いぶん、法定上限との差も大きくなります。率は物件によらず同じで、ローン事務代行手数料などの名目の費用はいただきません。費用が発生するのは成約時のみです。'],
          },
          {
            q: '東京23区の中古マンション相場はどのくらいですか？',
            a: '国土交通省の成約価格データを当社で集計すると、2025年の東京23区の中古マンションの成約㎡単価（中央値）は100.0万円で、70㎡に換算すると約7,000万円でした。区別では港区（188.2万円）、中央区（181.8万円）、千代田区（171.4万円）が高く、足立区（54.3万円）、葛飾区（58.5万円）が低くなっています。',
            table: {
              caption: '東京23区の中古マンション成約㎡単価（2025年、区別の中央値）',
              head: ['区', '成約㎡単価（中央値）', '70㎡に換算', '件数'],
              rows: TOKYO_ROWS_JA,
              note: '出典：国土交通省 不動産情報ライブラリ（成約価格情報）をもとに当社集計。2025年1〜12月、中古マンション等。築年数・広さの違いは調整していないため、区ごとの水準をつかむための目安です。',
            },
            body: ['同じ区でも、駅からの距離や築年数で価格は大きく変わります。気になる物件があれば、同じマンションと周辺の成約事例をお調べしてご説明します。'],
            links: [{ label: '東京23区の中古マンションは値下がりしたのか？（記事）', href: '/blog/tokyo23ku-mansion-seiyaku-202609/' }],
          },
          {
            q: '川崎・横浜と比べると、価格はどう違いますか？',
            a: '2025年の成約㎡単価（中央値）で比べると、武蔵小杉のある川崎市中原区（104.3万円）は東京23区全体（100.0万円）を上回りました。一方、川崎市全体（64.7万円）と横浜市全体（51.7万円）は23区より3〜5割ほど低い水準です。',
            table: {
              caption: '東京23区と川崎市・横浜市の比較（2025年、成約㎡単価の中央値）',
              head: ['市区', '成約㎡単価（中央値）', '70㎡に換算'],
              rows: COMPARE_ROWS_JA,
              note: '出典：国土交通省 不動産情報ライブラリ（成約価格情報）をもとに当社集計。2025年1〜12月、中古マンション等。築年数・広さの違いは調整していません。',
            },
            body: [
              '多摩川を挟んだ隣どうしでも差があります。大田区（80.0万円）と向かい合う川崎市幸区は78.8万円でほぼ同じ水準ですが、世田谷区（98.5万円）と接する川崎市高津区は62.7万円です。東急東横線・田園都市線や JR 南武線を使えば、渋谷・品川・東京方面へ通える駅も多くあります。',
              '当社は川崎市・横浜市を主戦場にしています。23区で探していて予算が合わないときは、通勤時間を条件に川崎・横浜の物件もあわせてご提案します。',
            ],
            links: [{ label: '川崎・横浜で中古マンションを買う（全25区の相場）', href: '/buy/chuko-mansion/' }],
          },
          {
            q: '価格が適正かどうか、どう判断しますか？',
            a: '国土交通省の成約価格データと、同じマンション・周辺の最近の成約事例を照らし合わせて判断します。売り出し価格ではなく「実際に売れた価格」と比べるのがポイントです。',
            body: ['築年数、階数、向き、リフォームの有無で価格は変わりますので、比べる事例の条件をそろえてご説明します。相場より高いと判断した場合は、価格交渉の材料としてもお使いいただけます。'],
          },
          {
            q: '管理の状態や修繕積立金は何を確認しますか？',
            a: '重要事項調査報告書、長期修繕計画、管理規約、総会議事録で、修繕積立金の残高と値上げの予定、滞納、大規模修繕の履歴と予定を確認します。確認の中身は川崎・横浜の物件と同じです。',
            links: [{ label: '管理・修繕積立金・耐震基準の確認ポイント（川崎・横浜のページ）', href: '/buy/chuko-mansion/' }],
          },
          {
            q: 'SUUMO などで見つけた23区の中古マンションも仲介してもらえますか？',
            a: 'はい。物件の URL をお送りください。売買物件の多くは不動産会社どうしの情報網（レインズ）で共有されていますので、原則として当社から購入の申込ができます。',
            body: ['売主側の会社だけで扱う物件もありますので、その場合は確認のうえお伝えします。内見は現地でお待ち合わせしてご案内します。'],
            links: [{ label: 'SUUMOで見つけた物件、別の不動産会社で買える？（記事）', href: '/blog/portal-bukken-url-chukai/' }],
          },
        ],
        steps: [
          { title: 'お問い合わせ', body: '希望エリア・予算・時期や、気になる物件の URL を、下のフォームか LINE でお送りください。' },
          { title: '相場と資金計画', body: '成約価格データで相場をご説明し、住宅ローンの事前審査のタイミングをご案内します。' },
          { title: '内見と書類の確認', body: '現地で物件をご案内し、重要事項調査報告書や長期修繕計画で管理の状態を確認します。' },
          { title: '購入申込・契約', body: '価格や条件の交渉、重要事項説明、売買契約を進めます。' },
          { title: '決済・お引渡し', body: `仲介手数料は${S.fees.sale}。ローン実行と登記手続きまでサポートします。` },
        ],
        faq: [
          { q: '東京23区の中古マンションも仲介手数料は半額ですか？', a: `はい。${S.fees.sale}です。1億円の物件なら1,683,000円（税込）で、法定上限との差は1,683,000円です。` },
          { q: '仲介手数料が半額になる条件はありますか？', a: BUY_CONDITION_FAQ_JA },
          { q: '東京23区の中古マンション相場は？', a: '国土交通省の成約価格データを当社で集計すると、2025年の成約㎡単価（中央値）は23区全体で100.0万円（70㎡で約7,000万円）です。港区188.2万円、中央区181.8万円、千代田区171.4万円が高くなっています。' },
          { q: '武蔵小杉は東京23区より高いのですか？', a: '2025年の成約㎡単価（中央値）では、武蔵小杉のある川崎市中原区が104.3万円で、東京23区全体の100.0万円を上回りました。築年数や広さは調整していない比較です。' },
          { q: '来店は必要ですか？', a: '不要です。ご相談から契約手続きまでフォーム・LINE・オンラインで進めます。内見は現地でご案内します。' },
        ],
        relatedSlugs: ['tokyo23ku-mansion-seiyaku-202609', 'musashikosugi-mansion-2021-2025', 'lehman-corona-mansion-kodate-tochi'],
        notes: [API_NOTICE_JA],
        ctaTitle: '東京23区の中古マンション購入のご相談',
      },
    };
  }

  return {
    'chuko-mansion': {
      key: 'chuko-mansion',
      path: BUY_TYPE_PATH['chuko-mansion'].en,
      label: 'Resale condominiums',
      title: 'Buying a resale condominium in Kawasaki or Yokohama | Brokerage fee: half the legal maximum',
      description: `We help you buy a resale condominium in Kawasaki or Yokohama for a brokerage fee of ${S.fees.sale}. We check the price against public transaction data and the building’s management through its documents. Includes 2025 closed prices by ward. In English or Japanese.`,
      eyebrow: 'Resale Condominiums',
      lead: `We check the price against public transaction data and the building’s management through its documents before you decide. Our fee for buying a resale condominium, mainly in Kawasaki and Yokohama, is ${S.fees.sale}.`,
      serviceType: 'Brokerage for buying resale condominiums',
      sections: [
        {
          q: 'How much is the brokerage fee for a resale condominium?',
          a: `${S.fees.sale}. On a ¥70 million condominium that is ¥1,188,000 including tax, ¥1,188,000 less than the legal maximum (¥2,376,000).`,
          body: ['The rate is the same for every property. We do not add loan-processing or similar fees. The fee is charged only when a contract is concluded.'],
        },
        {
          q: 'What do resale condominiums cost in Kawasaki and Yokohama?',
          a: 'By our count of public transaction data from the Ministry of Land, Infrastructure, Transport and Tourism, the median closed price of resale condominiums in 2025 was ¥647,000 per square meter in Kawasaki and ¥517,000 in Yokohama. By ward, Nakahara in Kawasaki (home to Musashikosugi, ¥1,043,000) and Nishi in Yokohama (home to Minato Mirai, ¥971,000) were the highest.',
          table: {
            caption: 'Resale condominium closed prices per square meter in Kawasaki and Yokohama (2025, median by ward)',
            head: ['Area', 'Median price per m²', 'For 70 m²', 'Transactions'],
            rows: WARD_ROWS_EN,
            note: 'Source: our count based on the Real Estate Information Library (transaction prices) of the Ministry of Land, Infrastructure, Transport and Tourism. January to December 2025, resale condominiums. Not adjusted for building age or size; a rough guide to each ward’s level.',
          },
          body: ['Prices vary widely within a ward by distance from the station and building age. If you have a property in mind, we will look up closed prices in the same building and nearby and explain them.'],
          links: [
            { label: 'Have Musashikosugi resale condo prices overtaken central Tokyo? (article)', href: '/en/blog/musashikosugi-mansion-2021-2025/' },
            { label: 'Estimate a Kawasaki condo’s price instantly (valuation tool)', href: '/en/sell/valuation/' },
            { label: 'Resale condo prices in Tokyo’s 23 wards, compared with Kawasaki and Yokohama', href: '/en/buy/resale-condo/tokyo/' },
          ],
        },
        {
          q: 'How do you judge whether a price is fair?',
          a: 'We compare it with the public transaction data and with recent closed prices in the same building and nearby. The key is to compare with prices that actually closed, not asking prices.',
          body: ['Age, floor, orientation and renovation all affect the price, so we line up comparable cases. If the price looks high, you can use the comparison in negotiation.'],
        },
        {
          q: 'How do you check how the building is managed?',
          a: 'Through the management company’s report on important matters (juyo jiko chosa hokokusho), the long-term repair plan and the building rules. In Japan it is often said that when you buy a condominium you are buying its management.',
          list: [
            'Repair reserve contributions and balance, and any planned increases',
            'Unpaid management fees or reserve contributions across the building',
            'History of major repairs and when the next one is planned',
            'Minutes of the owners’ association meetings (disputes or large planned expenses)',
            'Building rules (restrictions on pets, renovation, short-term rentals and so on)',
          ],
        },
        {
          q: 'Is a low repair reserve a good thing?',
          a: 'Not necessarily. A small reserve can lead to a large increase later, or a lump-sum charge when major repairs are due.',
          body: ['We compare the amounts in the long-term repair plan with the current reserve to see whether it falls short. Another reference is the ministry’s guideline on repair reserves (figures to be confirmed).'],
        },
        {
          q: 'How should I read building age and the earthquake standard?',
          a: 'One benchmark is whether building confirmation was granted on or after June 1, 1981 (the "new" earthquake standard). We check the confirmation date, not just the year built.',
          body: ['For the mortgage tax deduction, homes built in 1982 or later are treated as meeting the new standard. Older buildings may qualify with an earthquake-resistance certificate (requirements to be confirmed).'],
        },
        {
          q: 'What should I watch for in a tower condominium, such as in Musashikosugi?',
          a: 'Beyond the view and shared facilities, check the level of management fees and repair reserves, and how the building is prepared for disasters.',
          body: ['In Typhoon Hagibis in 2019, basement electrical equipment flooded in some Musashikosugi tower condominiums, causing power and water outages. We check where the electrical equipment is, what flood measures exist and whether there is an emergency generator. Flood risk along the Tama River can be checked on the hazard maps.'],
          list: [
            'Management fees and repair reserves, and the expected cost of high-rise repairs (facade, elevators)',
            'Location of electrical equipment, flood measures, emergency power and elevators during outages',
            'Price differences by floor and orientation within the same building',
          ],
          links: [
            { label: 'Which ward of Kawasaki has the most tower condominiums? (article)', href: '/en/blog/kawasaki-tower-mansion-ku-betsu/' },
            { label: 'Hazard Map Portal Site (Ministry of Land, Infrastructure, Transport and Tourism)', href: 'https://disaportal.gsi.go.jp/', external: true },
          ],
        },
        {
          q: 'What should I check if I plan to renovate?',
          a: 'First check the building rules for restrictions on the work (floor sound insulation, moving the kitchen or bathroom), then estimate the cost during the viewing.',
          body: ['Budget for the purchase price plus renovation, and ask the bank whether renovation costs can be included in the mortgage.'],
        },
        {
          q: 'Can you handle a resale condominium I found on SUUMO?',
          a: 'Yes. Send us the link. Most properties for sale are shared among agencies through the industry database (REINS), so in principle we can submit an offer on your behalf.',
          body: ['Some listings are kept exclusively by the seller’s agent. We will check and tell you.'],
          links: [{ label: 'Found a property on SUUMO? Can another agency handle it? (article)', href: '/en/blog/portal-bukken-url-chukai/' }],
        },
      ],
      steps: [
        { title: 'Contact us', body: 'Send your preferred area, budget and timing, or a link to a property you like, via the form below or LINE.' },
        { title: 'Market prices and financing', body: 'We explain prices with transaction data and guide you on mortgage pre-approval.' },
        { title: 'Viewings and documents', body: 'We show you the property on site and check its management through the report on important matters and the repair plan.' },
        { title: 'Offer and contract', body: 'We negotiate price and conditions, then handle the explanation of important matters and the sales contract.' },
        { title: 'Settlement and handover', body: `Brokerage fee: ${S.fees.sale}. We support you through loan execution and registration.` },
      ],
      faq: [
        { q: 'How much is the brokerage fee for a resale condominium?', a: `${S.fees.sale}. On a ¥70 million property, ¥1,188,000 including tax, ¥1,188,000 less than the legal maximum.` },
        { q: 'Are there conditions for the half-price fee?', a: BUY_CONDITION_FAQ_EN },
        { q: 'What do resale condominiums cost in Kawasaki and Yokohama?', a: 'By our count of public transaction data, the 2025 median was ¥647,000 per square meter in Kawasaki and ¥517,000 in Yokohama. Nakahara Ward in Kawasaki (¥1,043,000) and Nishi Ward in Yokohama (¥971,000) were the highest.' },
        { q: 'How do you check the building’s management?', a: 'Through the report on important matters, the long-term repair plan, the building rules and meeting minutes: reserve balance and planned increases, arrears, and past and planned major repairs.' },
        { q: 'Should I avoid buildings under the old earthquake standard?', a: 'Not necessarily, but for buildings whose confirmation predates June 1, 1981, check the earthquake assessment and retrofitting, and the mortgage tax deduction requirements (to be confirmed).' },
        { q: 'Do I need to visit an office?', a: 'No. Consultations and paperwork are handled via form, LINE and online meetings. Viewings take place on site.' },
      ],
      relatedSlugs: ['musashikosugi-mansion-2021-2025', 'kawasaki-mansion-seiyaku-202608', 'kawasaki-tower-mansion-ku-betsu'],
      notes: [API_NOTICE_EN],
      ctaTitle: 'Ask about buying a resale condominium',
      seeAlso: ['chuko-mansion-tokyo'],
    },
    'chuko-mansion-tokyo': {
      key: 'chuko-mansion-tokyo',
      path: BUY_TYPE_PATH['chuko-mansion-tokyo'].en,
      label: 'Tokyo 23 wards',
      title: 'Buying a resale condominium in Tokyo’s 23 wards | Brokerage fee: half the legal maximum',
      description: `We help you buy a resale condominium in Tokyo’s 23 wards for a brokerage fee of ${S.fees.sale}. Includes 2025 closed prices by ward from public data, and a comparison with Kawasaki and Yokohama across the Tama River. In English or Japanese.`,
      eyebrow: 'Resale Condominiums in Tokyo',
      lead: `We broker resale condominiums in Tokyo’s 23 wards for the same fee as in Kawasaki and Yokohama: ${S.fees.sale}. We check prices against public transaction data, and can also show you options just across the Tama River in Kawasaki and Yokohama.`,
      serviceType: 'Brokerage for buying resale condominiums (Tokyo 23 wards)',
      areaServed: [{ type: 'State', name: 'Tokyo' }],
      parent: 'chuko-mansion',
      seeAlso: ['chuko-mansion'],
      sections: [
        {
          q: 'How much is the brokerage fee for a resale condominium in Tokyo?',
          a: `${S.fees.sale}. On a ¥100 million condominium that is ¥1,683,000 including tax, ¥1,683,000 less than the legal maximum (¥3,366,000).`,
          body: ['Because prices in the 23 wards are high, the saving is large too. The rate is the same for every property, with no loan-processing or similar fees. The fee is charged only when a contract is concluded.'],
        },
        {
          q: 'What do resale condominiums cost in Tokyo’s 23 wards?',
          a: 'By our count of public transaction data from the Ministry of Land, Infrastructure, Transport and Tourism, the 2025 median closed price of resale condominiums in the 23 wards was ¥1,000,000 per square meter, about ¥70 million for 70 m². Minato (¥1,882,000), Chuo (¥1,818,000) and Chiyoda (¥1,714,000) were the highest; Adachi (¥543,000) and Katsushika (¥585,000) the lowest.',
          table: {
            caption: 'Resale condominium closed prices per square meter in Tokyo’s 23 wards (2025, median by ward)',
            head: ['Ward', 'Median price per m²', 'For 70 m²', 'Transactions'],
            rows: TOKYO_ROWS_EN,
            note: 'Source: our count based on the Real Estate Information Library (transaction prices) of the Ministry of Land, Infrastructure, Transport and Tourism. January to December 2025, resale condominiums. Not adjusted for building age or size; a rough guide to each ward’s level.',
          },
          body: ['Prices vary widely within a ward by distance from the station and building age. If you have a property in mind, we will look up closed prices in the same building and nearby and explain them.'],
          links: [{ label: 'Have Tokyo 23-ward resale condo prices fallen? (article)', href: '/en/blog/tokyo23ku-mansion-seiyaku-202609/' }],
        },
        {
          q: 'How do prices compare with Kawasaki and Yokohama?',
          a: 'On the 2025 median price per square meter, Nakahara Ward in Kawasaki, home to Musashikosugi (¥1,043,000), was above the 23 wards as a whole (¥1,000,000). Kawasaki as a whole (¥647,000) and Yokohama as a whole (¥517,000) were roughly 35 to 50% lower than the 23 wards.',
          table: {
            caption: 'Tokyo 23 wards vs Kawasaki and Yokohama (2025, median price per square meter)',
            head: ['Area', 'Median price per m²', 'For 70 m²'],
            rows: COMPARE_ROWS_EN,
            note: 'Source: our count based on the Real Estate Information Library (transaction prices), January to December 2025, resale condominiums. Not adjusted for building age or size.',
          },
          body: [
            'Neighbors across the Tama River differ too. Saiwai Ward in Kawasaki (¥788,000) is close to Ota Ward opposite it (¥800,000), while Takatsu Ward in Kawasaki (¥627,000) is well below neighboring Setagaya (¥985,000). Many stations on the Tokyu Toyoko and Den-en-toshi lines and the JR Nambu line give access to Shibuya, Shinagawa and Tokyo.',
            'Kawasaki and Yokohama are our home ground. If the 23 wards do not fit your budget, we can also suggest properties in Kawasaki and Yokohama based on your commute.',
          ],
          links: [{ label: 'Buying a resale condominium in Kawasaki or Yokohama (prices for all 25 wards)', href: '/en/buy/resale-condo/' }],
        },
        {
          q: 'How do you judge whether a price is fair?',
          a: 'We compare it with the public transaction data and with recent closed prices in the same building and nearby. The key is to compare with prices that actually closed, not asking prices.',
          body: ['Age, floor, orientation and renovation all affect the price, so we line up comparable cases. If the price looks high, you can use the comparison in negotiation.'],
        },
        {
          q: 'What do you check about management and repair reserves?',
          a: 'Through the report on important matters, the long-term repair plan, the building rules and meeting minutes, we check the reserve balance and planned increases, arrears, and past and planned major repairs. The checks are the same as for Kawasaki and Yokohama.',
          links: [{ label: 'What we check on management, repair reserves and earthquake standards (Kawasaki and Yokohama page)', href: '/en/buy/resale-condo/' }],
        },
        {
          q: 'Can you handle a Tokyo condominium I found on SUUMO?',
          a: 'Yes. Send us the link. Most properties for sale are shared among agencies through the industry database (REINS), so in principle we can submit an offer on your behalf.',
          body: ['Some listings are kept exclusively by the seller’s agent. We will check and tell you. Viewings take place on site.'],
          links: [{ label: 'Found a property on SUUMO? Can another agency handle it? (article)', href: '/en/blog/portal-bukken-url-chukai/' }],
        },
      ],
      steps: [
        { title: 'Contact us', body: 'Send your preferred area, budget and timing, or a link to a property you like, via the form below or LINE.' },
        { title: 'Market prices and financing', body: 'We explain prices with transaction data and guide you on mortgage pre-approval.' },
        { title: 'Viewings and documents', body: 'We show you the property on site and check its management through the report on important matters and the repair plan.' },
        { title: 'Offer and contract', body: 'We negotiate price and conditions, then handle the explanation of important matters and the sales contract.' },
        { title: 'Settlement and handover', body: `Brokerage fee: ${S.fees.sale}. We support you through loan execution and registration.` },
      ],
      faq: [
        { q: 'Is the fee also half price for a condominium in Tokyo?', a: `Yes. ${S.fees.sale}. On a ¥100 million property, ¥1,683,000 including tax, ¥1,683,000 less than the legal maximum.` },
        { q: 'Are there conditions for the half-price fee?', a: BUY_CONDITION_FAQ_EN },
        { q: 'What do resale condominiums cost in Tokyo’s 23 wards?', a: 'By our count of public transaction data, the 2025 median was ¥1,000,000 per square meter (about ¥70 million for 70 m²). Minato, Chuo and Chiyoda were the highest.' },
        { q: 'Is Musashikosugi more expensive than Tokyo’s 23 wards?', a: 'On the 2025 median price per square meter, Nakahara Ward in Kawasaki, home to Musashikosugi, was ¥1,043,000, above the 23-ward median of ¥1,000,000. The comparison is not adjusted for building age or size.' },
        { q: 'Do I need to visit an office?', a: 'No. Consultations and paperwork are handled via form, LINE and online meetings. Viewings take place on site.' },
      ],
      relatedSlugs: ['tokyo23ku-mansion-seiyaku-202609', 'musashikosugi-mansion-2021-2025', 'lehman-corona-mansion-kodate-tochi'],
      notes: [API_NOTICE_EN],
      ctaTitle: 'Ask about buying a resale condominium in Tokyo',
    },
  };
}
