import { site } from '../data/site';

// Only expose a valid source revision, never the rest of the build environment.
export function GET() {
  const sha = import.meta.env.PUBLIC_REVISION;
  return Response.json({
    revision: /^[0-9a-f]{40}$/.test(sha) ? sha : null,
    site: site.url,
    built: site.buildDate,
  });
}
