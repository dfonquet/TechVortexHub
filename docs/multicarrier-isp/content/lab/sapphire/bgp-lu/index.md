---
title: BGP Labeled Unicast
description: Design of Unified MPLS and hierarchical BGP Labeled Unicast in SAPPHIRE, AS65001.
---

# BGP Labeled Unicast { .mc-heading--sapphire }

<p class="mc-subtitle">Unified MPLS Design</p>

The [IS-IS chapter](../isis/index.md) ends with three domains that cannot reach each other. This chapter joins them. LDP carries labels inside each domain, and BGP Labeled Unicast (BGP-LU) carries labeled loopbacks from one domain to the next. I built it on December 26, 2026, on Cisco IOS XRd 24.2.11 and Juniper cRPD 26.2R1.7, and the captures are from that day.

ISP1-PE1 and ISP1-PE2 now reach both ASBRs over labeled paths. No IS-IS instance learned a route from another one.

| Page | What it covers |
|---|---|
| This page | Why Unified MPLS, domains, roles and design rules |
| [BGP Topology](topology.md) | Interactive sessions, prefix propagation and labels |
| [Configuration Strategy](configuration-strategy.md) | Groups, inheritance and policies on both vendors |
| [Cisco IOS XR](ios-xr.md) and [Juniper cRPD](crpd.md) | The configuration in use, line by line |
| [Route Reflection](route-reflection.md) | Two levels of reflection, Cluster IDs and next hops |
| [Label Distribution](label-distribution.md) | One prefix followed from its origin to a PE |
| [Routing & Forwarding](forwarding.md) | From BGP path to forwarding entry on each platform |
| [Verification](verification.md) | Sessions, paths and connectivity |
| [Troubleshooting](troubleshooting.md) | Five problems and what I learned from them |
| [Command Reference](commands.md) | What to run, what to read and what it means |
| [References](references.md) | Standards and vendor documentation |

## The problem Unified MPLS solves

An MPLS service needs one thing from the transport: a labeled path to the loopback of the remote PE. In a single-domain network, the IGP carries that /32 and LDP assigns a label to it. The price is that every router in the network holds every loopback, and every router runs SPF when a link flaps anywhere.

Summarization does not fix it. An LDP label is bound to a prefix, so if the /32 disappears behind a summary, the end-to-end LSP breaks at the summarizing router.

Unified MPLS splits the job in two:

- **The IGP and LDP stay local.** They only reach the routers of their own domain, including its boundary routers.
- **BGP carries the remote loopbacks**, each with a label. BGP already handles large numbers of routes, has policy, and only sends updates when a path changes.

The PE then uses two pieces of information: BGP says which boundary router leads to the remote loopback and which label it expects, and the IGP and LDP say how to get to that boundary router.

## Architecture

<figure id="figure-01" class="mc-diagram" markdown="1">
<figcaption><small>Figure 01</small>BGP-LU sessions over the three IGP domains</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![RR1 and RR2 peer with the five P routers. PE1 and PE2 peer with P1 and P3. ASBR1 peers with P2 and ASBR2 peers with P4.](../../../atlas/bgp-lu-hierarchy.svg)](../../../atlas/bgp-lu-hierarchy.svg){ .mc-zoom }
</div>
</figure>

| Domain | Routers | IGP | Transport labels |
|---|---|---|---|
| EDGE-1 | PE1, PE2, P1, P3 | IS-IS Level 2, IPv4 and IPv6 topologies | LDP |
| BACKBONE | P1, P2, P3, P4, P5, and both RRs | IS-IS Level 2, IPv4 and IPv6 topologies | LDP between the P routers |
| EDGE-2 | P2 and ASBR1, P4 and ASBR2 | IS-IS Level 2, IPv4 and IPv6 topologies | LDP |

P1, P2, P3 and P4 are aggregation routers: each runs two IS-IS instances and belongs to two domains. In BGP they have two roles as well. They are clients of the backbone route reflectors, and route reflectors for the edge routers behind them.

BGP-LU is IPv4 only here (AFI 1, SAFI 4). IS-IS carries IPv6, but there is no labeled IPv6 transport.

## Design decisions

**No redistribution between domains.** The IS-IS instances do not leak into each other, and nothing from BGP goes back into IS-IS. A remote loopback is a BGP route on the PE and nothing else. If I had redistributed those /32s into the IGP, the domains would be separate only in name.

**Next-hop-self on the aggregation routers.** This is what makes the hierarchy work. ISP1-PE1 has no route to ISP1-P2, so a path with that next hop would be unusable. When ISP1-P1 advertises the prefix with itself as next hop, the PE only needs to reach ISP1-P1, which is in its own domain. Changing the next hop also forces a new label, because the packet will now arrive at ISP1-P1 and it has to recognize it ([RFC 8277, section 3.2.2](https://www.rfc-editor.org/rfc/rfc8277#section-3.2.2)). Each aggregation router ends one labeled segment and starts the next.

**Next hop unchanged on the route reflectors.** RR1 and RR2 are not in the forwarding path. If either of them set itself as next hop, traffic would be pulled toward a router with a single link and no LDP.

**Two aggregation routers for the PEs.** Each PE peers with ISP1-P1 and ISP1-P3 and receives two paths to each ASBR. The ASBRs have one uplink and one BGP session each. That is a limit of the physical topology.

**The same roles on both vendors.** The PE, RR and ASBR pairs, and each pair of aggregation routers, have one Cisco and one Juniper router. Every type of session can be checked in both directions between vendors.

## Failure domains

| Event | Who recalculates | Who sees a BGP change |
|---|---|---|
| A link inside EDGE-1 fails | The four EDGE-1 routers | Nobody, while P1 and P3 stay reachable from the PEs |
| A backbone link fails | The seven BACKBONE routers | Nobody, while the BGP next hops stay reachable |
| An aggregation router fails | Both of its domains | The routers that used it as next hop |

This is the behavior I expect from the design. I have not failed any link or router yet, and I have no convergence measurements.

## What this layer does not do

BGP-LU builds transport, not services. There is no L3VPN or L2VPN on top of it yet, and the NNIs to the other operators do not carry MPLS. A service label would sit under the labels described in this chapter, and the core would never look at it.

The current state and the pending work are at the end of [Verification](verification.md#findings-and-current-limits).
