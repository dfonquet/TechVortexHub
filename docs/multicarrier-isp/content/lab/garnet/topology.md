---
title: Topology
description: Interactive topology, routers and links of GARNET, AS65002.
hide:
  - toc
---

# GARNET Topology { .mc-heading--garnet }

<p class="mc-subtitle">AS65002 · Traditional MPLS</p>

GARNET has 10 routers around a three-router core. The view includes the two SAPPHIRE ASBRs at the far end of its NNIs.

<figure id="figure-01" class="mc-diagram" markdown="1">
<figcaption><small>Figure 01</small>GARNET, AS65002</figcaption>
<iframe class="mc-atlas mc-atlas--garnet" src="../../../atlas/viewer.html?view=garnet&amp;embed" title="Interactive topology of GARNET, AS65002" allowfullscreen loading="lazy"></iframe>
</figure>

Each link shows its IPv4 subnet, with the interface and last octet at both ends. Select a device or link for full addresses, including IPv6. The design behind this layout is in [Architecture](architecture.md).

## Routers

| Role | Cisco IOS XR | Juniper cRPD | Cisco IOS |
|---|---|---|---|
| P | ISP2-P2 | ISP2-P1, ISP2-P3 | – |
| PE | ISP2-PE1 | ISP2-PE2 | – |
| RR | – | ISP2-RR1 | – |
| ASBR | ISP2-ASBR2 | ISP2-ASBR1 | – |
| CE | – | – | ISP2-CE1, ISP2-CE2 |

??? abstract "Link inventory: 13 internal and customer links, 2 NNIs"

    | Link | Side A | Side B | IPv4 | IPv6 | Role |
    |---|---|---|---|---|---|
    | L022 | ISP2-ASBR1 `eth1` | ISP2-P1 `eth1` | `10.141.20.44/31` | `fd42:141:20::2c/127` | Edge |
    | L023 | ISP2-ASBR2 `Gi0/0/0/0` | ISP2-P3 `eth1` | `10.141.20.46/31` | `fd42:141:20::2e/127` | Edge |
    | L024 | ISP2-ASBR1 `eth2` | ISP2-ASBR2 `Gi0/0/0/1` | `10.141.20.48/31` | `fd42:141:20::30/127` | Edge |
    | L025 | ISP2-P1 `eth2` | ISP2-P2 `Gi0/0/0/0` | `10.141.20.50/31` | `fd42:141:20::32/127` | Core |
    | L026 | ISP2-P2 `Gi0/0/0/1` | ISP2-P3 `eth2` | `10.141.20.52/31` | `fd42:141:20::34/127` | Core |
    | L027 | ISP2-P1 `eth3` | ISP2-P3 `eth3` | `10.141.20.54/31` | `fd42:141:20::36/127` | Core |
    | L028 | ISP2-PE1 `Gi0/0/0/0` | ISP2-P1 `eth4` | `10.141.20.56/31` | `fd42:141:20::38/127` | Access |
    | L029 | ISP2-PE1 `Gi0/0/0/1` | ISP2-P2 `Gi0/0/0/2` | `10.141.20.58/31` | `fd42:141:20::3a/127` | Access |
    | L030 | ISP2-PE2 `eth1` | ISP2-P3 `eth4` | `10.141.20.60/31` | `fd42:141:20::3c/127` | Access |
    | L031 | ISP2-PE2 `eth2` | ISP2-P2 `Gi0/0/0/3` | `10.141.20.62/31` | `fd42:141:20::3e/127` | Access |
    | L032 | ISP2-RR1 `eth1` | ISP2-P2 `Gi0/0/0/4` | `10.141.20.64/31` | `fd42:141:20::40/127` | RR |
    | L033 | ISP2-CE1 `Et0/1` | ISP2-PE1 `Gi0/0/0/2` | `10.141.60.66/31` | `fd42:141:60::42/127` | UNI |
    | L034 | ISP2-CE2 `Et0/1` | ISP2-PE2 `eth3` | `10.141.60.68/31` | `fd42:141:60::44/127` | UNI |
    | L047 | ISP1-ASBR1 `Gi0/0/0/1` | ISP2-ASBR1 `eth3` | `10.141.80.94/31` | `fd42:141:80::5e/127` | NNI |
    | L048 | ISP1-ASBR2 `eth3` | ISP2-ASBR2 `Gi0/0/0/2` | `10.141.80.96/31` | `fd42:141:80::60/127` | NNI |
