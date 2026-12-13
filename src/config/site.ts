/**
 * サイト全体で共有する会社情報・料金。
 * 値は CLAUDE.md「会社情報（正式・変更不可）」「料金体系」に従う。推測で変更しないこと。
 */
export const SITE = {
  name: '合同会社加藤プロパティマネジメント',
  shortName: '加藤プロパティマネジメント',
  /** 独自ドメイン（astro.config.mjs の site と揃える） */
  url: 'https://katohpm.com',
  description:
    '川崎市・横浜市（武蔵小杉が拠点）で、新築戸建て・中古マンション・中古戸建ての購入と売却を仲介する宅地建物取引業者。売買の仲介手数料は法定上限（成約価格の3%＋6万円）の半額、賃貸も家賃の半額（0.5ヶ月分＋税）。東京都・千葉県・埼玉県にも対応。来店不要。ご相談と契約手続きはフォーム・LINE・オンラインで進め、内見は現地でご案内。',
  license: '宅地建物取引業 神奈川県知事（2）第30531号',
  licenseNumber: '神奈川県知事（2）第30531号',
  /**
   * 所在地。事務所は自宅兼用のため、サイト・JSON-LD・メールには区まで（full / region / locality）だけを出す（2026-12-01 決定）。
   * postalCode / street は免許上の正式な住所（物件広告・契約書類用）。サイトには出さないこと。
   */
  address: {
    postalCode: '211-0025',
    region: '神奈川県',
    locality: '川崎市中原区',
    street: '木月4-51-1',
    full: '神奈川県川崎市中原区',
  },
  areaServed: ['東京都', '神奈川県', '千葉県', '埼玉県'],
  /** 主力の営業エリア（市）。JSON-LD の areaServed で都県より前に出す */
  areaServedCities: ['川崎市', '横浜市'],
  primaryArea: '武蔵小杉を中心に川崎市・横浜市',
  /** 重点の物件種別（売買） */
  focusPropertyTypes: ['新築戸建て', '中古マンション', '中古戸建て'],
  fees: {
    sale: '法定上限の半額（成約価格の1.5%＋3万円、税別）',
    saleNote: '法定上限は成約価格の3%＋6万円（税別）',
    rent: '家賃の半額（0.5ヶ月分＋税）',
    /** 半額の適用条件（短文）。「半額」の表示のすぐ近くに置く（景表法の打消し表示の考え方。要確認） */
    condition: '※当社サイト・LINE・ご紹介から新規にご相談いただいた場合の料金です。当社が売主様・貸主様からお預かりして広告掲載している物件のご購入・ご入居は、各広告に表示する条件となります。売買価格800万円以下の物件は対象外です（国土交通省告示の特例の対象となるため、媒介契約の前に報酬額をご説明します）。',
    /** 賃貸だけの適用条件（短文）。売買の条件（800万円以下）を含まない。JSON-LD の賃貸 Offer で使う */
    conditionRent: '※当社サイト・LINE・ご紹介から新規にご相談いただいた場合の料金です。当社が貸主様からお預かりして広告掲載している物件へのご入居は、各広告に表示する条件となります。',
    /** 半額の適用条件（詳細） */
    conditionDetail: [
      '対象：当社サイトのフォーム・LINE、または当社のお客様・知人からのご紹介を通じて新規にご相談いただいた、お部屋探し（借主側の仲介）、住まいの購入、住まいの売却のご依頼',
      '対象外：当社が売主様・貸主様からお預かりし、ポータルサイト等に広告掲載している物件へのお問い合わせ（当社サイト経由の場合を含む）。この場合の仲介手数料は、各広告および媒介契約書に表示する額（法定上限の範囲内）となります',
      '対象外：売買価格800万円以下（税抜）の物件の購入・売却。この価格帯は国土交通省告示の特例（報酬の上限30万円＋税）の対象となるため、媒介契約の前に報酬額をご説明し、合意のうえで決めます',
      '適用の有無は最初のお問い合わせの時点で決まり、媒介契約書（賃貸は重要事項説明）に適用する報酬額を明記します',
    ],
    /** 賃貸で「半額」が仲介手数料だけだと分かるようにする FAQ（トップ・/rent/ で使う） */
    /** 目的別の「半額になる条件は？」FAQ の答え。conditionDetail から各目的に関係する部分だけをまとめたもの（/rent/ /buy/ /sell/ と物件種別ページで使う） */
    conditionFaq: {
      buy: 'はい。当社サイトのフォーム・LINE、またはご紹介から新規にご相談いただいた購入が対象です。次の2つは対象外です。①当社が売主様からお預かりして広告掲載している物件（当社サイトからのお問い合わせを含む）は、各広告と媒介契約書に表示する額（法定上限の範囲内）になります。②売買価格800万円以下（税抜）の物件は、国土交通省告示の特例（報酬の上限30万円＋税）の対象となるため、媒介契約の前に報酬額をご説明し、合意のうえで決めます。適用の有無は最初のお問い合わせの時点で決まり、媒介契約書に明記します。',
      sell: 'はい。当社サイトのフォーム・LINE、またはご紹介から新規にご相談いただいた売却が対象です。売買価格800万円以下（税抜）の物件は対象外で、国土交通省告示の特例（報酬の上限30万円＋税）の対象となるため、媒介契約の前に報酬額をご説明し、合意のうえで決めます。適用の有無は最初のお問い合わせの時点で決まり、媒介契約書に明記します。',
      rent: 'はい。当社サイトのフォーム・LINE、またはご紹介から新規にご相談いただいたお部屋探しが対象です。当社が貸主様からお預かりして広告掲載している物件（当社サイトからのお問い合わせを含む）は対象外で、各広告と媒介契約書に表示する額（法定上限の範囲内）になります。適用の有無は最初のお問い合わせの時点で決まり、重要事項説明に明記します。',
    },
    rentOtherCostsFaq: {
      q: '更新料や礼金も半額になりますか？',
      a: 'いいえ。半額になるのは、契約時に当社にお支払いいただく仲介手数料だけです。更新料・礼金・保証会社の保証料・火災保険料・鍵交換代などは、貸主様・管理会社・保証会社などの条件によるもので、当社の仲介手数料とは別の費用です。',
    },
  },
  /** 電話番号はサイトに掲載しない（CLAUDE.md 作業ルール）。以下は未設定なら非表示 */
  /** LINE 公式アカウントの URL */
  lineUrl: 'https://lin.ee/uRSd3Se' as string,
  /** Google ビジネスプロフィール（住所非表示のサービス提供地域型）。JSON-LD の sameAs / hasMap に使う */
  googleBusinessProfileUrl: 'https://maps.google.com/?cid=17616079581879737384',
  /** ロゴ画像（JSON-LD の logo / image。brand/mark-navy-1024.png の複製） */
  logoImage: '/images/logo-mark-1024.png',
  /** Google Analytics 4 の測定 ID。本番ビルドのときだけタグを出力する（Base.astro） */
  gaMeasurementId: 'G-P4BQ3L3J87',
  /** 代表社員（宅建業免許上の代表者は加藤良枝）。会社概要に併記する */
  representatives: ['加藤良枝', '加藤隆寛'],
  /** 紹介欄に顔出しで載せる代表（代表の一人） */
  representative: {
    name: '加藤隆寛',
    title: '代表社員',
    qualification: '宅地建物取引士',
    bio: '宅地建物取引士。横浜市生まれ、母の実家がある川崎市と横浜で育ち、いまも川崎市に住んでいます。両親が横浜・川崎で40年以上不動産業を営んできた家族とともに、川崎市・横浜市を中心に住まいの購入・売却とお部屋探しのご相談に対応します。旅行系 YouTube チャンネル「加藤トラベル」（登録者数36万人）も運営しています。',
    /** 詳しいプロフィールページ（ブログ記事の著者欄からもリンクする） */
    profilePath: '/company/takahiro-katoh/',
    /** graduated: false は在籍のみ（JSON-LD の alumniOf には入れない。卒業したように読める書き方をしない） */
    education: [
      { school: 'ニューヨーク市立大学シティカレッジ（The City College of New York）', detail: '在籍後、帰国して早稲田大学に入学', graduated: false },
      { school: '早稲田大学', detail: '文化構想学部 文芸・ジャーナリズム論系 卒業', graduated: true },
      { school: '一橋大学大学院', detail: '経営管理研究科（MBA）修了', graduated: true },
    ],
    /** 川崎市内で開いている合気道の道場（日英で別サイト） */
    dojo: { name: '合気道加藤道場', url: 'https://katohdojo.com/' },
    /** public/ 配下のパス。ファイルが無い間は表示しない */
    photo: '/images/representative.jpg',
    photoAlt: '代表社員 加藤隆寛',
    youtube: {
      name: '加藤トラベル',
      url: 'https://www.youtube.com/@katohtravel',
      subscribers: '36万人',
    },
  },
  /** ロゴ表記（金色の部分 + 残り） */
  logo: { accent: '加藤', rest: 'プロパティマネジメント' },
  /** トップページの <title> */
  defaultTitle: '川崎・横浜の不動産売買仲介｜仲介手数料は法定上限の半額（賃貸も半額）｜合同会社加藤プロパティマネジメント',
  /** JSON-LD knowsAbout */
  knowsAbout: ['川崎市', '横浜市', '武蔵小杉', '不動産売買仲介', '新築戸建て', '中古マンション', '中古戸建て', '不動産売却', '仲介手数料', '賃貸仲介'],
};

export type SiteConfig = typeof SITE;

/**
 * 英語版。会社情報・料金の数値は日本語版と同一（CLAUDE.md）。表記のみ英訳。
 * 合同会社は LLC と表記する。
 */
export const SITE_EN: SiteConfig = {
  ...SITE,
  name: 'Katoh Property Management LLC',
  shortName: 'Katoh Property Management',
  description:
    'Licensed real estate brokerage based in Musashikosugi, Kawasaki, helping people buy and sell new houses, resale condominiums and resale houses in Kawasaki and Yokohama, and also across Tokyo, Chiba and Saitama. Sales brokerage fees are half the legal maximum, and rentals are half a month’s rent. No office visit needed: consultations and contract paperwork are handled via form, LINE and online meetings, and viewings take place on site. English or Japanese.',
  license: 'Licensed real estate broker: Kanagawa Prefecture Governor (2) No. 30531',
  licenseNumber: 'Kanagawa Prefecture Governor (2) No. 30531',
  address: {
    postalCode: '211-0025',
    region: 'Kanagawa',
    locality: 'Nakahara-ku, Kawasaki',
    street: '4-51-1 Kizuki',
    full: 'Nakahara-ku, Kawasaki, Kanagawa, Japan',
  },
  areaServed: ['Tokyo', 'Kanagawa', 'Chiba', 'Saitama'],
  areaServedCities: ['Kawasaki', 'Yokohama'],
  primaryArea: 'Musashikosugi, Kawasaki and Yokohama',
  focusPropertyTypes: ['new houses', 'resale condominiums', 'resale houses'],
  fees: {
    sale: 'half the legal maximum (1.5% of the sale price + ¥30,000, plus tax)',
    saleNote: 'the legal maximum is 3% of the sale price + ¥60,000, plus tax',
    rent: 'half a month’s rent (0.5 months + tax)',
    condition: 'These rates apply to new inquiries received through this website, LINE or a personal referral. For properties we list ourselves on behalf of a seller or landlord (including on portal sites), the fee stated in that listing applies. Properties priced at ¥8 million or less are not eligible (a government notice allows a higher fee for this price band, so we explain the fee before the brokerage agreement).',
    conditionRent: 'This rate applies to new inquiries received through this website, LINE or a personal referral. For properties we list ourselves on behalf of a landlord (including on portal sites), the fee stated in that listing applies.',
    conditionDetail: [
      'Eligible: new rental searches, home purchases and home sales requested through the form on this site, LINE, or a referral from one of our clients or acquaintances',
      'Not eligible: inquiries about properties we list on behalf of a seller or landlord on portal sites or elsewhere, even if you contact us through this site. For those, the fee stated in the listing and in the brokerage agreement applies (within the legal maximum)',
      'Not eligible: buying or selling a property priced at ¥8 million or less (before tax). A Ministry of Land, Infrastructure, Transport and Tourism notice allows a fee of up to ¥300,000 plus tax for this price band, so we explain and agree the fee with you before the brokerage agreement',
      'Eligibility is fixed at the time of your first inquiry, and the applicable fee is written into the brokerage agreement (for rentals, the explanation of important matters)',
    ],
    conditionFaq: {
      buy: 'Yes. The half-price fee applies to new purchase inquiries made through the form on this site, LINE, or a referral. Two cases are not eligible. (1) Properties we list ourselves on behalf of a seller (even if you contact us through this site): the fee stated in the listing and the brokerage agreement applies, within the legal maximum. (2) Properties priced at ¥8 million or less (before tax): a government notice allows a fee of up to ¥300,000 plus tax for this price band, so we explain and agree the fee with you before the brokerage agreement. Eligibility is fixed at your first inquiry and written into the brokerage agreement.',
      sell: 'Yes. The half-price fee applies to new sale inquiries made through the form on this site, LINE, or a referral. Properties priced at ¥8 million or less (before tax) are not eligible: a government notice allows a fee of up to ¥300,000 plus tax for this price band, so we explain and agree the fee with you before the brokerage agreement. Eligibility is fixed at your first inquiry and written into the brokerage agreement.',
      rent: 'Yes. The half-price fee applies to new rental searches requested through the form on this site, LINE, or a referral. Properties we list ourselves on behalf of a landlord (even if you contact us through this site) are not eligible: the fee stated in the listing and the brokerage agreement applies, within the legal maximum. Eligibility is fixed at your first inquiry and written into the explanation of important matters.',
    },
    rentOtherCostsFaq: {
      q: 'Are renewal fees and key money also half price?',
      a: 'No. Only the brokerage fee you pay us when the lease is signed is half price. Renewal fees, key money (reikin), guarantee company fees, fire insurance and key replacement are set by the landlord, the management company or the guarantee company, and are separate from our fee.',
    },
  },
  representatives: ['Yoshie Katoh', 'Takahiro Katoh'],
  representative: {
    ...SITE.representative,
    name: 'Takahiro Katoh',
    title: 'Managing Member',
    qualification: 'Licensed Real Estate Transaction Specialist (Takken-shi)',
    bio: 'Licensed real estate transaction specialist (takken-shi). Born in Yokohama and raised between Yokohama and Kawasaki, where the family on the mother’s side is from, and still living in Kawasaki. Together with parents who have run a real estate business in Yokohama and Kawasaki for over 40 years, handles home purchases, sales and rentals centered on Kawasaki and Yokohama, in English or Japanese. Also runs the travel YouTube channel "Katoh Travel" (360,000 subscribers).',
    profilePath: '/en/company/takahiro-katoh/',
    education: [
      { school: 'The City College of New York (CUNY)', detail: 'attended before returning to Japan to study at Waseda University', graduated: false },
      { school: 'Waseda University', detail: 'BA, School of Culture, Media and Society (Contemporary Literature and Criticism)', graduated: true },
      { school: 'Hitotsubashi University', detail: 'MBA, Graduate School of Business Administration', graduated: true },
    ],
    dojo: { name: 'Aikido Katoh Dojo', url: 'https://katohdojo-en.com/' },
    photoAlt: 'Takahiro Katoh, Managing Member',
    youtube: { ...SITE.representative.youtube, name: 'Katoh Travel', subscribers: '360,000' },
  },
  logo: { accent: 'Katoh', rest: ' Property Management' },
  defaultTitle: 'Buy & sell homes in Kawasaki and Yokohama | Half-price brokerage fees | Katoh Property Management',
  knowsAbout: ['Kawasaki', 'Yokohama', 'Musashikosugi', 'real estate sales brokerage', 'new houses', 'resale condominiums', 'resale houses', 'selling property in Japan', 'buying property in Japan', 'brokerage fees', 'renting in Japan'],
};

export const siteFor = (locale: 'ja' | 'en'): SiteConfig => (locale === 'en' ? SITE_EN : SITE);
