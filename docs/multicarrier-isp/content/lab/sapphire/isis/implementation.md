---
title: IS-IS Implementation
description: IS-IS configuration groups, instances and route reflectors on Cisco IOS XR and Juniper cRPD.
---

# IS-IS Implementation { .mc-heading--sapphire }

<p class="mc-subtitle">SAPPHIRE · AS65001</p>

I wanted each router's IS-IS configuration to show only what is unique to it: the NET and the interfaces. Everything else lives in a configuration group called `ISP-G`, with one version for each vendor.

The blocks on this page are transcribed from the captures, with values unchanged. In the cRPD captures I masked the username in the prompt. Select a screenshot to enlarge it.

## Configuration groups

### Cisco IOS XR

IOS XR groups match object names with regular expressions in single quotes. `router isis '.*'` applies to every instance, and `'GigabitEthernet.*'` to every interface of that type configured under it.

```text title="ISP1-P1, Cisco IOS XR: group ISP-G"
--8<-- "lab/sapphire/isis/configs/isp1-p1-iosxr-isp-g-group.txt"
```

[Download this configuration](configs/isp1-p1-iosxr-isp-g-group.txt){ download }

<figure id="figure-05" class="mc-shot" markdown="1">
<figcaption><small>Figure 05</small>ISP-G on ISP1-P1, Cisco IOS XR</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show running-config group ISP-G on ISP1-P1.](../../../assets/figures/sapphire-isis/p1-iosxr-isp-g-group.png){ loading=lazy }](../../../assets/figures/sapphire-isis/p1-iosxr-isp-g-group.png){ .mc-zoom }
</div>
</figure>

The IPv4 metric under `GigabitEthernet.*` is 280, not the planned 180. The group applies it to every transport interface at once, which is why the difference appears in the LSPs of both ISP1-P1 and ISP1-PE2.

`mpls ldp sync` appears only under `address-family ipv4 unicast`. That matters when reading the [metrics in the LSDB](multi-topology.md#ldp-synchronization-before-ldp).

### Juniper cRPD

Junos groups use wildcards in angle brackets. `<eth*>` matches the transport interfaces and `<*>` matches any instance name.

```text title="ISP1-P3, Juniper cRPD: group ISP-G"
--8<-- "lab/sapphire/isis/configs/isp1-p3-crpd-isp-g-group.txt"
```

[Download this configuration](configs/isp1-p3-crpd-isp-g-group.txt){ download }

<figure id="figure-06" class="mc-shot" markdown="1">
<figcaption><small>Figure 06</small>ISP-G on ISP1-P3, Juniper cRPD</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show configuration groups ISP-G in set format on ISP1-P3.](../../../assets/figures/sapphire-isis/p3-crpd-isp-g-group.png){ loading=lazy }](../../../assets/figures/sapphire-isis/p3-crpd-isp-g-group.png){ .mc-zoom }
</div>
</figure>

The same statements appear twice. `protocols isis` is the default instance and `protocols isis-instance` holds the named ones. They are different hierarchies, and a group written for the first one gives nothing to the second. I found that out when I [migrated ISP1-PE1](troubleshooting.md#case-4-group-inheritance-after-migrating-pe1).

### What each statement does

| Purpose | Cisco IOS XR | Juniper cRPD |
|---|---|---|
| Level 2 only | `is-type level-2-only` | `level 1 disable` |
| Wide metrics | `metric-style wide`, in each address family | `level 2 wide-metrics-only` |
| IPv6 topology | `address-family ipv6 unicast`, in the instance and on each interface | `topologies ipv6-unicast` |
| IPv4 link metric | `metric 280 level 2` under IPv4 | `level 2 metric 180` |
| IPv6 link metric | `metric 280 level 2` under IPv6 | `level 2 ipv6-unicast-metric 280` |
| Point-to-point | `point-to-point` | `point-to-point` |
| Hello padding off | `hello-padding disable` | `hello-padding disable` |
| Advertise the loopback without adjacencies | `passive` | `interface lo passive` |
| Overload at startup | `set-overload-bit on-startup 180 level 2` | `overload timeout 180` |
| LDP synchronization | `mpls ldp sync level 2` under IPv4 | `ldp-synchronization` on the interface |
| LDP on IS-IS interfaces | `mpls ldp auto-config` | Not in this group |

- **IPv6 topology.** On IOS XR, a separate IPv6 topology is the default, and `single-topology` would turn it off. On Junos the default is the opposite, and `topologies ipv6-unicast` turns the separate topology on. One line on cRPD does what the absence of a line does on IOS XR.
- **Wide metrics.** Narrow metrics stop at 63 per link, so neither 180 nor 280 would fit. Multi-Topology advertisements already use the wide format.
- **Point-to-point.** The links are Ethernet, but each has two routers. This removes the DIS election and the pseudonode LSP that a broadcast link would add to the database.
- **Hello padding.** Padded hellos fill the MTU and expose an MTU mismatch, because the adjacency does not form. Without padding I lose that check, so I have to verify the MTU another way once labels are on the links. The [initial validation](../../../setup.md#initial-validation) already found one mismatch in a pilot.
- **Overload.** For 180 seconds after startup the router asks the others not to use it for transit, while its own prefixes stay reachable. This gives LDP and BGP time to come up once they exist. All the LSPs in the IOS XR captures show the overload bit at 0, so none was in that window.
- **LDP synchronization.** If a link has an IGP adjacency but no LDP session, it is advertised with the highest usable metric. This keeps labeled traffic away from a link that cannot switch it. It was already active when LDP was not, which had a visible effect in this chapter.

## Instances on a boundary router

With the group in place, a boundary router needs very little. ISP1-P1 on IOS XR and ISP1-P3 on cRPD have the same role: both join EDGE-1 to BACKBONE.

=== "ISP1-P1, Cisco IOS XR"

    ```text title="ISP1-P1, Cisco IOS XR: router isis"
    --8<-- "lab/sapphire/isis/configs/isp1-p1-iosxr-isis.txt"
    ```

    [Download this configuration](configs/isp1-p1-iosxr-isis.txt){ download }

=== "ISP1-P3, Juniper cRPD"

    ```text title="ISP1-P3, Juniper cRPD: protocols"
    --8<-- "lab/sapphire/isis/configs/isp1-p3-crpd-isis.txt"
    ```

    [Download this configuration](configs/isp1-p3-crpd-isis.txt){ download }

- The NET is the same in both instances.
- The loopback is in both. Every other interface is in only one.
- `apply-group` (IOS XR) and `apply-groups` (Junos) sit inside each instance, so the group applies there and nowhere else.

<figure id="figure-07" class="mc-shot" markdown="1">
<figcaption><small>Figure 07</small>EDGE-1 and BACKBONE on ISP1-P1</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Running configuration of both IS-IS instances on ISP1-P1.](../../../assets/figures/sapphire-isis/p1-iosxr-edge1-backbone-config.png){ loading=lazy }](../../../assets/figures/sapphire-isis/p1-iosxr-edge1-backbone-config.png){ .mc-zoom }
</div>
</figure>

EDGE-1 has the two links toward the PEs. BACKBONE has four: ISP1-P2, ISP1-P3, ISP1-P5 and ISP1-RR1.

## Checking what was inherited

The short configuration is easy to read, but it hides what the router is really using. Before I trust it, I expand the inheritance.

<figure id="figure-08" class="mc-shot" markdown="1">
<figcaption><small>Figure 08</small>Explicit and inherited configuration on ISP1-P3</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Set-format configuration of ISP1-P3 followed by the same configuration with group inheritance expanded.](../../../assets/figures/sapphire-isis/p3-crpd-edge1-backbone-inheritance.png){ loading=lazy }](../../../assets/figures/sapphire-isis/p3-crpd-edge1-backbone-inheritance.png){ .mc-zoom }
</div>
</figure>

The upper half is what I typed. The lower half, from `display inheritance no-comments`, is what applies. Each `eth` interface now has both metrics, `ldp-synchronization`, `hello-padding disable` and `point-to-point`, and the instance has `level 1 disable`, `topologies ipv6-unicast` and the overload timer. The capture ends partway through BACKBONE.

If a group does not match, the upper half looks exactly the same and the lower half comes out almost empty. On IOS XR the equivalent is `show running-config inheritance`.

## PE and ASBR routers

These routers run a single instance, so the configuration is even shorter.

=== "ISP1-PE2, Cisco IOS XR"

    ```text title="ISP1-PE2, Cisco IOS XR: router isis"
    --8<-- "lab/sapphire/isis/configs/isp1-pe2-iosxr-isis.txt"
    ```

    [Download this configuration](configs/isp1-pe2-iosxr-isis.txt){ download }

=== "ISP1-ASBR1, Cisco IOS XR"

    ```text title="ISP1-ASBR1, Cisco IOS XR: router isis"
    --8<-- "lab/sapphire/isis/configs/isp1-asbr1-iosxr-isis.txt"
    ```

    [Download this configuration](configs/isp1-asbr1-iosxr-isis.txt){ download }

=== "ISP1-ASBR2, Juniper cRPD"

    ```text title="ISP1-ASBR2, Juniper cRPD: protocols"
    --8<-- "lab/sapphire/isis/configs/isp1-asbr2-crpd-isis.txt"
    ```

    [Download this configuration](configs/isp1-asbr2-crpd-isis.txt){ download }

For ISP1-PE1 I only have the inherited view:

??? abstract "ISP1-PE1, Juniper cRPD: display inheritance no-comments"

    ```text title="ISP1-PE1, Juniper cRPD: display inheritance no-comments"
    --8<-- "lab/sapphire/isis/configs/isp1-pe1-crpd-isis-inherited.txt"
    ```

    [Download this configuration](configs/isp1-pe1-crpd-isis-inherited.txt){ download }

## Route reflectors

The route reflectors do not use `ISP-G`. They need different metrics, they have one link each, and they will not forward labeled traffic, so LDP synchronization would only push their link to the maximum metric for no benefit. I configured them explicitly, without LDP synchronization or the overload timer.

=== "ISP1-RR1, Cisco IOS XR"

    ```text title="ISP1-RR1, Cisco IOS XR: router isis"
    --8<-- "lab/sapphire/isis/configs/isp1-rr1-iosxr-isis.txt"
    ```

    [Download this configuration](configs/isp1-rr1-iosxr-isis.txt){ download }

=== "ISP1-RR2, Juniper cRPD"

    ```text title="ISP1-RR2, Juniper cRPD: protocols"
    --8<-- "lab/sapphire/isis/configs/isp1-rr2-crpd-isis.txt"
    ```

    [Download this configuration](configs/isp1-rr2-crpd-isis.txt){ download }

ISP1-RR1 is also the clearest view of what a full IOS XR interface needs without a group: each address family enabled on the interface, with its own metric.

<figure id="figure-09" class="mc-shot" markdown="1">
<figcaption><small>Figure 09</small>ISP1-RR1 configuration and neighbor</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Running IS-IS configuration of ISP1-RR1 and its adjacency with ISP1-P1.](../../../assets/figures/sapphire-isis/rr1-iosxr-config-neighbor.png){ loading=lazy }](../../../assets/figures/sapphire-isis/rr1-iosxr-config-neighbor.png){ .mc-zoom }
</div>
</figure>

ISP1-P1 is up on `Gi0/0/0/0` with both topologies. Its area is `49.0001.0010` and the one on ISP1-RR1 is `49.0001.0001`, which is fine for Level 2.

<figure id="figure-10" class="mc-shot" markdown="1">
<figcaption><small>Figure 10</small>ISP1-RR2 configuration and adjacency</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![IS-IS configuration of ISP1-RR2 in set format and its adjacency with ISP1-P2.](../../../assets/figures/sapphire-isis/rr2-crpd-config-adjacency.png){ loading=lazy }](../../../assets/figures/sapphire-isis/rr2-crpd-config-adjacency.png){ .mc-zoom }
</div>
</figure>

ISP1-P2 is up on `eth1` with `Unicast` and `IPV6-Unicast`. Both route reflectors use the instance name `RR` while their neighbors use `BACKBONE`.

## Scope of these blocks

Each block describes the router named in its title. ISP1-P2, ISP1-P4 and ISP1-P5 are not included yet, and neither is the `ISP-G` group on the remaining routers.
