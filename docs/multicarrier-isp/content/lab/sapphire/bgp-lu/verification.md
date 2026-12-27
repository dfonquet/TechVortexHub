---
title: BGP-LU Verification
description: Control-plane and data-plane validation of BGP Labeled Unicast in SAPPHIRE, with captures from both vendors.
---

# BGP-LU Verification { .mc-heading--sapphire }

<p class="mc-subtitle">SAPPHIRE · AS65001</p>

I checked the network in the order in which it can fail: sessions, prefixes, paths, and then packets. Unless noted, the captures are from December 26, 2026, between 22:18 and 22:33 UTC.

## Sessions

### Route reflectors

<figure id="figure-23" class="mc-shot" markdown="1">
<figcaption><small>Figure 23</small>BGP-LU sessions on ISP1-RR1</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show bgp ipv4 labeled-unicast summary on ISP1-RR1, with five neighbors.](../../../assets/figures/sapphire-bgp-lu/rr1-bgp-lu-summary.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/rr1-bgp-lu-summary.webp){ .mc-zoom }
</div>
</figure>

On IOS XR, a number in the last column means that the session is established. A word, such as `Idle` or `Active`, means that it is not. `BGP table state: Active` near the top is something else: it is the state of the table, and it is correct.

<figure id="figure-24" class="mc-shot" markdown="1">
<figcaption><small>Figure 24</small>BGP sessions on ISP1-RR2</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show bgp summary on ISP1-RR2, with five established peers.](../../../assets/figures/sapphire-bgp-lu/rr2-bgp-lu-summary.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/rr2-bgp-lu-summary.webp){ .mc-zoom }
</div>
</figure>

Both reflectors receive the same number of prefixes from each client:

| Client | Received by RR1 | Received by RR2 | Active on RR2 | Prefixes |
|---|---|---|---|---|
| ISP1-P1 | 3 | 3 | 2 | Its loopback, PE1, PE2 |
| ISP1-P2 | 2 | 2 | 1 | Its loopback, ASBR1 |
| ISP1-P3 | 3 | 3 | 0 | Its loopback, PE1, PE2 |
| ISP1-P4 | 2 | 2 | 1 | Its loopback, ASBR2 |
| ISP1-P5 | 1 | 1 | 0 | Its loopback |

The last column is my reading of the design, confirmed by [Figure 10](route-reflection.md#figure-10) for ISP1-P2. The active routes on RR2 make sense: the five P loopbacks lose against IS-IS, and four edge loopbacks remain. ISP1-P3 has zero because RR2 prefers the paths from ISP1-P1. Zero active routes from a neighbor is not a fault by itself.

### Provider Edge routers

<figure id="figure-25" class="mc-shot" markdown="1">
<figcaption><small>Figure 25</small>BGP sessions on ISP1-PE1</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show bgp summary on ISP1-PE1, with peers P1 and P3 established.](../../../assets/figures/sapphire-bgp-lu/pe1-bgp-lu-summary.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/pe1-bgp-lu-summary.webp){ .mc-zoom }
</div>
</figure>

??? abstract "ISP1-PE2 shows the same counts on IOS XR"

    <figure id="figure-26" class="mc-shot" markdown="1">
    <figcaption><small>Figure 26</small>BGP-LU sessions on ISP1-PE2</figcaption>
    <div class="mc-canvas" tabindex="0" markdown="1">
    [![Terminal output of show bgp ipv4 labeled-unicast summary on ISP1-PE2, with neighbors P1 and P3.](../../../assets/figures/sapphire-bgp-lu/pe2-bgp-lu-summary.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/pe2-bgp-lu-summary.webp){ .mc-zoom }
    </div>
    </figure>

In these captures, each PE receives eight prefixes from ISP1-P1 and three from ISP1-P3. Two different vendors agree, so the difference came from the senders. That is how I found the problem on ISP1-P3.

### After the corrections

Later I corrected the advertisements of RR2, ISP1-P3 and ISP1-P2, and then LDP on ISP1-ASBR2. The captures above are from before, and I keep them as they were. ISP1-P4 is in the table as a reference: it runs IOS XR and I did not change it.

| Validation | Before | After | Evidence after the change |
|---|---:|---:|---|
| Prefixes from RR2 to ISP1-P5 | 4 | 8 | [Figure 11](route-reflection.md#figure-11), [Figure 12](route-reflection.md#figure-12) |
| Prefixes from ISP1-P3 to ISP1-PE1 | 3 | 8 | [Figure 44](troubleshooting.md#figure-44), [Figure 46](troubleshooting.md#figure-46) |
| Prefixes from ISP1-P3 to ISP1-PE2 | 3 | 8 | [Figure 45](troubleshooting.md#figure-45), [Figure 47](troubleshooting.md#figure-47) |
| Prefixes from ISP1-P2 to ISP1-ASBR1 | 4 | 8 | [Figure 52](troubleshooting.md#figure-52), [Figure 55](troubleshooting.md#figure-55) |
| Prefixes from ISP1-P4 to ISP1-ASBR2 | 8 | 8 | [Figure 56](troubleshooting.md#figure-56), [Figure 57](troubleshooting.md#figure-57) |
| LDP neighbors of ISP1-P4 | 3 | 4 | [Figure 59](troubleshooting.md#figure-59) |
| LDP synchronization on ISP1-P4 toward ISP1-ASBR2 | Not Achieved | Achieved | [Figure 60](troubleshooting.md#figure-60) |
| IS-IS metric from ISP1-ASBR2 to ISP1-P4 | 16777394 | 360 | [Figure 61](troubleshooting.md#figure-61) |
| BGP `Metric2` on ISP1-ASBR2 toward ISP1-P4 | 16777394 | 1 | [Figure 61](troubleshooting.md#figure-61) |

Receiving a prefix is only the first step. This is how far each receiver went, according to its own output:

| Receiver | Accepted | Selected | Not shown |
|---|---:|---|---|
| ISP1-P5, Junos, from RR2 | 8 | None active in `inet.0` | |
| ISP1-PE1, Junos, from ISP1-P3 | 8 | None active in `inet.0` | |
| ISP1-PE2, IOS XR, from ISP1-P3 | 8 | 1 BGP best path | RIB and CEF after the change |
| ISP1-ASBR1, IOS XR, from ISP1-P2 | 8 | 8 BGP best paths | RIB and CEF |
| ISP1-ASBR2, Junos, from ISP1-P4 | 8 | 7 active in `inet.0` | Forwarding table |

The control plane is more complete now. The active paths and the forwarding on the PEs did not change, so the tests in the rest of this page still apply. The full process is in Cases [6](troubleshooting.md#case-6-rr2-lost-a-change-that-had-worked), [7](troubleshooting.md#case-7-p3-advertised-fewer-prefixes-than-p1), [8](troubleshooting.md#case-8-p2-had-the-same-gap-toward-asbr1) and [9](troubleshooting.md#case-9-missing-ldp-configuration-and-igp-synchronization).

The four summaries at the beginning confirm 14 of the 16 sessions. The one of ISP1-P2 ([Figure 53](troubleshooting.md#figure-53)) adds ISP1-ASBR1. The last one, ISP1-ASBR2 to ISP1-P4, is confirmed by the routes it carries.

## Paths to the ASBRs

### ISP1-PE2, Cisco IOS XR

<figure id="figure-27" class="mc-shot" markdown="1">
<figcaption><small>Figure 27</small>Two paths to ISP1-ASBR1 on ISP1-PE2</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show bgp ipv4 labeled-unicast 10.140.10.31/32 on ISP1-PE2.](../../../assets/figures/sapphire-bgp-lu/pe2-bgp-lu-asbr1-paths.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/pe2-bgp-lu-asbr1-paths.webp){ .mc-zoom }
</div>
</figure>

??? abstract "Paths to ISP1-ASBR2"

    <figure id="figure-28" class="mc-shot" markdown="1">
    <figcaption><small>Figure 28</small>Two paths to ISP1-ASBR2 on ISP1-PE2</figcaption>
    <div class="mc-canvas" tabindex="0" markdown="1">
    [![Terminal output of show bgp ipv4 labeled-unicast 10.140.10.32/32 on ISP1-PE2.](../../../assets/figures/sapphire-bgp-lu/pe2-bgp-lu-asbr2-paths.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/pe2-bgp-lu-asbr2-paths.webp){ .mc-zoom }
    </div>
    </figure>

### ISP1-PE1, Juniper cRPD

<figure id="figure-29" class="mc-shot" markdown="1">
<figcaption><small>Figure 29</small>Two paths to ISP1-ASBR1 on ISP1-PE1</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show route 10.140.10.31/32 exact detail on ISP1-PE1, with an active path through P1 and an inactive one through P3.](../../../assets/figures/sapphire-bgp-lu/pe1-bgp-lu-asbr1-paths.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/pe1-bgp-lu-asbr1-paths.webp){ .mc-zoom }
</div>
</figure>

??? abstract "Paths to ISP1-ASBR2"

    <figure id="figure-30" class="mc-shot" markdown="1">
    <figcaption><small>Figure 30</small>Two paths to ISP1-ASBR2 on ISP1-PE1</figcaption>
    <div class="mc-canvas" tabindex="0" markdown="1">
    [![Terminal output of show route 10.140.10.32/32 exact detail on ISP1-PE1.](../../../assets/figures/sapphire-bgp-lu/pe1-bgp-lu-asbr2-paths.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/pe1-bgp-lu-asbr2-paths.webp){ .mc-zoom }
    </div>
    </figure>

Both PEs have the same information:

| Destination | Best path | Label | Alternate path | Label | Cluster List of the best path |
|---|---|---|---|---|---|
| `10.140.10.31/32` | ISP1-P1 | 24018 | ISP1-P3 | 41 | `.21`, `.91`, `.22` |
| `10.140.10.32/32` | ISP1-P1 | 24017 | ISP1-P3 | 31 | `.21`, `.91`, `.24` |

The first and last Cluster IDs name the aggregation router on each side. The attributes describe the topology.

### Why ISP1-P1 wins

On ISP1-PE2 the two paths tie in almost everything:

| Criterion | Through ISP1-P1 | Through ISP1-P3 |
|---|---|---|
| Local preference | 100 | 100 |
| Origin and AS path | IGP, empty | IGP, empty |
| MED | 0 or absent | 0 or absent |
| IGP metric to the next hop | 460 | 460 |
| Router ID, replaced by the Originator ID | Same originator | Same originator |
| Cluster List length | 3 | 3 |
| Neighbor address | `10.140.10.21` | `10.140.10.23` |

Only the last row is different, and the lower address wins. Junos says it openly: `Inactive reason: Not Best in its group - Update source`.

So the primary path is not a decision of mine. It is the last tie-breaker of the protocol. All the PE traffic goes through ISP1-P1 while ISP1-P3 waits. If I want to choose the primary, or use both, it has to be configured with local preference or multipath.

## Connectivity

<figure id="figure-31" class="mc-shot" markdown="1">
<figcaption><small>Figure 31</small>Ping from ISP1-PE1 to both ASBRs</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of two pings from ISP1-PE1 with source 10.140.10.11. Five of five replies in each.](../../../assets/figures/sapphire-bgp-lu/pe1-end-to-end-ping.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/pe1-end-to-end-ping.webp){ .mc-zoom }
</div>
</figure>

??? abstract "Ping from ISP1-PE2"

    <figure id="figure-32" class="mc-shot" markdown="1">
    <figcaption><small>Figure 32</small>Ping from ISP1-PE2 to both ASBRs</figcaption>
    <div class="mc-canvas" tabindex="0" markdown="1">
    [![Terminal output of two pings from ISP1-PE2 with source Loopback0. Five of five replies in each.](../../../assets/figures/sapphire-bgp-lu/pe2-end-to-end-ping.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/pe2-end-to-end-ping.webp){ .mc-zoom }
    </div>
    </figure>

| Source | Destination | Replies | Average RTT | Earlier run, not captured |
|---|---|---|---|---|
| ISP1-PE1, Juniper | ISP1-ASBR1, Cisco | 5 of 5 | 3.447 ms | 3.923 ms |
| ISP1-PE1, Juniper | ISP1-ASBR2, Juniper | 5 of 5 | 3.460 ms | 4.179 ms |
| ISP1-PE2, Cisco | ISP1-ASBR1, Cisco | 5 of 5 | 5 ms | 32 ms |
| ISP1-PE2, Cisco | ISP1-ASBR2, Juniper | 5 of 5 | 6 ms | 5 ms |

That is 20 of 20 in each run. The 32 ms average did not repeat, and with five packets on virtual routers I would not read anything into it.

The source address matters. With the loopback as source, the reply also needs a route back to `10.140.10.11` or `10.140.10.12`, which exists on the ASBRs only through BGP-LU. So a reply proves that both directions work, although I have not captured the return path itself.

## Traceroute

<figure id="figure-33" class="mc-shot" markdown="1">
<figcaption><small>Figure 33</small>Traceroute from ISP1-PE2 to both ASBRs</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of two traceroutes from ISP1-PE2. The first hop shows MPLS labels 24018 and 24017, the second does not answer.](../../../assets/figures/sapphire-bgp-lu/pe2-mpls-traceroute.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/pe2-mpls-traceroute.webp){ .mc-zoom }
</div>
</figure>

??? abstract "Traceroute from ISP1-PE1"

    <figure id="figure-34" class="mc-shot" markdown="1">
    <figcaption><small>Figure 34</small>Traceroute from ISP1-PE1 to both ASBRs</figcaption>
    <div class="mc-canvas" tabindex="0" markdown="1">
    [![Terminal output of two traceroutes from ISP1-PE1. The second hop does not answer.](../../../assets/figures/sapphire-bgp-lu/pe1-end-to-end-traceroute.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/pe1-end-to-end-traceroute.webp){ .mc-zoom }
    </div>
    </figure>

IOS XR prints the label that the packet had when it arrived at the first hop: 24018 toward ISP1-ASBR1 and 24017 toward ISP1-ASBR2. They are the labels that ISP1-P1 advertised in BGP-LU. The control plane promised them and the packet carried them. ISP1-PE1 follows the same path, but its traceroute does not print labels.

**The second hop does not answer.** That is not packet loss. A probe is lost only for the router that has to reply when the TTL expires, and that router may not generate the ICMP message, may limit it, or may not be able to return it. The third hop answers, so the packets crossed the second one.

**Three hops to ISP1-ASBR2 are one fewer than I expected.** ISP1-P1 and ISP1-P4 have no link between them, so there has to be another P router in the middle. The path should be PE, P1, another P, P4 and ASBR2: four hops. The ping points in the same direction, because the replies from ISP1-ASBR2 arrive with TTL 62, which is two routers and not three. One router is not decrementing the TTL that the endpoints see.

My hypothesis is the LDP hop. If the router that pops the LDP label does not copy its TTL to the label below, that hop becomes invisible. [RFC 3443](https://www.rfc-editor.org/rfc/rfc3443) describes both behaviors. I have not confirmed it. It needs the label tables of the core routers and a capture on the wire.

## Findings and current limits

What this implementation showed me:

- **IOS XR and cRPD interoperate in every role.** Each vendor originates, reflects, relabels and receives routes from the other. I found no incompatibility in BGP-LU or LDP. The problems were in configuration and in the platform below the protocols.
- **The biggest difference is what each one advertises.** IOS XR advertises its best BGP path. Junos, by default, advertises it only if it is also the active route. The same design needs one more statement on one vendor.
- **An established session proves very little.** In four of my cases the sessions were up and the routes accepted, and the prefixes were still missing one hop later.
- **A change is not finished until it is confirmed.** RR2 lost a correct change because I left the router with a rollback pending.
- **Control plane and forwarding are separate questions.** On cRPD, IP worked, and MPLS did not exist in the kernel.
- **Consistent names pay off.** Four routers have two BGP roles at once, and `RR` and `CUST` kept their configuration readable on both vendors.
- **Hierarchy keeps the edge small.** ISP1-PE1 reaches five loopbacks outside its domain, and its IS-IS database still has only the four EDGE-1 routers.

| Behavior | Status |
|---|---|
| BGP-LU sessions, propagation and reflection | Lab-validated |
| Two paths from each PE to each ASBR | Lab-validated |
| Same prefixes from ISP1-P1 and ISP1-P3 toward the PEs | Lab-validated |
| Same prefixes from ISP1-P2 and ISP1-P4 toward the ASBRs | Lab-validated |
| Connectivity between PE and ASBR loopbacks | Lab-validated |
| Operations on ISP1-P1, P2 and P4 | Derived from the advertised labels, not captured |
| Failure of ISP1-P1 or ISP1-P3 | Not tested |
| Failure of a route reflector | Not tested |
| Return path from the ASBRs, hop by hop | Not captured |
| LDP between ISP1-P4 and ISP1-P2, P3, P5 and ASBR2 | Lab-validated |
| Other LDP sessions | Seen through their labels, without `show` output for the sessions |
| MPLS settings on cRPD after recreating a container | Not verified |
| LDP synchronization on ISP1-P1 toward RR1 | Known exception, not fixed |
| LDP label filtering | Planned |
| Inter-AS MPLS | Planned |

This milestone is the first working version of BGP-LU inside AS65001. It is not a high-availability validation. No convergence, throughput or scale figure can be taken from these tests.
