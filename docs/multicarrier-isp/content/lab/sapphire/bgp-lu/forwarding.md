---
title: Routing and Forwarding
description: How a BGP-LU path becomes a forwarding entry on Cisco IOS XR and Juniper Junos, with captures from both PEs.
---

# Routing & Forwarding { .mc-heading--sapphire }

<p class="mc-subtitle">SAPPHIRE · AS65001</p>

A BGP route with a label is not yet a packet with a label. Between the two there is a route selection, a recursive lookup and a forwarding table, and each vendor organizes them differently. I followed the same prefix on both PEs.

## What runs where

<figure id="figure-17" class="mc-diagram" markdown="1">
<figcaption><small>Figure 17</small>From routing protocols to packet forwarding</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Four columns: router with IOS XR, XRd Control Plane, router with Junos OS and cRPD. The protocols and tables are equivalent in each pair. Packet forwarding is hardware on physical routers, software in XRd and the Linux kernel in cRPD.](../../../assets/forwarding-planes.svg)](../../../assets/forwarding-planes.svg){ .mc-zoom }
</div>
</figure>

The protocols and tables are the vendor's own software, so control-plane behavior is worth studying here. The last row is different. Cisco describes XRd Control Plane as having [minimal forwarding capabilities](https://www.cisco.com/c/en/us/products/collateral/routers/ios-xrd/ios-xrd-ds.html), intended for roles such as route reflector, and cRPD hands forwarding to Linux. This lab can prove that a labeled packet arrives. It cannot say anything about throughput, latency, hardware label limits or QoS in an ASIC.

## Side by side

| Step | Cisco IOS XR | Juniper Junos |
|---|---|---|
| BGP paths | Kept by the BGP process, one table per address family | Kept in the routing table itself, `inet.0` here |
| Choice between protocols | Administrative distance: iBGP 200 | Route preference: BGP 170, IS-IS Level 2 18 |
| Losing BGP path | Visible in `show bgp`, absent from `show route` | Visible in `show route`, without `*` |
| Labeled transport for next hops | LDP label attached to the IGP route, resolved in CEF | Separate table, `inet.3` |
| Label table | `show mpls forwarding` | `show route table mpls.0` |
| Owner of local labels | Label switching database (LSD), shared by LDP and BGP | `rpd` |
| Final forwarding state | CEF, `show cef` | Forwarding table on a Junos router. Linux kernel on cRPD |

The row that surprises people most is the third one. On IOS XR, `show route` answers *what am I using*. On Junos it also answers *what else do I have, and why not that one*.

## IOS XR: following one prefix

### RIB

<figure id="figure-18" class="mc-shot" markdown="1">
<figcaption><small>Figure 18</small>ASBR loopbacks in the RIB of ISP1-PE2</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show route for 10.140.10.31/32 and 10.140.10.32/32 on ISP1-PE2.](../../../assets/figures/sapphire-bgp-lu/pe2-ipv4-rib.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/pe2-ipv4-rib.webp){ .mc-zoom }
</div>
</figure>

BGP won, with distance 200 and nothing to compete with. The next hop is `10.140.10.21`, a loopback without an outgoing interface. The RIB stores the route like that and leaves the rest for later. There is a `Local Label`, 24010, but the label received from BGP is not shown here.

### CEF

<figure id="figure-19" class="mc-shot" markdown="1">
<figcaption><small>Figure 19</small>CEF entries for both ASBR loopbacks on ISP1-PE2</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show cef detail for 10.140.10.31/32 and 10.140.10.32/32 on ISP1-PE2.](../../../assets/figures/sapphire-bgp-lu/pe2-cef-label-resolution.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/pe2-cef-label-resolution.webp){ .mc-zoom }
</div>
</figure>

This is the most useful output of the chapter. From top to bottom:

| Line | Meaning |
|---|---|
| `via 10.140.10.21/32, 3 dependencies, recursive` | The BGP next hop. It needs another lookup |
| `next hop 10.140.10.21/32 via 24001/0/21` | Resolved with the MPLS entry for local label 24001, and not with a plain IP route |
| `next hop 10.141.10.7/32 Gi0/0/0/0` | The physical next hop: ISP1-P1 |
| `labels imposed {ImplNull 24018}` | The stack, with the top label first. Transport asks for none, then the BGP-LU label |

`ImplNull` is the important word. If LDP had no label for ISP1-P1, this field would be different, and traffic across more than one hop would break.

### MPLS forwarding table

This is an excerpt of the actual `show mpls forwarding` output on ISP1-PE2, from 22:27:46 UTC. I left out one management entry and two link subnets, so it is text and not a screenshot:

```text title="ISP1-PE2, Cisco IOS XR: excerpt of the actual output of show mpls forwarding"
Local  Outgoing    Prefix             Outgoing     Next Hop        Bytes
Label  Label       or ID              Interface                    Switched
------ ----------- ------------------ ------------ --------------- ------------
24000  32          10.140.10.11/32    Gi0/0/0/1    10.141.10.9     0
24001  Pop         10.140.10.21/32    Gi0/0/0/0    10.141.10.7     61922
24002  Pop         10.140.10.23/32    Gi0/0/0/1    10.141.10.9     154055
24006  24008       10.140.10.22/32                 10.140.10.21    0
24007  24013       10.140.10.25/32                 10.140.10.21    440
24008  24012       10.140.10.24/32                 10.140.10.21    0
24009  24017       10.140.10.32/32                 10.140.10.21    808
24010  24018       10.140.10.31/32                 10.140.10.21    1616
```

The entries with an interface come from LDP: they belong to EDGE-1. The entries without one come from BGP-LU, and their next hop is a loopback that resolves through label 24001. The table shows the hierarchy without any diagram.

Several labels take part for the same prefix, and it helps to keep them apart. For `10.140.10.31/32` on ISP1-PE2:

| Element | Value | Where it is | Meaning |
|---|---|---|---|
| Received label | 24018 | BGP | What ISP1-P1 asked for |
| Local label | 24010 | BGP, RIB and MPLS table | What ISP1-PE2 would ask from others. It advertises it to nobody |
| BGP next hop | `10.140.10.21` | RIB | A loopback, with no interface |
| Recursion | Through local label 24001 | CEF | How to reach that loopback |
| Imposed stack | `{ImplNull 24018}` | CEF | What goes on an IP packet |
| Label operation | 24010 to 24018 | MPLS table | What would happen to a packet that *arrives* with a label |

The RIB decides, CEF resolves, and the last two rows are the result: one for IP packets and one for labeled packets.

Local label 24000 leaves with label 32, and `mpls.0` on ISP1-P3 has `32 ... Pop` toward ISP1-PE1 ([Figure 15](label-distribution.md#figure-15)). Two vendors agree on the same number, seen from both ends.

## Junos: following the same prefix

### inet.0

<figure id="figure-20" class="mc-shot" markdown="1">
<figcaption><small>Figure 20</small>Loopbacks in inet.0 on ISP1-PE1</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show route table inet.0 on ISP1-PE1, cropped after the loopback prefixes.](../../../assets/figures/sapphire-bgp-lu/pe1-inet0-routing-table.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/pe1-inet0-routing-table.webp){ .mc-zoom }
</div>
</figure>

I cropped the capture after the loopbacks. The rest is connected and management routes. Three groups are visible:

| Prefixes | Active route | Other routes |
|---|---|---|
| Inside EDGE-1: `.12`, `.21`, `.23` | IS-IS, preference 18 | BGP, preference 170 |
| P routers outside EDGE-1: `.22`, `.24`, `.25` | BGP through ISP1-P1 | None |
| ASBRs: `.31`, `.32` | BGP through ISP1-P1 | BGP through ISP1-P3 |

IS-IS wins for local routers and BGP is the only source for remote ones, as intended. The second row shows something I did not plan: those three prefixes have a single path. This capture is from before the correction on ISP1-P3. ISP1-PE1 now receives them from both routers, and the table went from 28 to 33 routes with the same 22 active ([Case 7](troubleshooting.md#case-7-p3-advertised-fewer-prefixes-than-p1)).

The route to ISP1-PE2 goes through ISP1-P3 with metric 540. The IS-IS chapter [predicted that value and that path](../isis/multi-topology.md#what-happens-after-ldp) for the moment when LDP came up.

### inet.3

<figure id="figure-21" class="mc-shot" markdown="1">
<figcaption><small>Figure 21</small>LDP routes in inet.3 on ISP1-PE1</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show route table inet.3 on ISP1-PE1, with four LDP routes.](../../../assets/figures/sapphire-bgp-lu/pe1-inet3-transport-table.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/pe1-inet3-transport-table.webp){ .mc-zoom }
</div>
</figure>

`inet.3` holds the destinations that have an LSP, and only BGP uses it, to resolve next hops. ISP1-P1 and ISP1-P3 are there without a label because of Implicit Null. ISP1-PE2 is two hops away and needs `Push 33`.

The IS-IS route in `inet.0` and the LDP route in `inet.3` do not compete with each other. Each one is active in its own table, and IP forwarding still follows IS-IS. BGP is the exception: to resolve a next hop such as `10.140.10.21` it consults both tables, and here it uses the LDP route ([Juniper: LSP Routes](https://www.juniper.net/documentation/us/en/software/junos/mpls/topics/topic-map/lsp-routes.html)). The proof is in `show route detail`. `Metric2` is the cost to the BGP next hop, and it says 1, the metric of the LDP route. If the route had resolved through IS-IS, it would say 360.

If a next hop disappears from `inet.3`, the route may still resolve through `inet.0`. BGP looks healthy, and the transport label is gone. Checking `inet.3` first saves time. ISP1-ASBR2 was in that state for a while, and [Case 9](troubleshooting.md#case-9-missing-ldp-configuration-and-igp-synchronization) shows how it looked.

### mpls.0

<figure id="figure-22" class="mc-shot" markdown="1">
<figcaption><small>Figure 22</small>Label table of ISP1-PE1</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show route table mpls.0 on ISP1-PE1, with reserved and LDP labels.](../../../assets/figures/sapphire-bgp-lu/pe1-mpls0-label-table.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/pe1-mpls0-label-table.webp){ .mc-zoom }
</div>
</figure>

There are only LDP labels here, plus the reserved ones. A PE pushes BGP-LU labels, and a push starts from an IP route, so it is in `inet.0`. `mpls.0` describes what to do with packets that *arrive* with a label. The aggregation routers are the ones with BGP-LU entries in that table.

## Three questions, in order

When a prefix is in BGP but traffic does not work, I ask:

1. **Is it active?** `show route` on both platforms. On Junos, read the inactive reason.
2. **Is the next hop resolved over a label?** `show cef ... detail` on IOS XR. `inet.3` and `Metric2` on Junos.
3. **Does the forwarding layer have it?** `show mpls forwarding` counters on IOS XR. On a Junos router, `show route forwarding-table`. On cRPD that command does not exist, so `mpls.0` is where the CLI ends and a traffic test has to take over.
