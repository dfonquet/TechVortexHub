---
title: Topology
description: Interactive topology, routers and links of EMERALD, AS65003.
hide:
  - toc
---

# EMERALD Topology { .mc-heading--emerald }

<p class="mc-subtitle">AS65003 · Segment Routing</p>

EMERALD has nine routers and the same core shape as GARNET. The view includes the two SAPPHIRE ASBRs at the far end of its NNIs.

<figure id="figure-01" class="mc-diagram" markdown="1">
<figcaption><small>Figure 01</small>EMERALD, AS65003</figcaption>
<iframe class="mc-atlas mc-atlas--emerald" src="../../../atlas/viewer.html?view=emerald&amp;embed" title="Interactive topology of EMERALD, AS65003" allowfullscreen loading="lazy"></iframe>
</figure>

Each link shows its IPv4 subnet, with the interface and last octet at both ends. Select a device or link for full addresses, including IPv6. The design behind this layout is in [Architecture](architecture.md).

## Routers

| Role | Cisco IOS XR | Juniper cRPD | Cisco IOS |
|---|---|---|---|
| P | ISP3-P1 | ISP3-P2, ISP3-P3 | – |
| PE | ISP3-PE2 | ISP3-PE1 | – |
| ASBR | ISP3-ASBR1 | ISP3-ASBR2 | – |
| CE | – | – | ISP3-CE1, ISP3-CE2 |

??? abstract "Link inventory: 12 internal and customer links, 2 NNIs"

    | Link | Side A | Side B | IPv4 | IPv6 | Role |
    |---|---|---|---|---|---|
    | L035 | ISP3-ASBR1 `Gi0/0/0/0` | ISP3-P1 `Gi0/0/0/0` | `10.141.30.70/31` | `fd42:141:30::46/127` | Edge |
    | L036 | ISP3-ASBR2 `eth1` | ISP3-P3 `eth1` | `10.141.30.72/31` | `fd42:141:30::48/127` | Edge |
    | L037 | ISP3-ASBR1 `Gi0/0/0/1` | ISP3-ASBR2 `eth2` | `10.141.30.74/31` | `fd42:141:30::4a/127` | Edge |
    | L038 | ISP3-P1 `Gi0/0/0/1` | ISP3-P2 `eth1` | `10.141.30.76/31` | `fd42:141:30::4c/127` | Core |
    | L039 | ISP3-P2 `eth2` | ISP3-P3 `eth2` | `10.141.30.78/31` | `fd42:141:30::4e/127` | Core |
    | L040 | ISP3-P1 `Gi0/0/0/2` | ISP3-P3 `eth3` | `10.141.30.80/31` | `fd42:141:30::50/127` | Core |
    | L041 | ISP3-PE1 `eth1` | ISP3-P1 `Gi0/0/0/3` | `10.141.30.82/31` | `fd42:141:30::52/127` | Access |
    | L042 | ISP3-PE1 `eth2` | ISP3-P2 `eth3` | `10.141.30.84/31` | `fd42:141:30::54/127` | Access |
    | L043 | ISP3-PE2 `Gi0/0/0/0` | ISP3-P3 `eth4` | `10.141.30.86/31` | `fd42:141:30::56/127` | Access |
    | L044 | ISP3-PE2 `Gi0/0/0/1` | ISP3-P2 `eth4` | `10.141.30.88/31` | `fd42:141:30::58/127` | Access |
    | L045 | ISP3-CE1 `Et0/1` | ISP3-PE1 `eth3` | `10.141.60.90/31` | `fd42:141:60::5a/127` | UNI |
    | L046 | ISP3-CE2 `Et0/1` | ISP3-PE2 `Gi0/0/0/2` | `10.141.60.92/31` | `fd42:141:60::5c/127` | UNI |
    | L049 | ISP1-ASBR1 `Gi0/0/0/2` | ISP3-ASBR1 `Gi0/0/0/2` | `10.141.80.98/31` | `fd42:141:80::62/127` | NNI |
    | L050 | ISP1-ASBR2 `eth4` | ISP3-ASBR2 `eth3` | `10.141.80.100/31` | `fd42:141:80::64/127` | NNI |
