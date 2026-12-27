# Documentation architecture (internal)

Internal project notes. This folder is outside `docs_dir`, so it is never compiled, but it is visible to anyone with repository access. Keep secrets and personal paths out.

## Flow

`content/` -> `mkdocs build --strict` -> `build/multicarrier-isp/` (ignored by Git) -> review -> `integrate_site.py` -> `My_Website/labs/multicarrier-isp/` -> `check_csp.py --write` -> authorized commit -> Cloudflare Pages

## Boundaries

| Path | Purpose | Published |
|---|---|---|
| `content/` | Public source, in English | After build and approval |
| `tools/` | Topology generator, viewer template, integration and site checks | No |
| `project/` | Architecture and decisions | No |
| `build/` | Disposable output | No |
| `My_Website/labs/multicarrier-isp/` | Compiled output, written only by `tools/integrate_site.py` | Yes |

The original lab, inventory and Atlas live outside this repository and are read-only.

## Stages

All five stages are complete and published. The table is kept as a record.

| Stage | Deliverable | Gate |
|---|---|---|
| A | Documentation base and local preview | Owner review |
| A.1 | Visual, navigation and editorial refinement | Owner review |
| B | Visual architecture, sanitized Atlas, operator chapters and editorial pass | Owner review |
| C | Compiled site in `My_Website/labs/multicarrier-isp/`, Engineering Projects and Certification Labs on the main site. Local only | Owner review |
| D | Commit and publication | Explicit authorization, and Cloudflare output directory confirmed |

## Navigation

- Project Overview and Lab Infrastructure & Deployment are single pages whose chapters appear in the right-hand index. Split a chapter into its own page when it has enough content.
- Each operator has Topology and Architecture pages. Add protocols, configuration, validation and troubleshooting as real work is added.
- The operator colours in the sidebar depend on the three ISP chapters being the last entries under Service Provider Engineering.

## Figures

Number figures in order within each page, or across the whole chapter when it has several pages, and keep the screenshot's original meaning. Store images in `content/assets/figures/`.

```html
<figure id="figure-01" markdown="span">
  <figcaption><small>Figure 01</small>Virtual machine hardware settings</figcaption>
  ![Describe what the screenshot shows](assets/figures/vm-hardware.png)
</figure>
```

Terminal captures use `class="mc-shot"` and a `.mc-zoom` link to the image, which `assets/zoom.js` opens enlarged. Crop copies to the terminal and keep hostnames, prompts and the username `daniel`, as the owner decided on 2026-12-26. The IS-IS captures were masked before that and stay as they are. Never edit the owner's originals or other CLI content.

Before adding a screenshot, check it for passwords, tokens, management addresses, paths, addresses, serials and license data.

### Commands and output

Give every block a `title` with the device. It renders as the terminal bar.

````markdown
```text title="ISP1-P1 | Cisco IOS XRd 24.2.11 | captured YYYY-MM-DD"
RP/0/RP0/CPU0:ISP1-P1# show ...
```
````

## Other files

| File | Purpose |
|---|---|
| `overrides/partials/source.html` | Author's website link in the header and mobile menu |
| `content/assets/logo.svg` | Project mark and favicon |
| `content/assets/methodology.svg` | Workflow diagram. Hand-written, not a topology |
| `content/assets/a11y.js` | Search box name and keyboard scrolling of wide tables |

## Topology

`tools/build_topology.py <original-atlas.html>` reads the original without changing it and writes `content/atlas/`:

| File | Used in |
|---|---|
| `viewer.html` | Network Topology and the three operator chapters, embedded with `?view=<name>&embed`. Without `embed` it is the standalone Atlas |
| `architecture.svg` | Home and Network Topology |
| `intercarrier.svg` | Intercarrier Connectivity |
| `legend.svg` | Legend in Network Topology |
| `isis-*.svg` | SAPPHIRE IS-IS chapter. The metrics in `isis-forwarding.svg` come from the captured EDGE-1 LSPs, not from the inventory |

- Views: `all`, `sapphire`, `garnet`, `emerald`. Operator views add only the neighboring ASBRs at the far end of their NNIs.
- `tools/viewer.template.html` is the original engine adapted to read-only use. Dragging pans, and there is no layout editing, storage or import.
- `tools/viewer.bgp.js` adds the BGP-LU view, `?view=bgp`. Routers can be dragged there, and the position is not stored.
- `tools/bgp_lu.json` is the only source of BGP-LU facts: sessions, labels, attributes, evidence level and the figure that supports each one. The generator checks it against the inventory and builds the view and `bgp-lu-*.svg`. Update its figure numbers when the chapter is renumbered.
- The generator copies an explicit list of fields. It takes the forbidden management values from the original, so none is written in the repository, and it writes nothing if one of them, a forbidden pattern, or a count other than 36 nodes, 50 links and the four known NNIs is found.
- Icon geometry is the original. Gradients, gloss and shadows are flattened.
- Compared with the original layout, operator views bring the neighboring ASBRs closer, and ISP2-RR1 moves 65 units left to make room for labels.
- The link tables in the operator chapters come from the same data. Regenerate them if the inventory changes.

## Tooling limits

- No MkDocs `hooks` or third-party plugins, to keep a move to Zensical cheap.
- The only external runtime request is the Google Fonts stylesheet already used by the main site. Self-host Mermaid if it is ever needed.
