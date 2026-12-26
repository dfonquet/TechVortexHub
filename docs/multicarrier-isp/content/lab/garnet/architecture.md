---
title: Architecture
description: Transport, core and edge design of GARNET, AS65002.
---

# GARNET Architecture { .mc-heading--garnet }

<p class="mc-subtitle">AS65002 · Traditional MPLS</p>

GARNET represents an operator with a traditional MPLS core. It gives me a baseline to compare with the other two transport designs.

## Core

The three P routers form a triangle, and each PE connects to two of them. ISP2-P2 is the common point: both PEs and the route reflector connect to it.

ISP2-RR1 is the only route reflector, and it has a single link to ISP2-P2. The BGP design has to consider what happens when either of them is unavailable.

## Edge and customers

Each PE serves one customer site. ISP2-PE1 is Cisco and ISP2-PE2 is Juniper, so a service between the two sites always involves both vendors.

The two ASBRs connect to different P routers and also directly to each other.

## Connections to other operators

Both NNIs go to SAPPHIRE, and both join a Cisco router to a Juniper router. That makes this boundary the first place I plan to look at intercarrier interoperability. GARNET has no direct link to EMERALD. See [Intercarrier Connectivity](../intercarrier.md).
