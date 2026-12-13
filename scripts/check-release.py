"""Check actual HTTP responses on Cloudflare Pages or a disposable local container."""
import argparse
import json
import subprocess
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from xml.etree import ElementTree

SITE = "https://garv-gupta-portfolio.pages.dev"
parser = argparse.ArgumentParser()
parser.add_argument("--image", help="Run this Docker image on an ephemeral loopback port")
parser.add_argument("--revision", help="Full Git commit expected at /version.json")
parser.add_argument("--wait", type=int, default=0, help="Seconds allowed for deployment")
args = parser.parse_args()


def fetch(path, status=200):
    req = Request(origin + path, headers={"Cache-Control": "no-cache", "User-Agent": "portfolio-release-check/1"})
    try:
        response = urlopen(req, timeout=12)
    except HTTPError as exc:
        if exc.code != status:
            raise
        response = exc
    with response:
        if response.status != status or response.url != req.full_url:
            raise ValueError(f"{path} returned {response.status} at {response.url}")
        return response.read()


def ready(timeout):
    deadline = time.monotonic() + timeout
    while True:
        try:
            info = json.loads(fetch("/version.json"))
            if info["site"] != SITE or (args.revision and info["revision"] != args.revision):
                raise ValueError(f"Unexpected release: {info}")
            print("Release", info, flush=True)
            return
        except (URLError, TimeoutError, ValueError) as error:
            if time.monotonic() >= deadline:
                raise
            print("Waiting for release:", error, flush=True)
            time.sleep(1 if args.image else 10)


def check():
    ready(max(args.wait, 15 if args.image else 0))
    sitemap = ElementTree.fromstring(fetch("/sitemap.xml"))
    urls = {loc.text for loc in sitemap.findall(".//{*}loc")}
    for path in ["/", "/about/", "/projects/sscprep-platform/", "/projects/shipforge/",
                 "/projects/containerized-portfolio/", "/contact/"]:
        if SITE + path not in urls:
            raise ValueError(f"Missing from sitemap: {path}")
    for url in sorted(urls):
        if not url.startswith(SITE + "/"):
            raise ValueError(f"Unexpected sitemap URL: {url}")
        html = fetch(url[len(SITE):]).decode()
        if f'rel="canonical" href="{url}"' not in html or "Wipro Limited" not in html:
            raise ValueError(f"Stale content or incorrect canonical URL: {url}")
    if not fetch("/resume/Garv_Gupta_Resume.pdf").startswith(b"%PDF-"):
        raise ValueError("Expected a PDF")
    fetch("/missing-release-test/", status=404)
    print(f"Checked {len(urls)} canonical pages, the resume and a missing URL")


def docker(*arguments):
    return subprocess.check_output(["docker", *arguments], text=True).strip()


if args.image:
    container = docker("run", "-d", "-p", "127.0.0.1::80", args.image)
    try:
        origin = "http://" + docker("port", container, "80/tcp")
        docker("exec", container, "nginx", "-t")
        print(origin)
        check()
        started = time.monotonic()
        docker("restart", container)
        # Docker may allocate a different ephemeral port on restart.
        origin = "http://" + docker("port", container, "80/tcp")
        ready(15)
        fetch("/")
        print(f"Restart to HTTP success: {time.monotonic() - started:.2f}s")
    finally:
        docker("rm", "-f", container)
else:
    origin = SITE
    check()
