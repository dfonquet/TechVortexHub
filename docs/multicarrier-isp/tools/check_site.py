"""Check the website in My_Website before publishing. Standard library only, nothing is written.

    python docs/multicarrier-isp/tools/check_site.py

Covers internal links and anchors, static files, page metadata, sitemaps, basic HTML and
accidental secrets. Paths are compared with exact case, because Cloudflare Pages is case-sensitive.
"""
import re
import sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

ROOT = Path(__file__).resolve().parents[3]
SITE = ROOT / "My_Website"
HOST = "danielfonque.com"
BASE = f"https://{HOST}/"
SITEMAPS = ("sitemap.xml", "labs/multicarrier-isp/sitemap.xml")
REDIRECT_PAGES = ("My_Website/", "TechVortexHub/")
HOME_COPY = "daftiel.html"
EMBEDDED = {"labs/multicarrier-isp/atlas/viewer.html"}  # shown inside other pages, so not in the sitemap
MAX_BYTES = 25 * 1024 * 1024  # Cloudflare Pages limit for one file

# Values are never printed, only the file, the line and the kind.
SECRETS = {
    "private key": r"-----BEGIN (?:[A-Z]+ )*PRIVATE KEY",
    "GitHub token": r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_\w{60,})",
    "GitLab token": r"\bglpat-[\w-]{20,}",
    "AWS key": r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b",
    "Google key": r"\bAIza[\w-]{35}",
    "Slack token": r"\bxox[abprs]-[\w-]{10,}",
    "API key": r"\bsk-[A-Za-z0-9_-]{32,}",
    "JSON Web Token": r"\beyJ[\w-]{10,}\.eyJ[\w-]{10,}\.[\w-]{10,}",
    "password in URL": r"\b[a-z][a-z0-9+.-]*://[^\s/:@\"'<>]+:[^\s/@\"'<>${}]+@",
    "password hash": r"\$(?:1|5|6|8|9|14)\$[\w./$-]{12,}",
    "Cisco password": r"(?i)\b(?:password|secret|key|key-string)\s+(?:encrypted\s+|7\s+)[0-9A-F]{8,}\b",
    "SNMP community": r"(?i)\bsnmp-server\s+community\s+(?!<|\{)\S+",
}
SECRETS = {kind: re.compile(pattern) for kind, pattern in SECRETS.items()}


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.ids, self.refs, self.tags, self.problems = [], [], Counter(), []
        self.canonical = self.og_url = self.refresh = self.lang = None
        self.noindex = False
        self.title = ""
        self._in = None
        self.feed(text)

    def handle_starttag(self, tag, attributes):
        a = dict(attributes)
        self.tags[tag] += 1
        self._in = tag
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "html":
            self.lang = a.get("lang")
        elif tag == "meta":
            content = a.get("content") or ""
            if a.get("property") == "og:url":
                self.og_url = content
            elif a.get("property") == "og:image":
                self.refs.append(content)
            elif a.get("name") == "robots" and "noindex" in content:
                self.noindex = True
            elif (a.get("http-equiv") or "").lower() == "refresh":
                self.refresh = content.partition("url=")[2]
                self.refs.append(self.refresh)
        elif tag == "link" and a.get("rel") == "canonical":
            self.canonical = a.get("href")
        elif tag == "img" and "alt" not in a:
            self.problems.append(f"image without alt: {a.get('src')}")
        for name in ("href", "src", "poster"):
            if a.get(name):
                self.refs.append(a[name])
        self.refs += [part.split()[0] for part in (a.get("srcset") or "").split(",") if part.strip()]

    def handle_endtag(self, tag):
        self._in = None

    def handle_data(self, data):
        if self._in == "title" and self.tags["title"] == 1 and not self.tags["svg"]:
            self.title += data


def resolve(path, files):
    path = unquote(path).lstrip("/")
    names = [path + "index.html"] if not path or path.endswith("/") else [path, path + ".html", path + "/index.html"]
    return next((name for name in names if name in files), None)


def address(name):
    """Final address on Cloudflare Pages, which removes .html and index.html."""
    return BASE + re.sub(r"(^|/)index$", r"\1", name.removesuffix(".html"))


def check_pages(files, redirects):
    problems, indexed = [], set()
    pages = {n: Page((SITE / n).read_text(encoding="utf-8")) for n in files if n.endswith(".html")}
    for name, page in pages.items():
        found = list(page.problems)
        found += [f"repeated id: {i}" for i, count in Counter(page.ids).items() if count > 1]
        if not page.lang:
            found.append("html without lang")
        if not page.title.strip():
            found.append("missing title")
        for ref in page.refs:
            url = urlsplit(urljoin(BASE + name, ref))
            if url.netloc != HOST or url.scheme not in ("http", "https") or url.path in redirects:
                continue
            target = resolve(url.path, files)
            if not target:
                found.append(f"broken link: {ref}")
            elif url.fragment and target in pages and unquote(url.fragment) not in pages[target].ids:
                found.append(f"missing anchor: {ref}")
        if name.startswith(REDIRECT_PAGES):
            if not page.refresh or page.canonical != page.refresh:
                found.append("redirect page without matching refresh and canonical")
        elif name.rpartition("/")[2] != "404.html" and name not in EMBEDDED and not page.noindex:
            expected = BASE if name == HOME_COPY else address(name)
            if page.canonical != expected:
                found.append(f"canonical is {page.canonical}, expected {expected}")
            if page.og_url and page.og_url != page.canonical:
                found.append("og:url differs from canonical")
            if page.tags["h1"] != 1:
                found.append(f"{page.tags['h1']} h1 elements")
            indexed.add(expected)
        problems += [f"{name}: {text}" for text in found]

    listed = Counter()
    for sitemap in SITEMAPS:
        listed.update(re.findall(r"<loc>(.*?)</loc>", (SITE / sitemap).read_text(encoding="utf-8")))
    problems += [f"sitemap: repeated {url}" for url, count in listed.items() if count > 1]
    problems += [f"sitemap: missing {url}" for url in sorted(indexed - listed.keys())]
    problems += [f"sitemap: not an indexed page {url}" for url in sorted(listed.keys() - indexed)]
    robots = (SITE / "robots.txt").read_text(encoding="utf-8")
    problems += [f"robots.txt: missing {s}" for s in SITEMAPS if f"Sitemap: {BASE}{s}" not in robots]
    print(f"{len(pages)} pages, {sum(len(p.refs) for p in pages.values())} references, {len(listed)} sitemap addresses")
    return problems


def check_files(files):
    problems = [f"{n}: larger than 25 MiB" for n in files if (SITE / n).stat().st_size > MAX_BYTES]
    problems += [f"{n}: empty file" for n in files if not (SITE / n).stat().st_size and not n.endswith(".gitkeep")]
    for name in files:
        if name.endswith(".css"):
            css = re.sub(r"/\*.*?\*/", "", (SITE / name).read_text(encoding="utf-8"), flags=re.S)
            for ref in re.findall(r"url\(\s*[\"']?([^\"')]+)", css):
                url = urlsplit(urljoin(BASE + name, ref))
                if url.scheme == "https" and url.netloc == HOST and url.path != "/" and not resolve(url.path, files):
                    problems.append(f"{name}: broken url({ref})")
    if (SITE / "index.html").read_bytes() != (SITE / "daftiel.html").read_bytes():
        problems.append("index.html and daftiel.html differ: copy the first to the second")
    return problems


def check_secrets():
    problems, count = [], 0
    skip = {".git", ".vs", ".venv-docs", "build", "node_modules", ".playwright-mcp", ".wrangler"}
    for path in sorted(ROOT.rglob("*")):
        parts = path.relative_to(ROOT).parts
        if skip.intersection(parts) or not path.is_file():
            continue
        data = path.read_bytes()
        if b"\0" in data[:8000]:
            continue
        count += 1
        for number, line in enumerate(data.decode("utf-8", errors="replace").splitlines(), 1):
            for kind, pattern in SECRETS.items():
                if pattern.search(line):
                    problems.append(f"{'/'.join(parts)}:{number}: possible {kind}")
    print(f"{count} text files checked for secrets")
    return problems


def main():
    files = {p.relative_to(SITE).as_posix() for p in SITE.rglob("*") if p.is_file()}
    rules = (SITE / "_redirects").read_text(encoding="utf-8").splitlines()
    redirects = {line.split()[0]: line.split()[1] for line in rules if line.strip() and not line.startswith("#")}
    problems = [f"_redirects: missing target {t}" for t in redirects.values() if not resolve(urlsplit(t).path, files)]
    problems += check_pages(files, redirects) + check_files(files) + check_secrets()
    print("\n".join(problems) or "No problems found")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
