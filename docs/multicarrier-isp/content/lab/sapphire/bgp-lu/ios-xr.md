---
title: BGP-LU on Cisco IOS XR
description: BGP Labeled Unicast configuration on IOS XR aggregation routers and route reflectors, explained statement by statement.
---

# Cisco IOS XR Implementation { .mc-heading--sapphire }

<p class="mc-subtitle">IOS XRd Control Plane 24.2.11</p>

Five of the eleven BGP-LU routers run IOS XR: ISP1-PE2, P1, P4, RR1 and ASBR1. I have the BGP configuration of ISP1-P1, ISP1-P4 and ISP1-RR1 in captures. They cover both roles in the reflection hierarchy.

## ISP1-P1: aggregation router

```text title="ISP1-P1, Cisco IOS XR: router bgp"
--8<-- "lab/sapphire/bgp-lu/configs/isp1-p1-iosxr-bgp.txt"
```

[Download this excerpt, `router bgp` only](configs/isp1-p1-iosxr-bgp.txt){ download }

<figure id="figure-03" class="mc-shot" markdown="1">
<figcaption><small>Figure 03</small>BGP on ISP1-P1, Cisco IOS XR</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show run router bgp on ISP1-P1, with neighbor groups RR and CUST.](../../../assets/figures/sapphire-bgp-lu/p1-hierarchical-bgp-config.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/p1-hierarchical-bgp-config.webp){ .mc-zoom }
</div>
</figure>

### Global statements

| Statement | Purpose |
|---|---|
| `bgp router-id 10.140.10.21` | Fixes the BGP identifier to the loopback. It is also the Cluster ID, because this router has no `bgp cluster-id` |
| `address-family ipv4 unicast` | The table that holds both unicast and labeled-unicast paths. The labeled family on a neighbor depends on it |
| `network 10.140.10.21/32` | Originates the router's own loopback |
| `allocate-label all` | Assigns a local label to the prefixes in the table, so they can be advertised as labeled routes |
| `ibgp policy out enforce-modifications` | Lets next-hop-self apply to reflected iBGP routes |

The last two are the ones that are easy to miss.

**`allocate-label all`.** Enabling labeled-unicast on a neighbor negotiates the capability. It does not create labels. Without an allocation, the router has nothing to put in the NLRI. The keyword `all` can be replaced with a route policy that selects prefixes, which is the better choice in a network with many routes, because each label uses forwarding resources on every router that allocates one.

**`ibgp policy out enforce-modifications`.** A route reflector should not change the next hop of a route it reflects ([RFC 4456, section 10](https://www.rfc-editor.org/rfc/rfc4456#section-10)), and IOS XR protects that behavior. ISP1-P1 is a reflector that has to break the rule on purpose, because it is also an aggregation router in the forwarding path. This statement removes the protection for the whole BGP process. It is safe here because the new next hop is a router that has the label and forwards the packet. On RR1 it would be a mistake, and it is not there.

### Neighbor groups

| Statement | `RR` | `CUST` | Effect |
|---|---|---|---|
| `remote-as 65001` | Yes | Yes | iBGP |
| `update-source Loopback0` | Yes | Yes | The session survives the loss of one link, as long as there is another path to the loopback |
| `address-family ipv4 labeled-unicast` | Yes | Yes | AFI 1, SAFI 4. Plain IPv4 unicast is not enabled on these sessions |
| `next-hop-self` | Yes | Yes | ISP1-P1 becomes the next hop, in both directions |
| `route-reflector-client` | No | Yes | The PEs are clients. RR1 and RR2 are not |

`next-hop-self` in `CUST` lets a PE use a backbone path. In `RR` it does the same for the opposite direction: the rest of the backbone has no route to ISP1-PE1, only to ISP1-P1.

`route-reflector-client` only appears in `CUST`, and that defines the hierarchy. A route from a client goes to everyone, so the PE loopbacks reach RR1 and RR2. A route from a non-client goes only to clients, so what ISP1-P1 learns from RR1 goes to the PEs and never back to RR2.

## ISP1-P4: the same role in EDGE-2

```text title="ISP1-P4, Cisco IOS XR: router bgp"
--8<-- "lab/sapphire/bgp-lu/configs/isp1-p4-iosxr-bgp.txt"
```

[Download this excerpt, `router bgp` only](configs/isp1-p4-iosxr-bgp.txt){ download }

<figure id="figure-04" class="mc-shot" markdown="1">
<figcaption><small>Figure 04</small>BGP on ISP1-P4, Cisco IOS XR</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show running-config router bgp on ISP1-P4, with neighbor groups RR and CUST.](../../../assets/figures/sapphire-bgp-lu/p4-bgp-config.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/p4-bgp-config.webp){ .mc-zoom }
</div>
</figure>

Only the identity changes: the router ID, the originated loopback and one client, ISP1-ASBR2, instead of two. The groups are identical to those of ISP1-P1, and that is what I want from two routers with the same role.

There is no counterpart of `advertise-inactive` here. ISP1-P4 has IS-IS routes to the other P routers and still advertises their BGP-LU paths to ISP1-ASBR2. The comparison with ISP1-P2, its Junos equivalent, is in [Case 8](troubleshooting.md#isp1-p4-as-the-ios-xr-reference).

## ISP1-RR1: backbone route reflector

```text title="ISP1-RR1, Cisco IOS XR: router bgp"
--8<-- "lab/sapphire/bgp-lu/configs/isp1-rr1-iosxr-bgp.txt"
```

[Download this excerpt, `router bgp` only](configs/isp1-rr1-iosxr-bgp.txt){ download }

<figure id="figure-05" class="mc-shot" markdown="1">
<figcaption><small>Figure 05</small>BGP on ISP1-RR1, Cisco IOS XR</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show running-config router bgp on ISP1-RR1, with neighbor group RR-CLIENT and five neighbors.](../../../assets/figures/sapphire-bgp-lu/rr1-route-reflector-config.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/rr1-route-reflector-config.webp){ .mc-zoom }
</div>
</figure>

What is missing says as much as what is there:

- **No `next-hop-self`.** The next hop stays on the aggregation router.
- **No `allocate-label`.** With the next hop unchanged, RR1 has to send the label it received. It has no reason to assign its own.
- **No `network`.** RR1 does not advertise its own loopback in BGP. Every P router already has it through IS-IS.
- **`bgp cluster-id 10.140.10.91`** is explicit, although it matches the router ID. RR2 uses the same value, and writing it shows that the match is intentional.

`address-family vpnv4 unicast` is enabled in the process, but no neighbor uses it yet. It is there for the VPN services that will come later.

## From BGP to a forwarding entry

BGP-LU on IOS XR involves four components, and each one can fail on its own:

1. **BGP** receives the prefix with its label, selects the best path and allocates a local label if the configuration asks for one.
2. **The RIB** accepts the path if no other protocol has a better administrative distance. iBGP uses 200, and on ISP1-PE2 the ASBR loopbacks are there with `distance 200`.
3. **CEF** resolves the BGP next hop recursively until it finds an outgoing interface, and builds the complete label stack.
4. **The MPLS forwarding table** gets an entry if the router has a local label for the prefix.

ISP1-PE2 shows each of these steps in [Routing & Forwarding](forwarding.md#ios-xr-following-one-prefix).

## Not in the captures

I have no BGP configuration for ISP1-PE2 and ISP1-ASBR1, and no `mpls ldp` configuration from any IOS XR router. Their sessions and routes are visible from the other side. The IS-IS group applies `mpls ldp auto-config`, so LDP follows the IS-IS interfaces without a list of its own.
