# Architecture

Astro renders the portfolio as static HTML. Cloudflare Pages hosts the public site. The nginx container serves the same routes for independent testing.

## Content and rendering

- [Project records](../src/data/projects.ts) describe the problem, implementation, decisions, limitations and evidence for each case study. [Shared types](../src/types/index.ts) define the shape.
- [Static routing](../src/pages/projects/%5Bslug%5D.astro) creates a page per project. The home page selects the three featured entries, while the archive exposes every category.
- [Base layout](../src/layouts/Base.astro) sets metadata, self-hosted fonts and theme preferences. The [sitemap](../src/pages/sitemap.xml.ts) and canonical links use the configured site origin.
- [Responsive images](../src/components/Intro.astro) are generated at build time from the original portrait. CSS handles positioning and the animated orbit.

## Browser behavior

Small modules in [features](../src/scripts/features/) handle navigation, filtering, dialogs and diagrams. State stays local to each page. Only the theme preference uses local storage.

The technology stack loads Three.js near the viewport. A static SVG remains available without hardware acceleration. The layer controls work independently of the renderer. Reduced-motion preferences disable decorative movement and smooth scrolling.

The [contact adapter](../src/lib/api/contact.js) defaults to composing email. With a configured endpoint, it distinguishes successful submission, rejection and network failure. No credentials belong in public client settings.

## Release boundary

The [workflow](../.github/workflows/docker-ci.yml) runs independently of Cloudflare. The [release probe](../scripts/check-release.py) compares the intended revision with the deployed build and exercises HTTP routes in both deployment modes. [Recovery instructions](DEPLOYMENT.md) cover a stale release and a failed deployment.
