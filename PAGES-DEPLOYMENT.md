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
| `Blog/archive.html` | `/Blog/archive` |
| `Blog/blog.html` | `/Blog/blog` |
| `Blog/campus-floor-connectivity-design.html` | `/Blog/campus-floor-connectivity-design` |
| `Blog/ccie-sp-multicast-asm.html` | `/Blog/ccie-sp-multicast-asm` |
| `Blog/ccie-sp-ospf-isis-sr-mpls-migration.html` | `/Blog/ccie-sp-ospf-isis-sr-mpls-migration` |
| `Blog/gitlab-ci-network-configuration.html` | `/Blog/gitlab-ci-network-configuration` |
| `Blog/ios-xr-network-state-collection-engine.html` | `/Blog/ios-xr-network-state-collection-engine` |
| `Blog/junos-troubleshooting-field-notes.html` | `/Blog/junos-troubleshooting-field-notes` |
| `Blog/netdevops-controlled-change-ios-xr.html` | `/Blog/netdevops-controlled-change-ios-xr` |
| `Blog/netlab-core-eve-ng-golden-image.html` | `/Blog/netlab-core-eve-ng-golden-image` |
| `Blog/route-target-rd-l3vpn.html` | `/Blog/route-target-rd-l3vpn` |
| `Projects/ccie-sp-labs.html` | `/Projects/ccie-sp-labs` |
| `Projects/projects.html` | `/Projects/projects` |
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

## Publishing

GitHub Actions only validates. Cloudflare Pages publishes, so a failed check does not stop a deployment:
look at the check before updating `main`.

1. Run the checks listed in the [README](README.md).
2. Push the working branch. Cloudflare creates a preview if previews are enabled for the project.
3. Review the preview: pages, `_headers`, a missing address with status 404, `/projects/`, Web-Stat and
   the browser console.
4. After approval, update `main` and check `danielfonque.com`, including both Cloudflare scripts.

To roll back, open the project in Cloudflare Pages, go to **Deployments** and choose **Rollback to this
deployment** on the previous production deployment. Then revert the commit in Git, so the next push does
not publish it again.

## URLs and missing pages

- Cloudflare Pages serves `page.html` at `/page` and redirects the first form to the second.
  Canonical links, `og:url` and `sitemap.xml` use the final address, without `.html`. Links between
  pages keep `.html`, so the site also works on a plain local server.
- `My_Website/404.html` makes unknown addresses return HTTP 404. Without it, Cloudflare answers with
  the home page and status 200. It uses paths from the root because it is served at any depth.

## Images

Article images are WebP, with `width` and `height`. Screenshots and diagrams use lossless WebP:
lossy compression blurs colored terminal text. The cover loads first with `fetchpriority="high"`,
and the other images use `loading="lazy"`. The original PNG files stay, because their addresses are
public and link previews use them.

## Security headers

`My_Website/_headers` sets the response headers on Cloudflare Pages. A plain local HTTP server
ignores this file, so check it on a preview deployment before `main`.

- Enforced: `frame-ancestors 'self'`, `X-Frame-Options`, `nosniff`, `Referrer-Policy`,
  `Permissions-Policy` and HSTS (30 days, no `includeSubDomains`, no `preload`).
- Report-Only: the full Content Security Policy. Violations appear in the browser console.

Inline scripts are allowed by hash. After rebuilding the documentation or editing an inline
script, update the hashes:

```powershell
.\.venv-docs\Scripts\python.exe docs\multicarrier-isp\tools\check_csp.py --write
```

### Analytics

The site uses Web-Stat and Cloudflare Web Analytics. The policy allows only these resources:

| Platform | Directive | Resource | Use |
|---|---|---|---|
| Web-Stat | `script-src` | `https://app.ardalio.com/wts7.js` | Tracking script, loaded by `web-stat.js` |
| Web-Stat | `connect-src` | `https://app.ardalio.com/submit/2217668` | Page view |
| Web-Stat | `connect-src` | `https://app.ardalio.com/image` | Time on page and interaction |
| Web-Stat | `img-src` | `https://app.ardalio.com/7/4/2217668.png` | Counter without JavaScript |
| Web-Stat | `img-src` | `https://www.web-stat.com/triangles_large_ffffff.png` | Image in the hidden badge |
| Cloudflare | `script-src` | `https://static.cloudflareinsights.com/beacon.min.js/` | Beacon. The version follows the final slash |
| Cloudflare | `connect-src` | `'self'` | Data goes to `/cdn-cgi/rum` on this domain |

- Web-Stat also has an error report to `https://app1.ardalio.com/print.pl`. It is not needed for
  the statistics, so the policy does not allow it.
- Subresource Integrity: Cloudflare adds it to its beacon. It cannot be used with `wts7.js`, which
  has no fixed version and is served without CORS headers. The provider can change that script at
  any time, and it runs with full access to the page.
- If Web-Stat changes its addresses, or the account number changes, update `_headers`.

### Before enforcing the full policy

Cloudflare injects an inline bot detection script on `danielfonque.com`. Its content changes on
every request, so a hash cannot allow it, and the enforced policy would block it. It needs a nonce
generated for each response. Never write a fixed nonce in `_headers`.

`pages.dev` addresses receive neither this script nor the Cloudflare beacon. Use them to check
Web-Stat and the site, and check both Cloudflare scripts on `danielfonque.com` while the policy is
Report-Only.

### Rollback

To roll back, remove `My_Website/_headers` and deploy again. Browsers that already received HSTS
keep it until it expires.
