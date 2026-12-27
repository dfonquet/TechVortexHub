---
title: BGP Topology
description: Interactive BGP Labeled Unicast sessions, IGP domains, prefix propagation and labels in SAPPHIRE.
hide:
  - toc
---

# BGP-LU Topology { .mc-heading--sapphire }

<p class="mc-subtitle">SAPPHIRE · AS65001</p>

The solid gray lines are physical links. Everything dashed or dotted is a logical relationship. The orange arrows follow one prefix through BGP, in the direction of the advertisement.

<figure id="figure-02" class="mc-diagram" markdown="1">
<figcaption><small>Figure 02</small>BGP-LU sessions, domains and prefix explorer</figcaption>
<iframe class="mc-atlas mc-atlas--bgp" src="../../../../atlas/viewer.html?view=bgp&amp;embed" title="Interactive BGP Labeled Unicast topology of SAPPHIRE, AS65001" allowfullscreen loading="lazy"></iframe>
</figure>

- **Layers.** Each protocol and each group of BGP sessions can be shown alone.
- **Prefix explorer.** Choose a loopback, a router that sees it and one of its paths. The panel shows the attributes from the capture and where they come from.
- **Data plane path.** Turn it on to compare the packet with the advertisement. They travel in opposite directions, and the packet never crosses a route reflector.
- **Routers and sessions.** Select one for its role, Cluster ID, neighbors and commands. Drag a router to move it.

ISP1-P1, P2, P3 and P4 sit on the border between two domains because they belong to both.

The labels are the ones the routers had during the captures. A router can assign a different value after a restart or a session reset. The panel says whether a value was captured, derived from other captured values, or taken from my notes.

## Sessions

| Group | Sessions | Reflector side | Client side |
|---|---|---|---|
| RR1 | 5 | ISP1-RR1 | ISP1-P1, P2, P3, P4, P5 |
| RR2 | 5 | ISP1-RR2 | ISP1-P1, P2, P3, P4, P5 |
| EDGE-1 | 4 | ISP1-P1 and ISP1-P3 | ISP1-PE1 and ISP1-PE2 |
| EDGE-2 | 2 | ISP1-P2 for ASBR1, ISP1-P4 for ASBR2 | ISP1-ASBR1 and ISP1-ASBR2 |

That makes 16 iBGP sessions, all between loopbacks. RR1 and RR2 do not peer with each other, and ISP1-P5 has no BGP clients. [Route Reflection](route-reflection.md) explains why.
