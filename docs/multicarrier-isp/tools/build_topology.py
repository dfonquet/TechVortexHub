"""Build the public topology files from the original lab Atlas.

    python tools/build_topology.py <path-to-original-atlas.html>

Reads the original (never writes to it) and creates in content/atlas/:
  viewer.html        interactive Atlas: complete view plus one per operator
  architecture.svg   high-level architecture
  intercarrier.svg   the six ASBRs and four NNIs
  legend.svg         platforms, link types and domain colors
  isis-*.svg         SAPPHIRE IS-IS domains and observed forwarding paths
  bgp-lu-*.svg       SAPPHIRE BGP Labeled Unicast, from tools/bgp_lu.json

Only an explicit list of fields is copied. If a check fails, nothing is written.
"""
import ipaddress
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "content" / "atlas"
NAMES = {1: "SAPPHIRE", 2: "GARNET", 3: "EMERALD"}
BOX = {1: ("#DBEAFE", "#7fa3dc", "#1e3a8a"), 2: ("#FEE2E2", "#d99a9a", "#7f1d1d"),
       3: ("#D1FAE5", "#7dbfa3", "#064e3b"), 0: ("#F1F5F9", "#a3b1c2", "#334155")}
ALIAS = {"NETLAB-JUN-MGMT": "OOB-JUN-MGMT", "NETLAB-JUMP01": "OOB-JUMP01"}
SERVER = ('<symbol id="server-symbol" viewBox="0 0 48 48"><g fill="#dbe1e8" stroke="#334155" stroke-width="1.4"><rect x="3" y="3" width="42" height="12" rx="1.5"/>'
          '<rect x="3" y="18" width="42" height="12" rx="1.5"/><rect x="3" y="33" width="42" height="12" rx="1.5"/>'
          '<path d="M20 7h20M20 11h20M20 22h20M20 26h20M20 37h20M20 41h20M8 9h4M8 24h4M8 39h4"/></g></symbol>')
PLATFORM = {"xrd": "Cisco IOS XRd", "crpd": "Juniper cRPD", "iol": "Cisco IOL"}
NNI = {("ISP1-ASBR1", "ISP2-ASBR1"), ("ISP1-ASBR2", "ISP2-ASBR2"),
       ("ISP1-ASBR1", "ISP3-ASBR1"), ("ISP1-ASBR2", "ISP3-ASBR2")}


def constant(source: str, name: str):
    match = re.search(rf"^const {name}\s*=\s*(.+);\s*$", source, re.M)
    if not match:
        sys.exit(f"ERROR: const {name} not found in the original Atlas")
    return json.loads(match[1])


def sanitize(raw: dict) -> dict:
    """Copy allowed fields only. Management nodes keep no address at all."""
    nodes = {}
    for name, n in raw["nodes"].items():
        node = {k: n[k] for k in ("isp", "role", "platform", "asn")}
        if n["role"] != "MGMT":
            node["loopback"] = {k: n["loopback"][k] for k in ("ipv4", "ipv6")}
        node["ports"] = [{k: p[k] for k in ("link", "role", "peer", "interface", "ipv4", "ipv6")} for p in n["ports"]]
        nodes[name] = node
    return {
        "operators": {i: {k: o[k] for k in ("asn", "architecture")} for i, o in raw["operators"].items()},
        "nodes": nodes,
        "links": [{k: link[k] for k in ("id", "a", "b", "role")} for link in raw["links"]],
    }


def flat_symbols(defs: str) -> str:
    """Same icon geometry, solid colours instead of gradients, gloss and shadow."""
    defs = re.sub(r"<defs>\s*(?:<(linear|radial)Gradient.*?</\1Gradient>\s*)+</defs>", "", defs, flags=re.S)
    defs = re.sub(r"<path[^>]*url\(#round-gloss\)[^>]*/>", "", defs)
    defs = re.sub(r'<ellipse[^>]*opacity="\.18"/>', "", defs)
    for ref, colour in {"xr-ref-body": "#38b6e2", "xr-ref-top": "#74d6f5", "round-rim": "#8fa8ba", "round-blue": "#17699b"}.items():
        defs = defs.replace(f"url(#{ref})", colour)
    if "url(#" in defs or "Gradient" in defs:
        sys.exit("ERROR: unexpected gradient left in the symbols")
    return defs


# ---------- static figures ----------
def text(x, y, value, size=18, fill="#213044", weight=400, anchor="middle"):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{value}</text>'


def line(a, b, kind=""):
    style = {"": 'stroke="#56687a" stroke-width="2.2"', "nni": 'stroke="#c2410c" stroke-width="3.2"',
             "backdoor": 'stroke="#56687a" stroke-width="2.2" stroke-dasharray="8 5"',
             "oob": 'stroke="#64748b" stroke-width="1.8" stroke-dasharray="7 5"'}[kind]
    return f'<path d="M{a[0]} {a[1]}L{b[0]} {b[1]}" fill="none" {style}/>'


def pad(x, y, value, size, fill, weight=600):
    w = len(value) * size * 0.56 + 10
    return f'<rect x="{x - w / 2:.1f}" y="{y - size * .95:.1f}" width="{w:.1f}" height="{size * 1.3:.1f}" fill="#fff"/>' + text(x, y, value, size, fill, weight)


def router(data, name, x, y, scale=1.0, platform=False):
    kind = data["nodes"][name]["platform"]
    symbol, w, h = {"xrd": ("router-xr-symbol", 64, 48), "iol": ("router-xe-symbol", 64, 48),
                    "crpd": ("router-juniper-symbol", 54, 54), "linux": ("server-symbol", 48, 48)}[kind]
    w, h = w * scale, h * scale
    size = 17 * scale
    out = f'<g data-node="{name}"><use href="#{symbol}" x="{x - w / 2:.1f}" y="{y - h / 2:.1f}" width="{w:.1f}" height="{h:.1f}"/>'
    out += pad(x, y + 27 * scale + size, ALIAS.get(name, name), size, "#213044", 700)
    if platform:
        out += pad(x, y + 27 * scale + size * 2.25, PLATFORM[kind], size * .82, "#526077", 400)
    return out + "</g>"


def domain(isp, x, y, w, h, title, sub):
    fill, stroke, ink = BOX[isp]
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>'
            + text(x + 18, y + 33, title, 24, ink, 700, "start") + text(x + 18, y + 57, sub, 17, ink, 400, "start"))


def svg(width, height, title, desc, defs, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" '
            f'font-family="Arial, Helvetica, sans-serif"><title>{title}</title><desc>{desc}</desc>{defs}'
            f'<rect width="{width}" height="{height}" fill="#fff"/>{body}</svg>\n')


def architecture(data, defs):
    """PE, CE and ASBR routers are drawn one by one. P and RR routers are summarized as the core."""
    pos = {"ISP1-CE1": (105, 300), "ISP1-CE2": (105, 480), "ISP1-CE3": (105, 700), "ISP1-CE4": (440, 815),
           "ISP1-PE1": (265, 390), "ISP1-PE2": (265, 700), "ISP1-ASBR1": (680, 390), "ISP1-ASBR2": (680, 700)}
    core = {1: (360, 290, 210, 445), 2: (1090, 255, 190, 225), 3: (1090, 645, 190, 225)}
    for isp, top in ((2, 170), (3, 560)):
        for row, y in ((1, top + 115), (2, top + 265)):
            pos.update({f"ISP{isp}-ASBR{row}": (980, y), f"ISP{isp}-PE{row}": (1375, y), f"ISP{isp}-CE{row}": (1515, y)})
    roles = {i: Counter(n["role"] for n in data["nodes"].values() if n["isp"] == i) for i in (1, 2, 3)}
    body = ""
    for x in (400, 835, 1235):  # logical management reach, one drop per operator
        body += line((x, 145), (x, 170 if x != 835 else 600), "oob")
    body += line((835, 600), (895, 600), "oob") + line((400, 145), (1235, 145), "oob")
    body += domain(0, 520, 15, 630, 112, "OOB Management", "Logical access to every device")
    pos |= {"NETLAB-JUN-MGMT": (900, 50), "NETLAB-JUMP01": (1070, 50)}
    body += line((835, 127), (835, 145), "oob")
    for isp, (x, y, w, h) in {1: (30, 170, 745, 725), 2: (895, 170, 700, 345), 3: (895, 550, 700, 345)}.items():
        op = data["operators"][str(isp)]
        body += domain(isp, x, y, w, h, f"{NAMES[isp]} · AS{op['asn']}", op["architecture"])
    drawn = set()
    for link in data["links"]:
        a, b = link["a"], link["b"]
        if a in pos and b in pos:
            body += line(pos[a], pos[b], {"NNI": "nni", "BACKDOOR": "backdoor"}.get(link["role"], ""))
        elif a in pos or b in pos:  # one line to the summarized core per router
            edge = a if a in pos else b
            isp = data["nodes"][edge]["isp"]
            if edge in drawn or data["nodes"][edge]["role"] not in ("PE", "ASBR"):
                continue
            drawn.add(edge)
            cx, _, cw, _ = core[isp]
            x, y = pos[edge]
            body += line((x, y), (cx if x < cx else cx + cw, y))
    for isp, (x, y, w, h) in core.items():
        body += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="#fff" stroke="#56687a" stroke-width="1.6"/>'
        mid = y + h / 2
        count = f"{roles[isp]['P']} P routers"
        rr = roles[isp]["RR"]
        body += text(x + w / 2, mid - 16, "IP/MPLS core", 20, weight=700) + text(x + w / 2, mid + 12, count, 17)
        if rr:
            body += text(x + w / 2, mid + 36, f"{rr} route reflector{'s' if rr > 1 else ''}", 17)
    for name, (x, y) in pos.items():
        body += router(data, name, x, y)
    for link in data["links"]:
        if link["role"] == "NNI":
            a, b = pos[link["a"]], pos[link["b"]]
            k = .5 if link["id"] in ("L047", "L050") else .3
            body += pad(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k + 6, f"{link['id']} NNI", 15, "#b03a0a")
    body += text(1595, 45, "36 devices", 17, "#526077", anchor="end") + text(1595, 69, "50 physical links", 17, "#526077", anchor="end") + text(1595, 93, "4 NNIs", 17, "#526077", anchor="end")
    return svg(1625, 915, "Multicarrier ISP high-level architecture",
               "SAPPHIRE connects to GARNET through links L047 and L048 and to EMERALD through L049 and L050. GARNET and EMERALD have no direct link.", defs, body)


def intercarrier(data, defs):
    pos = {f"ISP{isp}-ASBR{row}": (x, y) for isp, x in ((2, 170), (1, 800), (3, 1430)) for row, y in ((1, 175), (2, 445))}
    body = ""
    for isp, x in ((2, 25), (1, 655), (3, 1285)):
        op = data["operators"][str(isp)]
        body += domain(isp, x, 25, 290, 545, f"{NAMES[isp]} · AS{op['asn']}", op["architecture"])
    labels = ""
    for link in data["links"]:
        a, b = link["a"], link["b"]
        if a not in pos or b not in pos:
            continue
        body += line(pos[a], pos[b], "nni" if link["role"] == "NNI" else "")
        if link["role"] != "NNI":
            labels += pad(pos[a][0], 332, f"{link['id']} internal", 14, "#526077")
            continue
        (xa, y), (xb, _) = pos[a], pos[b]
        labels += pad((xa + xb) / 2, y + 5, link["id"], 16, "#b03a0a", 700)
        for name, x, other in ((a, xa, xb), (b, xb, xa)):
            port = next(p for p in data["nodes"][name]["ports"] if p["link"] == link["id"])
            side = 1 if other > x else -1
            tx, anchor = x + side * 153, "start" if side > 0 else "end"
            iface = port["interface"].replace("GigabitEthernet", "Gi")
            labels += text(tx, y - 12, iface, 16, "#111827", 700, anchor)
            labels += text(tx, y + 24, port["ipv4"], 15, "#14692f", 400, anchor)
            labels += text(tx, y + 45, port["ipv6"], 15, "#075985", 400, anchor)
    for name, (x, y) in pos.items():
        body += router(data, name, x, y, 1.25, True)
    return svg(1600, 595, "Intercarrier connectivity",
               "Six ASBRs and four NNIs. L047 joins IOS XRd to cRPD, L048 joins cRPD to IOS XRd, L049 joins two IOS XRd routers and L050 joins two cRPD routers.", defs, body + labels)


def legend(data, defs):
    body = ""
    icons = [("router-xr-symbol", 64, 48, "Cisco IOS XRd", "P, PE, RR, ASBR"), ("router-xe-symbol", 64, 48, "Cisco IOL", "CE"),
             ("router-juniper-symbol", 54, 54, "Juniper cRPD", "P, PE, RR, ASBR, OOB"), ("server-symbol", 48, 48, "Linux", "Automation node")]
    for i, (symbol, w, h, name, use) in enumerate(icons):
        x = 30 + i * 300
        body += f'<use href="#{symbol}" x="{x + 32 - w / 2}" y="{52 - h / 2}" width="{w}" height="{h}"/>' + text(x + 80, 48, name, 18, weight=700, anchor="start") + text(x + 80, 71, use, 15, "#526077", anchor="start")
    for i, (kind, name) in enumerate([("", "Physical link"), ("nni", "NNI between operators"), ("backdoor", "CE backdoor link"), ("oob", "OOB management, logical")]):
        x = 30 + i * 300
        body += line((x, 130), (x + 64, 130), kind) + text(x + 80, 136, name, 16, anchor="start")
    for i, (isp, name) in enumerate([(1, "SAPPHIRE · AS65001"), (2, "GARNET · AS65002"), (3, "EMERALD · AS65003"), (0, "OOB Management")]):
        x, (fill, stroke, ink) = 30 + i * 300, BOX[isp]
        body += f'<rect x="{x}" y="172" width="64" height="34" rx="4" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>' + text(x + 80, 195, name, 16, ink, 700, "start")
    return svg(1220, 230, "Topology legend", "Router icons by platform, line styles by link type and background colors by operator.", defs, body)


# ---------- SAPPHIRE IS-IS ----------
# Instance per link role. Only the operator's own transport links run the IGP.
INSTANCE = {"ACCESS": "EDGE-1", "CORE": "BACKBONE", "RR": "BACKBONE", "EDGE": "EDGE-2"}


def igp_links(data):
    return [link for link in data["links"] if link["role"] in INSTANCE and data["nodes"][link["a"]]["isp"] == 1]


def port(data, name, link):
    return next(p for p in data["nodes"][name]["ports"] if p["link"] == link["id"])


def area(x, y, w, h, title, sub, fill="#EFF6FF", tx=None, anchor="start"):
    tx = x + 16 if tx is None else tx
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="{fill}" stroke="#7fa3dc" stroke-width="1.6"/>'
            + text(tx, y + 30, title, 21, "#1e3a8a", 700, anchor) + text(tx, y + 52, sub, 15, "#1e3a8a", 400, anchor))


def between(a, b, k):
    return a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k


def isis_domains(data, defs):
    """Boundary routers sit on the border between the two domains they join."""
    pos = {"ISP1-PE1": (150, 330), "ISP1-PE2": (150, 760), "ISP1-P1": (490, 330), "ISP1-P3": (490, 760), "ISP1-P5": (720, 545),
           "ISP1-P2": (950, 330), "ISP1-P4": (950, 760), "ISP1-RR1": (600, 150), "ISP1-RR2": (840, 150),
           "ISP1-ASBR1": (1290, 330), "ISP1-ASBR2": (1290, 760)}
    body = area(30, 215, 460, 660, "EDGE-1", "4 routers · 4 links")
    body += area(490, 30, 460, 845, "BACKBONE", "7 routers · 8 core and 2 RR links", "#DBEAFE")
    body += area(950, 215, 460, 230, "EDGE-2", "ISP1-P2 and ISP1-ASBR1", tx=1394, anchor="end")
    body += area(950, 645, 460, 230, "EDGE-2", "ISP1-P4 and ISP1-ASBR2", tx=1394, anchor="end")
    labels = ""
    for link in igp_links(data):
        a, b = pos[link["a"]], pos[link["b"]]
        body += line(a, b)
        diagonal = link["id"] in ("L002", "L003")
        x, y = between(a, b, .3 if diagonal else .5)
        labels += pad(x, y + 5, link["id"], 14, "#526077")
    for name, (x, y) in pos.items():
        labels += router(data, name, x, y, 1.05)
    return svg(1440, 905, "SAPPHIRE IS-IS domains",
               "EDGE-1 joins ISP1-PE1, ISP1-PE2, ISP1-P1 and ISP1-P3. BACKBONE joins the five P routers and both route reflectors. EDGE-2 is two separate segments, ISP1-P2 to ISP1-ASBR1 and ISP1-P4 to ISP1-ASBR2.", defs, body + labels)


def isis_detail(data, defs, domain, pos, size, title, desc, areas="", offset=None, ends=.24):
    """One domain with the interface at each end and the subnets of every link."""
    body, labels, offset = areas, "", offset or {}
    for link in igp_links(data):
        if INSTANCE[link["role"]] != domain:
            continue
        a, b = pos[link["a"]], pos[link["b"]]
        pa, pb = port(data, link["a"], link), port(data, link["b"], link)
        body += line(a, b)
        near = .31 if abs(a[0] - b[0]) < 5 else ends
        for p, k in ((pa, near), (pb, 1 - near)):
            x, y = between(a, b, k)
            labels += pad(x, y + 5, p["interface"].replace("GigabitEthernet", "Gi"), 14, "#111827", 700)
        x, y = between(a, b, offset.get(link["id"], .5))
        v4, v6 = (str(ipaddress.ip_interface(pa[v]).network) for v in ("ipv4", "ipv6"))
        labels += pad(x, y - 13, link["id"], 14, "#526077") + pad(x, y + 5, v4, 14, "#14692f", 400) + pad(x, y + 23, v6, 14, "#075985", 400)
    for name, (x, y) in pos.items():
        labels += router(data, name, x, y, 1.1, True)
    return svg(*size, title, desc, defs, body + labels)


def isis_forwarding(data, defs):
    """Paths seen by traceroute from ISP1-PE1, with the link metrics in the captured EDGE-1 LSPs."""
    pos = {"ISP1-PE1": (150, 300), "ISP1-P1": (700, 120), "ISP1-P3": (700, 480), "ISP1-PE2": (1250, 300)}
    v4, v6, top = "#14692f", "#075985", 16777214
    metric = {("ISP1-PE1", "ISP1-P1"): (top, top), ("ISP1-P1", "ISP1-PE2"): (top, 280),
              ("ISP1-PE1", "ISP1-P3"): (top, top), ("ISP1-P3", "ISP1-PE2"): (top, top)}
    body = '<rect x="20" y="20" width="1360" height="580" rx="4" fill="#EFF6FF" stroke="#7fa3dc" stroke-width="1.6"/>' + text(38, 52, "EDGE-1", 21, "#1e3a8a", 700, "start")
    labels = ""
    for (a, b), (m4, m6) in metric.items():
        colour = v6 if "ISP1-P1" in (a, b) else v4
        (xa, ya), (xb, yb) = pos[a], pos[b]
        body += f'<path d="M{xa} {ya}L{xb} {yb}" fill="none" stroke="{colour}" stroke-width="5"/>'
        x, y = between(pos[a], pos[b], .5)
        labels += pad(x, y - 3, f"IPv4 metric {m4}", 15, v4) + pad(x, y + 17, f"IPv6 metric {m6}", 15, v6)
    labels += pad(700, 62, "Observed IPv6 path: PE1, P1, PE2", 18, v6, 700) + pad(700, 578, "Observed IPv4 path: PE1, P3, PE2", 18, v4, 700)
    for name, (x, y) in pos.items():
        labels += router(data, name, x, y, 1.15)
    return svg(1400, 620, "Observed forwarding paths in EDGE-1",
               "From ISP1-PE1 to ISP1-PE2, IPv4 was observed through ISP1-P3 and IPv6 through ISP1-P1. Metrics are the ones advertised in the direction of ISP1-PE2.", defs, body + labels)


def isis_figures(data, defs):
    box = lambda x, y, w, h, title, sub="", fill="#EFF6FF": area(x, y, w, h, title, sub, fill)
    return {
        "isis-domains.svg": isis_domains(data, defs),
        "isis-backbone.svg": isis_detail(
            data, defs, "BACKBONE", {"ISP1-RR1": (300, 130), "ISP1-RR2": (1100, 130), "ISP1-P1": (300, 440), "ISP1-P2": (1100, 440),
                         "ISP1-P3": (300, 1000), "ISP1-P4": (1100, 1000), "ISP1-P5": (700, 720)}, (1400, 1110), "SAPPHIRE BACKBONE",
            "ISP1-P1, P2, P4 and P3 form a square. ISP1-P5 connects to all four. ISP1-RR1 attaches to ISP1-P1 and ISP1-RR2 to ISP1-P2.",
            box(20, 20, 1360, 1070, "BACKBONE", "Route reflectors use the local instance name RR", "#DBEAFE")),
        "isis-edge1.svg": isis_detail(
            data, defs, "EDGE-1", {"ISP1-PE1": (180, 130), "ISP1-P1": (1220, 130), "ISP1-PE2": (180, 560), "ISP1-P3": (1220, 560)}, (1400, 680), "SAPPHIRE EDGE-1",
            "ISP1-PE1 and ISP1-PE2 each connect to ISP1-P1 and ISP1-P3.", box(20, 20, 1360, 640, "EDGE-1"), {"L002": .36, "L003": .36}, .17),
        "isis-edge2.svg": isis_detail(
            data, defs, "EDGE-2", {"ISP1-P2": (250, 130), "ISP1-ASBR1": (1150, 130), "ISP1-P4": (250, 390), "ISP1-ASBR2": (1150, 390)}, (1400, 520), "SAPPHIRE EDGE-2",
            "Two separate segments: ISP1-P2 to ISP1-ASBR1 and ISP1-P4 to ISP1-ASBR2.",
            box(20, 20, 1360, 225, "EDGE-2") + box(20, 275, 1360, 225, "EDGE-2")),
        "isis-forwarding.svg": isis_forwarding(data, defs),
    }


# ---------- SAPPHIRE BGP Labeled Unicast ----------
BGP_COLOUR = {"EDGE-1": ("#be185d", "10 6"), "EDGE-2": ("#a16207", "10 6"), "RR1": ("#6d28d9", "1 6"), "RR2": ("#0369a1", "1 6")}


def check_bgp(data, bgp):
    """The sessions, prefixes and labels in bgp_lu.json have to agree with each other and with the inventory."""
    problems, seen = [], set()
    count = {group: len(pairs) for group, pairs in bgp["sessions"].items()}
    if count != {"EDGE-1": 4, "EDGE-2": 2, "RR1": 5, "RR2": 5}:
        problems.append(f"unexpected BGP sessions: {count}")
    for a, b in (pair for pairs in bgp["sessions"].values() for pair in pairs):
        seen |= {(a, b), (b, a)}
        problems += [f"unknown router {n}" for n in (a, b) if f"ISP1-{n}" not in data["nodes"]]
    if ("RR1", "RR2") in seen:
        problems.append("there is no session between the route reflectors")
    links = {frozenset((x["a"], x["b"])) for x in igp_links(data)}
    for name, prefix in bgp["prefixes"].items():
        labels = {}
        for _, a, b, label, _ in prefix["hops"]:
            if (a, b) not in seen:
                problems.append(f"{name}: no BGP session {a}-{b}")
            labels[a, b] = label
        for router, paths in prefix["seen"].items():
            problems += [f"{name}: {router} via {p['via']} differs from the hop" for p in paths if labels.get((p["via"], router)) != p["label"]]
        for via, path in prefix["fwd"].items():
            for a, b in path["segments"]:
                ends = frozenset(f"ISP1-{'PE1' if n == 'PE' else n}" for n in (a, b))
                if any("RR" in n for n in ends):
                    problems.append(f"{name}: a route reflector is not a transit router")
                if ends not in links and (a, b) != ("P1", "P4"):  # the only segment that is not one link
                    problems.append(f"{name}: no link {a}-{b}")
    if problems:
        sys.exit("ERROR: bgp_lu.json\n  " + "\n  ".join(problems))


def curve(a, b, bend, colour, dash="", width=3.0):
    """Curved line. Returns the path and its midpoint."""
    n = ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** .5
    cx, cy = (a[0] + b[0]) / 2 - (b[1] - a[1]) / n * bend * 2, (a[1] + b[1]) / 2 + (b[0] - a[0]) / n * bend * 2
    style = f' stroke-dasharray="{dash}" stroke-linecap="round"' if dash else ""
    mid = (a[0] + 2 * cx + b[0]) / 4, (a[1] + 2 * cy + b[1]) / 4
    return f'<path d="M{a[0]} {a[1]}Q{cx:.1f} {cy:.1f} {b[0]} {b[1]}" fill="none" stroke="{colour}" stroke-width="{width}"{style}/>', mid


def arrow(a, b, colour, gap=0, width=3.5):
    """Straight arrow that stops `gap` units before each end."""
    n = ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** .5
    ux, uy = (b[0] - a[0]) / n, (b[1] - a[1]) / n
    x1, y1, x2, y2 = a[0] + ux * gap, a[1] + uy * gap, b[0] - ux * gap, b[1] - uy * gap
    return (f'<path d="M{x1:.1f} {y1:.1f}L{x2 - ux * 12:.1f} {y2 - uy * 12:.1f}" stroke="{colour}" stroke-width="{width}" fill="none"/>'
            f'<path d="M{x2:.1f} {y2:.1f}L{x2 - ux * 16 - uy * 8:.1f} {y2 - uy * 16 + ux * 8:.1f}L{x2 - ux * 16 + uy * 8:.1f} {y2 - uy * 16 - ux * 8:.1f}Z" fill="{colour}"/>')


def bgp_hierarchy(data, defs, bgp):
    """Two levels of reflection over the three IGP domains. BGP sessions only, no physical links."""
    pos = {"RR1": (560, 130), "RR2": (880, 130), "PE1": (150, 390), "PE2": (150, 720), "P1": (430, 390), "P3": (430, 720), "P5": (720, 555),
           "P2": (1010, 390), "P4": (1010, 720), "ASBR1": (1290, 390), "ASBR2": (1290, 720)}
    body = area(30, 280, 400, 540, "EDGE-1", "Clients of P1 and P3")
    body += area(430, 20, 580, 800, "BACKBONE", "Clients of RR1 and RR2", "#DBEAFE")
    body += area(1010, 280, 400, 215, "EDGE-2", "Client of P2", tx=1394, anchor="end")
    body += area(1010, 610, 400, 210, "EDGE-2", "Client of P4", tx=1394, anchor="end")
    bends = {("RR1", "P3"): 30, ("RR2", "P4"): -30, ("RR1", "P4"): -26, ("RR2", "P3"): 26}
    for group, pairs in bgp["sessions"].items():
        colour, dash = BGP_COLOUR[group]
        for a, b in pairs:
            body += curve(pos[a], pos[b], bends.get((a, b), 0), colour, dash, 3.4)[0]
    for name, (x, y) in pos.items():
        body += router(data, f"ISP1-{name}", x, y, 1.05)
    for i, (group, (colour, dash)) in enumerate(BGP_COLOUR.items()):
        x = 60 + i * 345
        body += curve((x, 868), (x + 70, 868), 0, colour, dash, 3.4)[0] + text(x + 84, 874, f"{group}: {len(bgp['sessions'][group])} sessions", 17, anchor="start")
    return svg(1440, 900, "SAPPHIRE hierarchical BGP Labeled Unicast",
               "Ten sessions join RR1 and RR2 to the five P routers. PE1 and PE2 peer with P1 and P3, ASBR1 peers with P2 and ASBR2 peers with P4. There is no session between RR1 and RR2.", defs, body)


def bgp_prefix(data, defs, bgp):
    """Life of the ISP1-ASBR1 loopback: the advertisement on top, a packet to it below."""
    names = ["PE1", "P1", "RR1", "P2", "ASBR1"]
    x = dict(zip(names, (140, 440, 740, 1040, 1340)))
    c, d, soft = "#c2410c", "#15803d", "#526077"
    label = {(a, b): v for _, a, b, v, _ in bgp["prefixes"]["ASBR1"]["hops"]}
    body = f'<rect x="20" y="20" width="1440" height="345" rx="4" fill="#EFF6FF" stroke="#7fa3dc" stroke-width="1.6"/><rect x="20" y="385" width="1440" height="300" rx="4" fill="#fff" stroke="#a3b1c2" stroke-width="1.6"/>'
    body += text(38, 54, "Control plane: 10.140.10.31/32 travels from right to left", 21, c, 700, "start")
    body += text(38, 419, "Data plane: a packet from ISP1-PE1 travels from left to right", 21, d, 700, "start")
    for name in names:
        body += router(data, f"ISP1-{name}", x[name], 150, 1.1)
    for a, b, hop in (("ASBR1", "P2", "ASBR1"), ("P2", "RR1", "P2"), ("RR1", "P1", "P2"), ("P1", "PE1", "P1")):
        value, mid = label[a, b], (x[a] + x[b]) / 2
        body += arrow((x[a], 150), (x[b], 150), c, 52)
        body += text(mid, 128, "Label 3 (Implicit Null)" if value == 3 else f"Label {value}", 17, c, 700) + text(mid, 180, f"Next hop {hop}", 16)
    for name, first, second in (("P2", "Next-hop-self", "New label: 45"), ("RR1", "Next hop unchanged", "Label unchanged"), ("P1", "Next-hop-self", "New label: 24018")):
        body += text(x[name], 268, first, 16, weight=700) + text(x[name], 291, second, 16)
    for name, cluster in (("P2", "10.140.10.22"), ("RR1", "10.140.10.91"), ("P1", "10.140.10.21")):
        body += text(x[name], 332, f"Adds cluster {cluster}", 15, soft)
    body += text(x["ASBR1"], 268, "Originator ID", 16, weight=700) + text(x["ASBR1"], 291, "10.140.10.31", 16)
    for name in ("PE1", "P1", "P2", "ASBR1"):
        body += router(data, f"ISP1-{name}", x[name], 520, 1.1)
    for a, b, stack in (("PE1", "P1", "24018"), ("P1", "P2", "45"), ("P2", "ASBR1", "IPv4")):
        body += arrow((x[a], 520), (x[b], 520), d, 52) + pad((x[a] + x[b]) / 2, 526, stack, 19, d, 700)
    for name, op in (("PE1", "Push 24018"), ("P1", "Swap 24018 to 45"), ("P2", "Pop 45"), ("ASBR1", "Receives IPv4")):
        body += text(x[name], 632, op, 17, weight=700)
    body += text(740, 667, "RR1 is not in this path. The swap on P1 and the pop on P2 are derived from the advertised labels.", 16, soft)
    return svg(1480, 705, "Life of the ISP1-ASBR1 loopback",
               "ASBR1 advertises label 3 to P2. P2 sets itself as next hop and advertises label 45. RR1 reflects it unchanged. P1 sets itself as next hop and advertises 24018 to PE1. A packet is pushed 24018 at PE1, swapped to 45 at P1 and popped at P2.", defs, body)


def bgp_alternate(data, defs, bgp):
    """Label stack on the alternate path through ISP1-P3, from the captured mpls.0."""
    names = ["PE1", "P3", "P5", "P2", "ASBR1"]
    x = dict(zip(names, (140, 440, 740, 1040, 1340)))
    d, soft = "#15803d", "#526077"
    body = '<rect x="20" y="20" width="1440" height="350" rx="4" fill="#fff" stroke="#a3b1c2" stroke-width="1.6"/>'
    for a, b in zip(names, names[1:]):
        body += arrow((x[a], 170), (x[b], 170), d, 52)
    cell = lambda cx, cy, value, fill: f'<rect x="{cx - 58}" y="{cy}" width="116" height="30" fill="{fill}" stroke="#56687a" stroke-width="1.4"/>' + text(cx, cy + 21, value, 16, weight=700)
    for a, b, stack in (("PE1", "P3", ["41"]), ("P3", "P5", ["LDP 20", "45"]), ("P5", "P2", ["45"]), ("P2", "ASBR1", [])):
        rows = stack + ["IPv4"]
        for i, value in enumerate(rows):
            body += cell((x[a] + x[b]) / 2, 150 - 30 * (len(rows) - i), value, {"LDP": "#fbd9b8", "IPv": "#F1F5F9"}.get(value[:3], "#D1FAE5"))
    for name, op, ev in (("PE1", "Push 41", "Captured"), ("P3", "Swap 45, Push 20", "Captured"), ("P5", "Pop 20", "Derived"), ("P2", "Pop 45", "Derived"), ("ASBR1", "Receives IPv4", "")):
        body += router(data, f"ISP1-{name}", x[name], 170, 1.1) + text(x[name], 290, op, 17, weight=700) + text(x[name], 314, ev, 15, soft)
    body += text(740, 350, "Top label first. This path is installed as an alternate and has not carried test traffic.", 16, soft)
    return svg(1480, 390, "Label stack on the alternate path to ISP1-ASBR1",
               "PE1 pushes 41. P3 swaps 41 for 45 and pushes LDP label 20 on top because it reaches P2 through P5. P5 pops 20 and P2 pops 45.", defs, body)


def bgp_figures(data, defs, bgp):
    return {"bgp-lu-hierarchy.svg": bgp_hierarchy(data, defs, bgp), "bgp-lu-prefix.svg": bgp_prefix(data, defs, bgp),
            "bgp-lu-alternate.svg": bgp_alternate(data, defs, bgp)}


def check(raw, data, files):
    problems = []
    if len(data["nodes"]) != 36 or len(data["links"]) != 50:
        problems.append(f"expected 36 nodes and 50 links, got {len(data['nodes'])} and {len(data['links'])}")
    nni = {tuple(sorted((x["a"], x["b"]))) for x in data["links"] if x["role"] == "NNI"}
    if nni != NNI:
        problems.append(f"unexpected NNIs: {sorted(nni)}")
    igp = Counter(INSTANCE[link["role"]] for link in igp_links(data))
    if igp != {"EDGE-1": 4, "BACKBONE": 10, "EDGE-2": 2}:
        problems.append(f"unexpected SAPPHIRE IGP links: {dict(igp)}")
    # Forbidden values come from the original itself, so none is written down here.
    secrets = {n["mgmt"][v].split("/")[0] for n in raw["nodes"].values() for v in ("ipv4", "ipv6")}
    secrets |= {v.split("/")[0].rstrip("0").rstrip(":") for v in raw["management"].values()}
    secrets |= {n["loopback"][v].split("/")[0] for n in raw["nodes"].values() if n["role"] == "MGMT" for v in ("ipv4", "ipv6")}
    secrets |= set(raw["images"].values())
    patterns = [r"trident", r"\bssh\b", r"192\.168\.", r"mgmt\.ip", r"[A-Za-z]:\\\\?Users", r"\w+@\w", r"password", r"localStorage"]
    for name, content in files.items():
        problems += [f"{name}: contains a management value" for s in secrets if s in content]
        problems += [f"{name}: matches {p}" for p in patterns if re.search(p, content, re.I)]
    if problems:
        sys.exit("ERROR: nothing written\n  " + "\n  ".join(sorted(set(problems))))


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    source = Path(sys.argv[1]).read_text(encoding="utf-8")
    raw, defs = constant(source, "D"), flat_symbols(constant(source, "DEFS"))
    data = sanitize(raw)
    bgp = json.loads((HERE / "bgp_lu.json").read_text(encoding="utf-8"))
    check_bgp(data, bgp)
    template = (HERE / "viewer.template.html").read_text(encoding="utf-8")
    dump = lambda value: json.dumps(value, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    files = {
        "viewer.html": template.replace("/*BGPCODE*/", (HERE / "viewer.bgp.js").read_text(encoding="utf-8"))
        .replace("/*BGPDATA*/", dump(bgp)).replace("/*DATA*/", dump(data)).replace("/*SYMBOLS*/", dump(defs)),
        "architecture.svg": architecture(data, defs.replace("</defs>", SERVER + "</defs>")),
        "intercarrier.svg": intercarrier(data, defs),
        "legend.svg": legend(data, defs.replace("</defs>", SERVER + "</defs>")),
        **isis_figures(data, defs),
        **bgp_figures(data, defs, bgp),
    }
    check(raw, data, files)
    OUT.mkdir(parents=True, exist_ok=True)
    for name, content in files.items():
        (OUT / name).write_text(content, encoding="utf-8", newline="\n")
        print(f"{name}: {len(content) / 1024:.0f} KB")
    print("36 nodes, 50 links, 4 NNIs")


if __name__ == "__main__":
    main()
