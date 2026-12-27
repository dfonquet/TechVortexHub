---
title: Home
description: Multivendor Service Provider architecture, interoperability and operations. An independent engineering project by Daniel Fonque.
---

# Multicarrier ISP

<p class="mc-subtitle">Multivendor Service Provider Architecture, Interoperability &amp; Operations</p>

<p class="mc-byline"><strong>Daniel Fonque</strong> — Network Consulting Engineer · <a href="https://danielfonque.com" target="_blank" rel="noopener">danielfonque.com</a></p>

Multicarrier ISP is an independent, hands-on engineering project inspired by the technical challenges I encounter in my daily work as a Network Consulting Engineer. It is built around three Service Provider networks. Each one has its own autonomous system and its own transport architecture, and all three run Cisco and Juniper routers in the same roles.

I use it to work through architecture decisions, multivendor interoperability, intercarrier services, troubleshooting and migration strategies in a controlled environment, where I can test a design and document the result.

<ul class="mc-scale">
<li><strong>3</strong> Autonomous systems</li>
<li><strong>36</strong> Network nodes</li>
<li><strong>50</strong> Network links</li>
<li><strong>2</strong> Routing vendors, Cisco and Juniper</li>
</ul>

<figure id="figure-01" class="mc-diagram" markdown="1">
<figcaption><small>Figure 01</small>High-level architecture</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![SAPPHIRE, AS65001, connects to GARNET, AS65002, through NNIs L047 and L048, and to EMERALD, AS65003, through L049 and L050. GARNET and EMERALD are not directly connected. Out-of-band management reaches all three.](atlas/architecture.svg)](lab/topology.md)
</div>
</figure>

## The three operators

| Operator | Transport | Role in the topology | Documentation |
|---|---|---|---|
| <span class="mc-op mc-op--sapphire">SAPPHIRE</span><br>AS65001 | Unified MPLS | Transit operator with 15 routers. Connects to both of the others | [Topology](lab/sapphire/topology.md) · [Architecture](lab/sapphire/architecture.md) · [IS-IS](lab/sapphire/isis/index.md) |
| <span class="mc-op mc-op--garnet">GARNET</span><br>AS65002 | Traditional IP/MPLS | 10 routers, the baseline for comparing transport designs | [Topology](lab/garnet/topology.md) · [Architecture](lab/garnet/architecture.md) |
| <span class="mc-op mc-op--emerald">EMERALD</span><br>AS65003 | Segment Routing | 9 routers on a core with the same shape as GARNET | [Topology](lab/emerald/topology.md) · [Architecture](lab/emerald/architecture.md) |

GARNET and EMERALD have no direct link, so any traffic between them crosses SAPPHIRE.

## Current work

SAPPHIRE is the first operator in implementation. Its dual-stack IS-IS underlay and its labeled transport are running on IOS XR and cRPD. The [IS-IS Multi-Topology](lab/sapphire/isis/index.md) and [BGP Labeled Unicast](lab/sapphire/bgp-lu/index.md) chapters cover the design, configuration, verification and troubleshooting. Failure tests come next. The [Engineering Roadmap](roadmap.md) shows the complete sequence.

## Where to start

- [Project Overview](purpose.md): objectives and architectural approach.
- [Network Topology](lab/topology.md): interactive view of every device, interface and address.
- [Lab Infrastructure & Deployment](setup.md): how the environment is built and maintained.
- [Engineering Methodology](conventions.md): how I implement and validate each function.
