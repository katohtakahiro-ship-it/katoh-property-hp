/**
 * 海外のお客様向けの案内ページ（2026-12-27 新設）。
 * - /kaigai-zaiju/ … 海外在住・駐在中の日本人向け（売る・買う・貸す・窓口業務）
 * - /en/foreign-buyers/ … 日本の不動産を買いたい外国人向け（海外在住と日本在住の両方）
 * 対象の読者が違い、対訳ではない。hreflang で対にせず、言語切替は相手言語のトップへ送る。
 * ルール（CLAUDE.md）: 見出しは質問文、直後に結論。「無料」「オンライン完結」は使わない。動画撮影と郵送には触れない。
 * 法令・税務は断定せず要確認。司法書士は「提携」と書かない。料金の数値は site.ts と tax-agent.ts に合わせる。
 */
import { siteFor } from '../config/site';
import type { Locale } from '../i18n';
import type { InquiryType } from './contact-fields';
import type { TypeSection } from './buy-type-pages';

export const OVERSEAS_PATH: Record<Locale, string> = {
  ja: '/kaigai-zaiju/',
  en: '/en/foreign-buyers/',
};

export interface OverseasContent {
  /** パンくず・フッターで使う短い名前 */
  label: string;
  title: string;
  h1: string;
  description: string;
  eyebrow: string;
  lead: string;
  priceLabel: string;
  fees: { name: string; value: string }[];
  priceNote: string;
  sections: TypeSection[];
  notes: string[];
  steps: { title: string; body: string }[];
  faq: { q: string; a: string }[];
  /** 関連記事のスラッグ（表示順。下書きは自動で外れる） */
  relatedSlugs: string[];
  /** JSON-LD の Service */
  serviceName: string;
  audience: string;
  ctaTitle: string;
  ctaNote: string;
  /** フォームで選択済みにする相談の種類。省略時は本人が選ぶ */
  inquiryType?: InquiryType;
}

export function getOverseasPage(locale: Locale): OverseasContent {
  const S = siteFor(locale);

  if (locale === 'ja') {
    return {
      label: '海外在住の日本人の方へ',
      title: '海外在住・駐在中の日本人の方へ｜日本の家の売却・購入を、帰国せずに進められます',
      h1: '海外在住・駐在中の日本人の方へ',
      description:
        '海外赴任中・海外在住の日本人の方に、日本の家の売却・購入・賃貸の仲介をしています。契約は電子契約で、帰国せずに進められます。仲介手数料は法定上限の半額（条件あり）。納税管理人・国内管理人・登記の国内連絡先もお引き受けします。川崎市・横浜市を中心に一都3県、それ以外の地域も全国でご相談をお受けします。',
      eyebrow: 'For Japanese Living Abroad',
      lead: '日本に残した自宅を売りたい。相続した実家を手放したい。帰任に合わせて家を買いたい。海外にお住まいのまま、ご相談から契約、登記まで進められます。',
      priceLabel: '仲介手数料（売却・購入）',
      fees: [{ name: '法定上限の半額', value: '成約価格の1.5%＋3万円（税別）' }],
      priceNote: S.fees.condition,
      sections: [
        {
          divider: { src: '/images/blog/kaigai-annai-section-umikoe.png', alt: '海外から売買する' },
          q: '海外に住んだまま、日本の家を売ったり買ったりできますか？',
          a: 'できます。契約は電子契約で結び、登記は司法書士が申請するため、帰国せずに進められます。',
          figure: {
            src: '/images/blog/kaigai-zaiju-touki-shorui-hayami.png',
            alt: '海外在住の日本人が登記で用意する書類の早見表。署名証明は、買うときは通常不要、売るときは必要、相続では遺産分割協議書を作るときに必要。在留証明と国内連絡先は、買うときと相続で不動産を取得するときに必要で、売るときは登記の住所が今の住所と違う場合に必要。',
            width: 1200,
            height: 675,
          },
          table: {
            caption: '海外から進めるときの手続き',
            head: ['手続き', '売るとき', '買うとき'],
            rows: [
              ['物件の確認', '当社が現地で確認し、内見もご案内', '当社が現地で確認し、結果をお伝え'],
              ['契約', '電子契約', '重要事項説明をオンラインで受け、電子契約'],
              ['登記', '署名証明などを用意し、司法書士が申請', '在留証明などを用意し、司法書士が申請'],
              ['代金', '日本か海外の口座で受け取り', '海外から日本の口座へ送金'],
            ],
            note: '電子契約には相手方の承諾が必要です。必要な書類は、登記を担当する司法書士がご案内します。',
          },
          body: [
            '海外在住の方は、印鑑証明書の代わりに署名証明を、住民票の代わりに在留証明を使うのが一般的です。日本大使館・総領事館で受けられますが、予約や日数が必要なことがあるため、早めの準備をおすすめします。登記は、国際業務に慣れた司法書士事務所と進めます。',
          ],
        },
        {
          divider: { src: '/images/blog/kaigai-annai-section-zeikin.png', alt: '自宅を売る' },
          q: '駐在中に自宅を売るとき、何に気をつければよいですか？',
          a: '3,000万円特別控除の期限と、買主による源泉徴収の2つです。',
          list: [
            '3,000万円特別控除：住まなくなった日から3年を経過する日の属する年の12月31日までに売ることが、条件のひとつです。海外赴任中でも、期限とほかの条件を満たせば対象になります',
            '源泉徴収：売主が日本の非居住者の場合、買主は原則として代金の10.21%を差し引いて税務署に納めます。個人の買主が自分や親族の住まいとして1億円以下で買う場合は、差し引かれません',
            '確定申告：控除を使うときや、差し引かれた税金を精算するときは、売った翌年に日本で申告します',
          ],
          body: ['税額の計算と申告書の作成は税理士の業務です。ご希望があれば、当社の提携する税理士法人をご紹介します。'],
          links: [
            { label: '赴任の前と赴任中、どちらで売るのがよいか', href: '/blog/tenkin-kaigai-funin-baikyaku/' },
            { label: '転勤・海外駐在で自宅は売る？ 貸す？', href: '/blog/tenkin-jitaku-uru-kasu/' },
          ],
        },
        {
          divider: { src: '/images/blog/kaigai-annai-section-souzoku.png', alt: '相続した実家' },
          q: '相続した日本の実家も、海外から売れますか？',
          a: '売れます。先に相続登記が必要です。',
          figure: {
            src: '/images/blog/souzoku-jikka-baikyaku-kigen.png',
            alt: '相続登記の期限。2024年4月1日より前に相続を知った場合は、施行日から3年の2027年3月31日まで。2024年4月1日以後に知った場合は、知った日から3年以内で、2025年9月10日に知った場合は2028年9月10日まで。',
            width: 1200,
            height: 675,
          },
          body: [
            '相続登記は2024年4月から義務になりました。2024年3月以前に相続した不動産も対象で、多くの場合は2027年3月31日が期限です。',
            '空き家の3,000万円特別控除など、売却の期限がある特例もあります。登記と売却の順番を先に決めておくと、期限に間に合わせやすくなります。',
          ],
          links: [{ label: '海外在住のまま、相続した実家を売るには', href: '/blog/kaigai-kara-baikyaku/' }],
        },
        {
          divider: { src: '/images/blog/kaigai-annai-section-kinin.png', alt: '帰任と住まい' },
          q: '帰任に合わせて家を買うには、いつから準備すればよいですか？',
          a: '帰任の時期の見当がついたら、住宅ローンを使うかどうかを先に決めることをおすすめします。使うかどうかで、契約できる時期が変わるためです。',
          figure: {
            src: '/images/blog/kaigai-kara-kounyu-flow.png',
            alt: '日本に来なくても進められる購入の流れ。1 物件の確認（当社が現地で確認し結果をお伝えする）、2 重要事項説明（宅地建物取引士がオンラインで説明）、3 売買契約（電子契約）、4 登記（司法書士が申請）、5 代金の支払い（海外から日本の口座へ送金）。海外在住の方は在留証明・署名証明と、登記の国内連絡先を用意する。',
            width: 1200,
            height: 675,
          },
          table: {
            caption: '支払い方法ごとの進め方',
            head: ['', '現金で買う', '住宅ローンを使う'],
            rows: [
              ['契約の時期', '帰国の前でも進めやすい', '金融機関の条件による'],
              ['先に確認すること', '送金の方法と日数', '海外在住のまま審査を受けられるか'],
              ['帰国の前にできること', '物件探しから登記まで', '物件探し、相場の確認、金融機関への相談'],
            ],
            note: '日本の住宅ローンの多くは、日本に住んでいることを条件にしています。海外赴任中の方が使える商品もありますが、条件は金融機関によって異なります。',
          },
          links: [{ label: '海外在住のまま日本の不動産を買う手続き', href: '/blog/kaigai-kara-kounyu/' }],
        },
        {
          divider: { src: '/images/blog/kaigai-annai-section-kashi.png', alt: '留守中に貸す' },
          q: '海外にいる間、日本の家を貸せますか？',
          a: '貸せます。川崎市・横浜市・東京23区の物件を中心に、借主の募集と入居後の管理をお引き受けします。',
          body: [
            '月々の管理手数料はいただきません。契約時に賃料の1.5か月分＋税、更新・再契約のときに1か月分＋税です。帰国の時期が決まっている方には、決めた期間で終わる定期借家契約をおすすめします。',
            '長く貸してから売ると、3,000万円特別控除の期限を過ぎることがあります。貸す前に、売却と比べておくと安心です。',
          ],
          links: [{ label: '転勤・海外赴任中のご自宅を貸したい方へ', href: '/rent-out/' }],
        },
        {
          divider: { src: '/images/blog/kaigai-annai-section-madoguchi.png', alt: '日本の窓口' },
          q: '海外にいる間、日本でどんな窓口が必要ですか？',
          a: '税金の書類を受け取る納税管理人が、原則として必要です。マンションの総会や登記の連絡先もあわせてお引き受けします。',
          figure: {
            src: '/images/blog/kaigai-kara-kounyu-madoguchi.png',
            alt: '海外から日本の不動産を持つときの3つの窓口。納税管理人は税金の書類を受け取り納める（原則として届け出が必要）。国内管理人はマンションの総会で議決権の行使などを行う（任意）。国内連絡先は登記簿に載り、届いた連絡を所有者に伝える（取得や住所変更の登記のときに登記する）。',
            width: 1200,
            height: 675,
          },
          table: {
            caption: '料金（年額・1年分の前払い）',
            head: ['窓口', '料金'],
            rows: [
              ['納税管理人', 'US$200（同じ市区町村の物件3件まで）'],
              ['国内管理人', 'US$200（同じマンションの住戸3戸まで）'],
              ['登記の国内連絡先', 'US$200（全国の物件をあわせて3件まで）'],
            ],
            note: '当社の仲介で海外から購入された物件は、国内連絡先を追加料金なしでお引き受けし、納税管理人と国内管理人の両方をご依頼の間は合わせて年 US$300 です（通常は年 US$400）。当社が納税管理人か国内管理人をお引き受けしている物件も、国内連絡先は追加料金なしです。',
          },
          links: [
            { label: '納税管理人のページ', href: '/nozei-kanrinin/' },
            { label: '国内管理人とは', href: '/blog/kokunai-kanrinin/' },
            { label: '登記の国内連絡先とは', href: '/blog/kokunai-renrakusaki/' },
          ],
        },
        {
          q: '売却・購入の仲介手数料はいくらですか？',
          a: '法定上限の半額、成約価格の1.5%＋3万円（税別）です。',
          figure: {
            src: '/images/blog/kaigai-kara-kounyu-tesuryo.png',
            alt: '物件価格ごとの仲介手数料（税込）。3,000万円：法定上限1,056,000円、当社528,000円。5,000万円：1,716,000円と858,000円。1億円：3,366,000円と1,683,000円。2億円：6,666,000円と3,333,000円。',
            width: 1200,
            height: 675,
          },
          table: {
            caption: '成約価格ごとの仲介手数料（税込）',
            head: ['成約価格', '法定上限', '当社'],
            rows: [
              ['3,000万円', '1,056,000円', '528,000円'],
              ['5,000万円', '1,716,000円', '858,000円'],
              ['8,000万円', '2,706,000円', '1,353,000円'],
            ],
            note: S.fees.condition,
          },
        },
        {
          q: 'どのエリアの物件に対応していますか？',
          a: '売却と購入は、川崎市・横浜市を中心に一都3県、それ以外の地域も全国でご相談をお受けします。',
          body: ['遠方の物件で現地の確認に出向く場合は、事前にご依頼とご承諾をいただいたうえで、交通費などの実費をご負担いただくことがあります。必ず事前にお見積もりします。'],
          links: [
            { label: '川崎市の相場', href: '/area/kawasaki/' },
            { label: '横浜市の相場', href: '/area/yokohama/' },
            { label: '東京23区の相場', href: '/area/tokyo-23ku/' },
          ],
        },
      ],
      notes: ['法令と税金の説明は2026年12月時点の一般的な内容です。特例の適用、税額、必要な書類は個別の事情によって異なるため、税務署・税理士・司法書士・金融機関にご確認ください。'],
      steps: [
        { title: 'お問い合わせ', body: 'フォームで、お住まいの国、物件の所在地（購入の場合は希望のエリアとご予算）、帰国の予定をお知らせください。' },
        { title: 'ご希望の整理', body: '売る・買う・貸すのどれが合うか、期限のある手続きがないかを確認します。売却と賃貸で迷っている方には、両方の査定をお出しします。' },
        { title: '媒介契約', body: '仲介手数料と条件をご説明し、電子契約で結びます。' },
        { title: '販売活動・物件探し', body: '売却では販売と内見のご案内を、購入では物件の現地確認を当社が行い、状況をお伝えします。' },
        { title: '売買契約', body: '電子契約で結びます。並行して、署名証明や在留証明などの書類をご用意いただきます。' },
        { title: '決済と登記', body: '司法書士が登記を申請します。その後の税金の窓口も、ご希望に応じてお引き受けします。' },
      ],
      faq: [
        { q: '一度も帰国せずに売却できますか？', a: 'できます。媒介契約と売買契約は電子契約で結び、内見は当社が現地でご案内します。登記は、日本大使館・総領事館などで受ける署名証明を使い、司法書士が申請します。室内の片付けや鍵の受け渡しなど、現地での作業が必要なときは事前にご相談ください。' },
        { q: '仲介手数料が半額になる条件はありますか？', a: 'あります。当社サイトのフォームかご紹介から、新規にご相談いただいた売却・購入が対象です。当社が売主様からお預かりして広告掲載している物件の購入と、売買価格800万円以下（税抜）の物件は対象外です。適用の有無は最初のお問い合わせの時点で決まり、媒介契約書に報酬額を明記します。' },
        { q: '売るか貸すかを決めていなくても相談できますか？', a: 'ご相談いただけます。売却の査定と賃料の査定の両方をお出しし、税金の特例の期限とあわせて比べていただけます。賃貸の募集と管理は、川崎市・横浜市・東京23区の物件が中心です。' },
        { q: '赴任の前でも相談できますか？', a: 'できます。戻って住む予定がない方は、赴任の前に売り出しと書類の準備を済ませておくと、手続きが少なく済みます。内示が出た段階でもご相談ください。' },
        { q: '確定申告も頼めますか？', a: '申告書の作成と税務相談は税理士の業務のため、当社ではお受けしていません。ご希望があれば、当社の提携する税理士法人をご紹介します。当社は納税管理人として、税務署への届出や書類の受け取りを行います。' },
        { q: '配偶者が外国籍でも相談できますか？', a: 'できます。日本語と英語でご対応します。契約書と重要事項説明書は日本語が正本で、英訳は参考資料としてご用意します。' },
      ],
      relatedSlugs: ['kaigai-kara-kounyu', 'tenkin-kaigai-funin-baikyaku', 'kaigai-kara-baikyaku', 'kaigai-zaiju-touki-shorui', 'kaigai-kara-shiharai-wise'],
      serviceName: '海外在住・駐在中の日本人向けの不動産売買仲介',
      audience: '海外在住・海外赴任中の日本人',
      ctaTitle: '海外からのご相談',
      ctaNote: 'お住まいの国と帰国の予定を、ご相談内容の欄にお書きください。',
    };
  }

  return {
    label: 'Foreign buyers',
    title: 'Buying Property in Japan as a Foreigner, from Abroad or in Japan | Licensed Broker',
    h1: 'Buying property in Japan as a foreigner',
    description:
      'A licensed Japanese real estate broker for foreign buyers, whether you live abroad or in Japan. Buy without travelling to Japan, in English, with a brokerage fee at half the legal maximum (conditions apply). Mainly Kawasaki, Yokohama and greater Tokyo, with inquiries welcome for all of Japan.',
    eyebrow: 'For Foreign Buyers',
    lead: 'We are a licensed real estate broker and work in English from the first question to the registration. If you live abroad, you can buy without coming to Japan. If you already live here, we show you homes in person.',
    priceLabel: 'Brokerage fee',
    fees: [{ name: 'Half the legal maximum', value: '1.5% of the price + ¥30,000 (plus tax)' }],
    priceNote: S.fees.condition,
    sections: [
      {
        divider: { src: '/images/blog/kaigai-annai-section-umikoe-en.png', alt: 'Open to foreigners' },
        q: 'Can foreigners buy property in Japan?',
        a: 'Yes. Japan does not restrict ownership of homes by nationality or visa status, and you do not need to live in Japan.',
        body: [
          'You own the land and building on the same terms as a Japanese citizen. Buying a home does not give you a visa or the right to live in Japan.',
        ],
      },
      {
        divider: { src: '/images/blog/kaigai-annai-section-chigai-en.png', alt: 'Where you live' },
        q: 'What is different if I live abroad or in Japan?',
        a: 'The right to buy is the same. The documents, the mortgage options and what you arrange afterwards are different.',
        table: {
          caption: 'Living abroad and living in Japan compared',
          head: ['', 'You live abroad', 'You live in Japan'],
          rows: [
            ['Viewings', 'We check the property and report to you', 'We meet you at the property'],
            ['Mortgage in Japan', 'Few options, so plan on paying in cash', 'Very strict without permanent residency'],
            ['Address and signature documents', 'Certificates from your country, usually notarised', 'Residence certificate and seal certificate'],
            ['Contact person in the property register', 'Registered with the title', 'Not needed'],
            ['Report under the Foreign Exchange Act', 'Within 20 days of the purchase', 'Generally not needed for residents'],
            ['Tax agent', 'Generally needed', 'Not needed while you live in Japan'],
          ],
          note: 'Whether you count as a resident under the Foreign Exchange and Foreign Trade Act depends on your circumstances. Please confirm your own case before you buy.',
        },
      },
      {
        q: 'Can I buy without travelling to Japan?',
        a: 'In many cases, yes. Each step can be handled while you stay abroad.',
        figure: {
          src: '/images/blog/kaigai-kara-kounyu-flow-en.png',
          alt: 'Buying property in Japan without travelling, in five steps: 1. we check the property and report in English, 2. the explanation of important matters is given online, 3. the sales contract is signed electronically, 4. a judicial scrivener files the registration, 5. payment by international transfer. From abroad you provide proof of address, a notarised signature and a contact person in Japan for the register.',
          width: 1200,
          height: 675,
        },
        body: ['Electronic contracts need the seller’s consent. For the registration, we work with a judicial scrivener firm experienced in international cases.'],
        links: [
          { label: 'Buying property in Japan from abroad: the full guide', href: '/en/blog/buying-property-in-japan-from-abroad/' },
          { label: 'How to pay from abroad', href: '/en/blog/kaigai-kara-shiharai-wise/' },
        ],
      },
      {
        divider: { src: '/images/blog/kaigai-annai-section-loan-en.png', alt: 'Mortgages' },
        q: 'Can a foreigner get a mortgage in Japan?',
        a: 'It depends mainly on where you live and your residence status. Check with a bank before you choose a property.',
        list: [
          'Living in Japan with permanent residency: you can generally apply on terms close to those for Japanese citizens',
          'Living in Japan without permanent residency: a small number of banks lend, but the conditions are very strict. Depending on the bank, they include a high income, a large down payment, several years in Japan, or a spouse who is Japanese or a permanent resident',
          'Living abroad: most Japanese home loans require you to live in Japan, so plan on cash or on financing in your own country',
          'Banks from your home country: some Taiwanese and Chinese banks with branches in Tokyo lend for property in Japan, in some cases to buyers living abroad. If a bank from your country has a branch in Japan, ask it early',
        ],
        body: ['Lending terms differ by bank and change over time. The bank makes the decision, and we cannot guarantee approval.'],
      },
      {
        divider: { src: '/images/blog/kaigai-annai-section-hiyou-en.png', alt: 'What it costs' },
        q: 'How much does it cost to buy a home in Japan?',
        a: 'On top of the price, you pay the brokerage fee, registration costs and taxes. Our brokerage fee is half the legal maximum.',
        figure: {
          src: '/images/blog/kaigai-kara-kounyu-tesuryo-en.png',
          alt: 'Brokerage fee by property price, including tax. ¥30 million: legal maximum ¥1,056,000, our fee ¥528,000. ¥50 million: ¥1,716,000 and ¥858,000. ¥100 million: ¥3,366,000 and ¥1,683,000. ¥200 million: ¥6,666,000 and ¥3,333,000.',
          width: 1200,
          height: 675,
        },
        table: {
          caption: 'Brokerage fee by property price (tax included)',
          head: ['Price', 'Legal maximum', 'Our fee'],
          rows: [
            ['¥30 million', '¥1,056,000', '¥528,000'],
            ['¥50 million', '¥1,716,000', '¥858,000'],
            ['¥100 million', '¥3,366,000', '¥1,683,000'],
          ],
          note: S.fees.condition,
        },
        list: [
          'Registration and licence tax, and the judicial scrivener’s fee',
          'Real estate acquisition tax, billed some months after the purchase',
          'Your share of the year’s fixed asset tax, settled with the seller',
          'Fire insurance, and bank fees if you use a mortgage',
        ],
        body: ['We give you an estimate of these costs for the property you are considering before you decide.'],
      },
      {
        divider: { src: '/images/blog/kaigai-annai-section-keiyaku-en.png', alt: 'The contract' },
        q: 'Will the contract be in English?',
        a: 'The binding documents are in Japanese. We provide English translations for reference and explain everything in English.',
        figure: {
          src: '/images/blog/keiyakusho-eigo-yakuwari-en.png',
          alt: 'What each version is for. The Japanese version is the original: it is the one you sign, it prevails if the two differ, and it is used in court. The English version is a reference translation, given to you so that you can understand the terms.',
          width: 1200,
          height: 675,
        },
        body: ['A licensed real estate transaction specialist explains the property and the contract terms to you before you sign. If the Japanese original and the translation differ, the Japanese original prevails.'],
      },
      {
        divider: { src: '/images/blog/kaigai-annai-section-madoguchi-en.png', alt: 'After you buy' },
        q: 'What do I need after buying if I live abroad?',
        a: 'Mainly someone in Japan to receive tax notices and other official contact for you. We offer all three roles.',
        figure: {
          src: '/images/blog/kaigai-kara-kounyu-madoguchi-en.png',
          alt: "Three local roles for an owner living abroad. Tax agent: receives tax notices and pays the tax, generally required. Domestic administrator: votes at condominium owners' meetings on your instructions, optional. Contact person in Japan: recorded in the register and passes contact on to you, registered when you acquire property or update your address.",
          width: 1200,
          height: 675,
        },
        table: {
          caption: 'Yearly fees if you buy from abroad through us',
          head: ['Role', 'Fee per year'],
          rows: [
            ['Contact person in Japan', 'No extra charge for that property'],
            ['Tax agent', 'US$200'],
            ['Domestic administrator (condominiums)', 'US$200'],
            ['Tax agent and domestic administrator', 'US$300 together'],
          ],
          note: 'The US$300 rate applies to the home you bought through us while you use both services. A tax agent is not a tax accountant: tax returns and tax advice are reserved for licensed tax accountants.',
        },
        links: [
          { label: 'Tax agent service', href: '/en/tax-agent/' },
          { label: 'What a domestic administrator does', href: '/en/blog/kokunai-kanrinin/' },
          { label: 'Contact person in the property register', href: '/en/blog/contact-person-in-japan-property-register/' },
        ],
      },
      {
        divider: { src: '/images/blog/kaigai-annai-section-area-en.png', alt: 'Where we work' },
        q: 'Which areas do you cover?',
        a: 'Mainly Kawasaki and Yokohama, across Tokyo, Kanagawa, Chiba and Saitama. We also take inquiries about property elsewhere in Japan.',
        body: ['For a property far from our office, we may charge travel and other actual costs of a site visit. We do this only if you ask for the visit and agree to a quote in advance.'],
        links: [
          { label: 'Home prices in Kawasaki by ward', href: '/en/area/kawasaki/' },
          { label: 'Home prices in Yokohama by ward', href: '/en/area/yokohama/' },
          { label: 'Home prices in Tokyo by ward', href: '/en/area/tokyo/' },
          { label: 'Resale condominiums', href: '/en/buy/resale-condo/' },
          { label: 'Resale houses', href: '/en/buy/resale-house/' },
          { label: 'New houses', href: '/en/buy/new-house/' },
        ],
      },
    ],
    notes: ['This page gives general information as of December 2026 and is not legal or tax advice. Reporting duties, registration documents and loan terms depend on your circumstances, so please confirm them for your purchase.'],
    steps: [
      { title: 'Get in touch', body: 'Use the form. Tell us where you live, the area you are interested in, your budget and whether you plan to live in the home.' },
      { title: 'Search', body: 'We suggest properties that fit. You can also send us links to listings you have found on Japanese portals.' },
      { title: 'Viewing or site check', body: 'If you are in Japan, we meet you at the property. If you are abroad, we visit it and report to you in English.' },
      { title: 'Offer', body: 'We send your offer to the seller’s side and negotiate the price and terms.' },
      { title: 'Explanation and contract', body: 'We explain the important matters in English, then you sign the contract and pay the deposit.' },
      { title: 'Closing', body: 'You pay the balance, the judicial scrivener files the registration and the home is yours.' },
    ],
    faq: [
      { q: 'Do I need a visa to buy property in Japan?', a: 'No. You can buy on any residence status, or without living in Japan at all. Owning a home does not give you a visa or the right to live in Japan.' },
      { q: 'Are there conditions for the half-price fee?', a: S.fees.conditionFaq.buy },
      { q: 'Can you help me buy a very cheap vacant house (akiya)?', a: 'You can ask us, but the half-price fee does not apply to properties priced at ¥8 million or less. A government notice allows a fee of up to ¥300,000 plus tax for this price band, so we explain and agree the fee with you before the brokerage agreement. Repairs can also cost more than the house itself, so please budget for them from the start.' },
      { q: 'Can I buy a property I found online?', a: 'Usually, yes. Send us the link and we will check whether we can handle it. Some properties are sold only by the listing company, and we will tell you if that is the case.' },
      { q: 'Can you help if I leave Japan after buying?', a: 'Yes. We can help you rent out or sell the home, and we can act as your tax agent while you are abroad. Tenant recruitment and management are mainly for homes in Kawasaki, Yokohama and the 23 wards of Tokyo.' },
      { q: 'Do I have to visit your office?', a: 'No. We handle consultations and paperwork through the form, email or LINE, and online meetings.' },
    ],
    relatedSlugs: ['buying-property-in-japan-from-abroad', 'japanese-property-contracts-in-english', 'property-registration-documents-from-abroad', 'contact-person-in-japan-property-register', 'selling-your-home-before-leaving-japan'],
    serviceName: 'Real estate brokerage for foreign buyers in Japan',
    audience: 'Foreign nationals buying property in Japan, living abroad or in Japan',
    ctaTitle: 'Ask about buying a home in Japan',
    ctaNote: '“I want to buy” is preselected.',
    inquiryType: 'buy',
  };
}
