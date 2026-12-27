---
title: BGP-LU Command Reference
description: Operational commands for BGP Labeled Unicast on Cisco IOS XR and Juniper Junos, with what to read and what it means.
---

# Command Reference { .mc-heading--sapphire }

<p class="mc-subtitle">Cisco IOS XR 24.2.11 · Juniper cRPD 26.2R1.7</p>

The commands are in the order of the questions I ask, from *which router is this* to *does the packet arrive*. The addresses are the ones in the lab. Where the site has a capture, there is a link to it.

## Platform and configuration

??? example "Identify the platform and version"

    === "Cisco IOS XR"

        ```text
        show version
        show install active summary
        ```

    === "Juniper Junos"

        ```text
        show version
        ```

    - **Shows:** software release, platform and uptime.
    - **Why:** defaults and available commands change between releases and platforms. A documentation page is only useful for the version in front of you.
    - **Key fields:** `Version` on IOS XR, `Junos` on cRPD, and the uptime.
    - **Healthy:** the version matches the inventory, and the uptime matches the last change.
    - **Symptom:** a short uptime explains missing labels, new label values and young BGP sessions.
    - **Platform limits:** both are containers. A restart also resets the settings that live in the network namespace.

??? example "Read the BGP configuration, with inheritance"

    === "Cisco IOS XR"

        ```text
        show running-config router bgp
        show running-config inheritance router bgp
        show bgp neighbor-group CUST configuration
        ```

    === "Juniper Junos"

        ```text
        show configuration protocols bgp
        show configuration protocols bgp | display inheritance no-comments
        show configuration policy-options policy-statement BGP-LU-EXPORT
        ```

    - **Shows:** the configuration as written, and after groups are expanded.
    - **Why:** a group that matches nothing gives no error.
    - **Key fields:** address family, next-hop-self, client status, Cluster ID and export policy.
    - **Healthy:** each neighbor has one role, and only the address and the Cluster ID change between routers with the same role.
    - **Symptom:** a statement is in the group and not in the expanded output.
    - **Captures:** [Figure 03](ios-xr.md#figure-03), [Figure 06](crpd.md#figure-06).
    - **Platform limits:** none for the configuration.

??? example "Apply a change and confirm it"

    === "Cisco IOS XR"

        ```text
        show commit changes diff
        commit confirmed 300
        commit
        show configuration commit list
        ```

    === "Juniper Junos"

        ```text
        show | compare
        commit check
        commit confirmed 5
        commit
        show system commit
        ```

    - **Shows:** the difference before the change, and who changed what afterward.
    - **Why:** an unconfirmed change disappears on its own, and the checks done before that look correct.
    - **Key fields:** `commit confirmed, rollback in 5mins`, the user and the time in `show system commit`.
    - **Healthy:** entry 0 is a plain commit from the person who made the change.
    - **Symptom:** a commit by `root via other` a few minutes after a confirmed commit fits an automatic rollback.
    - **Next step:** if the configuration is not what you applied, read the history before you apply it again.
    - **Captures:** [Figure 39](troubleshooting.md#figure-39), [Figure 43](troubleshooting.md#figure-43), [Figure 54](troubleshooting.md#figure-54).
    - **Vendor difference:** the timer is in seconds on IOS XR and in minutes on Junos. The first three commands run in configuration mode.

## BGP sessions

??? example "Session summary"

    === "Cisco IOS XR"

        ```text
        show bgp ipv4 labeled-unicast summary
        ```

    === "Juniper Junos"

        ```text
        show bgp summary
        ```

    - **Shows:** neighbors, state, uptime and number of prefixes.
    - **Why:** it is the first check, and it answers *is it up* and *is it sending anything*.
    - **Key fields:** `Up/Down` and `St/PfxRcd` on IOS XR. `Establ` and `Active/Received/Accepted/Damped` on Junos.
    - **Healthy:** a number under `St/PfxRcd`, or `Establ`, with the expected number of prefixes.
    - **Symptom:** `Idle` or `Active` in the state column. Zero received prefixes with the session up points to the sender's export or address family.
    - **Do not confuse:** `BGP table state: Active` on IOS XR is normal. Zero *active* prefixes on Junos means that other routes were better, not that the neighbor failed.
    - **Captures:** [Figure 23](verification.md#figure-23), [Figure 24](verification.md#figure-24).

??? example "Negotiated capabilities"

    === "Cisco IOS XR"

        ```text
        show bgp neighbors 10.140.10.22
        ```

    === "Juniper Junos"

        ```text
        show bgp neighbor 10.140.10.21
        ```

    - **Shows:** everything about one session, including the address families that both sides agreed on.
    - **Why:** a session can be up with IPv4 unicast only. BGP-LU needs AFI 1, SAFI 4 on both ends.
    - **Key fields:** `Address family IPv4 Labeled-unicast` advertised *and* received on IOS XR. `NLRI for this session` on Junos, with `inet-labeled-unicast`.
    - **Healthy:** the labeled family appears on both sides.
    - **Symptom:** the family is advertised and not received. The other end does not have it configured.

## Received and advertised routes

??? example "What a neighbor sends"

    === "Cisco IOS XR"

        ```text
        show bgp ipv4 labeled-unicast neighbors 10.140.10.21 routes
        show bgp ipv4 labeled-unicast received-label
        ```

    === "Juniper Junos"

        ```text
        show route receive-protocol bgp 10.140.10.21 detail
        ```

    - **Shows:** the prefixes from one neighbor, and the label of each one.
    - **Why:** it separates *they did not send it* from *I did not use it*.
    - **Key fields:** prefix, next hop, `Rcvd Label` or `Route Label`.
    - **Healthy:** the next hop is the neighbor when it is an aggregation router, and another P router when it is a reflector.
    - **Symptom:** the next hop is the address of a route reflector, which would attract traffic to it.
    - **Next step:** compare the count with a second router in the same role. A difference points to the sender, and its advertised routes are the next command.
    - **Do not confuse:** received, accepted, best and installed are four states. `>` on IOS XR and `*` on Junos mark the selected route.
    - **Captures:** [Figure 12](route-reflection.md#figure-12), [Figure 46](troubleshooting.md#figure-46), [Figure 47](troubleshooting.md#figure-47), [Figure 55](troubleshooting.md#figure-55), [Figure 57](troubleshooting.md#figure-57).
    - **Vendor difference:** the Junos command shows routes before the import policy changes them. On IOS XR, seeing them before the policy needs `soft-reconfiguration inbound`.

??? example "What this router advertises"

    === "Cisco IOS XR"

        ```text
        show bgp ipv4 labeled-unicast neighbors 10.140.10.91 advertised-routes
        ```

    === "Juniper Junos"

        ```text
        show route advertising-protocol bgp 10.140.10.91 detail
        ```

    - **Shows:** the routes that go to one neighbor, after the export policy.
    - **Why:** this is where a missing prefix usually appears.
    - **Key fields:** `Nexthop: Self`, `Route Label`, `Cluster ID` and `Originator ID` on Junos.
    - **Healthy:** an aggregation router shows itself as next hop. A reflector shows the original one.
    - **Symptom:** the prefix is in the BGP table and not in this output. On Junos, check if it is active.
    - **Reading tip:** on Junos, a route without `*` is inactive and is only here because of `advertise-inactive`.
    - **Next step:** if a prefix is missing here, `show route <prefix> exact detail` on the same router gives the reason.
    - **Captures:** [Figure 10](route-reflection.md#figure-10), [Figure 11](route-reflection.md#figure-11), [Figure 44](troubleshooting.md#figure-44), [Figure 52](troubleshooting.md#figure-52), [Figure 56](troubleshooting.md#figure-56).

## Best path and reflection

??? example "All the paths to a prefix"

    === "Cisco IOS XR"

        ```text
        show bgp ipv4 labeled-unicast 10.140.10.31/32
        show bgp ipv4 labeled-unicast 10.140.10.31/32 bestpath-compare
        ```

    === "Juniper Junos"

        ```text
        show route 10.140.10.31/32 exact detail
        ```

    - **Shows:** every path, which one won and its attributes.
    - **Why:** it answers most BGP-LU questions by itself.
    - **Key fields:** `Received Label`, `best`, `Originator` and `Cluster list` on IOS XR. `Protocol next hop`, `Label operation`, `State` and `Inactive reason` on Junos.
    - **Healthy:** two paths on a PE, with different first Cluster IDs.
    - **Symptom:** a single path where there should be two, or `inaccessible` on IOS XR when the next hop does not resolve.
    - **Vendor difference:** Junos gives the reason in the output. IOS XR gives it with `bestpath-compare`.
    - **Captures:** [Figure 27](verification.md#figure-27), [Figure 29](verification.md#figure-29).

??? example "Routes that cannot be used"

    === "Cisco IOS XR"

        ```text
        show bgp ipv4 labeled-unicast 10.140.10.31/32
        ```

    === "Juniper Junos"

        ```text
        show route hidden detail
        ```

    - **Shows:** routes that were received and are not eligible.
    - **Why:** a hidden route is not in the normal output, so it looks as if it never arrived.
    - **Key fields:** `Next hop type: Unusable` on Junos.
    - **Healthy:** no hidden routes. The captured `inet.0` tables have `0 hidden`.
    - **Symptom:** after losing LDP or the IGP route to a next hop, its BGP routes become hidden.
    - **Vendor difference:** IOS XR has no separate list. The path stays in the BGP table without `best`.

## Installation in the routing tables

??? example "The selected route"

    === "Cisco IOS XR"

        ```text
        show route 10.140.10.31/32
        show route ipv4 bgp
        ```

    === "Juniper Junos"

        ```text
        show route table inet.0 10.140.10.31/32
        show route protocol bgp table inet.0
        ```

    - **Shows:** the winner between protocols.
    - **Why:** the best BGP path can lose against the IGP.
    - **Key fields:** `Known via`, `distance` and `Local Label` on IOS XR. `*` and the preference in brackets on Junos.
    - **Healthy:** BGP for loopbacks in other domains, and IS-IS for loopbacks in this one.
    - **Symptom:** IS-IS or a static route for a prefix that belongs to another domain. Something is redistributing.
    - **Vendor difference:** iBGP is 200 on IOS XR and 170 on Junos, and the values cannot be compared across vendors.
    - **Captures:** [Figure 18](forwarding.md#figure-18), [Figure 20](forwarding.md#figure-20).

??? example "Recursive resolution of the BGP next hop"

    === "Cisco IOS XR"

        ```text
        show cef 10.140.10.31/32 detail
        ```

    === "Juniper Junos"

        ```text
        show route table inet.3
        show route 10.140.10.31/32 exact detail | match "Protocol next hop|Metric2|Label operation"
        ```

    - **Shows:** how a loopback next hop becomes an interface and a label stack.
    - **Why:** BGP can be perfect with a next hop that has no label.
    - **Key fields:** `labels imposed {transport BGP-LU}` on IOS XR. The next hop in `inet.3`, and `Metric2`, on Junos.
    - **Healthy:** `ImplNull` or a real label in the first position. An LDP route in `inet.3` for every BGP next hop.
    - **Symptom:** the next hop is missing from `inet.3`, or CEF does not show a transport label.
    - **Captures:** [Figure 19](forwarding.md#figure-19), [Figure 21](forwarding.md#figure-21).
    - **Platform limits:** on XRd Control Plane, CEF is software. It describes the entry, not a hardware program.

## LDP

??? example "LDP neighbors and sessions"

    === "Cisco IOS XR"

        ```text
        show mpls ldp neighbor brief
        show mpls ldp interface brief
        show mpls ldp igp sync
        ```

    === "Juniper Junos"

        ```text
        show ldp neighbor
        show ldp session
        show ldp interface
        ```

    - **Shows:** discovery, sessions, and the interfaces where LDP runs.
    - **Why:** discovery and session are two steps. Hellos can work while the TCP session does not come up.
    - **Key fields:** `Up Time` and `Discovery` on IOS XR. `State: Operational` on Junos.
    - **Healthy:** one session per directly connected MPLS router, on the same interfaces as IS-IS.
    - **Symptom:** an interface that is in IS-IS and not in LDP, as in [Case 2](troubleshooting.md#case-2-ldp-was-missing-on-isp1-p2) and [Case 9](troubleshooting.md#case-9-missing-ldp-configuration-and-igp-synchronization). An IS-IS metric near 16777214 is the other sign.
    - **Next step:** on IOS XR, `show isis interface <interface>` has `LDPv4 Sync Status`. On Junos, look at the metric in `show route <loopback> exact detail`.
    - **Expected absence:** the links to RR1 and RR2 have no LDP.
    - **Captures:** [Figure 59](troubleshooting.md#figure-59), [Figure 60](troubleshooting.md#figure-60).

??? example "Label bindings"

    === "Cisco IOS XR"

        ```text
        show mpls ldp bindings 10.140.10.22/32
        ```

    === "Juniper Junos"

        ```text
        show ldp database
        ```

    - **Shows:** the local label of each prefix and the labels received from the neighbors.
    - **Why:** it gives the transport label, the top one in the stack.
    - **Key fields:** `local binding` and `remote bindings` on IOS XR. `Input label database` and `Output label database` on Junos.
    - **Healthy:** the neighbor on the IGP path has given a label for the prefix.
    - **Symptom:** labels only for connected prefixes. The IGP does not have the others.
    - **Vendor difference:** by default, IOS XR gives labels to its IGP prefixes, and Junos only to its loopback and to what it learned from LDP. Their tables have different sizes.

## MPLS operations

??? example "Label forwarding table"

    === "Cisco IOS XR"

        ```text
        show mpls forwarding
        show mpls forwarding labels 24010 detail
        show mpls label table detail
        ```

    === "Juniper Junos"

        ```text
        show route table mpls.0
        show route table mpls.0 label 41 detail
        ```

    - **Shows:** what the router does with each incoming label.
    - **Why:** it is the only view of a transit router. A P router has no reason to look at the IP prefix.
    - **Key fields:** `Local`, `Outgoing Label` and `Bytes Switched` on IOS XR. The operation, `Pop`, `Swap` or `Swap, Push(top)`, on Junos.
    - **Healthy:** the outgoing label matches the label that the next router advertised.
    - **Symptom:** `Unlabelled` on IOS XR for a loopback that should have a label. The LSP ends there.
    - **Reading tip:** on Junos, `(S=0)` is the entry for packets with more labels below. `VPN` is the name for labels that BGP allocated.
    - **Captures:** [Figure 15](label-distribution.md#figure-15), [Figure 22](forwarding.md#figure-22).
    - **Platform limits:** on cRPD, `mpls.0` shows what `rpd` calculated. `show route forwarding-table` is not available, so there is no CLI proof of the kernel entry.

## Connectivity

??? example "Ping and traceroute between loopbacks"

    === "Cisco IOS XR"

        ```text
        ping 10.140.10.31 source Loopback0
        traceroute 10.140.10.31 source Loopback0
        ```

    === "Juniper Junos"

        ```text
        ping 10.140.10.31 source 10.140.10.11 count 5
        traceroute 10.140.10.31 source 10.140.10.11
        ```

    - **Shows:** reachability in both directions, and the visible hops.
    - **Why:** it is the only check on this page that sends a packet.
    - **Key fields:** success rate and TTL in the ping. `MPLS: Label` in the IOS XR traceroute.
    - **Healthy:** the label at the first hop is the one received in BGP-LU.
    - **Symptom:** the ping works without the loopback source and fails with it. The return route is missing.
    - **Do not confuse:** `* * *` in the middle with an answer after it is a router that does not reply, not packet loss.
    - **Captures:** [Figure 31](verification.md#figure-31), [Figure 33](verification.md#figure-33).
    - **Platform limits:** the RTT belongs to virtual routers on a shared host.
