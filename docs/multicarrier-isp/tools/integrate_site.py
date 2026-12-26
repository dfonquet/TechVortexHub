"""Build the documentation and copy it into the website.

    python docs/multicarrier-isp/tools/integrate_site.py          # build and copy
    python docs/multicarrier-isp/tools/integrate_site.py --check  # build and compare only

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


def without_source_map(text):
    # The bundles point to source maps that are not published.
    return re.sub(r"\n?(//# sourceMappingURL=\S+|/\*# sourceMappingURL=\S+ \*/)\s*$", "\n", text)


def comparable(path):
    """File content without what changes on its own: line endings and the build date."""
    data = path.read_bytes()
    try:
        text = data.decode("utf-8").replace("\r\n", "\n")
    except UnicodeDecodeError:
        return data
    if path.suffix in (".js", ".css"):
        text = without_source_map(text)
    return re.sub(r"<lastmod>.*?</lastmod>", "", text) if path.name == "sitemap.xml" else text


def check():
    def files(base):
        return {
            p.relative_to(base).as_posix(): p
            for p in base.rglob("*")
            if p.is_file() and p.suffix not in (".map", ".gz")
        }

    built, published = files(BUILD), files(TARGET)
    stale = sorted(built.keys() ^ published.keys())
    stale += sorted(n for n in built.keys() & published.keys() if comparable(built[n]) != comparable(published[n]))
    if stale:
        print("\n".join(f"out of date: {name}" for name in stale))
        sys.exit("ERROR: run integrate_site.py, then check_csp.py --write")
    print(f"{len(published)} compiled files match the source")


def main():
    subprocess.run([sys.executable, "-m", "mkdocs", "build", "--strict", "-f", str(CONFIG)], check=True, cwd=ROOT)
    if TITLE not in (BUILD / "index.html").read_text(encoding="utf-8"):
        sys.exit("ERROR: unexpected build output, nothing copied")
    if "--check" in sys.argv[1:]:
        return check()
    # Only replace a directory that a previous run created.
    if TARGET.exists():
        index = TARGET / "index.html"
        if not index.exists() or TITLE not in index.read_text(encoding="utf-8"):
            sys.exit(f"ERROR: {TARGET} is not a documentation build, nothing copied")
        shutil.rmtree(TARGET)
    shutil.copytree(BUILD, TARGET, ignore=SKIP)
    for path in [*TARGET.rglob("*.js"), *TARGET.rglob("*.css")]:
        text = path.read_text(encoding="utf-8")
        clean = without_source_map(text)
        if clean != text:
            path.write_text(clean, encoding="utf-8", newline="\n")
    files = [p for p in TARGET.rglob("*") if p.is_file()]
    print(f"{len(files)} files, {sum(p.stat().st_size for p in files) / 1e6:.1f} MB in {TARGET.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
