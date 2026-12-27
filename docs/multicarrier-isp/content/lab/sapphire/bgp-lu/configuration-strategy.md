---
title: BGP-LU Configuration Strategy
description: Configuration groups, BGP groups, inheritance and export policy for BGP-LU on Cisco IOS XR and Juniper Junos.
---

# Configuration Strategy { .mc-heading--sapphire }

<p class="mc-subtitle">SAPPHIRE · AS65001</p>

An aggregation router in this design has two kinds of BGP neighbor, and there are four aggregation routers on two operating systems. If I typed every attribute under every neighbor, a missing `next-hop-self` on one of them would look like a routing problem and take an hour to find.

I follow one rule: **what is common to a role is written once, and what is unique to a router stays visible.** The neighbor configuration should contain an address and the name of a role.

## What is common and what is not

| Common, inherited from the role | Unique, set on each router |
|---|---|
| Remote AS and session type | Router ID and local address |
| Source interface | Neighbor addresses |
| Address family | Cluster ID |
| Next-hop behavior | Own loopback in the network statement or policy |
| Client or non-client | |

I use the same names everywhere. `RR` is always the group that faces the backbone route reflectors, `CUST` always faces the edge clients, and `RR-CLIENT` is the group on the reflectors themselves.

| Role name | Used on | Next hop | Reflection |
|---|---|---|---|
| `RR` | Aggregation routers, toward RR1 and RR2 | Self | Not a client |
| `CUST` | Aggregation routers, toward PEs or ASBRs | Self | Neighbors are clients |
| `RR-CLIENT` | RR1 and RR2, toward the P routers | Unchanged | Neighbors are clients |

This helps in operation as well. To see why a PE behaves differently from another one, I compare two short blocks. To change how all clients are treated, I edit one group.

## Two kinds of inheritance

The word *group* means two different things, and both vendors have both.

| | Generic configuration group | BGP group |
|---|---|---|
| IOS XR | `group ISP-G`, applied with `apply-group` | `neighbor-group`, applied with `use neighbor-group` |
| Junos | `groups ISP-G`, applied with `apply-groups` | `protocols bgp group` |
| Scope | Any part of the configuration that matches | BGP neighbors only |
| Used here for | Interface and IGP settings | BGP sessions |

`ISP-G` is the generic group from the IS-IS work, with metrics, point-to-point links and LDP synchronization. The [IS-IS implementation](../isis/implementation.md#configuration-groups) shows it on both vendors. BGP does not need it, because the BGP group already covers the repeated part.

=== "Cisco IOS XR"

    Extract from ISP1-P1. The complete block is in [Cisco IOS XR](ios-xr.md#isp1-p1-aggregation-router).

    ```text title="ISP1-P1, Cisco IOS XR: a role and a neighbor"
    router bgp 65001
     neighbor-group CUST
      remote-as 65001
      update-source Loopback0
      address-family ipv4 labeled-unicast
       next-hop-self
       route-reflector-client
      !
     !
     neighbor 10.140.10.11
      use neighbor-group CUST
     !
    ```

=== "Juniper Junos"

    Extract from ISP1-P3. The complete block is in [Juniper cRPD](crpd.md#isp1-p3-aggregation-router).

    ```text title="ISP1-P3, Juniper cRPD: a role and its neighbors"
    group CUST {
        type internal;
        local-address 10.140.10.23;
        family inet {
            labeled-unicast;
        }
        export BGP-LU-EXPORT;
        cluster 10.140.10.23;
        neighbor 10.140.10.11;
        neighbor 10.140.10.12;
    }
    ```

They look alike, but they are different models:

- In IOS XR, a neighbor exists on its own and *uses* a neighbor group. A statement under the neighbor overrides the group.
- In Junos, the neighbor lives *inside* the group. A statement can be at the BGP, group or neighbor level, and the most specific one wins.
- In IOS XR, `next-hop-self` is a property of the neighbor's address family. In Junos, the next hop is changed by an export policy.
- In IOS XR, a client is marked with `route-reflector-client`, and the Cluster ID is separate. In Junos, `cluster` does both: it makes the neighbors clients and sets the ID.

## Policy

Both platforms have a policy language, Route Policy Language (RPL) on IOS XR and routing policy on Junos. In this implementation only Junos uses one.

`BGP-LU-EXPORT` on the cRPD aggregation routers defines everything that leaves in BGP-LU. It has three terms: the router's own loopback, the BGP routes with next hop self, and a final reject. The last one matters most. Without it, a route that matches nothing falls through to the default policy, and I would have to remember what that default is. With it, the policy is the complete list.

The captured IOS XR configuration has no RPL. iBGP does not require a policy on IOS XR, the prefix comes from a `network` statement and the next hop from `next-hop-self`. RPL will be needed for the eBGP sessions on the NNIs, where IOS XR does not exchange routes without an explicit policy.

## Checking before and after a change

A group that matches nothing is not an error on either platform, as I learned [migrating ISP1-PE1](../isis/troubleshooting.md#case-4-group-inheritance-after-migrating-pe1). So I look at the result of the inheritance, not at the group.

=== "Cisco IOS XR"

    ```text title="Cisco IOS XR"
    show running-config router bgp
    show running-config inheritance router bgp
    show bgp neighbor-group CUST configuration
    ```

    In configuration mode, `show commit changes diff` shows what is about to change, and `commit confirmed 300` goes back after 300 seconds unless a second `commit` arrives. IOS XR counts in seconds here, and Junos in minutes. `show configuration commit list` shows the history.

=== "Juniper Junos"

    ```text title="Juniper Junos"
    show configuration protocols bgp | display inheritance no-comments
    show configuration policy-options policy-statement BGP-LU-EXPORT
    ```

    In configuration mode:

    ```text title="Juniper Junos: configuration mode"
    show | compare
    commit check
    commit confirmed 5
    ```

    `commit check` validates syntax and references without applying anything. `commit confirmed 5` goes back after five minutes unless it is confirmed with a second `commit`. Leaving configuration mode does not confirm it. `show system commit` shows whether a rollback is pending, and it is a good last command before leaving the router.

These blocks show the procedure, not a transcript.

## Configuration drift

The groups reduce repetition, but they do not prevent drift. I found two examples in this network:

- **Between groups.** ISP1-P3 had `advertise-inactive` in `RR` and not in `CUST`. ISP1-P1 and ISP1-P3 have the same role, and the PEs received eight prefixes from one and three from the other. [Case 7](troubleshooting.md#case-7-p3-advertised-fewer-prefixes-than-p1) has the correction. ISP1-P2 had the same difference toward ISP1-ASBR1 ([Case 8](troubleshooting.md#case-8-p2-had-the-same-gap-toward-asbr1)).
- **Between what I applied and what stayed.** RR2 went back to its earlier configuration because I did not confirm a commit. [Case 6](troubleshooting.md#case-6-rr2-lost-a-change-that-had-worked) has the commit history.

A group makes the first type easy to fix: one statement changed the advertisement to both PEs. It does not make it easy to see. For that I compare the operational result of two routers with the same role.

The names also need care. The Cluster ID of `CUST` on ISP1-P2 was once the one of ISP1-P3, a normal result of copying a working block. Unique values deserve a second look every time a block is reused, and the short configuration makes that easier.
