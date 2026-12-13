# Garv Gupta · DevOps & Cloud Engineering

[![Portfolio CI](https://github.com/garvg4278/portfolio/actions/workflows/docker-ci.yml/badge.svg?branch=portfolio-astro-v2)](https://github.com/garvg4278/portfolio/actions/workflows/docker-ci.yml?query=branch%3Aportfolio-astro-v2)
[![Cloudflare Pages](https://img.shields.io/badge/Cloudflare_Pages-Visit_portfolio-105755?logo=cloudflare&logoColor=white)](https://garv-gupta-portfolio.pages.dev/)

I’m a **Graduate Engineer Trainee at Wipro Limited** in Gurugram, Haryana. I joined on 20 November 2026. My personal projects explore how to package services, test releases and diagnose failures.

[Live portfolio](https://garv-gupta-portfolio.pages.dev/) · [Résumé](https://garv-gupta-portfolio.pages.dev/resume/Garv_Gupta_Resume.pdf) · [LinkedIn](https://www.linkedin.com/in/garv-gupta/) · [Contact](https://garv-gupta-portfolio.pages.dev/contact/)

[![Desktop view of Garv Gupta’s portfolio](docs/home-1440.jpg)](https://garv-gupta-portfolio.pages.dev/)

<details>
<summary>Mobile preview</summary>

<img src="docs/home-390.jpg" width="320" alt="Mobile layout with portrait, current role and project navigation">

</details>

## Selected engineering work

| Case study | Engineering decision | Source |
| --- | --- | --- |
| [ShipForge](https://garv-gupta-portfolio.pages.dev/projects/shipforge/) | Start the API after PostgreSQL is healthy, then check configuration, endpoints, error responses and latency. | [Jenkins pipeline](https://github.com/garvg4278/shipforge/blob/main/Jenkinsfile) · [Python checks](https://github.com/garvg4278/shipforge/blob/main/backend/scripts/health_check.py) |
| [SSCPrep](https://garv-gupta-portfolio.pages.dev/projects/sscprep-platform/) | Preserve progress across refreshes and test scoring edge cases and malformed question imports. | [Test cases](https://github.com/garvg4278/SSCPrep-Platform/tree/main/tests) · [CI workflow](https://github.com/garvg4278/SSCPrep-Platform/blob/main/.github/workflows/ci.yml) |
| [This portfolio](https://garv-gupta-portfolio.pages.dev/projects/containerized-portfolio/) | Identify the live Git revision, follow every sitemap URL and exercise restart recovery in Docker. | [Release checks](scripts/check-release.py) · [Live revision](https://garv-gupta-portfolio.pages.dev/version.json) |
| [AWS recovery lab](infra/recovery/) | Model versioned release archives and check retention rules with a mocked AWS provider. | [Terraform plans and assertions](infra/recovery/archive.tftest.hcl) |

## How a change reaches production

```mermaid
flowchart LR
  A[portfolio-astro-v2] --> B[Cloudflare Pages]
  B --> C[Live site]
  A --> D[GitHub Actions]
  D --> E[Lint, types, unit tests and build]
  E --> F[Chromium and axe]
  E --> G[Docker and nginx restart test]
  E --> H[Compare deployed revision and routes]
  C --> H
```

Cloudflare builds directly from the default branch. GitHub Actions independently checks the release and keeps the static build for seven days. The container is an alternative way to serve the site. Publishing to GHCR is optional.

**Performance.** Astro generates three WebP sizes from a 1.23 MB portrait. The largest measured 69,766 bytes in the local build, a 94% reduction. Three.js loads as the scene approaches the viewport, with a static fallback for software rendering and data-saving mode.

## Run locally

Use Node.js 22.18 or newer and npm.

```sh
npm ci
npm run dev
```

Open [localhost:4321](http://localhost:4321/). Run `npm run verify` for linting, type checks, unit tests, the production build and internal link validation.

```sh
docker build -t garv-portfolio .
docker run --rm -p 127.0.0.1:8080:80 garv-portfolio
```

The contact form opens a draft in the visitor’s email client. A public form endpoint can be configured at build time through [the environment settings](.env.example).

## Repository guide

- [Project data](src/data/projects.ts) and [skill evidence](src/data/skills.ts) feed the static pages.
- [Architecture](docs/ARCHITECTURE.md) covers rendering, accessibility and interaction design.
- [Testing](docs/TESTING.md) describes reproducible checks and their limits.
- [Deployment and recovery](docs/DEPLOYMENT.md) covers branches, the Cloudflare release check, Docker and rollback.
