---
title: BGP-LU Troubleshooting
description: Nine problems found while building BGP Labeled Unicast on Cisco IOS XR and Juniper cRPD, with cause, fix and limits.
---

# BGP-LU Troubleshooting { .mc-heading--sapphire }

<p class="mc-subtitle">SAPPHIRE · AS65001</p>

The first five problems appeared between the first LDP session and the first ping across the three domains. The last four came later, from reviewing a network that already worked. I did not capture every faulty state while it was happening, and I did not break the network again to get a screenshot. Each case says what comes from a capture and what comes from my notes.

| Case | Layer | Platform |
|---|---|---|
| [1. MPLS was not enabled in the cRPD namespaces](#case-1-mpls-was-not-enabled-in-the-crpd-namespaces) | Forwarding | cRPD |
| [2. LDP was missing on ISP1-P2](#case-2-ldp-was-missing-on-isp1-p2) | Transport labels | cRPD |
| [3. LDP synchronization on links without LDP](#case-3-ldp-synchronization-on-links-without-ldp) | IGP metric | Both |
| [4. BGP routes that Junos did not advertise](#case-4-bgp-routes-that-junos-did-not-advertise) | BGP export | cRPD |
| [5. The wrong Cluster ID on ISP1-P2](#case-5-the-wrong-cluster-id-on-isp1-p2) | Route reflection | cRPD |
| [6. RR2 lost a change that had worked](#case-6-rr2-lost-a-change-that-had-worked) | Change management | cRPD |
| [7. P3 advertised fewer prefixes than P1](#case-7-p3-advertised-fewer-prefixes-than-p1) | BGP export | cRPD |
| [8. P2 had the same gap toward ASBR1](#case-8-p2-had-the-same-gap-toward-asbr1) | BGP export | cRPD |
| [9. Missing LDP configuration and IGP synchronization](#case-9-missing-ldp-configuration-and-igp-synchronization) | LDP and IS-IS | cRPD |

## Case 1: MPLS was not enabled in the cRPD namespaces

**Observed behavior.** IP forwarding through the cRPD routers worked, and labeled packets did not go through.

**Expected behavior.** A cRPD router with LDP and BGP-LU should receive a labeled packet, look up the label and forward it.

**Investigation.** Working IP forwarding ruled out the links and the IGP, so I looked at what cRPD needs from Linux. In the network namespace of the router, `net.mpls.platform_labels` was `0`, and MPLS input was disabled on the interfaces.

**Root cause.** cRPD writes MPLS routes into the Linux kernel, and the kernel has two independent switches. Both are closed by default, according to the [kernel documentation](https://docs.kernel.org/networking/mpls-sysctl.html):

| Setting | Default | Effect of the default |
|---|---|---|
| `net.mpls.platform_labels` | 0 | The label table has no size, so MPLS forwarding is off |
| `net.mpls.conf.<interface>.input` | 0 | Labeled packets that arrive on the interface are discarded |

`rpd` does not report an error about this in the routing tables. LDP and BGP are IP protocols and they work normally.

**Corrective action.** I set the size of the label table to its maximum, 1048575, and enabled MPLS input on the transport interfaces of each cRPD router. These are the two settings:

```text title="Settings inside the network namespace of each cRPD router"
net.mpls.platform_labels = 1048575
net.mpls.conf.<transport-interface>.input = 1
```

I enabled input one interface at a time. Management interfaces, customer-facing interfaces and the links toward the route reflectors stay out. Accepting labeled packets from a customer or from the management network would let someone outside the core choose a path inside it. An MX router does the same job with `family mpls` on each interface.

**Operational verification.** The label tables are populated ([Figure 15](label-distribution.md#figure-15)), and the pings from both PEs cross cRPD routers with labels ([Figure 31](verification.md#figure-31)). I have no capture of the kernel values.

**Remaining limitations.** The settings belong to the namespace, and a new container gets a new namespace. I have not checked what happens when one is recreated, so I treat this as a step to repeat after each deployment.

**Engineering lesson.** On a containerized router, *the control plane is up* and *the router can forward* are different statements. I now check the kernel prerequisites before the first LDP session.

## Case 2: LDP was missing on ISP1-P2

**Observed behavior.** IS-IS was up on ISP1-P2, and LDP was not running on its transport interfaces.

**Expected behavior.** Every link between two MPLS routers should have an LDP session. ISP1-P2 has four: three in BACKBONE and one toward ISP1-ASBR1.

**Investigation.** I compared the interfaces in IS-IS with the interfaces in LDP. The lists have to match on every transport link, and here they did not.

**Root cause.** On IOS XR, the IS-IS group applies `mpls ldp auto-config`, and LDP follows the IGP. On cRPD there was no equivalent in my configuration. LDP needs its own list of interfaces, and on ISP1-P2 it was not there. I had one mechanism on one vendor and assumed the same result on the other.

**Corrective action.** I enabled LDP on `eth1`, `eth2`, `eth3` and `eth5`. `eth4` goes to ISP1-RR2 and stays without LDP on purpose, because a route reflector does not switch labels.

**Operational verification.** ISP1-P2 now has nine LDP routes in `inet.3`, and one of them is ISP1-ASBR1 through `eth5` ([Figure 35](#figure-35)). ISP1-P3 receives label 20 from ISP1-P5 for ISP1-P2, so the backbone also has labels for it ([Figure 15](label-distribution.md#figure-15)).

**Remaining limitations.** Of the four LDP sessions, I only have a capture of the one with ISP1-P4 ([Figure 59](#figure-59)). For the others, the labels prove that bindings were exchanged, not the state of each session.

**Engineering lesson.** An IGP hides a missing LDP interface, because IP takes the same path without labels. The IS-IS and LDP interfaces have to be compared on every router. ISP1-ASBR2 had the same omission, and it took longer to find ([Case 9](#case-9-missing-ldp-configuration-and-igp-synchronization)).

## Case 3: LDP synchronization on links without LDP

**Observed behavior.** With LDP working in the core, the links toward the route reflectors still had the IPv4 metric 16777214.

**Expected behavior.** Those links should have their configured metric.

**Investigation.** It was the same value that the whole network had [before LDP](../isis/multi-topology.md#ldp-synchronization-before-ldp). This time LDP was running, but not on the links toward RR1 and RR2.

**Root cause.** LDP synchronization raises the metric of a link until LDP is operational on it ([RFC 5443](https://www.rfc-editor.org/rfc/rfc5443)). My IS-IS group applies it to all the core interfaces, and the links to the reflectors match the group. They will never have LDP, so they were waiting for something that was not going to happen.

**Corrective action.** I kept the group and added an exception for one interface on ISP1-P2:

```text title="ISP1-P2, Juniper cRPD: exception for the link to ISP1-RR2"
set protocols isis-instance BACKBONE interface eth4 ldp-synchronization disable
```

**Operational verification.** I have no capture of the metric after the change. The BGP session between ISP1-P2 and ISP1-RR2 is up ([Figure 24](verification.md#figure-24)), although it would also be up with the maximum metric, since that value keeps the link usable.

**Remaining limitations.** The link from ISP1-P1 to ISP1-RR1 needs the same exception on IOS XR, and I have not applied it. It has no effect on transport today: each reflector has one link, so there is no better path to lose. It is still an incorrect metric that can confuse the next person who reads the LSDB.

**Engineering lesson.** A group makes the common case easy and hides the exception. When a feature depends on another protocol, I have to ask which links in the group will never run that protocol.

## Case 4: BGP routes that Junos did not advertise

**Observed behavior.** ISP1-P2 had the BGP-LU route to ISP1-ASBR1, accepted and valid, and did not advertise it to the route reflectors. ISP1-P3 did the same with the PE loopbacks. The policy accepted those routes.

**Expected behavior.** An aggregation router should send to the backbone all the loopbacks it learns from its clients.

**Investigation.** The detail of the route on ISP1-P2 has the answer. I took this capture after the fix, and the state of the route is the same:

<figure id="figure-35" class="mc-shot" markdown="1">
<figcaption><small>Figure 35</small>ISP1-ASBR1 on ISP1-P2: IS-IS is active and BGP is not</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show route 10.140.10.31/32 exact detail on ISP1-P2, with an active IS-IS route and an inactive BGP route.](../../../assets/figures/sapphire-bgp-lu/p2-bgp-lu-route-preference.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/p2-bgp-lu-route-preference.webp){ .mc-zoom }
</div>
</figure>

| Route | Preference | State |
|---|---|---|
| IS-IS, instance EDGE-2 | 18 | Active |
| BGP, from `10.140.10.31`, label 3 | 170 | Accepted, `Inactive reason: Route Preference` |
| LDP, in `inet.3` | 9 | Active in its own table |

**Root cause.** Two correct behaviors meet here. ISP1-ASBR1 is a neighbor of ISP1-P2, so IS-IS knows its loopback and wins with a better preference. By default, Junos only exports active routes to BGP. The route never reached the export policy, so changing the policy would not have helped.

The same situation exists on ISP1-P1 with the PE loopbacks, and there was no problem. IOS XR advertises the best path of the BGP table, whatever the RIB prefers.

**Corrective action.** I added [`advertise-inactive`](https://www.juniper.net/documentation/us/en/software/junos/cli-reference/topics/ref/statement/advertise-inactive-edit-protocols-bgp.html) to group `RR` on ISP1-P2 and ISP1-P3. It makes Junos advertise the best BGP route even if another protocol is active for that prefix.

I did not consider changing the preference of BGP. It would have made the route active, but it would also have replaced the IGP path inside the domain.

**Operational verification.** ISP1-P2 advertises `10.140.10.31/32` to RR1 with label 45 ([Figure 10](route-reflection.md#figure-10)). The line has no `*`, so the route is still inactive and is advertised anyway. RR1 receives three prefixes from ISP1-P3 ([Figure 23](verification.md#figure-23)).

### What remained

I added the statement only to the groups that had the problem in front of me. The same rule was still affecting three others: `RR-CLIENT` on RR2, `CUST` on ISP1-P3 and `CUST` on ISP1-P2. Cases [6](#case-6-rr2-lost-a-change-that-had-worked), [7](#case-7-p3-advertised-fewer-prefixes-than-p1) and [8](#case-8-p2-had-the-same-gap-toward-asbr1) close them.

**Remaining limitations.** `advertise-inactive` is not a requirement of BGP-LU. It is necessary where the prefix also comes from a protocol with better preference, which is normal on the border between two IGP domains.

**Engineering lesson.** On Junos, *BGP has the route* and *BGP can advertise the route* are separate questions. Now I read `Inactive reason` before I look at the policy, and I check every group that depends on the same behavior.

## Case 5: The wrong Cluster ID on ISP1-P2

**Observed behavior.** Group `CUST` on ISP1-P2 had `cluster 10.140.10.23`, the ID of ISP1-P3.

**Expected behavior.** ISP1-P2 and ISP1-P3 have different clients in different domains, so each needs its own Cluster ID.

**Investigation.** I compared the configuration with the design, where the Cluster ID of each aggregation router is its own loopback.

**Root cause.** A wrong value, most likely from reusing the block of ISP1-P3. The configuration was valid, so `commit` had no reason to complain, and the BGP sessions did not depend on it.

The effect would have appeared somewhere else. A reflector ignores a route that has its own Cluster ID in the Cluster List ([RFC 4456, section 8](https://www.rfc-editor.org/rfc/rfc4456#section-8)). The routes from ISP1-ASBR1 would have carried `10.140.10.23`, and ISP1-P3 would have discarded them as a loop. The PEs would have had one path to ISP1-ASBR1 instead of two. This is what the standard says should happen. I did not capture it.

**Corrective action.** I changed the Cluster ID of the group to `10.140.10.22`.

**Operational verification.** The new value is in the configuration ([Figure 08](crpd.md#figure-08)), in the advertisement to RR1 ([Figure 10](route-reflection.md#figure-10)) and at the end of the Cluster List on both PEs. ISP1-P3 has the route and gives it label 41, and the PEs have two paths ([Figure 27](verification.md#figure-27)).

**Remaining limitations.** I compared the Cluster IDs by hand. Nothing in the lab checks yet that they are unique.

**Engineering lesson.** A repeated Cluster ID removes redundancy without bringing any session down. It is a good reason to check the number of paths and not only that one exists. Sharing the ID is correct on RR1 and RR2, because they serve the same clients.

## Case 6: RR2 lost a change that had worked

**Initial condition.** I had added `advertise-inactive` to group `RR-CLIENT` on ISP1-RR2 with `commit confirmed`. Hours later, the statement was not in the configuration:

<figure id="figure-36" class="mc-shot" markdown="1">
<figcaption><small>Figure 36</small>Before: BGP on ISP1-RR2 without advertise-inactive</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show configuration protocols bgp on ISP1-RR2 before the correction.](../../../assets/figures/sapphire-bgp-lu/rr2-route-reflector-config.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/rr2-route-reflector-config.webp){ .mc-zoom }
</div>
</figure>

**Expected behavior.** Both reflectors should give ISP1-P5 the same set of loopbacks. SAPPHIRE has nine in BGP-LU. ISP1-P5 originates one of them, so the correct number is eight.

**Observed behavior.** RR2 reflected four, the loopbacks of the PEs and the ASBRs:

<figure id="figure-37" class="mc-shot" markdown="1">
<figcaption><small>Figure 37</small>Before: ISP1-RR2 reflects four prefixes to ISP1-P5</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show route advertising-protocol bgp 10.140.10.25 detail on ISP1-RR2 before the correction, with four prefixes.](../../../assets/figures/sapphire-bgp-lu/rr2-bgp-lu-reflection.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/rr2-bgp-lu-reflection.webp){ .mc-zoom }
</div>
</figure>

**Diagnostic commands.** I had two questions, and each needed its own command.

*Why these four?* `show route advertising-protocol bgp 10.140.10.25 detail` shows what leaves the router after every selection step. The four prefixes have a `*`, so they are active in `inet.0`. The missing ones, ISP1-P1 to ISP1-P4, are inside BACKBONE and RR2 also knows them through IS-IS. That is the pattern of [Case 4](#case-4-bgp-routes-that-junos-did-not-advertise), and it told me which statement was missing.

`show route 10.140.10.21/32 exact detail` confirms it for one of the missing prefixes. I took this capture after the correction:

??? abstract "`show route 10.140.10.21/32 exact detail` on ISP1-RR2"

    <figure id="figure-38" class="mc-shot" markdown="1">
    <figcaption><small>Figure 38</small>The route to ISP1-P1 on ISP1-RR2</figcaption>
    <div class="mc-canvas" tabindex="0" markdown="1">
    [![Terminal output of show route 10.140.10.21/32 exact detail on ISP1-RR2, with an active IS-IS route and an inactive BGP path.](../../../assets/figures/sapphire-bgp-lu/rr2-isis-bgp-route.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/rr2-isis-bgp-route.webp){ .mc-zoom }
    </div>
    </figure>

IS-IS is active with preference 18, and the BGP path is `Accepted` and inactive because of `Route Preference`. It is still inactive with the statement in place. The header says `2 announced`, so both routes are being passed on, and the one for BGP is the inactive one. `Metric2: 560` is also interesting: it is the IS-IS metric, because RR2 has no LDP and resolves the next hop in `inet.0`. A reflector can do that. It never forwards the traffic.

*Why is the statement missing, if I had applied it?* `show system commit` lists every commit with its time, user and method:

<figure id="figure-39" class="mc-shot" markdown="1">
<figcaption><small>Figure 39</small>Commit history of ISP1-RR2</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show system commit on ISP1-RR2, with two confirmed commits, a commit by root and the final commit by daniel.](../../../assets/figures/sapphire-bgp-lu/rr2-commit-history.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/rr2-commit-history.webp){ .mc-zoom }
</div>
</figure>

| Entry | Time, UTC | Event |
|---|---|---|
| 3 | 20:02:40 | My original change, `commit confirmed, rollback in 5mins` |
| 2 | 20:07:43 | A commit by `root via other`, five minutes and three seconds later |
| 1 | 23:08:20 | Corrective change, again with `commit confirmed` |
| 0 | 23:08:53 | Permanent commit by `daniel` |

**Root cause.** I never confirmed the first change. Entry 2 has no comment that says *rollback*, but the user, the time and the missing statement all agree with an automatic rollback when the five minutes ended. Junos did what I had asked. The mistake was mine.

Four commands take part in this, and they are easy to mix up:

| Command | What it does |
|---|---|
| `commit check` | Validates the candidate configuration. It activates nothing |
| `commit confirmed 5` | Activates the change now, and goes back in five minutes if nobody confirms it |
| `commit` | Activates the change permanently. After a `commit confirmed`, it is also the confirmation |
| `show system commit` | Shows the history, and whether a rollback is pending |

Leaving configuration mode does not confirm anything. The timer keeps running after `exit`, and the operational checks done in those minutes look perfect. Juniper also documents that a `commit check` inside the window [confirms the pending commit](https://www.juniper.net/documentation/us/en/software/junos/cli-reference/topics/ref/command/commit.html). I prefer an explicit `commit`, because it leaves its own entry in the history.

**Corrective configuration.**

```text title="ISP1-RR2, Juniper cRPD: configuration mode"
configure
set protocols bgp group RR-CLIENT advertise-inactive
show | compare
commit check
commit confirmed 5
```

I checked the advertisement and the sessions, and then made it permanent:

```text title="ISP1-RR2, Juniper cRPD: confirmation"
commit
exit
```

**Post-change verification.** The statement is in the [final configuration](crpd.md#figure-09), and RR2 now advertises eight prefixes to ISP1-P5 ([Figure 11](route-reflection.md#figure-11)). ISP1-P5 has the eight, all `Accepted` ([Figure 12](route-reflection.md#figure-12)).

<figure id="figure-40" class="mc-shot" markdown="1">
<figcaption><small>Figure 40</small>After: BGP sessions on ISP1-RR2</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show bgp summary on ISP1-RR2 after the correction, with five established peers, 11 paths and 4 active.](../../../assets/figures/sapphire-bgp-lu/rr2-after-bgp-summary.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/rr2-after-bgp-summary.webp){ .mc-zoom }
</div>
</figure>

The counters explain the change better than the list of prefixes:

| On ISP1-RR2 | Before | After |
|---|---:|---:|
| Prefixes advertised to ISP1-P5 | 4 | 8 |
| BGP paths, total | 11 | 11 |
| BGP paths, active | 4 | 4 |
| `inet.0` destinations and routes | 24 and 31 | 24 and 31 |
| Session uptime | About 2:19 | About 3:11 |

RR2 learned nothing new. The four extra routes were already there, accepted and inactive, because IS-IS wins those prefixes. The statement changed what BGP may export and left the routing table alone. In [Figure 11](route-reflection.md#figure-11) the four new prefixes have no `*`, which confirms it. The uptime also kept growing, with zero flaps and empty output queues, so no session was reset.

**Remaining limitations and lesson.** The change makes both reflectors equivalent in what they advertise. I have not turned one off to see the other work alone.

`commit confirmed` is still the right tool for a change like this one. The lesson is in the last step: `show system commit` before leaving the router. Entry 0 has to be a plain commit, with my name.

## Case 7: P3 advertised fewer prefixes than P1

**Initial condition.** ISP1-P1 and ISP1-P3 have the same role for the PEs. ISP1-P3 had `advertise-inactive` in group `RR`, from Case 4, and not in group `CUST`:

<figure id="figure-41" class="mc-shot" markdown="1">
<figcaption><small>Figure 41</small>Before: BGP groups on ISP1-P3</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show configuration protocols bgp on ISP1-P3 before the correction. Only group RR has advertise-inactive.](../../../assets/figures/sapphire-bgp-lu/p3-hierarchical-bgp-config.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/p3-hierarchical-bgp-config.webp){ .mc-zoom }
</div>
</figure>

**Expected behavior.** Each PE should learn from ISP1-P3 every SAPPHIRE loopback except its own.

**Observed behavior.** ISP1-P3 sent three prefixes to each PE: its own loopback and the two ASBRs. The PEs counted them in [Figure 25](verification.md#figure-25) and [Figure 26](verification.md#figure-26). From ISP1-P1 they accepted eight.

The command output on ISP1-P1 listed nine prefixes toward ISP1-PE1, one more than ISP1-PE1 accepted. Nine is the complete set, so it includes the loopback of ISP1-PE1 itself. A route that comes back to its originator is discarded because of the Originator ID, and it adds no reachability. That is why I compare what the receiver can use, and not the raw counters of two vendors.

**Diagnostic commands.** I looked at one missing prefix at a time on ISP1-P3:

```text title="ISP1-P3, Juniper cRPD"
show route 10.140.10.22/32 exact detail
show route 10.140.10.24/32 exact detail
show route 10.140.10.25/32 exact detail
```

`exact` keeps the output to one prefix, and `detail` adds the inactive reason. The first one is captured, and I took it after the correction. The table adds my notes for the other two:

??? abstract "`show route 10.140.10.22/32 exact detail` on ISP1-P3"

    <figure id="figure-42" class="mc-shot" markdown="1">
    <figcaption><small>Figure 42</small>The route to ISP1-P2 on ISP1-P3</figcaption>
    <div class="mc-canvas" tabindex="0" markdown="1">
    [![Terminal output of show route 10.140.10.22/32 exact detail on ISP1-P3, with an active IS-IS route and two inactive BGP paths.](../../../assets/figures/sapphire-bgp-lu/p3-isis-bgp-route.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/p3-isis-bgp-route.webp){ .mc-zoom }
    </div>
    </figure>

| Field | ISP1-P2 | ISP1-P4 | ISP1-P5 |
|---|---:|---:|---:|
| IS-IS preference | 18 | 18 | 18 |
| IS-IS metric | 540 | 360 | 360 |
| BGP preference | 170/-101 | 170/-101 | 170/-101 |
| BGP paths | 2 | 2 | 2 |
| Received BGP label | 3 | 3 | 3 |
| LDP preference, in `inet.3` | 9 | 9 | 9 |

The two BGP paths were accepted, and each one lost for a different reason:

| Path | Inactive reason | Lost against |
|---|---|---|
| From RR1 | `Route Preference` | IS-IS. It is the best BGP path |
| From RR2 | `Not Best in its group - Update source` | The BGP path from RR1 |

**Root cause.** The output contains four separate decisions:

1. **BGP best path.** Between RR1 and RR2, BGP prefers RR1 because of its lower address.
2. **Route preference.** In `inet.0`, that best BGP path competes with IS-IS, and 18 beats 170. IS-IS becomes active.
3. **Next-hop resolution.** The BGP next hops resolve through LDP in `inet.3`. For ISP1-P2, `Push 20` and `Metric2: 1` show it. The 9 of LDP does not compete with the 18 of IS-IS here, because they are in different tables. Transport was not the problem.
4. **Eligibility to be advertised.** Junos exports active routes to BGP. The best BGP path was not active, so it was not a candidate, and the export policy never saw it.

Only the fourth one needed a change. The IGP route is the right one for forwarding inside the backbone, and I wanted to keep it.

**Corrective configuration.**

```text title="ISP1-P3, Juniper cRPD: configuration mode"
configure
set protocols bgp group CUST advertise-inactive
show | compare
commit check
commit confirmed 5
```

`advertise-inactive` does not open the door to every inactive path. It makes the *best BGP path* eligible when another protocol has the active route. The path from RR2 is still not advertised, and `BGP-LU-EXPORT` still filters and sets the next hop. I did not touch preferences, metrics, timers, the Cluster ID or the policy.

The confirmed commit was at 23:15:21 UTC and the permanent one at 23:17:07 UTC, on December 26, 2026. The history shows both:

<figure id="figure-43" class="mc-shot" markdown="1">
<figcaption><small>Figure 43</small>Commit history of ISP1-P3</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show system commit on ISP1-P3. Entry 1 is a confirmed commit at 23:15:21 UTC and entry 0 is the permanent commit at 23:17:07 UTC.](../../../assets/figures/sapphire-bgp-lu/p3-commit-history.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/p3-commit-history.webp){ .mc-zoom }
</div>
</figure>

Entry 0 is a plain commit, so nothing is pending. Entries 2 and 3 are an earlier confirmed commit that was also made permanent.

**Post-change verification.** I checked the sender first and then both receivers.

<figure id="figure-44" class="mc-shot" markdown="1">
<figcaption><small>Figure 44</small>After: ISP1-P3 advertises eight prefixes to ISP1-PE1</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show route advertising-protocol bgp 10.140.10.11 on ISP1-P3 after the correction, with eight prefixes and next hop Self.](../../../assets/figures/sapphire-bgp-lu/p3-after-advertisement-pe1.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/p3-after-advertisement-pe1.webp){ .mc-zoom }
</div>
</figure>

I took this capture inside the confirmation window, and Junos says so above the prompt: `commit confirmed will be rolled back in 4 minutes`. The `*` marks the three prefixes that were already advertised. The other five are inactive on ISP1-P3 and are here because of the new statement. ISP1-P2, P4 and P5 were the ones I was looking for. ISP1-PE2 and ISP1-P1 came with them, for the same reason.

The advertisement to ISP1-PE2 is from after the permanent commit, and the banner is gone:

<figure id="figure-45" class="mc-shot" markdown="1">
<figcaption><small>Figure 45</small>After: ISP1-P3 advertises eight prefixes to ISP1-PE2</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show route advertising-protocol bgp 10.140.10.12 on ISP1-P3 after the correction, with eight prefixes and next hop Self.](../../../assets/figures/sapphire-bgp-lu/p3-after-advertisement-pe2.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/p3-after-advertisement-pe2.webp){ .mc-zoom }
</div>
</figure>

<figure id="figure-46" class="mc-shot" markdown="1">
<figcaption><small>Figure 46</small>After: ISP1-PE1 receives eight prefixes from ISP1-P3</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show route receive-protocol bgp 10.140.10.23 on ISP1-PE1, with eight prefixes.](../../../assets/figures/sapphire-bgp-lu/pe1-received-from-p3.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/pe1-received-from-p3.webp){ .mc-zoom }
</div>
</figure>

<figure id="figure-47" class="mc-shot" markdown="1">
<figcaption><small>Figure 47</small>After: ISP1-PE2 receives eight prefixes from ISP1-P3</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show bgp ipv4 labeled-unicast neighbors 10.140.10.23 routes on ISP1-PE2, with eight prefixes and one best path.](../../../assets/figures/sapphire-bgp-lu/pe2-received-from-p3.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/pe2-received-from-p3.webp){ .mc-zoom }
</div>
</figure>

Receiving a route is not the same as using it, and the receivers show the difference:

| | ISP1-PE1, Junos | ISP1-PE2, IOS XR |
|---|---|---|
| Prefixes from ISP1-P3 | 8 | 8 |
| Selected | None is active | One is best, `10.140.10.23/32` |
| Compared with the earlier captures | 28 to 33 routes, still 22 destinations | BGP table version still 15 |

None of the five new paths was selected on either PE. On ISP1-PE2, the only `>` is on the loopback of ISP1-P3 itself, and a path without `>` does not go to the RIB. For the other seven prefixes the best path is still the one from ISP1-P1.

The sessions stayed up through the change:

<figure id="figure-48" class="mc-shot" markdown="1">
<figcaption><small>Figure 48</small>After: BGP sessions on ISP1-P3</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show bgp summary on ISP1-P3 after the correction, with four established peers, 18 paths and 2 active.](../../../assets/figures/sapphire-bgp-lu/p3-after-bgp-summary.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/p3-after-bgp-summary.webp){ .mc-zoom }
</div>
</figure>

ISP1-P3 accepts eight prefixes from each reflector. Only two of the 18 paths are active, the ones to the ASBRs, because IS-IS wins the rest. The sessions with the PEs are more than five hours old, with no flaps and empty queues.

**Remaining limitations and lesson.** The control plane now offers a second path for every loopback that the PEs need from outside. It is a condition for redundancy, not proof of it. I have not failed ISP1-P1, so I do not know if forwarding moves to ISP1-P3 or how long it takes.

What I take from this one is to validate from the receiver. The configuration of ISP1-P3 looked complete, all sessions were up, and the end-to-end pings worked. Only the count on the PEs showed that something was missing.

## Case 8: P2 had the same gap toward ASBR1

**Initial condition.** A later review of the captures showed the same difference on ISP1-P2. It also had `advertise-inactive` in `RR` and not in `CUST`:

<figure id="figure-49" class="mc-shot" markdown="1">
<figcaption><small>Figure 49</small>Before: BGP groups on ISP1-P2</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show configuration protocols bgp on ISP1-P2 before the correction. Only group RR has advertise-inactive.](../../../assets/figures/sapphire-bgp-lu/p2-before-bgp-config.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/p2-before-bgp-config.webp){ .mc-zoom }
</div>
</figure>

**Expected behavior.** ISP1-ASBR1 should receive the eight loopbacks that are not its own. This one matters more than it does for a PE, because ISP1-ASBR1 has a single BGP-LU neighbor. What ISP1-P2 does not send, it does not have.

**Observed behavior.** ISP1-P2 sent four:

<figure id="figure-50" class="mc-shot" markdown="1">
<figcaption><small>Figure 50</small>Before: ISP1-P2 advertises four prefixes to ISP1-ASBR1</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show route advertising-protocol bgp 10.140.10.31 on ISP1-P2 before the correction, with four active prefixes.](../../../assets/figures/sapphire-bgp-lu/p2-before-advertisement-asbr1.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/p2-before-advertisement-asbr1.webp){ .mc-zoom }
</div>
</figure>

The missing ones were the loopbacks of ISP1-P1, P3, P4 and P5. The pings between PEs and ASBRs never showed it, because they only need the edge loopbacks.

**Diagnostic commands.** I took one of the missing prefixes and looked at the route:

??? abstract "`show route 10.140.10.21/32 exact detail` on ISP1-P2"

    <figure id="figure-51" class="mc-shot" markdown="1">
    <figcaption><small>Figure 51</small>Before: the route to ISP1-P1 on ISP1-P2</figcaption>
    <div class="mc-canvas" tabindex="0" markdown="1">
    [![Terminal output of show route 10.140.10.21/32 exact detail on ISP1-P2, with an active IS-IS route, two inactive BGP paths and the start of the LDP route in inet.3.](../../../assets/figures/sapphire-bgp-lu/p2-isis-bgp-route.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/p2-isis-bgp-route.webp){ .mc-zoom }
    </div>
    </figure>

The header says `3 entries, 1 announced`. IS-IS is active with preference 18 and metric 360. The BGP path from RR1 is inactive because of `Route Preference`, and the one from RR2 because of `Not Best in its group - Update source`.

The ages tell a second story. The path from RR1 is almost four hours old, and the one from RR2 only 26 minutes. That takes it back to the correction of [Case 6](#case-6-rr2-lost-a-change-that-had-worked). Until then, ISP1-P2 had this prefix from one reflector only.

**Root cause.** The same as in [Case 7](#case-7-p3-advertised-fewer-prefixes-than-p1): the best BGP path exists, IS-IS is active for that prefix, and `CUST` could only export active routes.

**Corrective configuration.**

```text title="ISP1-P2, Juniper cRPD: configuration mode"
configure
set protocols bgp group CUST advertise-inactive
show | compare
commit check
commit confirmed 5
```

The export policy, the Cluster ID, the metrics and the preferences stayed as they were. The [final configuration](crpd.md#figure-08) has the statement in both groups.

**Post-change verification.** First the sender:

<figure id="figure-52" class="mc-shot" markdown="1">
<figcaption><small>Figure 52</small>After: ISP1-P2 advertises eight prefixes to ISP1-ASBR1</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show route advertising-protocol bgp 10.140.10.31 detail on ISP1-P2 after the correction, with eight prefixes, their labels and next hop Self.](../../../assets/figures/sapphire-bgp-lu/p2-after-advertisement-asbr1.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/p2-after-advertisement-asbr1.webp){ .mc-zoom }
</div>
</figure>

The four new prefixes have no `*` and now say `3 entries, 2 announced`. ISP1-P2 assigned them labels 46 to 49, because it is the next hop for all of them. Its own loopback goes with label 3.

The sessions did not notice the change, and the commit is permanent:

<figure id="figure-53" class="mc-shot" markdown="1">
<figcaption><small>Figure 53</small>After: BGP sessions on ISP1-P2</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show bgp summary on ISP1-P2 after the correction, with three established peers, 15 paths and 3 active.](../../../assets/figures/sapphire-bgp-lu/p2-after-bgp-summary.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/p2-after-bgp-summary.webp){ .mc-zoom }
</div>
</figure>

<figure id="figure-54" class="mc-shot" markdown="1">
<figcaption><small>Figure 54</small>Commit history of ISP1-P2</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show system commit on ISP1-P2. Entry 1 is a confirmed commit at 23:36:47 UTC and entry 0 is the permanent commit at 23:37:17 UTC.](../../../assets/figures/sapphire-bgp-lu/p2-commit-history.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/p2-commit-history.webp){ .mc-zoom }
</div>
</figure>

Every session has been up for more than three and a half hours, much longer than the change. There are 15 paths and three active, the same as before. The commit was confirmed after 30 seconds, and entry 0 is a plain commit.

Then the receiver:

<figure id="figure-55" class="mc-shot" markdown="1">
<figcaption><small>Figure 55</small>After: ISP1-ASBR1 receives eight prefixes from ISP1-P2</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show bgp ipv4 labeled-unicast neighbors 10.140.10.22 routes on ISP1-ASBR1, with eight valid and best paths.](../../../assets/figures/sapphire-bgp-lu/asbr1-received-from-p2.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/asbr1-received-from-p2.webp){ .mc-zoom }
</div>
</figure>

ISP1-ASBR1 accepted the eight, and all of them have `>`. That is normal with only one BGP neighbor, since there is nothing to compare. *Best* is a BGP decision, and it does not say what the RIB did. For `10.140.10.22/32` I expect the RIB to keep the IS-IS route, because ISP1-P2 is in the same domain and IS-IS has a better administrative distance. I have no capture of the RIB or CEF on this router.

### ISP1-P4 as the IOS XR reference

EDGE-2 has the same role on two vendors, ISP1-P2 on Junos and ISP1-P4 on IOS XR. I checked ISP1-P4 before closing the case, and it needed no change:

<figure id="figure-56" class="mc-shot" markdown="1">
<figcaption><small>Figure 56</small>ISP1-P4 advertises eight prefixes to ISP1-ASBR2</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show bgp ipv4 labeled-unicast neighbors 10.140.10.32 advertised-routes on ISP1-P4, with eight prefixes and next hop 10.140.10.24.](../../../assets/figures/sapphire-bgp-lu/p4-advertisement-asbr2.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/p4-advertisement-asbr2.webp){ .mc-zoom }
</div>
</figure>

<figure id="figure-57" class="mc-shot" markdown="1">
<figcaption><small>Figure 57</small>ISP1-ASBR2 receives eight prefixes from ISP1-P4</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show route receive-protocol bgp 10.140.10.24 on ISP1-ASBR2, with eight prefixes, seven of them active.](../../../assets/figures/sapphire-bgp-lu/asbr2-received-from-p4.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/asbr2-received-from-p4.webp){ .mc-zoom }
</div>
</figure>

The `From` column shows that ISP1-P4 took seven prefixes from RR1 and originated the other one. Its [configuration](ios-xr.md#isp1-p4-the-same-role-in-edge-2) has nothing equivalent to `advertise-inactive`, and in this network it did not need it.

ISP1-ASBR2 runs Junos, so its output adds one detail. Seven routes have `*` and are active in `inet.0`. The exception is `10.140.10.24/32`, the loopback of ISP1-P4, which is in the same IS-IS domain. That is the expected result.

The same output lists `inet.0`, `mpls.0` and `inet6.0`, and not `inet.3`. On ISP1-PE1 and ISP1-P5 the same command does list it. So ISP1-ASBR2 had no LDP routes, and that is [Case 9](#case-9-missing-ldp-configuration-and-igp-synchronization).

**Remaining limitations and lesson.** These captures show what each ASBR received and selected. They do not show the forwarding entries, or the path of a packet from an ASBR back to a PE.

The three corrections were one missing statement in three places. When a group needs a correction, the same line deserves a check on every router with the same role.

The results of the three cases are together in [Verification](verification.md#after-the-corrections).

## Case 9: Missing LDP configuration and IGP synchronization

**Initial condition.** The output of ISP1-ASBR2 in [Case 8](#isp1-p4-as-the-ios-xr-reference) had no `inet.3`. ISP1-ASBR2 connects to the rest of SAPPHIRE through one link, to ISP1-P4. BGP-LU was up on it, and the pings from both PEs reached its loopback.

**Expected behavior.** That link joins two MPLS routers, so it should have an LDP session, like the other three core links of ISP1-P4. With LDP up, both sides use their configured IS-IS metric.

**Observed behavior.** ISP1-P4 had three LDP neighbors, and ISP1-ASBR2 was not one of them. LDP synchronization on that interface was `Not Achieved`. On ISP1-ASBR2, the IS-IS route to ISP1-P4 had metric 16777394.

**Diagnostic commands.** Two routers and two protocols take part, so I needed both ends:

| Command | Router | What it answers |
|---|---|---|
| `show mpls ldp neighbor` | ISP1-P4 | Which neighbors have a session, and over which interface |
| `show isis interface GigabitEthernet0/0/0/3` | ISP1-P4 | `LDPv4 Sync Status`: is IS-IS still waiting for LDP? |
| `show route 10.140.10.24/32 exact detail` | ISP1-ASBR2 | The IS-IS metric, the LDP route in `inet.3`, and `Metric2` in BGP |
| `show route table mpls.0` | ISP1-ASBR2 | Are there LDP labels, or only the reserved ones? |

The metric gives the answer before looking at LDP. 16777394 is 16777214 plus 180. The first number is what a link gets while it waits for LDP, as in the [IS-IS chapter](../isis/multi-topology.md#ldp-synchronization-before-ldp), and 180 is the loopback of ISP1-P4.

**Root cause.** ISP1-ASBR2 had no LDP on `eth1`. It is the same omission as in [Case 2](#case-2-ldp-was-missing-on-isp1-p2). On IOS XR, `mpls ldp auto-config` follows IS-IS, so ISP1-P4 was ready on its side. On cRPD, LDP needs its own interface list, and it was missing on this router.

The rest is a consequence. Without a session there was no LDP route in `inet.3`, and BGP resolved its next hop through IS-IS in `inet.0`. That is why `Metric2` had the same 16777394.

It stayed hidden because nothing failed. The BGP next hop is a direct neighbor, and with LDP the label for it would be Implicit Null. The packet leaves with the BGP-LU label alone in both cases. The high metric had no better path to lose against, because there is only one link.

**Corrective configuration.**

```text title="ISP1-ASBR2, Juniper cRPD: configuration mode"
set protocols ldp interface eth1
```

<figure id="figure-58" class="mc-shot" markdown="1">
<figcaption><small>Figure 58</small>LDP on ISP1-ASBR2, Juniper cRPD</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show configuration protocols ldp on ISP1-ASBR2, with interface eth1.](../../../assets/figures/sapphire-bgp-lu/asbr2-ldp-config.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/asbr2-ldp-config.webp){ .mc-zoom }
</div>
</figure>

[Download this excerpt, `protocols ldp` only](configs/isp1-asbr2-crpd-ldp.txt){ download }

I finished it with a permanent commit. Nothing changed in BGP or IS-IS, or on ISP1-P4.

**Post-change verification.** First the session, from ISP1-P4:

<figure id="figure-59" class="mc-shot" markdown="1">
<figcaption><small>Figure 59</small>After: four LDP neighbors on ISP1-P4</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show mpls ldp neighbor on ISP1-P4, with ISP1-P5, P3, P2 and ASBR2 in state Oper.](../../../assets/figures/sapphire-bgp-lu/p4-ldp-neighbors.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/p4-ldp-neighbors.webp){ .mc-zoom }
</div>
</figure>

ISP1-ASBR2 is the fourth neighbor, `Oper` over `GigabitEthernet0/0/0/3`. Its session is two and a half minutes old, and the other three have been up for more than four hours. This is also the first direct capture of the sessions with ISP1-P2, P3 and P5.

Then IS-IS, on the same interface:

??? abstract "`show isis interface GigabitEthernet0/0/0/3` on ISP1-P4"

    <figure id="figure-60" class="mc-shot" markdown="1">
    <figcaption><small>Figure 60</small>After: LDP synchronization achieved on ISP1-P4</figcaption>
    <div class="mc-canvas" tabindex="0" markdown="1">
    [![Terminal output of show isis interface GigabitEthernet0/0/0/3 on ISP1-P4, with LDPv4 Sync Status Achieved.](../../../assets/figures/sapphire-bgp-lu/p4-isis-ldp-sync.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/p4-isis-ldp-sync.webp){ .mc-zoom }
    </div>
    </figure>

`LDPv4 Sync Status` is `Achieved`. The IPv6 topology says `Disabled` for LDP sync, which is correct: synchronization is configured only for IPv4.

And the result on ISP1-ASBR2:

<figure id="figure-61" class="mc-shot" markdown="1">
<figcaption><small>Figure 61</small>After: the route to ISP1-P4 on ISP1-ASBR2</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show route 10.140.10.24/32 exact detail on ISP1-ASBR2, with an IS-IS route of metric 360, an inactive BGP path with Metric2 1 and an LDP route in inet.3.](../../../assets/figures/sapphire-bgp-lu/asbr2-isis-ldp-route.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/asbr2-isis-ldp-route.webp){ .mc-zoom }
</div>
</figure>

<figure id="figure-62" class="mc-shot" markdown="1">
<figcaption><small>Figure 62</small>After: label table of ISP1-ASBR2</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Terminal output of show route table mpls.0 on ISP1-ASBR2, with four reserved labels and LDP label 16.](../../../assets/figures/sapphire-bgp-lu/asbr2-mpls0.webp){ loading=lazy }](../../../assets/figures/sapphire-bgp-lu/asbr2-mpls0.webp){ .mc-zoom }
</div>
</figure>

| On ISP1-P4 and ISP1-ASBR2 | Before | After |
|---|---:|---:|
| LDP neighbors of ISP1-P4 | 3 | 4 |
| LDP synchronization on ISP1-P4 | Not Achieved | Achieved |
| Routes in `inet.3` on ISP1-ASBR2 | 0 | 1 |
| Entries in `mpls.0` on ISP1-ASBR2 | 4 | 6 |
| IS-IS metric from ISP1-ASBR2 to ISP1-P4 | 16777394 | 360 |
| BGP `Metric2` on ISP1-ASBR2 | 16777394 | 1 |

The *before* values come from my notes, except the `mpls.0` count, which is in [Figure 57](#figure-57). The new metric is 180 for the link plus 180 for the loopback. `Metric2` is now 1, the metric of the LDP route, so BGP resolves its next hop in `inet.3`. The two new entries in `mpls.0` are label 16 and `16(S=0)`: ISP1-ASBR2 assigned that label to ISP1-P4, and it pops it toward `eth1`.

IS-IS is still the active route for `10.140.10.24/32` in `inet.0`. LDP changed how BGP resolves the next hop, and not which protocol wins the prefix.

**Remaining limitations and lesson.** These captures verify the control plane: the session, the synchronization, the metric and the resolution. I did not repeat the traffic tests after the change, and ISP1-ASBR2 still has one link and one BGP-LU neighbor. Nothing here says how the network behaves when something fails.

A ping between loopbacks could not find this problem. The metric could, and so could a comparison of the IS-IS and LDP interfaces on each cRPD router. That comparison has to include the routers with a single link, where a mistake has no visible effect.

## Order of checks

After these nine cases, this is the order I follow when a loopback in another domain does not answer:

1. **Is the BGP route there, and is it active?** If it is missing, go one router back along the Cluster List and ask the same question.
2. **Does the previous router advertise it?** On Junos, check `Inactive reason` before the policy.
3. **Does the BGP next hop have a label?** `inet.3` on Junos, `show cef` on IOS XR.
4. **Is LDP on every transport link?** Compare its interfaces with those of IS-IS.
5. **Can the platform forward labels?** On cRPD, check the kernel settings on each transit router.
6. **Does the return path exist?** Repeat the same checks from the other end.
7. **Is the change permanent?** `show system commit` before leaving the router.
