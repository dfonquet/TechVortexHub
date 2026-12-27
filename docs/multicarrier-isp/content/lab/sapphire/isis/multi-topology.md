---
title: IS-IS Multi-Topology in Detail
description: Multi-Topology IS-IS, its TLVs and metrics, read from LSPs captured in SAPPHIRE.
---

# IS-IS Multi-Topology in Detail { .mc-heading--sapphire }

<p class="mc-subtitle">SAPPHIRE · AS65001</p>

## Single topology and Multi-Topology

In single-topology IS-IS, IPv4 and IPv6 share one SPF. The router builds one tree from the IS neighbors and hangs both sets of prefixes on it. That works as long as every link carries both protocols. If one link has only IPv4, SPF can still choose it, and the IPv6 traffic sent there is lost.

Multi-Topology IS-IS ([RFC 5120](https://www.rfc-editor.org/rfc/rfc5120)) keeps one adjacency, one flooding process and one LSDB, but describes more than one graph inside it. Each topology has an MT ID, its own neighbor entries, its own metrics and its own SPF. In SAPPHIRE:

- **MT ID 0** is the standard topology and carries IPv4 unicast.
- **MT ID 2** carries IPv6 unicast.

On a point-to-point link, routers announce their topologies in the hellos. If the neighbor does not announce MT 2, the adjacency still forms because both share MT 0, but the router must not list that neighbor in MT 2 (RFC 5120, section 2.1). The adjacency looks healthy and IPv6 has no path. That is what I saw in [Case 1](troubleshooting.md#case-1-ipv6-routes-missing-on-ios-xr).

## The TLVs involved

IOS XR prints the name of each element, not its TLV number. The third column is how I match them. TLV 236 is in the table as background: I do not see it in these captures.

| TLV | Name | In the capture |
|---|---|---|
| 22 | Extended IS Reachability | `IS-Extended` |
| 222 | MT Intermediate Systems | `MT (IPv6 Unicast) IS-Extended` |
| 135 | Extended IP Reachability | `IP-Extended` |
| 236 | IPv6 Reachability, single topology | Not present |
| 237 | MT Reachable IPv6 Prefixes | `MT (IPv6 Unicast) IPv6` |
| 229 | Multi-Topology | `MT: Standard (IPv4 Unicast)` and `MT: IPv6 Unicast` |

TLVs 22 and 135 come from [RFC 5305](https://www.rfc-editor.org/rfc/rfc5305), 236 from [RFC 5308](https://www.rfc-editor.org/rfc/rfc5308), and 222, 229 and 237 from RFC 5120. TLVs 222 and 237 reuse the format of 22 and 236 and add two bytes with the MT ID. The missing 236 is good news: IPv6 is entirely in its own topology.

IS reachability and prefix reachability answer different questions. TLVs 22 and 222 are the edges of the graph and feed SPF. TLVs 135 and 237 are the prefixes attached to each node. A link has a metric in both places, and in these captures the two values are often different.

## Reading the EDGE-1 database

A router can originate several LSP fragments. The last number in an LSP ID is the fragment, so `ISP1-P1.00-00` is fragment 0 of ISP1-P1, and a router with too much information for one LSP continues in `00-01`. The number between the dot and the hyphen is the pseudonode ID, and it is 00 for the router itself. In this small domain each router needs only fragment 0.

`show isis instance EDGE-1 database detail` on ISP1-P1 prints the four LSPs of the domain. I split the output into two figures: cRPD first, IOS XR second.

<figure id="figure-11" class="mc-shot" markdown="1">
<figcaption><small>Figure 11</small>LSPs of ISP1-PE1 and ISP1-P3, both cRPD, seen from ISP1-P1</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Detailed EDGE-1 link-state database on ISP1-P1 with the LSPs of ISP1-PE1 and ISP1-P3.](../../../assets/figures/sapphire-isis/p1-iosxr-edge1-lsdb-detail-pe1-p3.png){ loading=lazy }](../../../assets/figures/sapphire-isis/p1-iosxr-edge1-lsdb-detail-pe1-p3.png){ .mc-zoom }
</div>
</figure>

- Both `MT` lines are present, so each router takes part in both topologies.
- NLPID `0xcc` is IPv4 and `0x8e` is IPv6.
- Prefixes have the configured metrics: 180 for IPv4 and 280 for IPv6.
- Every neighbor, in both topologies, has metric **16777214**.

<figure id="figure-12" class="mc-shot" markdown="1">
<figcaption><small>Figure 12</small>LSPs of ISP1-PE2 and ISP1-P1, both IOS XR</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Detailed EDGE-1 link-state database on ISP1-P1 with the LSPs of ISP1-PE2 and ISP1-P1.](../../../assets/figures/sapphire-isis/p1-iosxr-edge1-lsdb-detail-pe2-p1.png){ loading=lazy }](../../../assets/figures/sapphire-isis/p1-iosxr-edge1-lsdb-detail-pe2-p1.png){ .mc-zoom }
</div>
</figure>

- The IPv4 loopbacks have metric 180, but the IPv4 link prefixes have 280. This is the value in the group, not an effect of LDP.
- IPv4 neighbors have metric **16777214**.
- IPv6 neighbors have metric **280**, the configured value.
- The area is `49.0001.0010`, against `49.0001` on the cRPD routers.
- `Total Level-2 LSP count: 4` closes the output. The asterisk marks the LSP that ISP1-P1 originated.

## LDP synchronization before LDP

The 16777214 comes from LDP synchronization. A wide metric has 24 bits. The top value, 2<sup>24</sup> − 1, takes the link out of SPF. The next one down, 2<sup>24</sup> − 2 = 16777214, keeps the link as a last resort, and it is the value [RFC 5443](https://www.rfc-editor.org/rfc/rfc5443) specifies for links where LDP is not fully operational. LDP is not deployed yet, so every transport link is in that state.

The two platforms do not apply it in the same way:

| Router advertising the link | IPv4 neighbor metric | IPv6 neighbor metric |
|---|---|---|
| ISP1-P1 and ISP1-PE2, IOS XR | 16777214 | 280 |
| ISP1-PE1 and ISP1-P3, cRPD | 16777214 | 16777214 |

The configuration points in the same direction: on IOS XR the statement is inside the IPv4 address family, and on cRPD it applies to the whole interface. That is consistent with the captures, but I have not isolated it as the cause. I will check it again when LDP is up.

### Five different metrics

The word *metric* means several things in this output. For the path from ISP1-ASBR1 to the loopback of ISP1-P2:

| Value | Where it comes from | IPv4 | IPv6 |
|---|---|---:|---:|
| Configured link metric | `ISP-G` on IOS XR | 280 | 280 |
| Advertised adjacency metric | TLV 22 or 222. Raised by LDP synchronization | 16777214 | 280 |
| Advertised prefix metric | TLV 135 or 237, for the loopback | 180 | 280 |
| Calculated SPF cost | Adjacency metric plus prefix metric | 16777394 | 560 |
| Installed route metric | Routing table, [Figure 21](verification.md#figure-21) | 16777394 | 560 |

The calculated cost and the installed metric agree in both families. The configured values are those of the group captured on ISP1-P1, and the ISP1-ASBR1 adjacency values are inferred from the installed routes. They match what the other IOS XR routers advertise in [Figure 12](#figure-12).

## One Destination, Two Paths

I traced from ISP1-PE1 to the loopback of ISP1-PE2 in both families.

<figure id="figure-13" class="mc-shot" markdown="1">
<figcaption><small>Figure 13</small>Traceroute from ISP1-PE1 to ISP1-PE2</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![IPv4 and IPv6 traceroutes from ISP1-PE1 to ISP1-PE2 with loopback sources.](../../../assets/figures/sapphire-isis/pe1-crpd-traceroute-ipv4-ipv6.png){ loading=lazy }](../../../assets/figures/sapphire-isis/pe1-crpd-traceroute-ipv4-ipv6.png){ .mc-zoom }
</div>
</figure>

| Family | First hop | Belongs to | Second hop | Path |
|---|---|---|---|---|
| IPv4 | `10.141.10.5` | ISP1-P3 `eth1` | `10.141.10.8`, ISP1-PE2 `Gi0/0/0/1` | PE1, P3, PE2 |
| IPv6 | `fd42:141:10::3` | ISP1-P1 `Gi0/0/0/0` | `fd42:140:10::c`, ISP1-PE2 loopback | PE1, P1, PE2 |

Two of the three IPv4 probes to the last hop had no answer. The one that did came back from the ISP1-PE2 interface that faces ISP1-P3, which agrees with the path.

<figure id="figure-14" class="mc-diagram" markdown="1">
<figcaption><small>Figure 14</small>Observed paths and the metrics advertised toward ISP1-PE2</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![From PE1 to PE2, IPv4 goes through P3 and IPv6 goes through P1. Each link shows its IPv4 and IPv6 metric.](../../../atlas/isis-forwarding.svg)](../../../atlas/isis-forwarding.svg){ .mc-zoom }
</div>
</figure>

### What the LSDB predicts

I added up the metrics in [Figure 11](#figure-11) and [Figure 12](#figure-12): the two links toward ISP1-PE2 plus its loopback metric. This is my calculation, not router output.

| Family | Through ISP1-P1 | Through ISP1-P3 | Result |
|---|---|---|---|
| IPv4 | 16777214 + 16777214 + 180 = 33554608 | 16777214 + 16777214 + 180 = 33554608 | Equal cost |
| IPv6 | 16777214 + 280 + 280 = 16777774 | 16777214 + 16777214 + 280 = 33554708 | ISP1-P1 is better |

For IPv6, only ISP1-P1 is a shortest path, and that is the path I saw. For IPv4 both are equal, so the traceroute shows one of two valid choices.

The paths can differ because each topology has its own metrics and its own SPF. This says nothing about failures: detecting a failure in one family and not the other, or converging independently, is a separate test.

Equal cost in the LSDB is also not the same as ECMP forwarding. There are four separate facts:

| Fact | Evidence needed | Status |
|---|---|---|
| Two IPv4 paths have the same calculated cost | LSDB | Calculated from [Figure 11](#figure-11) and [Figure 12](#figure-12) |
| Both next hops are in the RIB | `show route 10.140.10.12` on ISP1-PE1 | Pending |
| Both next hops are in the FIB | Kernel forwarding table on ISP1-PE1 | Pending |
| Traffic uses both | Several flows with different paths | One path observed |

### What happens after LDP

This is a prediction, to be checked when LDP is running. The difference above depends on LDP synchronization. If LDP comes up and both platforms go back to the configured metrics, with nothing else changed, the sums become:

| Family | Through ISP1-P1 | Through ISP1-P3 | Expected result |
|---|---|---|---|
| IPv4 | 180 + 280 + 180 = 640 | 180 + 180 + 180 = 540 | ISP1-P3 is better |
| IPv6 | 280 + 280 + 280 = 840 | 280 + 280 + 280 = 840 | Equal cost |

IPv4 would lose its equal-cost paths because ISP1-P1 uses 280 on its links and ISP1-P3 uses 180. With 180 everywhere, as planned, IPv4 would have two equal paths again. This is the practical reason for the pending metric review.

**Result.** With LDP running, ISP1-PE1 has the IPv4 route to ISP1-PE2 through ISP1-P3 with metric 540, as predicted. The capture is in [Routing & Forwarding](../bgp-lu/forwarding.md#figure-20). I have not repeated the IPv6 check.

## IPv6 next hops

IS-IS uses link-local addresses (`fe80::/10`) as IPv6 next hops. The routes in [Figure 21](verification.md#figure-21) and [Figure 22](verification.md#figure-22) point to `fe80::` addresses, while IPv4 points to the interface address. The links also have a /127 from the lab's unique local address (ULA) space, `fd42::/16`. IS-IS advertises it as a prefix, and it is the address that answers a traceroute, but it is not the next hop. cRPD displays it as `IPv6 Global Interface Address`. The label refers to the scope: a ULA has global scope in the addressing architecture, although it is not routed on the Internet.

## Control-Plane and Data-Plane Validation

A working adjacency and a working path are separated by several steps:

| Step | Question it answers | Where I look |
|---|---|---|
| Adjacency | Do the two routers exchange hellos and LSPs? | `State: Up` |
| Topology participation | Is the neighbor part of this family's graph? | `Topologies`, then TLV 222 in both LSPs |
| Route installation | Did SPF give a route, and did it win? | The IPv4 and IPv6 routing tables |
| Forwarding | Do packets arrive and come back? | Ping and traceroute with a loopback source |

Each one can fail while the previous one looks fine, so I check all four, in that order and for each family.
