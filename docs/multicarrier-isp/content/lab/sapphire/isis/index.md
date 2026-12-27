---
title: IS-IS Multi-Topology
description: Design of the dual-stack, multi-instance IS-IS underlay in SAPPHIRE, AS65001.
---

# IS-IS Multi-Topology { .mc-heading--sapphire }

<p class="mc-subtitle">Design, Implementation and Validation</p>

This chapter covers the first protocol I brought up in SAPPHIRE: a dual-stack IS-IS underlay on Cisco IOS XR and Juniper cRPD. I did the work on December 25, 2026. The router clocks run in UTC, so the captures show December 26.

The captures show the network before LDP and BGP Labeled Unicast. This IGP does not provide reachability from one edge of SAPPHIRE to the other, and that is part of the design. The [BGP Labeled Unicast chapter](../bgp-lu/index.md) adds it on top.

| Page | What it covers |
|---|---|
| This page | Goals, domains, instances, NETs and metrics |
| [Implementation](implementation.md) | Configuration groups, instances and route reflectors on both vendors |
| [Multi-Topology](multi-topology.md) | How MT IS-IS works, read from the captured LSPs |
| [Verification](verification.md) | Adjacencies, databases, routes and forwarding, domain by domain |
| [Troubleshooting](troubleshooting.md) | Six problems I ran into and how I fixed them |

## What I wanted from the IGP

The IGP in a Unified MPLS network has a small job: carry loopbacks and transport links, and only inside its own domain. Customer routes never enter it. I set these goals:

- Every router reaches the loopbacks of its own domain over IPv4 and IPv6.
- IPv4 and IPv6 have independent topologies, so a missing or broken IPv6 link does not black-hole IPv6 traffic that follows IPv4 paths.
- A change at the edge does not trigger flooding or SPF in the core.
- Both vendors follow the same model, even when the syntax and defaults differ.

## Domains

SAPPHIRE has 11 IGP routers and 16 physical IGP links. I split them into three domains, each running as separate IS-IS instances. The CE routers and the NNIs stay out of the IGP.

<figure id="figure-01" class="mc-diagram" markdown="1">
<figcaption><small>Figure 01</small>IS-IS domains in SAPPHIRE</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![EDGE-1 on the left joins PE1, PE2, P1 and P3. BACKBONE in the center joins the five P routers and both route reflectors. EDGE-2 on the right is two separate segments, P2 to ASBR1 and P4 to ASBR2.](../../../atlas/isis-domains.svg)](../../../atlas/isis-domains.svg){ .mc-zoom }
</div>
</figure>

| Router | Platform | IS-IS instance |
|---|---|---|
| ISP1-PE1 | Juniper cRPD | EDGE-1 |
| ISP1-PE2 | Cisco IOS XR | EDGE-1 |
| ISP1-P1 | Cisco IOS XR | EDGE-1, BACKBONE |
| ISP1-P2 | Juniper cRPD | BACKBONE, EDGE-2 |
| ISP1-P3 | Juniper cRPD | EDGE-1, BACKBONE |
| ISP1-P4 | Cisco IOS XR | BACKBONE, EDGE-2 |
| ISP1-P5 | Juniper cRPD | BACKBONE |
| ISP1-ASBR1 | Cisco IOS XR | EDGE-2 |
| ISP1-ASBR2 | Juniper cRPD | EDGE-2 |
| ISP1-RR1 | Cisco IOS XR | RR |
| ISP1-RR2 | Juniper cRPD | RR |

### BACKBONE

BACKBONE has the eight core links and the two route reflector links. ISP1-P5 connects to the other four P routers. Each route reflector hangs off a single P router and is not a transit node.

<figure id="figure-02" class="mc-diagram" markdown="1">
<figcaption><small>Figure 02</small>BACKBONE links, interfaces and subnets</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![P1, P2, P4 and P3 form a square with P5 in the center. RR1 attaches to P1 and RR2 attaches to P2.](../../../atlas/isis-backbone.svg)](../../../atlas/isis-backbone.svg){ .mc-zoom }
</div>
</figure>

### EDGE-1

EDGE-1 is a ring of four links. Each PE connects to ISP1-P1 and ISP1-P3. The direct link between those two P routers, L007, belongs to BACKBONE, so EDGE-1 cannot use it.

<figure id="figure-03" class="mc-diagram" markdown="1">
<figcaption><small>Figure 03</small>EDGE-1 links, interfaces and subnets</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![PE1 and PE2 each connect to P1 and P3.](../../../atlas/isis-edge1.svg)](../../../atlas/isis-edge1.svg){ .mc-zoom }
</div>
</figure>

### EDGE-2

EDGE-2 is one name for two separate flooding segments. ISP1-ASBR1 only connects to ISP1-P2, and ISP1-ASBR2 only connects to ISP1-P4. There is no EDGE-2 link between the two pairs, so each segment has its own database, with one LSP from each of its two routers.

<figure id="figure-04" class="mc-diagram" markdown="1">
<figcaption><small>Figure 04</small>EDGE-2 links, interfaces and subnets</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Two segments with no link between them: P2 to ASBR1 and P4 to ASBR2.](../../../atlas/isis-edge2.svg)](../../../atlas/isis-edge2.svg){ .mc-zoom }
</div>
</figure>

## Why separate instances

I could have used one IS-IS level for the whole operator, or Level 1 at the edge and Level 2 in the core. I chose Level 2-only instances for three reasons:

- **Isolation.** Each instance has its own LSDB, flooding and SPF. A flap between ISP1-PE1 and ISP1-P1 never reaches ISP1-P5.
- **No implicit leaking.** With L1/L2 routers, Level 1 prefixes go up to Level 2 by default and the attached bit draws a default route back. With separate instances, nothing crosses the boundary unless I configure it.
- **One adjacency type.** Everything is Level 2. There are no L1/L2 combinations to troubleshoot.

The cost is that nothing crosses the boundary. ISP1-PE1 has no IS-IS route to ISP1-P5 or to an ASBR.

ISP1-P1, ISP1-P2, ISP1-P3 and ISP1-P4 are the boundaries. Each one runs two instances and takes part in two independent databases. An interface belongs to only one instance, and the loopback is passive in both. That way the same router is reachable at the same address from either side.

### Terms that are easy to mix up

| Term | Meaning here |
|---|---|
| Instance name | A local label for an IS-IS process, such as `EDGE-1`. It is not sent to the neighbor and does not have to match |
| Flooding domain | The routers that exchange LSPs with each other. The links define it, not the name |
| LSDB | The LSPs of one instance. ISP1-P1 has two, and they do not share content |
| Area address | The first part of the NET. Level 1 adjacencies need a common area. Level 2 adjacencies do not |
| System ID | The six bytes that identify the router. It must be unique in a flooding domain |
| Routing instance | A Junos routing table context, similar to a VRF. All these IS-IS instances run in `master` |
| MT ID | A topology inside one IS-IS instance: 0 for IPv4 and 2 for IPv6 |

The route reflectors prove the first point. ISP1-RR1 and ISP1-RR2 call their process `RR`, their neighbors call theirs `BACKBONE`, and the adjacencies are up. See [Figure 09](implementation.md#figure-09) and [Figure 10](implementation.md#figure-10).

These instances are also not the Multi-Instance extension of [RFC 8202](https://www.rfc-editor.org/rfc/rfc8202), which adds an instance identifier to the PDUs so that several instances can share a circuit. I did not configure an instance ID, and I do not need one because each link carries a single instance.

## NET addressing

Each boundary router uses the same NET, IPv4 loopback and IPv6 loopback in both instances. The system IDs never meet, because the two databases are separate.

| Router | Platform | Area | System ID |
|---|---|---|---|
| ISP1-PE1 | cRPD | `49.0001` | `0101.4001.0011` |
| ISP1-P3 | cRPD | `49.0001` | `0101.4001.0023` |
| ISP1-ASBR2 | cRPD | `49.0001` | `0101.4001.0032` |
| ISP1-PE2 | IOS XR | `49.0001.0010` | `0140.0010.0012` |
| ISP1-P1 | IOS XR | `49.0001.0010` | `0140.0010.0021` |
| ISP1-ASBR1 | IOS XR | `49.0001.0010` | `0140.0010.0031` |
| ISP1-RR1 | IOS XR | `49.0001.0001` | `0000.0100.0091` |
| ISP1-RR2 | cRPD | `49.0001.0001` | `0000.0100.0092` |

A NET is read from the right: one byte for the selector, six for the system ID, and the rest is the area. On the cRPD transport routers the system ID is the IPv4 loopback written as twelve digits: `10.140.10.23` becomes `010.140.010.023` and then `0101.4001.0023`. The IOS XR NETs write each octet as its own group. That makes four groups, and the first one becomes part of the area.

The result is three area addresses in one Level 2 network. I am keeping them on purpose for now. They do not affect these adjacencies: ISP1-ASBR1 is in `49.0001.0010`, ISP1-P2 is in `49.0001`, and they are neighbors ([Figure 21](verification.md#figure-21)). A Level 1 adjacency between them would not form.

The table covers the routers whose NET appears in a capture.

## Metrics

The plan gives IPv6 a higher cost than IPv4, so the two are easy to tell apart in any output. The route reflectors get higher values because they are not transit nodes.

| Interface | Family | Planned | Configured on IOS XR | Configured on cRPD |
|---|---|---|---|---|
| Transport link | IPv4 | 180 | **280** | 180 |
| Transport link | IPv6 | 280 | 280 | 280 |
| Transport loopback | IPv4 | 180 | 180 | 180 |
| Transport loopback | IPv6 | 280 | 280 | 280 |
| Route reflector link and loopback | IPv4 | 200 | 200 | 200 |
| Route reflector link and loopback | IPv6 | 400 | 400 | 400 |

The IPv4 transport metric does not match the plan on IOS XR. The value comes from the configuration group itself ([Figure 05](implementation.md#figure-05)), and the LSPs of ISP1-P1 and ISP1-PE2 advertise it. I have left it as it is until I review metric consistency. [Multi-Topology](multi-topology.md#what-happens-after-ldp) works out what it would change.

## Where Unified MPLS comes in

Separate domains need something to join them. I use BGP Labeled Unicast ([RFC 8277](https://www.rfc-editor.org/rfc/rfc8277)), which binds an MPLS label to a loopback prefix and carries both in BGP. The boundary P routers set themselves as next hop, and the IGP and LDP in each domain only have to reach the next boundary. A PE can then build a labeled path to a remote ASBR without that ASBR ever appearing in EDGE-1.

This chapter shows the layer below it. The design and the results are in [BGP Labeled Unicast](../bgp-lu/index.md).

## Results and Pending Work

The IS-IS control plane is up for IPv4 and IPv6. I verified forwarding in both families in three places:

- [From ISP1-PE1](verification.md#figure-19) to the other routers in EDGE-1.
- [From ISP1-P5](verification.md#figure-16) to both route reflectors.
- [From ISP1-ASBR2](verification.md#figure-22) to ISP1-P4, after the migration to EDGE-2.

This work is still pending:

- Metric consistency review, starting with IPv4 on the IOS XR transport links.
- LDP synchronization on the ISP1-P1 link to ISP1-RR1, which will never have LDP. See [Case 3](../bgp-lu/troubleshooting.md#case-3-ldp-synchronization-on-links-without-ldp).
- Prefix suppression.
- BFD and resiliency.
- Controlled failure tests, with IPv4 and IPv6 convergence measured separately.
- Customer VPN services.

Platform versions come from the lab inventory: Cisco IOS XRd 24.2.11 and Juniper cRPD 26.2R1.7.

## References

| Document | Subject |
|---|---|
| [RFC 1195](https://www.rfc-editor.org/rfc/rfc1195) | Integrated IS-IS |
| [RFC 5120](https://www.rfc-editor.org/rfc/rfc5120) | Multi-Topology IS-IS |
| [RFC 5305](https://www.rfc-editor.org/rfc/rfc5305) | Extended IS and IP reachability, wide metrics |
| [RFC 5308](https://www.rfc-editor.org/rfc/rfc5308) | IPv6 in IS-IS |
| [RFC 5443](https://www.rfc-editor.org/rfc/rfc5443) | LDP IGP synchronization |
| [RFC 8202](https://www.rfc-editor.org/rfc/rfc8202) | IS-IS Multi-Instance |
| [Cisco: Implementing IS-IS, IOS XR 24.x](https://www.cisco.com/c/en/us/td/docs/iosxr/ncs560/routing/24xx/b-routing-cg-24xx-ncs560/implementing-is-is.html) | IOS XR configuration. Written for NCS 560 |
| [Cisco: Flexible CLI, IOS XR 24.x](https://www.cisco.com/c/en/us/td/docs/iosxr/ncs5500/sysman/24xx/configuration/guide/b-system-management-cg-ncs5500-24xx/configuring-flex-cli.html) | IOS XR configuration groups. Written for NCS 5500 |
| [Juniper: isis-instance](https://www.juniper.net/documentation/us/en/software/junos/cli-reference/topics/ref/statement/isis-instance.html) | Multiple IS-IS instances |
| [Juniper: topologies](https://www.juniper.net/documentation/us/en/software/junos/cli-reference/topics/ref/statement/topologies-edit-protocols-isis.html) | Enabling the IPv6 unicast topology |
| [Juniper: LDP-IGP synchronization](https://www.juniper.net/documentation/us/en/software/junos/is-is/topics/concept/ldp-igp-synchronization.html) | Synchronization behavior in Junos |
| [Juniper: Configuration groups](https://www.juniper.net/documentation/us/en/software/junos/cli/topics/topic-map/configuration-groups-usage.html) | Groups, wildcards and inheritance |
