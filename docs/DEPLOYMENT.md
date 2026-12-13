# Deployment and recovery

Production is [garv-gupta-portfolio.pages.dev](https://garv-gupta-portfolio.pages.dev/). Cloudflare Pages builds the Astro project from the repository root on **portfolio-astro-v2**, the default and working branch. The build command is `npm run build` and output directory is `dist`. Use Node 22.18 or newer.

## Branches

- Base changes and pull requests on `portfolio-astro-v2`. Cloudflare builds it independently of GitHub Actions, so run local checks and review the pull request before merging.
- `main` is a compatibility branch. It receives checks and a Cloudflare branch preview. It is not the release source. To bring it up to date after a verified release, use a fast-forward push from the default branch with `git push origin HEAD:main`. If Git rejects the push, inspect the divergence before proceeding.
- The legacy `portfolio-preview` branch contained generated files. Publishing build output there triggered an extra Cloudflare source build. The workflow now stores a downloadable `portfolio-dist` artifact for seven days instead. Use Cloudflare branch previews for visual review.

## Verify a release

Run these commands from the checked-out revision on the working branch. The live check waits for the deployment, then verifies the sitemap, canonical URLs, profile, résumé file signature and 404 response.

```sh
git rev-parse HEAD
python scripts/check-release.py --revision "$(git rev-parse HEAD)" --wait 420
python scripts/qa-release.py --url https://garv-gupta-portfolio.pages.dev
```

The quote syntax works in Bash and PowerShell. See [browser setup](TESTING.md). The [version file](https://garv-gupta-portfolio.pages.dev/version.json) records the Cloudflare or Actions source SHA. A plain local build without a supplied revision has a null revision.

## Incident response

1. Compare the live revision with the intended commit. Inspect the Cloudflare Pages check and [Actions logs](https://github.com/garvg4278/portfolio/actions/workflows/docker-ci.yml) for that commit. A green build alone cannot confirm the public deployment.
2. For an urgent rollback, select the last working production deployment in Cloudflare Pages and roll back to it. Verify the restored SHA with the same HTTP check.
3. Revert the faulty change on a branch off the current default branch, run `npm run verify` and review the diff. Merge the correction so the next build retains the fix.
4. Recheck production routes, download the résumé and exercise the mobile menu. Record the cause and add a regression check.

## Optional container delivery

The multi-stage Dockerfile builds Astro in Node and serves only the generated files from nginx. Run `python scripts/check-release.py --image garv-portfolio` after the local Docker build. It starts its own loopback container, checks every canonical route, restarts it and removes that container on exit.

To release an image, run **Portfolio CI** manually on the default branch with **publish_docker** enabled. After the container checks pass it uses the workflow token to push `ghcr.io/garvg4278/garv-portfolio` with the full commit SHA and `latest`. Use the SHA to select a particular image. This does not change Cloudflare production.
