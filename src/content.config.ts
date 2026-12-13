import { defineCollection } from 'astro:content';
import { z } from 'astro/zod';
import { glob } from 'astro/loaders';

/**
 * ブログ記事（src/content/blog/*.md）
 * frontmatter: title / date / description / tags / faq（Q&A配列）
 * faq は記事ページ末尾の FAQ ブロックと FAQPage JSON-LD の両方に使われる。
 */
const blog = defineCollection({
  loader: glob({ pattern: '**/[^_]*.md', base: './src/content/blog' }),
  schema: z.object({
    /** URL 用スラッグ。ファイル名と一致させる（Sveltia CMS が {{fields.page_slug}} でファイル名を決める。frontmatter の slug は Astro が ID に使うので使わない） */
    page_slug: z.string().optional(),
    /** 英語記事だけ：対になる日本語記事のスラッグ。日英でスラッグが違うときに書く（省略時は同じスラッグとみなす） */
    ja_slug: z.preprocess((v) => (v === '' || v == null ? undefined : v), z.string().optional()),
    title: z.string(),
    date: z.coerce.date(),
    description: z.string(),
    tags: z.array(z.string()).default([]),
    faq: z
      .array(
        z.object({
          q: z.string(),
          a: z.string(),
        }),
      )
      .default([]),
    /** 更新日（任意）。JSON-LD の dateModified に使う。Sveltia CMS は未入力時に '' を書くので空文字は未設定扱い */
    updated: z.preprocess((v) => (v === '' || v == null ? undefined : v), z.coerce.date().optional()),
    /** 扉絵（任意）。public/ からのパス（例 /images/blog/covers/slug.png、1200×630）。記事冒頭と og:image に使う */
    cover: z.string().optional(),
    /** 扉絵の代替テキスト */
    coverAlt: z.string().optional(),
    /** true なら一覧・ビルドから除外 */
    draft: z.boolean().default(false),
  }),
});

export const collections = { blog };
