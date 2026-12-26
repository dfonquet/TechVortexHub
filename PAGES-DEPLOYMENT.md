# Portfolio hosting

[Cloudflare Pages](https://techvortexhub.pages.dev) hosts [danielfonque.com](https://danielfonque.com/).
GitHub is the source repository. On December 16, 2026, GitHub reported a
successful Cloudflare Pages check on main. The legacy deploy-pages.yml
workflow was manually disabled. Leave it disabled.

Before publishing, confirm the connected repository, production branch,
automatic deployments, build command and output directory in Cloudflare.
A successful check alone does not establish these settings. Verify the
deployed revision and custom domain after an approved release.

Keep My_Website/index.html and My_Website/daftiel.html byte-identical.
Use the former as the source and copy it to the latter after edits.

## Local preview

Run from the repository root:

```sh
python -m http.server 8765 --bind 127.0.0.1 --directory My_Website
```

Open `http://127.0.0.1:8765/` to test the static site.

## Legacy public entry points

There are 28 small redirect pages: 14 previously published HTML entry points
under each of two prefixes. These files contain only a title, canonical URL,
immediate HTML meta refresh and clickable fallback link. They include no site
content, CSS, images, analytics or JavaScript. The main site is not mirrored.
They are inside `My_Website/`, so the existing artifact upload includes them.

| Published compatibility prefix | Source directory |
| --- | --- |
| `/My_Website/` | `My_Website/My_Website/` |
| `/TechVortexHub/My_Website/` | `My_Website/TechVortexHub/My_Website/` |

Append each entry below to either prefix. All targets are absolute HTTPS URLs
on `danielfonque.com`, going directly to content rather than another redirect.

| Legacy entry suffix | Canonical destination path |
| --- | --- |
| `Blog/archive.html` | `/Blog/archive.html` |
| `Blog/blog.html` | `/Blog/blog.html` |
| `Blog/campus-floor-connectivity-design.html` | `/Blog/campus-floor-connectivity-design.html` |
| `Blog/ccie-sp-multicast-asm.html` | `/Blog/ccie-sp-multicast-asm.html` |
| `Blog/ccie-sp-ospf-isis-sr-mpls-migration.html` | `/Blog/ccie-sp-ospf-isis-sr-mpls-migration.html` |
| `Blog/gitlab-ci-network-configuration.html` | `/Blog/gitlab-ci-network-configuration.html` |
| `Blog/ios-xr-network-state-collection-engine.html` | `/Blog/ios-xr-network-state-collection-engine.html` |
| `Blog/junos-troubleshooting-field-notes.html` | `/Blog/junos-troubleshooting-field-notes.html` |
| `Blog/netdevops-controlled-change-ios-xr.html` | `/Blog/netdevops-controlled-change-ios-xr.html` |
| `Blog/netlab-core-eve-ng-golden-image.html` | `/Blog/netlab-core-eve-ng-golden-image.html` |
| `Blog/route-target-rd-l3vpn.html` | `/Blog/route-target-rd-l3vpn.html` |
| `Projects/ccie-sp-labs.html` | `/Projects/ccie-sp-labs.html` |
| `Projects/projects.html` | `/Projects/projects.html` |
| `daftiel.html` | `/` |

Coverage comes from all 14 HTML entry points in the previously published
repository: the homepage linked by README, both Projects pages, Blog and
Archive, and all nine articles linked by the current navigation/archive.
This includes the existing engineering articles shared through the portfolio;
no enumeration of unrelated LinkedIn posts or private content is needed.
`My_Website/_redirects` holds the Cloudflare Pages rules. The portfolio lives in the
existing `Projects/` directory, and paths are case-sensitive on Cloudflare, so
`/projects/` redirects to `/Projects/`. `Projects/projects.html` is a separate page with the earlier labs and
projects. Links inside the site use the real directory name.

The Multicarrier ISP documentation in `My_Website/labs/multicarrier-isp/` is compiled
output. Do not edit it: change `docs/multicarrier-isp/content/` and run
`docs/multicarrier-isp/tools/integrate_site.py`, which replaces only that directory.

No redirects are added for raw images, downloadable lab files or other assets.

These files cover requests reaching the site. Forwarding from the former
GitHub Pages hostname is separate and has not been verified.
