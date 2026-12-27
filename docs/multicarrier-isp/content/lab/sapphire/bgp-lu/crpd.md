---
title: BGP-LU on Juniper cRPD
description: BGP Labeled Unicast configuration on cRPD aggregation routers and route reflectors, with export policy and routing tables.
---

# Juniper cRPD Implementation { .mc-heading--sapphire }

<p class="mc-subtitle">cRPD 26.2R1.7</p>

cRPD is the Junos routing process, `rpd`, in a container. The BGP configuration and the routing tables are the ones a Junos engineer already knows. What sits below them is not: there is no Packet Forwarding Engine, and packets are forwarded by the Linux kernel.

The captures cover BGP on ISP1-P2, ISP1-P3 and ISP1-RR2, and LDP on ISP1-ASBR2. The blocks on this page are excerpts, not complete configurations. The three BGP blocks are in their final state, after the corrections of December 26. The configurations from before are in Cases [6](troubleshooting.md#case-6-rr2-lost-a-change-that-had-worked), [7](troubleshooting.md#case-7-p3-advertised-fewer-prefixes-than-p1) and [8](troubleshooting.md#case-8-p2-had-the-same-gap-toward-asbr1).

## ISP1-P3: aggregation router

```text title="ISP1-P3, Juniper cRPD: protocols bgp"
--8<-- "lab/sapphire/bgp-lu/configs/isp1-p3-crpd-bgp.txt"
```

[Download this excerpt, `protocols bgp` only](configs/isp1-p3-crpd-bgp.txt){ download }

<figure id="figure-06" class="mc-shot" markdown="1">
<figcaption><small>Figure 06</small>Final BGP groups on ISP1-P3, Juniper cRPD</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show configuration protocols bgp on ISP1-P3 after the correction. Groups RR and CUST both have advertise-inactive.](../../../assets/figures/sapphire-bgp-lu/p3-after-bgp-config.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/p3-after-bgp-config.webp){ .mc-zoom }
</div>
</figure>

| Statement | Purpose |
|---|---|
| `type internal` | iBGP. The AS comes from `routing-options` |
| `local-address 10.140.10.23` | Uses the loopback as the source of the session |
| `family inet labeled-unicast` | Negotiates AFI 1, SAFI 4. By default the routes go into `inet.0` |
| `export BGP-LU-EXPORT` | Decides what is advertised and with which next hop |
| `cluster 10.140.10.23` | Makes the neighbors in the group route reflector clients and sets the Cluster ID |
| `advertise-inactive` | Makes the best BGP path eligible even if another protocol won in `inet.0` |

`advertise-inactive` is in both groups, and it took me two steps to get there. In `RR` it lets the PE loopbacks reach the reflectors ([Case 4](troubleshooting.md#case-4-bgp-routes-that-junos-did-not-advertise)). In `CUST` it lets the backbone loopbacks reach the PEs ([Case 7](troubleshooting.md#case-7-p3-advertised-fewer-prefixes-than-p1)). ISP1-P3 has an IS-IS route to all of them, because it is in both domains.

## Export policy

```text title="ISP1-P3, Juniper cRPD: policy-statement BGP-LU-EXPORT"
--8<-- "lab/sapphire/bgp-lu/configs/isp1-p3-crpd-bgp-lu-export.txt"
```

[Download this excerpt, one policy](configs/isp1-p3-crpd-bgp-lu-export.txt){ download }

<figure id="figure-07" class="mc-shot" markdown="1">
<figcaption><small>Figure 07</small>Export policy on ISP1-P3</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of the policy statement BGP-LU-EXPORT, with terms LOOPBACK, BGP and DEFAULT.](../../../assets/figures/sapphire-bgp-lu/p3-bgp-lu-export-policy.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/p3-bgp-lu-export-policy.webp){ .mc-zoom }
</div>
</figure>

- **`LOOPBACK`** originates the router's own /32. `protocol direct` alone would match every connected subnet, so the `route-filter ... exact` limits it to one prefix. This term does the job of the `network` statement on IOS XR.
- **`BGP`** takes the routes learned from other BGP neighbors, sets itself as next hop and accepts them. `next-hop self` is an action of the policy, so it applies to each route that matches and not to the neighbor as a whole. Junos then allocates a label for the prefix, because the packets will come here.
- **`DEFAULT`** rejects the rest. No IS-IS or connected route can leave by accident.

One policy serves both groups. The direction does not matter: toward the PEs or toward the backbone, ISP1-P3 is always the next hop.

## ISP1-P2: the same roles on the other side

<figure id="figure-08" class="mc-shot" markdown="1">
<figcaption><small>Figure 08</small>Final BGP groups on ISP1-P2, Juniper cRPD</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show configuration protocols bgp on ISP1-P2 after the correction. Groups RR and CUST both have advertise-inactive.](../../../assets/figures/sapphire-bgp-lu/p2-after-bgp-config.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/p2-after-bgp-config.webp){ .mc-zoom }
</div>
</figure>

```text title="ISP1-P2, Juniper cRPD: protocols bgp"
--8<-- "lab/sapphire/bgp-lu/configs/isp1-p2-crpd-bgp-groups.txt"
```

[Download this excerpt, `protocols bgp` only](configs/isp1-p2-crpd-bgp-groups.txt){ download }

Compared with ISP1-P3, the local address, the Cluster ID and the client change. The client here is ISP1-ASBR1. `CUST` got its `advertise-inactive` in [Case 8](troubleshooting.md#case-8-p2-had-the-same-gap-toward-asbr1). The Cluster ID is `10.140.10.22`, after [the correction in Case 5](troubleshooting.md#case-5-the-wrong-cluster-id-on-isp1-p2).

## ISP1-RR2: backbone route reflector

```text title="ISP1-RR2, Juniper cRPD: protocols bgp"
--8<-- "lab/sapphire/bgp-lu/configs/isp1-rr2-crpd-bgp.txt"
```

[Download this excerpt, `protocols bgp` only](configs/isp1-rr2-crpd-bgp.txt){ download }

<figure id="figure-09" class="mc-shot" markdown="1">
<figcaption><small>Figure 09</small>Final BGP group on ISP1-RR2, Juniper cRPD</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show configuration protocols bgp group RR-CLIENT on ISP1-RR2 after the correction, with advertise-inactive and five neighbors.](../../../assets/figures/sapphire-bgp-lu/rr2-after-bgp-config.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/rr2-after-bgp-config.webp){ .mc-zoom }
</div>
</figure>

There is no export policy. An iBGP route from a client is reflected with its attributes, so the next hop and the label stay as they came. The cluster is `10.140.10.91`, the address of RR1, because both reflectors form one cluster.

`advertise-inactive` matters on a reflector too. RR2 is in the backbone, so it knows the P loopbacks through IS-IS, and without the statement it would only reflect the PE and ASBR loopbacks. That was its behavior for three hours, because of a commit I did not confirm: see [Case 6](troubleshooting.md#case-6-rr2-lost-a-change-that-had-worked).

## ISP1-ASBR2: LDP on the only core link

```text title="ISP1-ASBR2, Juniper cRPD: protocols ldp"
--8<-- "lab/sapphire/bgp-lu/configs/isp1-asbr2-crpd-ldp.txt"
```

[Download this excerpt, `protocols ldp` only](configs/isp1-asbr2-crpd-ldp.txt){ download }

One line, and it has to be there. On cRPD, LDP does not follow the IS-IS interfaces as it does on IOS XR with `mpls ldp auto-config`. This one was missing at first, and [Case 9](troubleshooting.md#case-9-missing-ldp-configuration-and-igp-synchronization) has the effects. It is the only part of the ISP1-ASBR2 configuration that I have in captures.

## How Junos organizes the result

| Table | Content | Used for |
|---|---|---|
| `inet.0` | IPv4 routes from every protocol, including BGP-LU | IP forwarding, and resolution of BGP next hops |
| `inet.3` | Loopbacks reachable through an LSP, from LDP here | Resolution of BGP next hops only |
| `mpls.0` | Incoming labels and their operation | Label switching |

A few terms matter when reading them:

- **Route preference** compares protocols, and the lower value wins. The captures show LDP at 9, IS-IS Level 2 at 18 and BGP at 170. IOS XR calls the same idea administrative distance and uses other values, such as 200 for iBGP.
- **Active route**, marked with `*`, is the winner for a prefix. It is the one used for forwarding and, by default, the only one that BGP can export.
- **Inactive route** is valid but lost, against another protocol or another BGP path. `show route detail` gives the reason.
- **Hidden route** cannot be used at all, for example because its next hop does not resolve or an import policy rejected it. `show route hidden` lists them. The captured `inet.0` tables have none.

A BGP-LU route can be received, accepted and the best BGP path, and still be inactive. BGP chooses between BGP paths, and the routing table chooses between protocols. These are two separate decisions, and ISP1-P2 has a [clear example](troubleshooting.md#figure-35).

## Label operations

`show route detail` prints two label fields:

- `Route Label` is the label received in BGP for this prefix.
- `Label operation` is what the router will do with a packet, after resolving the next hop. It can include a transport label.

On ISP1-PE1 both show 24018, because ISP1-P1 is directly connected and LDP adds nothing. On ISP1-P3 the operation for label 41 is `Swap 45, Push 20(top)`: one label from BGP and one from LDP.

## Platform limits

cRPD does not have the command that shows the forwarding table of a Junos router:

```text title="ISP1-PE1, Juniper cRPD, from my notes"
show route forwarding-table destination 10.140.10.31
error: command is not valid on the crpd
```

On an MX router, that is where I would check what `rpd` handed to the kernel and the PFE. In cRPD, `rpd` programs the Linux kernel through Netlink ([What Is Containerized RPD?](https://www.juniper.net/documentation/us/en/software/crpd/crpd-deployment/topics/concept/understanding-crpd.html)). So a route in `mpls.0` proves that `rpd` calculated an operation. It does not prove that the kernel has it, or that the interface accepts MPLS packets. That gap is exactly where [Case 1](troubleshooting.md#case-1-mpls-was-not-enabled-in-the-crpd-namespaces) was.
