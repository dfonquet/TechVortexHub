---
title: Architecture
description: Transport, core and edge design of EMERALD, AS65003.
---

# EMERALD Architecture { .mc-heading--emerald }

<p class="mc-subtitle">AS65003 · Segment Routing</p>

EMERALD is the smallest operator and the one designed around Segment Routing.

## Core

The three P routers form a triangle, and each PE connects to two of them. This is the same core shape as GARNET, so I can compare traditional MPLS and Segment Routing without the topology getting in the way.

The inventory has no route reflector for this operator. How to build iBGP here is still an open design question.

## Edge and customers

Each PE serves one customer site. ISP3-PE1 is Juniper and ISP3-PE2 is Cisco. The two ASBRs connect to different P routers and also directly to each other.

## Connections to other operators

Both NNIs go to SAPPHIRE. One is Cisco to Cisco and the other is Juniper to Juniper, so interoperability work for EMERALD happens inside its own network rather than on the boundary. EMERALD has no direct link to GARNET. See [Intercarrier Connectivity](../intercarrier.md).
