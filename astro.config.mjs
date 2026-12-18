// @ts-check
import { defineConfig } from 'astro/config';

// Public address, used for canonical and og: URLs. Override with SITE_URL if it moves.
export default defineConfig({
  site: process.env.SITE_URL ?? 'https://hydropi.dombold.com',
  trailingSlash: 'always',
  build: { format: 'directory' },
  markdown: {
    shikiConfig: { theme: 'github-dark-dimmed', wrap: false },
  },
});
