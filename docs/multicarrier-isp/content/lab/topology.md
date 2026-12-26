---
description: High-level architecture and interactive topology of the 36-node Multicarrier ISP lab.
hide:
  - toc
---

# Network Topology

## High-level architecture

SAPPHIRE sits between the other two operators and holds one end of every NNI. The figure shows each PE, CE and ASBR. P routers and route reflectors are summarized as the core.

<figure id="figure-01" class="mc-diagram" markdown="1">
<figcaption><small>Figure 01</small>High-level architecture</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
![SAPPHIRE, AS65001, connects to GARNET, AS65002, through NNIs L047 and L048, and to EMERALD, AS65003, through L049 and L050. GARNET and EMERALD are not directly connected. Out-of-band management reaches all three.](../atlas/architecture.svg)
</div>
</figure>

## Legend

<figure id="figure-02" class="mc-diagram" markdown="1">
<figcaption><small>Figure 02</small>Platforms, links and operator colors</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Icons for Cisco IOS XRd, Cisco IOL, Juniper cRPD and Linux. Line styles for physical links, NNIs, the CE backdoor link and out-of-band management. Blue is SAPPHIRE, red is GARNET, green is EMERALD and gray is OOB Management.](../atlas/legend.svg)](../atlas/legend.svg){ .mc-zoom }
</div>
</figure>

The icon shows the platform, and the background color shows the operator. Device names carry both the operator and the role: `ISP1-PE1` is a PE in SAPPHIRE.

## Complete topology

All 36 devices and 50 physical links. Select a device or link for its interfaces and addresses, or switch to one operator.

<figure id="figure-03" class="mc-diagram" markdown="1">
<figcaption><small>Figure 03</small>Interactive topology</figcaption>
<iframe class="mc-atlas mc-atlas--all" src="../../atlas/viewer.html?view=all&amp;embed" title="Interactive topology of the Multicarrier ISP lab" allowfullscreen loading="lazy"></iframe>
</figure>

Drag to move, and use Ctrl + scroll or the buttons to zoom. The label selector adds interfaces and IPv4 or IPv6 addresses. The Atlas also opens [in its own tab](../atlas/viewer.html).

## Reading the topology

The dashed lines from OOB Management are logical. They show that management reaches every device and are not part of the 50 links.

Two connections in SAPPHIRE are easy to miss. ISP1-CE4 attaches to ISP1-ASBR2 instead of a PE, and ISP1-CE1 and ISP1-CE2 share a backdoor link.

| Role | SAPPHIRE | GARNET | EMERALD | Total |
|---|---:|---:|---:|---:|
| P | 5 | 3 | 3 | 11 |
| PE | 2 | 2 | 2 | 6 |
| Route reflector | 2 | 1 | 0 | 3 |
| ASBR | 2 | 2 | 2 | 6 |
| CE | 4 | 2 | 2 | 8 |
| **Routers** | **15** | **10** | **9** | **34** |

The other two devices are the management nodes.

| Link role | Links | Connects |
|---|---:|---|
| Core | 14 | P to P |
| Access | 12 | PE to P |
| Edge | 8 | ASBRs inside an operator |
| UNI | 8 | CE to the provider |
| NNI | 4 | One operator to another |
| RR | 3 | Route reflector to P |
| Backdoor | 1 | CE to CE |
