---
title: Topology
description: Interactive topology, routers and links of SAPPHIRE, AS65001.
hide:
  - toc
---

# SAPPHIRE Topology { .mc-heading--sapphire }

<p class="mc-subtitle">AS65001 · Unified MPLS</p>

SAPPHIRE is the largest of the three networks and the only one connected to both of the others. The view shows its 15 routers and the four neighboring ASBRs at the far end of its NNIs.

<figure id="figure-01" class="mc-diagram" markdown="1">
<figcaption><small>Figure 01</small>SAPPHIRE, AS65001</figcaption>
<iframe class="mc-atlas mc-atlas--sapphire" src="../../../atlas/viewer.html?view=sapphire&amp;embed" title="Interactive topology of SAPPHIRE, AS65001" allowfullscreen loading="lazy"></iframe>
</figure>

Each link shows its IPv4 subnet, with the interface and last octet at both ends. Select a device or link for full addresses, including IPv6. The design behind this layout is in [Architecture](architecture.md).

## Routers

| Role | Cisco IOS XR | Juniper cRPD | Cisco IOS |
|---|---|---|---|
| P | ISP1-P1, ISP1-P4 | ISP1-P2, ISP1-P3, ISP1-P5 | – |
| PE | ISP1-PE2 | ISP1-PE1 | – |
| RR | ISP1-RR1 | ISP1-RR2 | – |
| ASBR | ISP1-ASBR1 | ISP1-ASBR2 | – |
| CE | – | – | ISP1-CE1, ISP1-CE2, ISP1-CE3, ISP1-CE4 |

??? abstract "Link inventory: 21 internal and customer links, 4 NNIs"

    | Link | Side A | Side B | IPv4 | IPv6 | Role |
    |---|---|---|---|---|---|
    | L001 | ISP1-PE1 `eth1` | ISP1-P1 `Gi0/0/0/0` | `10.141.10.2/31` | `fd42:141:10::2/127` | Access |
    | L002 | ISP1-PE1 `eth2` | ISP1-P3 `eth1` | `10.141.10.4/31` | `fd42:141:10::4/127` | Access |
    | L003 | ISP1-PE2 `Gi0/0/0/0` | ISP1-P1 `Gi0/0/0/1` | `10.141.10.6/31` | `fd42:141:10::6/127` | Access |
    | L004 | ISP1-PE2 `Gi0/0/0/1` | ISP1-P3 `eth2` | `10.141.10.8/31` | `fd42:141:10::8/127` | Access |
    | L005 | ISP1-P1 `Gi0/0/0/2` | ISP1-P2 `eth1` | `10.141.10.10/31` | `fd42:141:10::a/127` | Core |
    | L006 | ISP1-P3 `eth3` | ISP1-P4 `Gi0/0/0/0` | `10.141.10.12/31` | `fd42:141:10::c/127` | Core |
    | L007 | ISP1-P1 `Gi0/0/0/3` | ISP1-P3 `eth4` | `10.141.10.14/31` | `fd42:141:10::e/127` | Core |
    | L008 | ISP1-P2 `eth2` | ISP1-P4 `Gi0/0/0/1` | `10.141.10.16/31` | `fd42:141:10::10/127` | Core |
    | L009 | ISP1-P5 `eth1` | ISP1-P1 `Gi0/0/0/4` | `10.141.10.18/31` | `fd42:141:10::12/127` | Core |
    | L010 | ISP1-P5 `eth2` | ISP1-P2 `eth3` | `10.141.10.20/31` | `fd42:141:10::14/127` | Core |
    | L011 | ISP1-P5 `eth3` | ISP1-P3 `eth5` | `10.141.10.22/31` | `fd42:141:10::16/127` | Core |
    | L012 | ISP1-P5 `eth4` | ISP1-P4 `Gi0/0/0/2` | `10.141.10.24/31` | `fd42:141:10::18/127` | Core |
    | L013 | ISP1-RR1 `Gi0/0/0/0` | ISP1-P1 `Gi0/0/0/5` | `10.141.10.26/31` | `fd42:141:10::1a/127` | RR |
    | L014 | ISP1-RR2 `eth1` | ISP1-P2 `eth4` | `10.141.10.28/31` | `fd42:141:10::1c/127` | RR |
    | L015 | ISP1-ASBR1 `Gi0/0/0/0` | ISP1-P2 `eth5` | `10.141.10.30/31` | `fd42:141:10::1e/127` | Edge |
    | L016 | ISP1-ASBR2 `eth1` | ISP1-P4 `Gi0/0/0/3` | `10.141.10.32/31` | `fd42:141:10::20/127` | Edge |
    | L017 | ISP1-CE1 `Et0/1` | ISP1-PE1 `eth3` | `10.141.60.34/31` | `fd42:141:60::22/127` | UNI |
    | L018 | ISP1-CE2 `Et0/1` | ISP1-PE1 `eth4` | `10.141.60.36/31` | `fd42:141:60::24/127` | UNI |
    | L019 | ISP1-CE3 `Et0/1` | ISP1-PE2 `Gi0/0/0/2` | `10.141.60.38/31` | `fd42:141:60::26/127` | UNI |
    | L020 | ISP1-CE4 `Et0/1` | ISP1-ASBR2 `eth2` | `10.141.60.40/31` | `fd42:141:60::28/127` | UNI |
    | L021 | ISP1-CE1 `Et0/2` | ISP1-CE2 `Et0/2` | `10.141.70.42/31` | `fd42:141:70::2a/127` | Backdoor |
    | L047 | ISP1-ASBR1 `Gi0/0/0/1` | ISP2-ASBR1 `eth3` | `10.141.80.94/31` | `fd42:141:80::5e/127` | NNI |
    | L048 | ISP1-ASBR2 `eth3` | ISP2-ASBR2 `Gi0/0/0/2` | `10.141.80.96/31` | `fd42:141:80::60/127` | NNI |
    | L049 | ISP1-ASBR1 `Gi0/0/0/2` | ISP3-ASBR1 `Gi0/0/0/2` | `10.141.80.98/31` | `fd42:141:80::62/127` | NNI |
    | L050 | ISP1-ASBR2 `eth4` | ISP3-ASBR2 `eth3` | `10.141.80.100/31` | `fd42:141:80::64/127` | NNI |
