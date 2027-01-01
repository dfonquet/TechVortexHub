# Decisions and open items (internal)

## Decisions

| Date | Decision | Reason |
|---|---|---|
| 2026-12-25 | Name is "Multicarrier ISP". It replaces the working name TRIDENT in documentation and web only | Owner decision. Original lab files, devices and containers keep their names |
| 2026-12-25 | Source in `docs/multicarrier-isp/`, web path `/labs/multicarrier-isp/` | Keeps internal material out of the web root |
| 2026-12-25 | MkDocs 1.6.1 with Material 9.8.3, fully pinned | Meets the requirements with static output |
| 2026-12-25 | Build locally and version the approved output (stage C) | No Cloudflare change, and a docs failure cannot block the main site |
| 2026-12-25 | Operators: SAPPHIRE blue, GARNET red, EMERALD green, always with the name | Consistent identity without relying on colour alone |
| 2026-12-25 | A.1: load Inter and Space Grotesk from Google Fonts, as the main site does | Owner asked to keep the site's typography. Replaces the earlier system-font choice |
| 2026-12-25 | A.1: original router icon as logo and favicon; no hero, cards or drawn topology | Notebook style, and the Atlas is the only topology drawing |
| 2026-12-25 | A.1: NNI for the topology, ENNI only when MEF attributes are defined | Matches the inventory and MEF usage |
| 2026-12-25 | B: one generator and one viewer for every topology view | Same data and engine everywhere, sanitized by script |
| 2026-12-25 | B: public Atlas is read-only and in American English | Readers explore it, they do not edit it. Nothing is stored in the browser |
| 2026-12-25 | B: white diagram background and flat domain colours in both themes | Owner decision: traditional network engineering look |
| 2026-12-25 | B: publish lab loopbacks, link addresses and interfaces, never management addressing | Owner decision |
| 2026-12-25 | B: status badges only on specific results | Repeated Planned and Design labels added noise |
| 2026-12-25 | IS-IS: one chapter in five pages under SAPPHIRE, with figures numbered across the chapter | Too long for one page |
| 2026-12-25 | IS-IS: screenshots are the primary evidence, with their values unchanged | Owner decision. RTT values come from the captures |
| 2026-12-25 | IS-IS: the three NET areas (49.0001, 49.0001.0010, 49.0001.0001) stay as configured | Owner decision: intentional for now. Do not normalize |
| 2026-12-25 | IS-IS: ISP1-ASBR2 forwarding after its migration is validated | Capture 18: 5 of 5 replies from ISP1-P4 in IPv4 and in IPv6 |
| 2026-12-25 | Configuration files live in `content/lab/sapphire/isis/configs/` and pages include them as snippets | One source for the page and the download |
| 2026-12-25 | Site identity: tricolor mark, "Service Provider Engineering", author's website in header, mobile menu and footer | Owner request. Replaces the blue router icon |
| 2026-12-25 | The theme's `repo_url` slot carries the website link, with one small override, `overrides/partials/source.html` | No copy of the header template to maintain |
| 2026-12-25 | Purpose, Setup, Roadmap and Conventions became Project Overview, Lab Infrastructure & Deployment, Engineering Roadmap and Engineering Methodology. File names and URLs are unchanged | Owner request |
| 2026-12-25 | Author facts: Daniel Fonque, 14 years, already holds CCNP SP and JNCIP-SP. CCIE SP is one use of the project, not its purpose | Owner correction |
| 2027-01-01 | Author facts: 15 years of experience, since 2012. Replaces the figure of 14 | Owner correction |
| 2026-12-25 | Status terms: Designed, Implemented, Lab-validated, In progress, Planned | Defined in Engineering Methodology |
| 2026-12-25 | Deployment tooling is documented from the 22-node release (MC-V3) and labelled as such, without paths or launcher internals | The project files have no launcher for the 36-node release |
| 2026-12-25 | No status badges or colored labels anywhere. Replaces the earlier badge rule | Owner request: engineering reference, not a dashboard |
| 2026-12-25 | Positioning: applied engineering inspired by daily work, in a controlled environment. Certification is a secondary benefit | Owner request |
| 2026-12-25 | Engineering Projects, Certification Labs and Technical Blog stay separate on the main site | Owner request |
| 2026-12-25 | Portfolio at `Projects/index.html`; `/projects/` redirects to `/Projects/` on Cloudflare | `projects/` and `Projects/` are the same directory on Windows and different ones on Cloudflare |
| 2026-12-25 | Certification Labs is a new page, `certification-labs/`. `Projects/ccie-sp-labs.html` and `Projects/labs/` keep their URLs and content | Workflows and published links depend on them |
| 2026-12-25 | NetLab-Core is listed under Certification Labs as supporting infrastructure | It is an automation host built for the EVE-NG study labs |
| 2026-12-25 | Main site editorial styles live in `My_Website/site-editorial.css`, loaded last | One place for navigation and plain labels, without rewriting four stylesheets |
| 2026-12-25 | Home has two separate sections: Engineering Projects (Multicarrier ISP) and Service Provider Labs (the original featured labs, unchanged). Original cards, buttons and animations stay | Owner request |
| 2026-12-25 | Main menu: About, Experience, Projects, Engineering Projects, Credentials, Blog, Contact. Inner pages keep their original menu plus Engineering Projects. `Projects/projects.html` keeps the earlier labs and projects | Owner correction |
| 2026-12-26 | Home and About show Cisco Insider Champion 2026, the name on the badge. It replaces the 2025 card; that image file stays | Owner confirmed with the badge |
| 2026-12-26 | Keep Web-Stat and Cloudflare Web Analytics. Full CSP in Report-Only, basic headers enforced | Owner decision. Cloudflare's inline bot script needs a nonce per response |
| 2026-12-26 | Public lab validation runs on GitHub-hosted runners. Lab and production stages are a disabled reference | The repository is public |
| 2026-12-26 | `ansible-core` 2.21 for the CCIE SP lab. It replaces 2.18, out of support since May 2026 | Not tested with the playbooks yet |
| 2026-12-26 | Article images in WebP, lossless for screenshots. PNG originals stay | Speed without losing legibility or public addresses |
| 2026-12-26 | Canonical addresses without `.html`, and a real 404 page | Matches how Cloudflare Pages serves the site |
| 2026-12-26 | The Campus drawing shows "Author" above the owner's name, instead of "Classification" | Owner decision |
| 2026-12-26 | One workflow, Site Checks, validates the site. It uses the same scripts as the local check and publishes nothing | Cloudflare Pages is the publishing platform |
| 2026-12-26 | No framework migration, shared-navigation generator or license for now | Owner decision. Reasons are in `docs/MAINTENANCE.md` |
| 2026-12-26 | The CCIE SP lab parser stops at the `end` line of each configuration | Notes after it were read as configuration. See `docs/MAINTENANCE.md` |
| 2026-12-26 | Files without references stay in the repository | Owner decision |
| 2026-12-26 | BGP Labeled Unicast is a chapter of its own, after IS-IS inside SAPPHIRE, with 12 pages and 62 figures | Owner decision |
| 2026-12-26 | RR2 and ISP1-P3 corrected by the owner with `advertise-inactive`. The captures from before stay in Cases 6 and 7 as history, and the final ones are in the configuration pages | Owner decision |
| 2026-12-26 | ISP1-P2 corrected by the owner in the same way (Case 8). ISP1-P4 checked and not changed | Owner decision |
| 2026-12-26 | LDP added by the owner on ISP1-ASBR2 `eth1` (Case 9). The values from before the change are the owner's notes | Owner decision |
| 2026-12-26 | The first milestone is intra-AS BGP-LU inside SAPPHIRE. Failure, convergence, persistence, LDP filtering and Inter-AS MPLS are later phases and do not block publication | Owner decision |
| 2026-12-26 | The owner authorized updating the CSP hash of the topology viewer in `_headers`, and nothing else in that file | Owner decision |
| 2026-12-26 | New captures keep the username `daniel` | Owner decision |
| 2026-12-26 | Two captures of ISP1-PE1 and ISP1-PE2 contain management addresses. `show route table inet.0` is cropped before them, and `show mpls forwarding` is a text extract | Management addressing is never published |

## Open items

- [ ] BGP-LU evidence to capture: LDP sessions, label tables of ISP1-P1, P2 and P4, return path from the ASBRs, configurations of ISP1-P5, PE1, PE2 and both ASBRs, cRPD kernel settings, metric of the ISP1-P2 link to RR2.
- [ ] BGP-LU: one router between ISP1-P1 and ISP1-P4 does not appear in traceroute or in the TTL. The TTL hypothesis is not confirmed.
- [ ] BGP-LU tests: failure of ISP1-P1, ISP1-P3 and each RR, cRPD MPLS settings after recreating a container, LDP label filtering, Inter-AS MPLS.
- [ ] LDP synchronization exception on ISP1-P1 toward ISP1-RR1.

- [ ] Lab Infrastructure needs from the 36-node release: launcher and workflow, directory layout, host and VM specifications, kernel, sysctl values, Docker and Containerlab versions, and the validation output.

- [ ] IS-IS metric review: IOS XR `ISP-G` sets 280 for IPv4 on GigabitEthernet, the plan is 180. Pending with the owner.
- [ ] IS-IS evidence still to come from the owner: captures 01, 06 and 07; raw configurations, including ISP1-P2, P4 and P5; output of the failed ISP1-PE1 migration and the other failures; adjacencies of the eight core links; BACKBONE and ISP1-PE1 routing tables; `show isis overview` and interface views; ping from ISP1-ASBR1.
- [ ] IS-IS: owner to review the design reasons and lessons written in first person.
- [ ] IS-IS: capture 10 is not used because 09 and 11 cover its content.
- [ ] Recheck neighbor metrics on both vendors after LDP: IOS XR raised IPv4 only, cRPD raised both.

- [ ] VM screenshots from the owner.
- [ ] The viewer has a strict CSP, so `mkdocs serve --livereload` logs a blocked request inside it. Local preview only.
- [ ] EMERALD has no route reflector in the inventory: confirm whether this is intentional.

- [ ] Review Zensical in Q1 2027. Critical fixes for Material end on 2027-05-05.
- [ ] Test the Ansible playbooks with 2.21 in the lab. Do not call them compatible before that.
- [ ] GitHub settings in `.github/REPOSITORY-SECURITY.md`, to be applied by the owner.
