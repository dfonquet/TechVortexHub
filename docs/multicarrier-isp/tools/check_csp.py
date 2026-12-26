"""Keep the inline script hashes in My_Website/_headers in step with the site.

The Content Security Policy allows each inline script by its SHA-256 hash. The
hashes change when the documentation is rebuilt with another theme version, or
when an inline script is edited.

    python docs/multicarrier-isp/tools/check_csp.py          # check only
    python docs/multicarrier-isp/tools/check_csp.py --write  # update _headers
"""

import base64
import hashlib
import re
import sys
from pathlib import Path

SITE = Path(__file__).resolve().parents[3] / "My_Website"
HEADERS = SITE / "_headers"
SCRIPT = re.compile(r"<script\b([^>]*)>(.*?)</script>", re.S | re.I)
HASHES = re.compile(r"(?: 'sha256-[A-Za-z0-9+/=]+')+")
MAX_LINE = 2000  # Cloudflare Pages limit for one _headers line


def site_hashes() -> set[str]:
    found = set()
    for page in SITE.rglob("*.html"):
        # Browsers hash the text after newline normalization.
        html = page.read_bytes().decode("utf-8").replace("\r\n", "\n")
        for attributes, body in SCRIPT.findall(html):
            is_data = re.search(r"type=[\"']?application/(ld\+)?json", attributes)
            if re.search(r"\bsrc=", attributes) or is_data or not body.strip():
                continue
            digest = hashlib.sha256(body.encode("utf-8")).digest()
            found.add(f"'sha256-{base64.b64encode(digest).decode()}'")
    return found


def main() -> int:
    text = HEADERS.read_text(encoding="utf-8")
    expected = site_hashes()
    if "--write" in sys.argv[1:]:
        text, count = HASHES.subn(" " + " ".join(sorted(expected)), text)
        if count != 1:
            print(f"Expected one group of hashes in {HEADERS.name}, found {count}")
            return 1
        HEADERS.write_text(text, encoding="utf-8", newline="\n")
    current = set(re.findall(r"'sha256-[^']+'", text))
    problems = [f"missing {h}" for h in sorted(expected - current)]
    problems += [f"unused {h}" for h in sorted(current - expected)]
    problems += [
        f"line {n} has {len(line)} characters (limit {MAX_LINE})"
        for n, line in enumerate(text.splitlines(), 1)
        if len(line) > MAX_LINE
    ]
    print("\n".join(problems) or f"_headers matches {len(expected)} inline scripts")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
