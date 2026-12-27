---
title: IS-IS Verification
description: Adjacency, database, routing and forwarding checks for each IS-IS domain in SAPPHIRE.
---

# IS-IS Verification { .mc-heading--sapphire }

<p class="mc-subtitle">SAPPHIRE · AS65001</p>

I checked each domain on its own, because each one has its own database. All pings use the loopback as source: the reply only arrives if the far end also has a route back to that loopback.

The round-trip times are from containers on one virtual machine. They show that forwarding works and say nothing about hardware performance.

## Commands

| What I want to know | Cisco IOS XR | Juniper cRPD |
|---|---|---|
| Neighbors and topologies | `show isis instance EDGE-1 neighbors detail` | `show isis adjacency igp-instance EDGE-1 detail` |
| Which LSPs are in the database | `show isis instance EDGE-1 database` | `show isis database igp-instance EDGE-1` |
| What each router advertises | `show isis instance EDGE-1 database detail` | `show isis database igp-instance EDGE-1 detail` |
| Interfaces in the instance | `show isis instance EDGE-1 interface` | `show isis interface igp-instance EDGE-1` |
| Instance settings | `show isis instance EDGE-1` | `show isis overview igp-instance EDGE-1` |
| IPv4 routes from IS-IS | `show route ipv4 isis` | `show route protocol isis table inet.0` |
| IPv6 routes from IS-IS | `show route ipv6 isis` | `show route protocol isis table inet6.0` |

The interface and instance commands, and the detailed database on cRPD, are not in the captures yet. Juniper documents `igp-instance` for the overview and database commands. The reference pages for `show isis adjacency` and `show isis interface` do not list it, although the first one works in this release.

How I read them:

- **Neighbors.** `Up` is not enough. `Topologies` must list both families. The uptime or last transition tells me if the adjacency came up after my last change.
- **Database.** Every router in the domain should appear with at least fragment 0. A router can originate more fragments, and a broadcast link adds a pseudonode LSP, so the LSP count is not always the router count. Here all links are point-to-point and every router fits in one fragment, so the two numbers match.
- **Attributes on cRPD.** `L1 L2` next to an LSP does not mean that Level 1 is running. Juniper lists `L1`, `L2`, `Overload` and `Attached` as attributes of the LSP. They come from its flags, and the IS Type field in ISO 10589 has only two valid values: 1 for a Level 1 router and 3, with both bits set, for a Level 2 router. The adjacency level and the empty Level 1 database confirm how the instance runs.
- **Routes.** The numbers in brackets on IOS XR are administrative distance and metric, `[115/560]`. cRPD shows its preference for Level 2 internal routes, 18, and the metric separately.

## BACKBONE

<figure id="figure-15" class="mc-shot" markdown="1">
<figcaption><small>Figure 15</small>BACKBONE database on ISP1-P5</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![IS-IS database of instance BACKBONE on ISP1-P5 with seven Level 2 LSPs and no Level 1 LSPs.](../../../assets/figures/sapphire-isis/p5-crpd-backbone-lsdb.png){ loading=lazy }](../../../assets/figures/sapphire-isis/p5-crpd-backbone-lsdb.png){ .mc-zoom }
</div>
</figure>

There are seven Level 2 LSPs: the five P routers and both route reflectors. Level 1 is empty. No PE or ASBR appears, so flooding stops at the boundary routers as intended.

ISP1-P5 has no direct link to ISP1-RR1 or ISP1-RR2. Their LSPs reached it through other P routers, so flooding works across the core.

| BACKBONE check | Expected | Evidence |
|---|---|---|
| Routers in the Level 2 database | 7 | [Figure 15](#figure-15) |
| Route reflector adjacencies | 2 | [Figure 09](implementation.md#figure-09) and [Figure 10](implementation.md#figure-10) |
| Reachability to the route reflectors | IPv4 and IPv6 | [Figure 16](#figure-16) |
| Core adjacencies | 8 links | Recorded as up in my notes. Output pending |
| IPv4 and IPv6 routing tables | Loopbacks and links of the domain | Output pending |

The database does not replace the adjacency check, because seven LSPs would still arrive with one core link down.

## Route reflectors

Both attachment adjacencies are up with both topologies. See [Figure 09](implementation.md#figure-09) for ISP1-RR1 to ISP1-P1, with an uptime of 00:33:53, and [Figure 10](implementation.md#figure-10) for ISP1-RR2 to ISP1-P2, with its last transition 00:31:47 before the capture.

I tested from ISP1-P5, which is two hops from each.

<figure id="figure-16" class="mc-shot" markdown="1">
<figcaption><small>Figure 16</small>Ping from ISP1-P5 to both route reflectors</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Four ping tests from ISP1-P5 to the IPv4 and IPv6 loopbacks of ISP1-RR1 and ISP1-RR2.](../../../assets/figures/sapphire-isis/p5-crpd-ping-route-reflectors.png){ loading=lazy }](../../../assets/figures/sapphire-isis/p5-crpd-ping-route-reflectors.png){ .mc-zoom }
</div>
</figure>

| Destination | Address | Received | RTT min/avg/max (ms) |
|---|---|---|---|
| ISP1-RR1 | `10.140.10.91` | 5 of 5 | 2.745 / 3.043 / 3.683 |
| ISP1-RR1 | `fd42:140:10::5b` | 5 of 5 | 2.795 / 3.414 / 4.229 |
| ISP1-RR2 | `10.140.10.92` | 5 of 5 | 0.085 / 0.101 / 0.115 |
| ISP1-RR2 | `fd42:140:10::5c` | 5 of 5 | 0.091 / 0.157 / 0.384 |

The replies arrived with a TTL of 254 from ISP1-RR1 in IPv4 and 63 in the other three. That is consistent with one router in between if the initial values were 255 and 64, but it depends on the platform and does not identify the path.

## EDGE-1

### ISP1-PE1

<figure id="figure-17" class="mc-shot" markdown="1">
<figcaption><small>Figure 17</small>EDGE-1 on ISP1-PE1: inherited configuration, adjacencies and database</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Inherited IS-IS configuration, two adjacencies and four Level 2 LSPs on ISP1-PE1.](../../../assets/figures/sapphire-isis/pe1-crpd-edge1-config-adjacency-lsdb.png){ loading=lazy }](../../../assets/figures/sapphire-isis/pe1-crpd-edge1-config-adjacency-lsdb.png){ .mc-zoom }
</div>
</figure>

ISP1-P1 is up on `eth1` and ISP1-P3 on `eth2`, both with `Unicast` and `IPV6-Unicast`. Each has a single transition, 00:12:39 before the capture. That is when both adjacencies recovered after the [migration to EDGE-1](troubleshooting.md#case-4-group-inheritance-after-migrating-pe1).

### ISP1-PE2

<figure id="figure-18" class="mc-shot" markdown="1">
<figcaption><small>Figure 18</small>EDGE-1 on ISP1-PE2: configuration, neighbors and database</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![IS-IS configuration, two neighbors and four Level 2 LSPs on ISP1-PE2.](../../../assets/figures/sapphire-isis/pe2-iosxr-edge1-config-neighbors-lsdb.png){ loading=lazy }](../../../assets/figures/sapphire-isis/pe2-iosxr-edge1-config-neighbors-lsdb.png){ .mc-zoom }
</div>
</figure>

Both neighbors are up. The area addresses are different, `49.0001.0010` for ISP1-P1 and `49.0001` for ISP1-P3, and neither affects the Level 2 adjacency.

### The same database on three routers

| LSP | Sequence | Checksum |
|---|---|---|
| ISP1-PE1 | `0x10` | `0x9e2d` |
| ISP1-P3 | `0x7` | `0x2ecc` |
| ISP1-PE2 | `0x8` | `0x1be4` |
| ISP1-P1 | `0x14` | `0xb5a0` |

The values are identical on ISP1-P1 ([Figure 11](multi-topology.md#figure-11) and [Figure 12](multi-topology.md#figure-12)), ISP1-PE1 and ISP1-PE2, across both vendors and several minutes. The three routers held the same version of these four LSPs, and none of them was reissued in that interval.

### Forwarding

<figure id="figure-19" class="mc-shot" markdown="1">
<figcaption><small>Figure 19</small>IPv4 ping from ISP1-PE1 to the EDGE-1 loopbacks</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Three IPv4 ping tests from ISP1-PE1 with source 10.140.10.11.](../../../assets/figures/sapphire-isis/pe1-crpd-edge1-ping-ipv4.png){ loading=lazy }](../../../assets/figures/sapphire-isis/pe1-crpd-edge1-ping-ipv4.png){ .mc-zoom }
</div>
</figure>

<figure id="figure-20" class="mc-shot" markdown="1">
<figcaption><small>Figure 20</small>IPv6 ping from ISP1-PE1 to the EDGE-1 loopbacks</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Three IPv6 ping tests from ISP1-PE1 with source fd42:140:10::b.](../../../assets/figures/sapphire-isis/pe1-crpd-edge1-ping-ipv6.png){ loading=lazy }](../../../assets/figures/sapphire-isis/pe1-crpd-edge1-ping-ipv6.png){ .mc-zoom }
</div>
</figure>

| Destination | Address | Received | RTT min/avg/max (ms) |
|---|---|---|---|
| ISP1-P1 | `10.140.10.21` | 5 of 5 | 1.204 / 1.393 / 1.735 |
| ISP1-P3 | `10.140.10.23` | 5 of 5 | 0.083 / 0.100 / 0.129 |
| ISP1-PE2 | `10.140.10.12` | 5 of 5 | 2.265 / 2.717 / 3.659 |
| ISP1-P1 | `fd42:140:10::15` | 5 of 5 | 1.297 / 1.550 / 1.927 |
| ISP1-P3 | `fd42:140:10::17` | 5 of 5 | 0.076 / 0.104 / 0.198 |
| ISP1-PE2 | `fd42:140:10::c` | 5 of 5 | 3.211 / 3.385 / 3.893 |

The six tests sent 30 packets and received 30 replies. Replies from ISP1-PE2 had a TTL one lower than those from ISP1-P1, 254 against 255 in IPv4 and 63 against 64 in IPv6. Both are IOS XR, so this is consistent with one more hop. The traceroute is what shows the path.

IPv4 and IPv6 use different P routers. See [One Destination, Two Paths](multi-topology.md#one-destination-two-paths).

## EDGE-2

### ISP1-ASBR1

<figure id="figure-21" class="mc-shot" markdown="1">
<figcaption><small>Figure 21</small>EDGE-2 on ISP1-ASBR1: configuration, neighbor, database and routes</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![IS-IS configuration, neighbor ISP1-P2, two LSPs and the IPv4 and IPv6 IS-IS routes on ISP1-ASBR1.](../../../assets/figures/sapphire-isis/asbr1-iosxr-edge2-config-neighbor-routes.png){ loading=lazy }](../../../assets/figures/sapphire-isis/asbr1-iosxr-edge2-config-neighbor-routes.png){ .mc-zoom }
</div>
</figure>

The database has two LSPs, ISP1-P2 and ISP1-ASBR1, and there is one route per family: the loopback of ISP1-P2. That is all this segment should contain.

The metrics confirm what the EDGE-1 LSPs showed:

| Family | Metric in the route | How it adds up |
|---|---|---|
| IPv4 | 16777394 | 16777214 for the link + 180 for the loopback |
| IPv6 | 560 | 280 for the link + 280 for the loopback |

### ISP1-ASBR2

<figure id="figure-22" class="mc-shot" markdown="1">
<figcaption><small>Figure 22</small>EDGE-2 on ISP1-ASBR2 after its migration</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![IS-IS configuration, adjacency with ISP1-P4, two LSPs, IS-IS routes and two ping tests on ISP1-ASBR2.](../../../assets/figures/sapphire-isis/asbr2-crpd-edge2-config-routes-ping.png){ loading=lazy }](../../../assets/figures/sapphire-isis/asbr2-crpd-edge2-config-routes-ping.png){ .mc-zoom }
</div>
</figure>

I took this capture after moving the router from BACKBONE to EDGE-2. The adjacency with ISP1-P4 has both topologies, Level 1 is empty, and Level 2 has two LSPs. ISP1-ASBR1 is not there, which confirms that EDGE-2 is two separate segments.

| Family | Metric in the route | How it adds up |
|---|---|---|
| IPv4 | 16777394 | 16777214 for the link + 180 for the loopback |
| IPv6 | 16777494 | 16777214 for the link + 280 for the loopback |

On cRPD the IPv6 link also has the maximum metric, unlike ISP1-ASBR1.

| Destination | Address | Received | RTT min/avg/max (ms) |
|---|---|---|---|
| ISP1-P4 | `10.140.10.24` | 5 of 5 | 1.236 / 1.378 / 1.479 |
| ISP1-P4 | `fd42:140:10::18` | 5 of 5 | 1.194 / 2.090 / 4.484 |

Forwarding after the migration works in both families. ISP1-P4 is the only other router in this segment, so there is nothing else to reach yet.

## What these tests do not cover

- **Convergence.** I have not failed a link or measured detection and recovery in either family.
- **Equal-cost paths.** The LSDB gives two equal IPv4 paths from ISP1-PE1 to ISP1-PE2, which is not evidence of ECMP in the RIB, in the FIB or in forwarding.
- **Reachability between domains.** There is none, by design, until BGP Labeled Unicast is in place. The [BGP Labeled Unicast chapter](../bgp-lu/index.md) covers it now.
- **LDP.** The metrics on this page belong to a network without LDP and will change when it synchronizes. LDP came up on December 26, 2026, and the new metrics match the [prediction](multi-topology.md#what-happens-after-ldp).
