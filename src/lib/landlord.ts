/**
 * 貸主向けページ（/rent-out/ ・ /en/rent-out/）の内容。日英。2026-12-15 決定。
 * 対象: 転勤・海外赴任などで自宅を貸したい方。募集から入居後の管理まで当社が行う（外部に再委託する「管理会社の紹介」ではない）。
 * 料金: 仲介手数料 0.5か月＋税、管理開始手数料 1か月＋税、更新・再契約の手数料 1か月＋税、月々の管理手数料なし。
 * エリア: 川崎市・横浜市・東京23区が中心（23区外の多摩地域も相談可。国立市あたりまで）。
 * ルール（CLAUDE.md）: 「無料」は使わない。他社名は出さない。転貸はしない。法令・税務は断定せず要確認と書く。
 */
import type { Locale } from '../i18n';
import type { TypeSection } from './buy-type-pages';

export const LANDLORD_PATH: Record<Locale, string> = {
  ja: '/rent-out/',
  en: '/en/rent-out/',
};

export interface LandlordContent {
  label: string;
  title: string;
  h1: string;
  description: string;
  eyebrow: string;
  lead: string;
  priceLabel: string;
  fees: { name: string; value: string }[];
  priceNote: string;
  doLabel: string;
  doList: string[];
  dontLabel: string;
  dontList: string[];
  sections: TypeSection[];
  notes: string[];
  steps: { title: string; body: string }[];
  faq: { q: string; a: string }[];
  ctaTitle: string;
}

export function getLandlordPage(locale: Locale): LandlordContent {
  if (locale === 'ja') {
    return {
      label: '貸したい方へ',
      title: '転勤・海外赴任中に自宅を貸したい方へ｜月々の管理手数料なし（川崎・横浜・東京23区）',
      h1: '転勤・海外赴任中のご自宅を貸したい方へ',
      description:
        '転勤や海外赴任でご自宅を貸したい方の借主募集と、入居後の管理をお引き受けします。月々の管理手数料はいただかず、契約時に賃料の1.5か月分＋税、更新・再契約時に1か月分＋税。川崎市・横浜市・東京23区の物件が中心です。ご帰国後の売却もご相談いただけます。',
      eyebrow: 'For Landlords',
      lead: '借主の募集から、入居後のご連絡の窓口、修繕の手配、退去の立会いまで、当社がお引き受けします。月々の管理手数料はいただきません。',
      priceLabel: '料金',
      fees: [
        { name: '契約時', value: '賃料の1.5か月分＋税' },
        { name: '月々の管理手数料', value: 'なし' },
        { name: '更新・再契約時', value: '賃料の1か月分＋税' },
      ],
      priceNote: '契約時の内訳は、仲介手数料0.5か月分＋税と、管理開始手数料1か月分＋税です。修繕費や清掃費などの実費は、オーナー様のご負担です。',
      doLabel: '当社が行うこと',
      doList: [
        '賃料の査定と、借主の募集・内見のご案内',
        '入居の審査の手配と、賃貸借契約の手続き',
        '入居前の室内の確認と写真の記録、鍵の管理',
        '入居中のご連絡の窓口と、修繕の手配',
        '更新・再契約の手続き',
        '退去の立会いと、敷金の精算の手続き',
      ],
      dontLabel: '当社が行わないこと',
      dontList: [
        '家賃の保証や、お部屋を借り上げて転貸すること',
        '修繕費・管理費・税金の立て替え',
        '入居者との紛争の代理',
        '確定申告書の作成と税務相談',
      ],
      sections: [
        {
          q: '自宅を貸すと、費用はいくらかかりますか？',
          a: '契約時に賃料の1.5か月分＋税、その後は更新・再契約のときに1か月分＋税です。月々の管理手数料はいただきません。',
          table: {
            caption: '賃料20万円のお部屋を貸した場合（税込）',
            head: ['費用', '計算', '金額'],
            rows: [
              ['仲介手数料', '0.5か月分＋税', '11万円'],
              ['管理開始手数料', '1か月分＋税', '22万円'],
              ['月々の管理手数料', 'なし', '0円'],
              ['更新・再契約の手数料', '1か月分＋税', '22万円'],
            ],
            note: '2年契約を1回更新して4年間貸した場合は、合計55万円です。仲介手数料と管理開始手数料は、入居者が決まって契約したときにいただきます。',
          },
          body: [
            '管理開始手数料は、入居前の室内の確認と写真の記録、鍵の管理、入居後の連絡体制の準備など、管理を始めるための作業の料金です。',
            'このほかに、修繕費、退去後の清掃や鍵の交換、マンションの管理費・修繕積立金、固定資産税などがかかります。修繕は、あらかじめ決めた金額を超えるときは、手配の前にご承認をいただきます。',
          ],
        },
        {
          q: '帰国したときに、自宅に戻れますか？',
          a: '戻る時期が決まっている方には、期間が来たら契約が終わる「定期借家契約」をおすすめします。',
          body: [
            '一般的な普通借家契約では、借主が住み続けたいと希望すると、貸主の都合だけで契約を終えるのは難しくなります。定期借家契約は更新がなく、決めた期間で終わります。帰国が延びたときは、借主と合意できれば再契約できます。',
            '定期借家契約には、契約前の書面での説明や、終了前の通知などの決まりがあります（借地借家法38条。要確認）。手続きは当社が行います。期間が限られる分、賃料は普通借家契約より低くなることがあります。',
          ],
        },
        {
          q: '会社に借り上げてもらう方法と、何が違いますか？',
          a: '当社の場合、オーナー様が入居者と直接契約します。借り上げでは、会社がオーナー様から借りて入居者に転貸します。',
          table: {
            caption: '直接契約と借り上げ（転貸）の違い',
            head: ['', '直接契約（当社）', '借り上げ（転貸）'],
            rows: [
              ['オーナー様の契約相手', '入居者', '借り上げる会社'],
              ['海外在住の方の家賃の源泉徴収', '個人が住むために借りる場合はなし', '20.42%'],
              ['空室・滞納への備え', '滞納は保証会社の保証を利用', '賃料の保証が付く商品もある'],
            ],
            note: '源泉徴収の扱いは借主や使い方によって変わります（要確認）。入居者が法人の場合は、直接契約でも20.42%が差し引かれます。',
          },
          body: [
            '空室の間の家賃も保証してほしい方には、借り上げのほうが合うことがあります。費用を抑えたい方、入居者や賃料をご自身で決めたい方には、直接契約が向いています。',
            '源泉徴収がない場合も、家賃収入の確定申告は必要です。差し引かれた税金は、確定申告で精算します。',
          ],
        },
        {
          q: '海外にいても、日本の家を貸せますか？',
          a: '貸せます。契約は電子契約で結び、入居中のやり取りは当社が窓口になります。',
          body: [
            '家賃は、原則として保証会社の集金代行を使い、オーナー様の口座に直接入るようにします。',
            '日本に住所がなくなる方は、税金の手続きのために納税管理人が必要になります。当社でもお引き受けしています（年 US$200。賃貸の管理とは別のご契約です）。確定申告は税理士の業務のため、ご希望があれば当社の提携する税理士法人をご紹介します。',
          ],
          links: [{ label: '納税管理人のページ', href: '/nozei-kanrinin/' }],
        },
        {
          q: '貸す前に確認しておくことはありますか？',
          a: '住宅ローンと、マンションの管理規約の2つは、募集の前に確認してください。',
          list: [
            '住宅ローン：自分が住むためのローンのため、貸す前に金融機関への相談が必要です。転勤の場合に認められるかどうかは、金融機関によって違います',
            'マンションの管理規約：部屋を貸すときの届出や、貸し方の制限が決められていることがあります',
            '火災保険：貸す場合は、契約内容の変更が必要になることがあります',
          ],
        },
        {
          q: '貸すか売るかで迷っています。相談できますか？',
          a: 'ご相談いただけます。賃料の査定と売却の査定の両方をお出しし、比べていただけます。',
          body: [
            'マイホームを売ったときの税金の特例（3,000万円の特別控除）には、住まなくなってからの期限があります。住まなくなった日から3年を経過する日の属する年の12月31日までに売ることが条件のひとつとされています（要確認。適用できるかどうかは税理士にご確認ください）。長く貸してから売ると使えないことがあるため、貸す前に期限を確かめておくことをおすすめします。',
            '売却の仲介は、川崎市・横浜市を中心に、東京・神奈川・千葉・埼玉の物件をお受けしています。',
          ],
          links: [{ label: '売りたい方へ', href: '/sell/' }],
        },
      ],
      notes: ['法令と税金の説明は2026年12月時点の一般的な内容です。個別の扱いは、税務署・税理士・金融機関などにご確認ください。'],
      steps: [
        { title: 'お問い合わせ', body: 'フォームか LINE で、物件の所在地、貸し始めたい時期、戻る予定の時期をお知らせください。' },
        { title: '賃料の査定', body: '募集する賃料の目安と、費用の見積もりをお出しします。売却と比べたい方には、売却の査定もお出しします。' },
        { title: 'ご契約', body: '現地で室内を確認したうえで、媒介契約と、入居後の管理に関する覚書を結びます。' },
        { title: '募集と審査', body: '募集を始め、内見をご案内します。申し込みがあれば保証会社の審査を手配し、どなたに貸すかはオーナー様にお決めいただきます。' },
        { title: '入居中の管理', body: '入居者からのご連絡は当社が受け、修繕の手配や更新の手続きを行います。' },
        { title: '退去・ご帰国', body: '退去に立ち会い、敷金の精算を進めます。次の募集、ご自身の入居、売却のいずれもご相談いただけます。' },
      ],
      faq: [
        { q: '月々の管理手数料がないのはなぜですか？', a: '管理にかかる料金を、契約時の管理開始手数料と、更新・再契約の手数料でいただいているためです。修繕費などの実費は別にかかります。' },
        { q: '対応エリアはどこですか？', a: '借主の募集と入居後の管理は、川崎市・横浜市・東京23区の物件が中心です。武蔵野市・三鷹市・調布市・府中市・国立市など、23区外の物件もご相談ください。' },
        { q: '入居者が決まらなかった場合も費用はかかりますか？', a: '仲介手数料と管理開始手数料は、入居者が決まって契約したときにいただきます。決まらない間は発生しません。' },
        { q: '入居者が家賃を滞納したらどうなりますか？', a: '入居者には原則として保証会社に加入していただきます。滞納があった場合は、保証会社の契約の範囲で立て替え払いを受けられます。当社が家賃を保証するものではありません。' },
        { q: 'まだ住んでいる間に相談できますか？', a: 'できます。転勤や赴任が決まった段階でご相談いただくと、住宅ローンや管理規約の確認と、募集の準備を余裕をもって進められます。' },
        { q: 'すでに入居者がいる部屋の管理だけ頼めますか？', a: '今の契約や管理の状況によって、お引き受けできる内容と料金が変わります。個別にご相談ください。' },
      ],
      ctaTitle: '貸し出しについて相談する',
    };
  }

  return {
    label: 'Renting out your home',
    title: 'Rent Out Your Home in Kawasaki, Yokohama or Tokyo | No Monthly Management Fee',
    h1: 'Renting out your home while you are away',
    description:
      'We find a tenant for your home in Japan and manage it while you are away. No monthly management fee: 1.5 months’ rent plus tax when the lease is signed, and one month’s rent plus tax at each renewal. Mainly Kawasaki, Yokohama and the 23 wards of Tokyo, in English or Japanese.',
    eyebrow: 'For Landlords',
    lead: 'Moving abroad or to another city, but keeping your home in Japan? We find the tenant, act as their contact, arrange repairs and handle the move-out. There is no monthly management fee.',
    priceLabel: 'Fees',
    fees: [
      { name: 'When the lease is signed', value: '1.5 months’ rent + tax' },
      { name: 'Monthly management fee', value: 'None' },
      { name: 'At renewal or a new term', value: '1 month’s rent + tax' },
    ],
    priceNote: 'The fee at signing is a brokerage fee of 0.5 months’ rent plus tax and a management set-up fee of one month’s rent plus tax. Actual costs such as repairs and cleaning are paid by the owner.',
    doLabel: 'What we do',
    doList: [
      'Estimate the rent, advertise the home and show it to applicants',
      'Arrange tenant screening and prepare the lease',
      'Check and photograph the home before move-in, and look after the keys',
      'Act as the tenant’s contact and arrange repairs',
      'Handle renewals and new fixed terms',
      'Attend the move-out and handle the deposit settlement',
    ],
    dontLabel: 'What we do not do',
    dontList: [
      'Guarantee the rent, or lease your home ourselves and sublet it',
      'Advance repair costs, building fees or taxes',
      'Represent you in a dispute with the tenant',
      'Prepare tax returns or give tax advice',
    ],
    sections: [
      {
        q: 'How much does it cost to rent out my home?',
        a: '1.5 months’ rent plus tax when the lease is signed, then one month’s rent plus tax at each renewal or new term. There is no monthly management fee.',
        table: {
          caption: 'Example: a home rented at ¥200,000 a month (tax included)',
          head: ['Fee', 'Basis', 'Amount'],
          rows: [
            ['Brokerage fee', '0.5 months + tax', '¥110,000'],
            ['Management set-up fee', '1 month + tax', '¥220,000'],
            ['Monthly management fee', 'None', '¥0'],
            ['Renewal or new-term fee', '1 month + tax', '¥220,000'],
          ],
          note: 'Over four years, with a two-year lease renewed once, the total is ¥550,000. The brokerage and set-up fees are charged only once a tenant has signed the lease.',
        },
        body: [
          'The set-up fee covers the work needed to start managing the home: checking and photographing the rooms, taking over the keys and setting up contact with the tenant.',
          'You also pay actual costs such as repairs, cleaning and lock changes after a move-out, condominium management fees and repair reserves, and fixed asset tax. We ask for your approval before arranging any repair above an amount agreed in advance.',
        ],
      },
      {
        q: 'Can I move back in when I return?',
        a: 'If you know roughly when you will return, we recommend a fixed-term lease (teiki shakuya), which ends on the agreed date.',
        body: [
          'Under a standard Japanese lease, it is hard for a landlord to end the contract if the tenant wants to stay. A fixed-term lease does not renew. If your return is delayed, you and the tenant can agree on a new term.',
          'Fixed-term leases have their own rules, such as a written explanation before signing and a notice before the end (Article 38 of the Act on Land and Building Leases; please confirm the details for your case). We handle this paperwork. Because the term is limited, the rent can be lower than under a standard lease.',
        ],
      },
      {
        q: 'How is this different from a company leasing my home and subletting it?',
        a: 'With us, you sign the lease directly with the tenant. In a sublease arrangement, a company rents the home from you and sublets it.',
        table: {
          caption: 'Direct lease and sublease compared',
          head: ['', 'Direct lease (us)', 'Sublease'],
          rows: [
            ['Your contract is with', 'The tenant', 'The company'],
            ['Withholding tax if you live abroad', 'None if an individual rents it to live in', '20.42%'],
            ['Vacancy and unpaid rent', 'Guarantor company covers unpaid rent', 'Some plans guarantee the rent'],
          ],
          note: 'Withholding depends on who the tenant is and how the home is used, so please confirm your case. If the tenant is a company, 20.42% is withheld under a direct lease too.',
        },
        body: [
          'If you want the rent guaranteed even while the home is empty, a sublease may suit you better. A direct lease suits owners who want lower costs and their own say over the tenant and the rent.',
          'Even without withholding, you need to file a Japanese tax return for the rental income. Any tax withheld is settled in that return.',
        ],
      },
      {
        q: 'Can I rent out my home in Japan while living abroad?',
        a: 'Yes. Contracts are signed electronically, and we are the tenant’s contact during the lease.',
        body: [
          'As a rule, rent is collected by a guarantor company and paid directly into your account.',
          'Owners with no address in Japan generally need a tax agent (nozei kanrinin). We can act as yours for US$200 a year, under a separate agreement. Tax returns are reserved for licensed tax accountants; if you wish, we can introduce a tax accounting firm we work with (the firm works in Japanese, and we can help with communication in English).',
        ],
        links: [{ label: 'Tax agent service', href: '/en/tax-agent/' }],
      },
      {
        q: 'What should I check before renting out my home?',
        a: 'Check your mortgage and your condominium’s rules before we start advertising.',
        list: [
          'Mortgage: home loans are for homes you live in, so speak to your bank first. Whether it allows renting during a job transfer depends on the bank',
          'Condominium rules: you may need to notify the owners’ association, and some buildings limit how units can be rented',
          'Fire insurance: your policy may need to be changed when the home is rented out',
        ],
      },
      {
        q: 'Should I rent out my home or sell it?',
        a: 'We can estimate both the rent and the sale price so you can compare them.',
        body: [
          'Japan has a special deduction of up to ¥30 million on the gain from selling your own home, with a time limit after you move out. One of the conditions is generally that you sell by December 31 of the year that includes the third anniversary of the day you stopped living there (please confirm with a tax accountant whether you qualify). Renting the home out for a long time before selling can mean missing this limit, so check the date first.',
          'We broker sales mainly in Kawasaki and Yokohama, across Tokyo, Kanagawa, Chiba and Saitama.',
        ],
        links: [{ label: 'Selling a home', href: '/en/sell/' }],
      },
    ],
    notes: ['The legal and tax information is general and reflects our understanding as of December 2026. Please confirm your own case with the tax office, a tax accountant or your bank. Contracts are in Japanese, and English versions are for reference.'],
    steps: [
      { title: 'Get in touch', body: 'Use the form or LINE. Tell us where the home is, when you want to start renting it out and when you expect to return.' },
      { title: 'Rent estimate', body: 'We send you an estimated rent and a breakdown of costs. If you are also considering a sale, we estimate the sale price too.' },
      { title: 'Agreement', body: 'After checking the home on site, we sign a brokerage agreement and a short memorandum on management during the lease.' },
      { title: 'Finding a tenant', body: 'We advertise the home, show it to applicants and arrange screening by a guarantor company. You decide who to rent to.' },
      { title: 'During the lease', body: 'The tenant contacts us, and we arrange repairs and handle renewals.' },
      { title: 'Move-out and return', body: 'We attend the move-out and handle the deposit settlement. You can then rent it out again, move back in or sell.' },
    ],
    faq: [
      { q: 'Why is there no monthly management fee?', a: 'Our management work is paid for by the set-up fee at signing and the fee at each renewal or new term. Actual costs such as repairs are separate.' },
      { q: 'Which areas do you cover?', a: 'Tenant recruitment and management are mainly for homes in Kawasaki, Yokohama and the 23 wards of Tokyo. Please also ask us about nearby cities in western Tokyo, such as Musashino, Mitaka, Chofu, Fuchu and Kunitachi.' },
      { q: 'Do I pay anything if no tenant is found?', a: 'The brokerage fee and the management set-up fee are charged only when a tenant signs the lease.' },
      { q: 'What happens if the tenant does not pay the rent?', a: 'As a rule, tenants must use a guarantor company, which pays unpaid rent within the terms of its contract. We do not guarantee the rent ourselves.' },
      { q: 'Can I contact you while I am still living there?', a: 'Yes. Contacting us as soon as your move is decided leaves time to check your mortgage and building rules and to prepare the listing.' },
      { q: 'Can you manage a home that already has a tenant?', a: 'It depends on the current lease and management arrangement, as do the fees. Please ask us.' },
    ],
    ctaTitle: 'Ask about renting out your home',
  };
}
