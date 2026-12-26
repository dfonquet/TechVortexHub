"""Build the documentation and copy it into the website, only under /labs/multicarrier-isp/.

    .venv-docs/Scripts/python docs/multicarrier-isp/tools/integrate_site.py

The target directory is replaced as a whole, so pages removed from the documentation do not
stay online. Nothing outside it is written. The script does not commit or publish.
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BUILD = ROOT / "build" / "multicarrier-isp"
TARGET = ROOT / "My_Website" / "labs" / "multicarrier-isp"
CONFIG = ROOT / "docs" / "multicarrier-isp" / "mkdocs.yml"
SKIP = shutil.ignore_patterns("*.map", "*.gz")
TITLE = "Multicarrier ISP"


def main():
    subprocess.run([sys.executable, "-m", "mkdocs", "build", "--strict", "-f", str(CONFIG)], check=True, cwd=ROOT)
    if TITLE not in (BUILD / "index.html").read_text(encoding="utf-8"):
        sys.exit("ERROR: unexpected build output, nothing copied")
    # Only replace a directory that a previous run created.
    if TARGET.exists():
        index = TARGET / "index.html"
        if not index.exists() or TITLE not in index.read_text(encoding="utf-8"):
            sys.exit(f"ERROR: {TARGET} is not a documentation build, nothing copied")
        shutil.rmtree(TARGET)
    shutil.copytree(BUILD, TARGET, ignore=SKIP)
    # The bundles point to source maps that are not published.
    for path in [*TARGET.rglob("*.js"), *TARGET.rglob("*.css")]:
        text = path.read_text(encoding="utf-8")
        clean = re.sub(r"\n?(//# sourceMappingURL=\S+|/\*# sourceMappingURL=\S+ \*/)\s*$", "\n", text)
        if clean != text:
            path.write_text(clean, encoding="utf-8", newline="\n")
    files = [p for p in TARGET.rglob("*") if p.is_file()]
    print(f"{len(files)} files, {sum(p.stat().st_size for p in files) / 1e6:.1f} MB in {TARGET.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
