# TechVortexHub

Static personal site (danielfonque.com) plus the **Multicarrier ISP — Multivendor Service Provider Engineering** documentation platform.

## Map

| Path | Role |
|---|---|
| `My_Website/` | Public web root: HTML, CSS and JS, no generator |
| `My_Website/Projects/labs/ccie-sp/` | Existing lab. Two workflows depend on this path; do not move it |
| `docs/multicarrier-isp/content/` | Public documentation source (MkDocs `docs_dir`) |
| `docs/multicarrier-isp/project/` | Internal architecture, decisions and open items |
| `docs/multicarrier-isp/tools/` | Topology generator and viewer template. Writes `content/atlas/` |
| `My_Website/Projects/index.html` | Engineering Projects portfolio. `/projects/` redirects here through `_redirects` |
| `My_Website/Projects/projects.html` | Projects: earlier labs and technical projects |
| `My_Website/certification-labs/` | Certification Labs page |
| `My_Website/labs/multicarrier-isp/` | Compiled docs. Written only by `tools/integrate_site.py` |
| `My_Website/404.html`, `_headers`, `_redirects` | Cloudflare Pages behavior |
| `docs/MAINTENANCE.md` | Adding content, checks, dependencies and technical debt |
| `.github/` | Workflows, Dependabot and `REPOSITORY-SECURITY.md` |
| `build/`, `.venv-docs/` | Local only, ignored by Git |

Before Multicarrier ISP work, read `docs/multicarrier-isp/project/architecture.md` and `decisions.md`. Hosting details are in `PAGES-DEPLOYMENT.md`, and content and maintenance tasks in `docs/MAINTENANCE.md`.

## Hard constraints

- Commit, push and publish only with explicit owner authorization.
- The original Containerlab lab, inventory and Atlas are outside this repository and read-only. Ask the owner for the location. Never rename their files, devices, containers or configurations.
- Never put credentials, usernames, management addressing, customer data or personal paths in any versionable file.
- Keep `My_Website/index.html` and `My_Website/daftiel.html` byte-identical. Edit the former, then copy.
- Leave `.github/workflows/deploy-pages.yml` disabled. Never register a self-hosted runner in this public repository.
- Keep Web-Stat and Cloudflare Web Analytics. The full CSP stays in Report-Only, and no global exceptions such as `unsafe-inline` are added.
- Keep public addresses, including redirect pages and original PNG files. Do not add a license without owner authorization.
- Do not place internal documentation in `My_Website/`, and do not hand-edit compiled output.
- Do not modify `My_Website/` during documentation work unless the approved stage includes it.

## Technical rules

- Never invent CLI, configurations, topology, output or validation results.
- State platform and version. Do not assume Cisco and Juniper behave the same.
- No status badges, pills or colored status labels. Say the status in a sentence or as plain text in a table, and omit it when the evidence already shows it. Do not repeat disclaimers. Terms are Designed, Implemented, Lab-validated, In progress and Planned. Lab-validated applies to a specific result and needs captured lab evidence.
- Cite RFC, MEF or vendor documentation for claims that depend on it.
- Talk to the owner in Spanish.
- Operators: SAPPHIRE AS65001 Unified MPLS (blue), GARNET AS65002 Traditional MPLS (red), EMERALD AS65003 Segment Routing (green). Always show the name with the colour.
- Positioning: an independent, hands-on engineering project inspired by the owner's daily work as a Network Consulting Engineer. Focus on applied Service Provider engineering: architecture, multivendor interoperability, IP/MPLS transport, intercarrier and wholesale services, provisioning, assurance, troubleshooting, migration and technical decisions. Never present it as a certification lab or as a production network.
- On the main site, keep Engineering Projects, Certification Labs and the Technical Blog conceptually separate. No empty sections or placeholder projects.

## Editorial and visual rules

- Public content is in American English: natural, plain and technical, like an engineer's notebook. Use first person singular for decisions, experience and motivation.
- No marketing tone, exaggerated claims, generic introductions or filler. Only state experiences the owner has confirmed; ask for missing facts.
- The owner already holds CCNP Service Provider and JNCIP-SP. Certification study is a secondary benefit, never the project's purpose, and no exam is scheduled. Do not claim MEF certification or compliance, or present the lab as a commercial network.
- Cisco's CCIE SP practice labs are an inspiration only. Never copy them or imply the lab is official Cisco material.
- Use UNI, NNI and ENNI precisely. The inventory's intercarrier links are NNI; use ENNI when MEF attributes are defined.
- Never distribute or link to copies of vendor network images.
- The Atlas is the definitive topology. All topology views and diagrams come from `tools/build_topology.py`, which reads the original and sanitizes it. Never hand-edit `content/atlas/` or draw a separate topology.
- Diagrams look like traditional network engineering drawings: white background in both themes, the existing Cisco and Juniper icons, and flat domain colors (SAPPHIRE #DBEAFE, GARNET #FEE2E2, EMERALD #D1FAE5, OOB #F1F5F9). No gradients, glows or heavy shadows. Keep the original relative layout.
- Each operator chapter has Topology and Architecture pages, and the topology comes before any table. Add protocol, service or troubleshooting pages only with real content.
- Lab loopbacks, link addresses and interfaces may be published. Management addressing may not.
- Keep the tricolor project mark (`assets/logo.svg`, logo and favicon), the website link in header and footer, Inter and Space Grotesk, the danielfonque.com palette, and light and dark modes. No AI-generated images, decorative icons or landing-page layouts.
- Author name on the site: Daniel Fonque, Network Consulting Engineer, 15 years of experience. Present the site as an independent engineering project.
- Screenshots use the numbered figure format in `project/architecture.md` and are reviewed for sensitive data first.

## Workflow

Work one stage at a time: plan, approval, implementation, validation, then update `decisions.md` and stop. Approval of one stage does not cover the next. Add a page to `nav` only when it has real content.

## Commands (PowerShell, repository root)

```powershell
# First-time setup
py -m venv .venv-docs
.\.venv-docs\Scripts\python.exe -m pip install -r docs\multicarrier-isp\requirements.txt

# Validate, then preview at http://127.0.0.1:8001/
.\.venv-docs\Scripts\python.exe -m mkdocs build --strict -f docs\multicarrier-isp\mkdocs.yml
.\.venv-docs\Scripts\python.exe -m mkdocs serve --livereload -f docs\multicarrier-isp\mkdocs.yml -a 127.0.0.1:8001

# Rebuild the topology files from the original Atlas (read-only input)
py docs\multicarrier-isp\tools\build_topology.py <path-to-original-atlas.html>

# Build the docs and copy them into the website
.\.venv-docs\Scripts\python.exe docs\multicarrier-isp\tools\integrate_site.py

# Check before publishing. After a docs build or an inline script change, run check_csp.py --write
.\.venv-docs\Scripts\python.exe docs\multicarrier-isp\tools\integrate_site.py --check
.\.venv-docs\Scripts\python.exe docs\multicarrier-isp\tools\check_site.py
.\.venv-docs\Scripts\python.exe docs\multicarrier-isp\tools\check_csp.py

# Main site preview
py -m http.server 8765 --bind 127.0.0.1 --directory My_Website
```

## Context efficiency

Do not read unless needed: binaries, `build/`, `.venv-docs/`, `.vs/`, `particles.min.js`, lab `generated/`, `rendered/` and `evidence/`, and the redirect pages in `My_Website/My_Website/` and `My_Website/TechVortexHub/`.
