---
title: BGP-LU Label Distribution
description: Label allocation, Implicit Null, PHP and label stacking in SAPPHIRE, following the ISP1-ASBR1 loopback.
---

# Label Distribution { .mc-heading--sapphire }

<p class="mc-subtitle">SAPPHIRE · AS65001</p>

A label is an instruction that a router gives to its neighbors: *if you want me to forward this, put this number on the packet.* Only that router knows what the number means. Everything on this page follows from that.

## One prefix from origin to PE

I use the loopback of ISP1-ASBR1, `10.140.10.31/32`, because it has the most complete set of captures.

<figure id="figure-14" class="mc-diagram" markdown="1">
<figcaption><small>Figure 14</small>The ISP1-ASBR1 loopback in the control plane and in the data plane</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![On top, the advertisement goes from ASBR1 to P2, RR1, P1 and PE1 with labels 3, 45, 45 and 24018. Below, a packet goes from PE1 to P1, P2 and ASBR1 with labels 24018 and 45, and then as IPv4.](../../../atlas/bgp-lu-prefix.svg)](../../../atlas/bgp-lu-prefix.svg){ .mc-zoom }
</div>
</figure>

| Step | From | To | Next hop | Label | What happened |
|---|---|---|---|---|---|
| 1 | ASBR1 | P2 | ASBR1 | 3 | It is its own loopback, so it asks for no label at all |
| 2 | P2 | RR1, RR2 | P2 | 45 | New next hop, new label |
| 3 | RR1, RR2 | P1, P3 | P2 | 45 | Reflected without changes |
| 4 | P1 | PE1, PE2 | P1 | 24018 | New next hop, new label |
| 4 | P3 | PE1, PE2 | P3 | 41 | New next hop, new label |

The figure shows RR1 and the primary path. ISP1-P1 receives the prefix from both reflectors, and I did not capture which copy it uses. ISP1-P3 uses the one from RR1, as its label table shows below.

The advertisement and the packet travel in opposite directions, and they do not visit the same routers. RR1 took part in every advertisement and never sees a packet.

## Push, swap and pop

A packet from ISP1-PE1 to ISP1-ASBR1 on the primary path:

| Router | Operation | Evidence |
|---|---|---|
| ISP1-PE1 | Push 24018 | `Label operation: Push 24018` in [Figure 29](verification.md#figure-29) |
| ISP1-P1 | Swap 24018 for 45 | Derived: its own label in, the label from ISP1-P2 out |
| ISP1-P2 | Pop 45, send IPv4 | Derived: ISP1-ASBR1 advertised label 3 |
| ISP1-ASBR1 | Receives IPv4 | |

I did not capture the forwarding tables of ISP1-P1 and ISP1-P2. The ping works, so labeled traffic crosses them, but the individual operations come from the advertised labels.

## The alternate path has a real label stack

ISP1-P3 is where the two label protocols meet. This is its complete label table.

<figure id="figure-15" class="mc-shot" markdown="1">
<figcaption><small>Figure 15</small>Label table of ISP1-P3</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show route table mpls.0 on ISP1-P3, with LDP and BGP-LU labels.](../../../assets/figures/sapphire-bgp-lu/p3-mpls-transit-operations.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/p3-mpls-transit-operations.webp){ .mc-zoom }
</div>
</figure>

| Incoming label | Destination | Operation | Next hop |
|---|---|---|---|
| 41 | ISP1-ASBR1 | Swap 45, Push 20 (top) | `10.141.10.22`, ISP1-P5 |
| 31 | ISP1-ASBR2 | Swap 24000 | `10.141.10.13`, ISP1-P4 |
| 42 | ISP1-PE1 | Pop | `10.141.10.4`, ISP1-PE1 |
| 43 | ISP1-PE2 | Pop | `10.141.10.8`, ISP1-PE2 |

Junos lists these four as `VPN/170`, its name for labels that BGP allocates. `LDP/9` entries are the transport inside a domain. The destination is not in the output. I matched it with the labels that the PEs receive, and with the neighbor after `from`.

The difference between labels 41 and 31 is the distance to the BGP next hop:

- **ISP1-ASBR2** is behind ISP1-P4, a direct neighbor of ISP1-P3. LDP asks for no label on the last hop, so the BGP label goes alone.
- **ISP1-ASBR1** is behind ISP1-P2, which is not a neighbor of ISP1-P3. The packet has to cross ISP1-P5 first. Label 45 means nothing there, so it travels under LDP label 20, which ISP1-P5 assigned to reach ISP1-P2.

<figure id="figure-16" class="mc-diagram" markdown="1">
<figcaption><small>Figure 16</small>Label stack through ISP1-P3</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![PE1 sends label 41. P3 replaces it with 45 and adds LDP 20 on top. P5 removes 20, and P2 removes 45 and sends IPv4 to ASBR1.](../../../atlas/bgp-lu-alternate.svg)](../../../atlas/bgp-lu-alternate.svg){ .mc-zoom }
</div>
</figure>

ISP1-P5 only reads the top label. It does not need to know that ISP1-ASBR1 exists. That is the property that keeps the core small.

Label 29 confirms it: it is the LDP label for the same next hop, and it swaps to 20 toward ISP1-P5 as well.

## Implicit Null and penultimate hop popping

Label 3 never appears in a packet. It is a reserved value that means *remove the label before sending me the packet*. The router before the last one does the pop, and the last one receives something it can process with a single lookup.

It appears at two levels here:

- **In BGP-LU.** ISP1-ASBR1 advertises label 3 for its loopback ([Figure 35](troubleshooting.md#figure-35)), and ISP1-P2 does the same for its own ([Figure 10](route-reflection.md#figure-10)).
- **In LDP.** Every router asks its neighbors for no label on its own loopback. That is why ISP1-PE1 and ISP1-PE2 send one label toward ISP1-P1 and not two. CEF on ISP1-PE2 writes it explicitly: `labels imposed {ImplNull 24018}`.

So an empty place in the stack does not mean that LDP is missing. LDP answered, and the answer was *nothing*.

## Labels are local

The same number appears in several places with different meanings:

| Label | On this router | Means |
|---|---|---|
| 24000 | ISP1-P1 | ISP1-PE1 |
| 24000 | ISP1-P4 | ISP1-ASBR2 |
| 24000 | ISP1-PE2 | ISP1-PE1, through LDP |
| 20 | ISP1-P5 | ISP1-P2, through LDP |
| 20 | ISP1-PE1 | ISP1-P1, through LDP |

A label only makes sense with the name of the router that assigned it. When I write a label in my notes, I always write both.

The ranges are a hint about the platform. In this lab the IOS XR routers assign values from 24000, and the cRPD routers assign low values from 20. It helps when reading a mixed path, but it is an allocation default and not a rule of the protocol.

## Every router allocates its own way

ISP1-PE2 has local labels 24009 and 24010 for the ASBR loopbacks, although it does not advertise them to anyone. ISP1-PE1 has no labels for them in `mpls.0`. The IOS XR router allocated a label when the prefix entered its table. The Junos router allocates one when it has to advertise the route with itself as next hop.

There is also a difference in LDP. `inet.3` on ISP1-PE1 has `10.141.10.6/31`, a link subnet and not a loopback, learned from ISP1-P1. By default, IOS XR LDP assigns labels to all its IGP and connected prefixes, not only to loopbacks. They do no harm here, but nobody uses them. Filtering LDP down to the loopbacks is on my list.

## Where a service label would go

With an L3VPN on top, ISP1-PE1 would add a VPN label below the BGP-LU label. On the alternate path the stack between ISP1-P3 and ISP1-P5 would then be three labels: LDP 20, BGP-LU 45 and the VPN label. Each label adds four bytes to the frame, so the MTU of the core links has to allow for the deepest stack and not for the average one.
