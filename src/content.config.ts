import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

const shared = {
  title: z.string(),
  description: z.string().default(''),
  date: z.coerce.date(),
  updated: z.coerce.date().optional(),
  hero: z.string().optional(),
  heroAlt: z.string().optional(),
};

const posts = defineCollection({
  loader: glob({ pattern: '*.md', base: './src/content/posts' }),
  schema: z.object({ ...shared, categories: z.array(z.string()).default([]) }),
});

const pages = defineCollection({
  loader: glob({ pattern: '*.md', base: './src/content/pages' }),
  schema: z.object({ ...shared, listCategory: z.string().optional() }),
});

type Comment = {
  author: string;
  date: string;
  byAuthor: boolean;
  body: string[];
  replies: Comment[];
};

const comment: z.ZodType<Comment> = z.lazy(() =>
  z.object({
    author: z.string(),
    date: z.string(),
    byAuthor: z.boolean(),
    body: z.array(z.string()),
    replies: z.array(comment),
  }),
);

const comments = defineCollection({
  loader: glob({ pattern: '*.json', base: './src/content/comments' }),
  schema: z.object({ comments: z.array(comment) }),
});

export const collections = { posts, pages, comments };
