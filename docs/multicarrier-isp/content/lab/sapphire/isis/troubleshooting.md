---
title: IS-IS Troubleshooting
description: Six IS-IS problems found while building the SAPPHIRE underlay on IOS XR and cRPD.
---

# IS-IS Troubleshooting { .mc-heading--sapphire }

<p class="mc-subtitle">SAPPHIRE · AS65001</p>

Six problems from building the underlay. The symptoms come from my notes, and the figures show the network after each fix.

| Case | Symptom | Cause |
|---|---|---|
| [1](#case-1-ipv6-routes-missing-on-ios-xr) | IPv4 works, no IPv6 routes | IPv6 not enabled on the IOS XR interface |
| [2](#case-2-interface-names-on-crpd) | IS-IS does not use the interface | `eth1.0` instead of `eth1` |
| [3](#case-3-asking-for-the-right-instance-on-crpd) | Cannot select the instance in `show` commands | The selector is `igp-instance` |
| [4](#case-4-group-inheritance-after-migrating-pe1) | No adjacencies after a migration | The group did not cover named instances |
| [5](#case-5-missing-is-is-adjacency-on-a-redundant-link) | One EDGE-1 adjacency missing | Interface not configured in the instance |
| [6](#case-6-asbr2-under-the-wrong-name) | Instance name does not match the design | ASBR2 configured under BACKBONE |

## Case 1: IPv6 routes missing on IOS XR

**Symptom.** The adjacency was up and IPv4 routes were there, but there were no IPv6 routes from IS-IS.

**Expected behavior.** Both topologies on the adjacency, and one set of routes per family.

**Diagnosis.** The adjacency state alone is misleading here. I look at which topologies it carries and then at the IPv6 routes:

```text title="Cisco IOS XR"
show isis instance EDGE-1 neighbors detail
show route ipv6 isis
```

**Cause.** IOS XR needs the IPv6 address family in two places, the instance and each interface. The inherited configuration did not have it under the interface, so the router did not take part in MT 2 on that link. RFC 5120 allows the adjacency to form with MT 0 alone, which is why IPv4 kept working.

**Fix.** I added the address family to the interface part of the group. These are the lines as they are in `ISP-G` now:

```text title="Cisco IOS XR: extract from group ISP-G"
 router isis '.*'
  interface 'GigabitEthernet.*'
   address-family ipv6 unicast
    metric 280 level 2
```

**After the change.** The neighbors on ISP1-PE2 list `'IPv4 Unicast' 'IPv6 Unicast'` ([Figure 18](verification.md#figure-18)), and ISP1-ASBR1 has an IPv6 route from IS-IS ([Figure 21](verification.md#figure-21)).

**Lesson.** An adjacency that is up says nothing about a specific address family. `Topologies` is the field to check.

## Case 2: Interface names on cRPD

**Symptom.** IS-IS did not run on the transport interfaces when I configured them as `eth1.0` and `eth2.0`.

**Expected behavior.** Elsewhere in Junos, protocols refer to logical units, such as `ge-0/0/0.0`. The configuration followed that form.

**Diagnosis.** The names in the IS-IS configuration have to match the ones the container has. cRPD uses the interfaces of the Linux network namespace.

**Cause.** In this environment, the interfaces are `eth1` and `eth2`, without a unit.

**Fix.** I used the Linux names in the instances and in the group wildcard:

```text title="Juniper cRPD: ISP1-P3"
set protocols isis-instance EDGE-1 interface eth1
set protocols isis-instance EDGE-1 interface eth2
set groups ISP-G protocols isis-instance <*> interface <eth*> point-to-point
```

**After the change.** The adjacencies on ISP1-PE1 appear on `eth1` and `eth2` ([Figure 17](verification.md#figure-17)).

**Lesson.** cRPD has the Junos routing stack, but its interfaces belong to Linux. The loopback follows the same rule: it is `lo`, not `lo0.0`.

## Case 3: Asking for the right instance on cRPD

**Symptom.** I could not get the adjacencies of a named IS-IS instance with the selector I expected.

**Expected behavior.** A way to limit each `show isis` command to one IS-IS instance, as `show isis instance EDGE-1` does on IOS XR.

**Diagnosis.** Junos already uses `instance` for routing instances. These IS-IS instances all live in the `master` routing instance, so that keyword selects something else.

**Cause.** The selector for a named IS-IS instance is `igp-instance`.

**Fix.**

```text title="Juniper cRPD"
show isis adjacency igp-instance EDGE-1 detail
show isis database igp-instance EDGE-1
```

**After the change.** The output names both: `ISIS instance: EDGE-1, Routing Instance: master` ([Figure 17](verification.md#figure-17)).

**Lesson.** Juniper documents `igp-instance` for [`show isis overview`](https://www.juniper.net/documentation/us/en/software/junos/cli-reference/topics/ref/command/show-isis-overview.html). The reference page I checked for `show isis adjacency` does not list it, but it works in this cRPD release. The CLI help on the router is the better source for this kind of detail.

## Case 4: Group inheritance after migrating PE1

The configuration committed and looked right, but the group had no effect on the new instance.

**Symptom.** I moved ISP1-PE1 from the default IS-IS instance to a named instance, EDGE-1. After the commit it had no adjacencies and no IS-IS routes.

**Expected behavior.** The same two adjacencies as before, now under EDGE-1, since the interfaces, NET and group had not changed.

**Diagnosis.** The explicit configuration was correct: it had the group, the interfaces and the NET. The useful command is the one that shows what was inherited:

```text title="Juniper cRPD"
show configuration protocols | display inheritance no-comments
show isis adjacency igp-instance EDGE-1 detail
show isis database igp-instance EDGE-1
```

**Cause.** `ISP-G` only had statements under `protocols isis`. The new instance is under `protocols isis-instance`, a different hierarchy. `apply-groups ISP-G` was valid but matched nothing, so EDGE-1 ran without `point-to-point`, `topologies ipv6-unicast`, the metrics and the Level 1 setting. The missing `point-to-point` alone would explain the lost adjacencies, because a broadcast interface does not form one with a point-to-point neighbor. I did not isolate it as the only reason.

**Fix.** I extended the group with a wildcard for named instances:

```text title="Juniper cRPD: statements for named instances in ISP-G"
set groups ISP-G protocols isis-instance <*> interface lo level 2 metric 180
set groups ISP-G protocols isis-instance <*> interface lo level 2 ipv6-unicast-metric 280
set groups ISP-G protocols isis-instance <*> interface lo passive
set groups ISP-G protocols isis-instance <*> interface <eth*> ldp-synchronization
set groups ISP-G protocols isis-instance <*> interface <eth*> level 2 metric 180
set groups ISP-G protocols isis-instance <*> interface <eth*> level 2 ipv6-unicast-metric 280
set groups ISP-G protocols isis-instance <*> interface <eth*> hello-padding disable
set groups ISP-G protocols isis-instance <*> interface <eth*> point-to-point
set groups ISP-G protocols isis-instance <*> level 1 disable
set groups ISP-G protocols isis-instance <*> level 2 wide-metrics-only
set groups ISP-G protocols isis-instance <*> topologies ipv6-unicast
set groups ISP-G protocols isis-instance <*> overload timeout 180
```

**After the change.** [Figure 17](verification.md#figure-17) shows the full recovery on one screen: every inherited statement inside EDGE-1, both adjacencies up with both topologies, and four LSPs. Forwarding followed, with no loss to any EDGE-1 loopback ([Figure 19](verification.md#figure-19) and [Figure 20](verification.md#figure-20)).

**Lesson.** A group that matches nothing is not an error, so the commit gives no warning. The inheritance has to be checked before the commit: `show | display inheritance` in configuration mode, compared with the old instance. `commit confirmed` adds a safety net, because the router goes back on its own if the change is not confirmed.

## Case 5: Missing IS-IS Adjacency on a Redundant Link

**Symptom.** ISP1-P1 and ISP1-PE2 had no direct adjacency.

**Expected behavior.** Four adjacencies in EDGE-1, two for each PE.

**Diagnosis.** A ping can miss this problem, because traffic can go around the other side of the ring. The neighbor count cannot: in the topology, ISP1-PE2 has two neighbors in EDGE-1.

**Cause.** `GigabitEthernet0/0/0/1` was missing from EDGE-1 on ISP1-P1.

**Fix.**

```text title="Cisco IOS XR: ISP1-P1"
router isis EDGE-1
 interface GigabitEthernet0/0/0/1
```

The group supplied the metrics, address families and point-to-point setting.

**After the change.** [Figure 07](implementation.md#figure-07) shows the interface in EDGE-1, and [Figure 18](verification.md#figure-18) shows `Total neighbor count: 2`. The uptimes also tell the story. At 00:10:32 UTC the adjacency with ISP1-P3 had been up for 01:01:29 and the one with ISP1-P1 for only 00:17:00, so it came up about 44 minutes later.

**Lesson.** Reachability does not prove redundancy. Adjacencies have to be counted against the design.

## Case 6: ASBR2 under the wrong name

**Symptom.** Nothing was broken. ISP1-ASBR2 had its IS-IS instance named BACKBONE, although it belongs to EDGE-2.

**Expected behavior.** The name of the instance matches the domain in the design.

**Diagnosis.** The name is local, so the protocol does not notice. Only a comparison between the configuration and the domain table shows it.

**Cause.** The initial configuration used the wrong name.

**Fix.** I removed the BACKBONE instance, created EDGE-2 with the same NET, loopback addresses and transport interface, checked the configuration and committed. The captured result is:

```text title="Juniper cRPD: ISP1-ASBR2, configuration after the migration"
set protocols isis-instance EDGE-2 apply-groups ISP-G
set protocols isis-instance EDGE-2 interface eth1
set protocols isis-instance EDGE-2 interface lo passive
set protocols isis-instance EDGE-2 net 49.0001.0101.4001.0032.00
```

I did not save the session, so the block below is a recommended procedure and not a transcript. It makes the whole change in one commit, which avoids a period with no instance, and it goes back automatically if the second commit does not arrive:

```text title="Juniper cRPD: recommended procedure, configuration mode"
delete protocols isis-instance BACKBONE
set protocols isis-instance EDGE-2 apply-groups ISP-G
set protocols isis-instance EDGE-2 interface eth1
set protocols isis-instance EDGE-2 interface lo passive
set protocols isis-instance EDGE-2 net 49.0001.0101.4001.0032.00
show | compare
show protocols | display inheritance no-comments
commit check
commit confirmed 5
commit
```

Between the last two commands, the adjacency, database, routes and a ping have to be checked.

**After the change.** [Figure 22](verification.md#figure-22) has the four checks on one screen:

| Check | Result |
|---|---|
| Adjacency | ISP1-P4 up on `eth1`, Level 2, both topologies |
| LSDB | Two Level 2 LSPs, no Level 1 LSPs |
| RIB | One IS-IS route in `inet.0` and one in `inet6.0`, both to the ISP1-P4 loopback |
| Forwarding | 5 of 5 replies in IPv4 and 5 of 5 in IPv6 |

**Lesson.** A wrong name does not break the network, but it misleads whoever troubleshoots it next. It is still a migration: the instance is deleted and created, so the adjacency goes down and has to be checked again.
