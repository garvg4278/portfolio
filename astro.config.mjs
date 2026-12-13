import { defineConfig } from 'astro/config';

// Cloudflare Pages and the optional nginx container share the same static build.
// `site` comes from PUBLIC_SITE_URL so the sitemap and canonical URLs follow the deployment (see .env.example).
const site = process.env.PUBLIC_SITE_URL || 'https://garv-gupta-portfolio.pages.dev';

export default defineConfig({
  site,
  output: 'static',
  trailingSlash: 'always',
  build: { format: 'directory', inlineStylesheets: 'auto' },
  devToolbar: { enabled: false },
  vite: {
    define: {
      'import.meta.env.PUBLIC_REVISION': JSON.stringify(process.env.CF_PAGES_COMMIT_SHA || process.env.GITHUB_SHA || ''),
    },
    build: { chunkSizeWarningLimit: 600 },
  },
});
