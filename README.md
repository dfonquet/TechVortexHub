# TechVortexHub

Source of [danielfonque.com](https://danielfonque.com/), the technical site of Daniel Fonque, Network
Consulting Engineer with 14 years of professional experience in Service Provider, enterprise and
multivendor networks.

It is a static site: HTML, CSS and JavaScript without a framework, plus a documentation section built
with MkDocs. Cloudflare Pages publishes it.

## Engineering Projects

**[Multicarrier ISP — Multivendor Service Provider Engineering](https://danielfonque.com/labs/multicarrier-isp/)**
is an independent, hands-on project inspired by my daily work. Three interconnected operators run on
Cisco IOS XRd, Cisco IOL and Juniper cRPD in a controlled lab:

| Operator | AS | Architecture |
|---|---|---|
| SAPPHIRE | 65001 | Unified MPLS |
| GARNET | 65002 | Traditional MPLS |
| EMERALD | 65003 | Segment Routing |

It covers design, multivendor interoperability, implementation, verification and troubleshooting. Results
are described as validated only where there is captured lab evidence. It is not a production network,
and it is separate from certification study.

The [Engineering Projects](https://danielfonque.com/Projects/) page also includes a campus network design case study.

## Other sections

| Section | Content |
|---|---|
| [Service Provider Labs](https://danielfonque.com/Projects/projects) | Earlier lab topologies, configurations and technical projects |
| [Certification Labs](https://danielfonque.com/certification-labs/) | Study environments for Cisco and Juniper Service Provider tracks |
| [Technical Blog](https://danielfonque.com/Blog/archive) | Notes on routing, MPLS, multicast, Junos, network design, automation and web security research |
| [Network automation](My_Website/Projects/labs/ccie-sp/automation/) | Python, Jinja2, Ansible and pyATS for the earlier EVE-NG lab |

In this repository, only the offline part of the automation runs in CI: it checks change data and renders
IOS XR configurations without contacting a device. The Ansible playbooks have not been tested yet with the
`ansible-core` version now listed in their requirements.

## Repository layout

| Path | Content |
|---|---|
| `My_Website/` | Everything that is published |
| `My_Website/labs/multicarrier-isp/` | Compiled documentation. Do not edit it by hand |
| `My_Website/Projects/labs/ccie-sp/` | Earlier lab: configurations, notes and automation |
| `docs/multicarrier-isp/content/` | Documentation source, in Markdown |
| `docs/multicarrier-isp/tools/` | Build, topology and validation scripts |
| `.github/` | Workflows, Dependabot and security notes |

## Build and check

Documentation needs Python 3.14 and the pinned versions in `docs/multicarrier-isp/requirements.txt`. The
rest of the site has no build step. In PowerShell, from the repository root:

```powershell
# First time
py -3.14 -m venv .venv-docs
.\.venv-docs\Scripts\python.exe -m pip install -r docs\multicarrier-isp\requirements.txt

# Preview the site at http://127.0.0.1:8765/
.\.venv-docs\Scripts\python.exe -m http.server 8765 --bind 127.0.0.1 --directory My_Website

# After changing the documentation: build it, copy it into the site and update the CSP hashes
.\.venv-docs\Scripts\python.exe docs\multicarrier-isp\tools\integrate_site.py
.\.venv-docs\Scripts\python.exe docs\multicarrier-isp\tools\check_csp.py --write

# Before publishing
.\.venv-docs\Scripts\python.exe docs\multicarrier-isp\tools\integrate_site.py --check
.\.venv-docs\Scripts\python.exe docs\multicarrier-isp\tools\check_site.py
.\.venv-docs\Scripts\python.exe docs\multicarrier-isp\tools\check_csp.py
```

The [Site Checks](.github/workflows/site-checks.yml) workflow runs the last three commands on every push.

## Publishing

Cloudflare Pages is connected to this repository and publishes `My_Website/`. GitHub Actions only
validates. Hosting, headers and rollback are described in [PAGES-DEPLOYMENT.md](PAGES-DEPLOYMENT.md).

## More documentation

- [Maintenance guide](docs/MAINTENANCE.md): adding projects and articles, dependencies and known technical debt.
- [Repository security](.github/REPOSITORY-SECURITY.md): workflows, runners and GitHub settings.
- [Documentation architecture](docs/multicarrier-isp/project/architecture.md): how the Multicarrier ISP section is built.
