# Maintenance guide (internal)

How the repository is organized, how to add content, and what is still pending. It is not published
on the website, but anyone can read it on GitHub.

## Sources and compiled files

| Kind | Path | Rule |
|---|---|---|
| Hand-written pages | `My_Website/*.html`, `Blog/`, `Projects/`, `certification-labs/` | Edit directly |
| Home page copy | `My_Website/daftiel.html` | Copy of `index.html`. Edit the first, then copy |
| Documentation source | `docs/multicarrier-isp/content/` | Edit here |
| Topology files | `docs/multicarrier-isp/content/atlas/` | Written by `build_topology.py` |
| Compiled documentation | `My_Website/labs/multicarrier-isp/` | Written by `integrate_site.py` |
| Redirect pages | `My_Website/My_Website/`, `My_Website/TechVortexHub/` | Old public addresses. Keep them |
| Lab library | `My_Website/Projects/labs/ccie-sp/` | Two workflows use this path. Do not move it |
| Internal notes | `docs/`, `.github/`, `CLAUDE.md`, `PAGES-DEPLOYMENT.md` | Outside the web root |

## Adding content

**An engineering project with one page or an external repository.** Add an entry to
`My_Website/Projects/index.html`, using the existing entries as a model. Study environments go to
`certification-labs/index.html`, and earlier labs stay in `Projects/projects.html`.

**A project with its own documentation.** Follow the Multicarrier ISP pattern: source in
`docs/<project>/`, compiled output in `My_Website/labs/<project>/`. The tools use fixed paths for one
project. Generalize them when a second one exists, not before. Add its sitemap to `robots.txt` and to
`SITEMAPS` in `check_site.py`.

**A blog article.**

1. Copy `My_Website/templates/blog-article-template.html.template` to `Blog/<name>.html` and fill it in.
2. Add the images as WebP, lossless for screenshots, with `width` and `height`. Use a PNG or JPG for
   `og:image`.
3. Add it to `Blog/archive.html`, to `Blog/blog.html` if it is featured, and to `sitemap.xml`.
4. Run `check_site.py` and `check_csp.py`.

## Checks

| Command | Checks |
|---|---|
| `integrate_site.py --check` | Strict MkDocs build, and that the published copy matches it |
| `check_site.py` | Links, anchors, static files, titles, canonical addresses, sitemaps, `robots.txt`, repeated ids, image alternatives, the home page copy and accidental secrets |
| `check_csp.py` | Hashes of inline scripts in `_headers` |

The secret check covers common token formats, private keys and network device passwords. It reports the
file, line and type, never the value. It does not read the Git history and does not replace GitHub
secret scanning.

External links, visual changes, keyboard use and screen readers still need a manual review.

## Python and dependencies

| Use | Python | File |
|---|---|---|
| Documentation and site checks | 3.14 | `docs/multicarrier-isp/requirements.txt`, every package pinned |
| Lab validation in CI | 3.12 | `automation/requirements-validate.txt` |
| Ansible, on the automation host | 3.12 | `automation/requirements.txt` |
| pyATS, on the automation host | 3.12 | `automation/requirements-pyats.txt` |

The lab files, under `My_Website/Projects/labs/ccie-sp/`, use version ranges, so two installations can
differ. After a successful lab test, save the exact versions with `pip freeze` on the automation host.

- **pyATS** needs `setuptools` below 80, so the two known advisories of 79.0.1 stay open. One affects
  building packages on macOS and the other installing old packages on Windows. pyATS runs on Linux
  here. Details are in [REPOSITORY-SECURITY.md](../.github/REPOSITORY-SECURITY.md).
- **Ansible 2.21** has not been tested. Version 2.19 changed how templates are evaluated, so the
  playbooks cannot be called compatible until they run in the lab, first with `--syntax-check` and
  `--check --diff`.
- **Dependabot updates to MkDocs** make Site Checks fail until the documentation is rebuilt and the
  result is committed. That is intended: review the new output before publishing it.

## Lab validation: repeated address on PE-1 and P1

`validate_lab_facts.py` used to report 192.0.2.5/30 on GigabitEthernet0/0/0/2 of both PE-1 and P1. It was
a false positive, corrected on December 26, 2026:

- `pe-1.txt` assigns 192.0.2.5/30 to that interface in VRF CUST-A. This is the real use.
- `p1.txt` assigns 10.0.13.6/31 to the same interface, the core link to P3, which has 10.0.13.7/31.
- `p1.txt` ends with working notes that repeat the PE-1 commands, and the parser read them as part of P1.

`build_lab_facts.py` now stops at the `end` line that closes a running configuration. This also corrected
the IPv6 prefixes of the two links from P1 to P4, and protocols that only appeared in the notes of P1, P2,
PE-2 and P-23-PCE. The facts describe the saved running configuration, not the planned commands below it.

`automation/tests/test_lab_facts.py` covers the case and checks that real duplicates are still reported.
Files without an `end` line, such as `pe-3.txt`, are read completely, so keep notes out of them.

The conclusion comes from the saved files. The configurations were not changed and no device was contacted.

## Technical debt

| Item | Situation | Recommendation |
|---|---|---|
| Repeated navigation | The menu and footer are copied in 19 pages, plus the template | Keep it. Changes are rare and a generator would add a build step. Reconsider it if the menu starts to change often |
| CSS and JavaScript versions | `?v=` is written by hand. `research.css`, `research.js` and `particles.min.js` have none | When a shared file changes, update its number on every page that loads it |
| Several style sheets | Six earlier sheets plus `site-shared.css` and `site-editorial.css`, which loads last | Keep the order. Merge only as part of a redesign |
| `daftiel.html` | Copy of the home page for old links | Keep it. The check fails if the copies differ. A 301 rule in `_redirects` could replace it, after testing it in a preview |
| Material for MkDocs | Critical fixes end on May 5, 2027. MkDocs 2 is not supported | Stay on the pinned versions until then |
| Zensical | Successor by the same team, version 0.1.8 on December 26, 2026 | Evaluate it in the first quarter of 2027 on a branch: compare pages, search, Atlas, `overrides/` and CSP hashes |
| `deploy-pages.yml` | Former GitHub Pages deployment, disabled on GitHub | Keep it disabled. Delete it when it is no longer useful as a reference |
| `ccie-sp-lab-operations.yml` | Reference only. No runner is registered | Move it to a private repository if it is ever needed |
| `scripts/update-lab-metrics.*` | Local tools stored inside the web root, so they are published. The PowerShell file mentions a tool-specific Node.js path | They contain no secrets. Move them out of `My_Website/` in a later change |
| Lab automation README | In Spanish, while the public content is in English | Translate it when the Ansible tests are done |

### Files without references

The owner decided to keep them.

| Files | Size | Note |
|---|---|---|
| `Blog/img/design/asteria-campus-connectivity.svg` | 6.2 MB | Vector version of the Campus drawing. The article uses the WebP and the PDF |
| PNG originals with a WebP version | 12.1 MB, 68 files | Some are still used by `og:image`. The rest keep old image addresses working |
| `certifications/cisco-champion-2025.png`, `certifications/cisco-insider-champion-2026.png` | 68 KB | Replaced on the home page |
| `img/GIT.png`, `img/IN.png` | 21 KB | From 2023 |
| `Blog/route-target-rd/` | 12 KB, 2 files | Double extensions, not used by the article |
