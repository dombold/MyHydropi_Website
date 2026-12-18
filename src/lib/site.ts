import { getCollection, type CollectionEntry } from 'astro:content';
import categoryNames from '../data/categories.json';

export const SITE_TITLE = 'My HydroPi';
export const SITE_TAGLINE = 'Raspberry Pi tutorials, projects and reviews';

export const NAV = [
  { href: '/', label: 'Home' },
  { href: '/pool-monitor/', label: 'Pool Monitor' },
  { href: '/getting-started/', label: 'Getting Started' },
  { href: '/category/tutorials/', label: 'Tutorials' },
  { href: '/category/review/', label: 'Reviews' },
  { href: '/resources/', label: 'Resources' },
  { href: '/about-me/', label: 'About' },
];

export const FOOTER_LINKS = [
  { href: '/privacy-policy/', label: 'Privacy Policy' },
  { href: '/affiliate-disclosure/', label: 'Affiliate Disclosure' },
  { href: '/contact/', label: 'Contact' },
  { href: '/about-me/', label: 'About Me' },
];

export function categoryName(slug: string): string {
  return (categoryNames as Record<string, string>)[slug] ?? slug;
}

export function allCategories(): string[] {
  return Object.keys(categoryNames);
}

export async function sortedPosts(): Promise<CollectionEntry<'posts'>[]> {
  const posts = await getCollection('posts');
  return posts.sort((a, b) => b.data.date.valueOf() - a.data.date.valueOf());
}

const fmt = new Intl.DateTimeFormat('en-AU', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' });
export const formatDate = (d: Date) => fmt.format(d);
