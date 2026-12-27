---
title: Architecture
description: Transport, core and edge design of SAPPHIRE, AS65001.
---

# SAPPHIRE Architecture { .mc-heading--sapphire }

<p class="mc-subtitle">AS65001 · Unified MPLS</p>

SAPPHIRE is the transit operator. Any service between GARNET and EMERALD has to cross it, so its design affects all three networks.

## Transport

The architecture is Unified MPLS. The network is split into access, core and edge domains, and the idea is to keep each domain's routing small while still providing labeled paths from end to end. The domains are marked in the [topology](topology.md). Two layers are running: [IS-IS Multi-Topology](isis/index.md) inside each domain, and [BGP Labeled Unicast](bgp-lu/index.md) between them.

## Core

Four P routers form a square, and ISP1-P5 connects to all of them. It gives the core a second way across, and it also has the most core links of any router, so its failure is the first one I want to test.

ISP1-RR1 and ISP1-RR2 each attach to a different P router, ISP1-P1 and ISP1-P2. One is Cisco and the other is Juniper.

## Edge and customers

- **Both vendors in each role.** The PE, RR and ASBR pairs each have one Cisco and one Juniper router. I can compare both vendors doing the same job in the same network.
- **Backdoor link.** ISP1-CE1 and ISP1-CE2 share ISP1-PE1 and also connect directly to each other. That sets up route preference and loop prevention problems between a VPN and a customer link.
- **A customer on an ASBR.** ISP1-CE4 connects to ISP1-ASBR2 instead of a PE. That router has customer-facing and intercarrier duties at the same time, which complicates its policy.

## Connections to other operators

ISP1-ASBR1 holds one NNI to GARNET and one to EMERALD, and ISP1-ASBR2 holds the other two. Losing either ASBR removes one path to both neighbors. See [Intercarrier Connectivity](../intercarrier.md).
