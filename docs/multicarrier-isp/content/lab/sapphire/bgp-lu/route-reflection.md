---
title: BGP-LU Route Reflection
description: Two-level route reflection in SAPPHIRE, with Cluster IDs, Originator IDs and next-hop preservation.
---

# Route Reflection { .mc-heading--sapphire }

<p class="mc-subtitle">SAPPHIRE · AS65001</p>

An iBGP speaker does not pass on routes learned from another iBGP speaker, so a plain iBGP design needs a full mesh. With 11 routers that means 55 sessions. SAPPHIRE has 16, on two levels.

## Two levels

| Level | Reflector | Clients | Next hop when reflecting | In the forwarding path |
|---|---|---|---|---|
| Backbone | ISP1-RR1, ISP1-RR2 | The five P routers | Unchanged | No |
| Edge | ISP1-P1, ISP1-P3 | ISP1-PE1, ISP1-PE2 | Self | Yes |
| Edge | ISP1-P2 | ISP1-ASBR1 | Self | Yes |
| Edge | ISP1-P4 | ISP1-ASBR2 | Self | Yes |

The two levels do different work. RR1 and RR2 only distribute information. The aggregation routers also join two labeled segments, and that is why the next-hop behavior is the opposite.

ISP1-P5 is a client of RR1 and RR2, with no clients of its own. It switches packets between the other P routers.

## Redundancy in the backbone

Every P router peers with both reflectors, and since the correction of RR2 both advertise the same prefixes to ISP1-P5. Losing one should not remove any route. One is Cisco and the other is Juniper, which avoids depending on a single implementation. I have not tested that failure.

They share the Cluster ID `10.140.10.91` and do not peer with each other. The two decisions go together. With the same Cluster ID, a route reflected by RR1 would be ignored by RR2, because it would find its own ID in the Cluster List. A session between them would carry nothing useful.

The shared ID has a cost: if a P router loses its session with RR1 and another one loses its session with RR2, they stop seeing each other's routes. Different Cluster IDs with a session between reflectors would cover that case, with more paths to store. With five clients and two sessions each, I preferred the simple option.

## Attributes that prevent loops

Reflection breaks the rule that stopped iBGP loops, so [RFC 4456](https://www.rfc-editor.org/rfc/rfc4456#section-8) adds two attributes:

- **Originator ID.** The router ID of the router that brought the route into the AS. The first reflector sets it and nobody changes it. A router that receives its own ID ignores the route.
- **Cluster List.** Each reflector adds its Cluster ID at the front. A reflector that finds its own ID in the list ignores the route.

Read from right to left, the Cluster List is the path that the advertisement followed. This is the loopback of ISP1-ASBR1 as ISP1-PE2 receives it:

| Position | Cluster ID | Added by |
|---|---|---|
| Third | `10.140.10.22` | ISP1-P2, when it reflected the route from its client |
| Second | `10.140.10.91` | RR1 or RR2. The ID is shared, so it does not say which |
| First | `10.140.10.21` | ISP1-P1, when it reflected the route to the PE |

## The route in three captures

### ISP1-P2 advertises it to RR1

<figure id="figure-10" class="mc-shot" markdown="1">
<figcaption><small>Figure 10</small>Routes that ISP1-P2 advertises to ISP1-RR1</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show route advertising-protocol bgp 10.140.10.91 detail on ISP1-P2.](../../../assets/figures/sapphire-bgp-lu/p2-bgp-lu-advertisement.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/p2-bgp-lu-advertisement.webp){ .mc-zoom }
</div>
</figure>

`Nexthop: Self` with label 45, Cluster ID `10.140.10.22` and Originator ID `10.140.10.31`. The first line of the route has no `*`, because the BGP route is not the active one on ISP1-P2. It is advertised anyway, thanks to `advertise-inactive`.

ISP1-P2 also advertises its own loopback with label 3, Implicit Null. It has no Originator ID or Cluster ID, since nobody has reflected it yet.

### RR2 reflects it to ISP1-P5

The capture is from after the correction of [Case 6](troubleshooting.md#case-6-rr2-lost-a-change-that-had-worked). Before it, RR2 reflected only four of these eight prefixes.

<figure id="figure-11" class="mc-shot" markdown="1">
<figcaption><small>Figure 11</small>Routes that ISP1-RR2 reflects to ISP1-P5</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show route advertising-protocol bgp 10.140.10.25 detail on ISP1-RR2 after the correction, with eight prefixes.](../../../assets/figures/sapphire-bgp-lu/rr2-after-advertisement-p5.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/rr2-after-advertisement-p5.webp){ .mc-zoom }
</div>
</figure>

| Prefix | Next hop | Label | Received Cluster List | Added by RR2 |
|---|---|---|---|---|
| `10.140.10.11/32` | `10.140.10.21` | 24000 | `10.140.10.21` | `10.140.10.91` |
| `10.140.10.12/32` | `10.140.10.21` | 24001 | `10.140.10.21` | `10.140.10.91` |
| `10.140.10.21/32` | `10.140.10.21` | 3 | None | `10.140.10.91` |
| `10.140.10.22/32` | `10.140.10.22` | 3 | None | `10.140.10.91` |
| `10.140.10.23/32` | `10.140.10.23` | 3 | None | `10.140.10.91` |
| `10.140.10.24/32` | `10.140.10.24` | 3 | None | `10.140.10.91` |
| `10.140.10.31/32` | `10.140.10.22` | 45 | `10.140.10.22` | `10.140.10.91` |
| `10.140.10.32/32` | `10.140.10.24` | 24000 | `10.140.10.24` | `10.140.10.91` |

There are two kinds of route here. The PE and ASBR loopbacks were already reflected once, so they arrive with a Cluster List. The P loopbacks come directly from their originator, with label 3 and no list, and RR2 is their first reflector. They have no `*` because IS-IS is active for them on RR2.

The next hop is always an aggregation router and never `10.140.10.92`. Label 45 leaves as it arrived. [RFC 8277](https://www.rfc-editor.org/rfc/rfc8277#section-3.2.1) requires it: if the next hop does not change, the label cannot change either, because it only means something to the router that assigned it.

The table also has a good example of that. Label 24000 appears twice, for `10.140.10.11/32` from ISP1-P1 and for `10.140.10.32/32` from ISP1-P4. There is no conflict. Each router has its own label space, and both start at the same number.

The PE loopbacks have two entries on RR2, one from ISP1-P1 and one from ISP1-P3. RR2 reflects only its best path, so ISP1-P5 receives one. Reflection hides paths, and it is worth remembering when looking for backup paths in the core. BGP ADD-PATH would change it, and it is not configured here.

### ISP1-P5 receives it

An advertisement on one side deserves a check on the other. This is what ISP1-P5 has from RR2:

<figure id="figure-12" class="mc-shot" markdown="1">
<figcaption><small>Figure 12</small>Routes that ISP1-P5 receives from ISP1-RR2</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show route receive-protocol bgp 10.140.10.92 detail on ISP1-P5, with eight accepted prefixes.](../../../assets/figures/sapphire-bgp-lu/p5-received-from-rr2.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/p5-received-from-rr2.webp){ .mc-zoom }
</div>
</figure>

The eight prefixes are `Accepted`, with the same labels and next hops. The Cluster List now starts with `10.140.10.91`, which shows that a reflector adds its ID when it sends the route and not when it receives it.

None of them has a `*`, so ISP1-P5 does not use any path from RR2 as its active route. The entry counts fit: two for the PE and ASBR loopbacks, one from each reflector, and three for the P loopbacks, which also have the IS-IS route. RR2 is the second source, as intended.

### RR1 has the same information

<figure id="figure-13" class="mc-shot" markdown="1">
<figcaption><small>Figure 13</small>ISP1-ASBR1 prefix on ISP1-RR1</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show bgp ipv4 labeled-unicast 10.140.10.31/32 on ISP1-RR1.](../../../assets/figures/sapphire-bgp-lu/rr1-bgp-lu-asbr1-prefix.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/rr1-bgp-lu-asbr1-prefix.webp){ .mc-zoom }
</div>
</figure>

`Received from a RR-client`, next hop `10.140.10.22`, received label 45, Originator `10.140.10.31`. There is no `Local Label` line: RR1 does not assign one.

The number in parentheses after the neighbor, `10.140.10.22 (10.140.10.31)`, is not the router ID of ISP1-P2. For a reflected route, IOS XR shows the Originator ID there.

The metric is useful too. The IGP cost of 660 matches the direct path: 200 from RR1 to ISP1-P1, 280 from ISP1-P1 to ISP1-P2 and 180 for the loopback. With LDP synchronization pending, the middle value would have been 16777214, as it was [before LDP](../isis/multi-topology.md#ldp-synchronization-before-ldp).
