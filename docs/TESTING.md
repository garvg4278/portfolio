# Verification

Run `npm ci` followed by `npm run verify` on Node 22.18 or newer. This runs ESLint, Astro type checking, Node tests, a static build and a link scan. The scan resolves internal assets, responsive image candidates and fragment identifiers. Third-party availability is outside its scope.

## Browser checks

From a Python 3.12+ environment, run these commands after a build.

```sh
python -m pip install -r scripts/requirements-browser.txt
python -m playwright install chromium
python scripts/qa-release.py
python scripts/qa-a11y.py
```

Set `BROWSER_CHANNEL=msedge` to use an installed Microsoft Edge instead. Add `--screenshots` to the release browser test to refresh the README previews.

The release suite checks desktop and phone widths, navigation, theme persistence, project filtering, keyboard controls, contact validation and image decoding. The axe suite checks 18 sitemap pages at two widths in both themes. Automated checks do not replace a screen reader session or physical device testing.

## Measurements

| Check | Local result | Reproduce |
| --- | --- | --- |
| Responsive portrait | 16,244 / 38,254 / 69,766 bytes from 1,234,108 bytes | Build and inspect `dist/_astro/garv*.webp` |
| Accessibility | 72 scans, no reported axe violations | `python scripts/qa-a11y.py` |
| Docker restart | 2.04 seconds to the first successful HTTP checks on one local Docker Desktop run | `python scripts/check-release.py --image garv-portfolio` |

The restart timing includes Docker command overhead. It measures this local run only. See the [deployment guide](DEPLOYMENT.md) for live revision checks and [mock recovery lab](../infra/recovery/) for infrastructure tests.
