---
title: Engineering Roadmap
description: Phases, dependencies and current status of the Multicarrier ISP project.
---

# Engineering Roadmap

The phases follow technical dependencies. Transport comes before services, and each operator has to work on its own before it connects to another. SAPPHIRE goes first because it is the transit network for the other two.

Phases 1 and 2 are underway, and the later phases have not started. The terms in the Phase 2 table are defined in [Engineering Methodology](conventions.md#status-terminology).

<div class="mc-phase" markdown="1">

## Phase 1 — Infrastructure & Foundation

<p class="mc-phase__meta">Required by every other phase</p>

- Virtualization, Linux and Docker
- Containerlab
- Network inventory
- Addressing and OOB management
- Initial infrastructure validation

The initial deployment is validated for the SAPPHIRE routers used in Phase 2. The checks on the complete topology are described in [Lab Infrastructure & Deployment](setup.md#initial-validation) and still have to be documented.

</div>

<div class="mc-phase" markdown="1">

## Phase 2 — SAPPHIRE: Unified MPLS

<p class="mc-phase__meta">Depends on Phase 1</p>

| Work | Status |
|---|---|
| IS-IS Level 2 in independent IGP domains | Lab-validated |
| IPv4 and IPv6 Multi-Topology | Lab-validated |
| Route reflector connectivity | Lab-validated |
| IS-IS metric consistency review | In progress |
| MPLS LDP and LDP-IGP synchronization | Implemented |
| BGP Labeled Unicast and hierarchical route reflection | Lab-validated |
| Labeled transport between PE and ASBR loopbacks | Lab-validated |
| Failure of aggregation routers and route reflectors | Planned |
| LDP label filtering | Planned |

Validation covers adjacencies, databases and the reachability tests in the [IS-IS chapter](lab/sapphire/isis/index.md). The [BGP Labeled Unicast chapter](lab/sapphire/bgp-lu/index.md) covers the transport between domains. Convergence has not been tested.

</div>

<div class="mc-phase" markdown="1">

## Phase 3 — GARNET: Traditional IP/MPLS

<p class="mc-phase__meta">Depends on Phase 1</p>

- IGP architecture
- MPLS LDP
- MP-BGP and route reflection
- MPLS VPN transport

GARNET is the reference design. Its results are the baseline for comparing SAPPHIRE and EMERALD.

</div>

<div class="mc-phase" markdown="1">

## Phase 4 — EMERALD: Segment Routing

<p class="mc-phase__meta">Depends on Phase 1. The comparison needs Phase 3</p>

- Segment Routing architecture and SR-MPLS
- Prefix-SIDs
- TI-LFA
- Traffic engineering

The topology has no route reflector for EMERALD, so the iBGP design is the first decision of this phase.

</div>

<div class="mc-phase" markdown="1">

## Phase 5 — Intercarrier Architecture

<p class="mc-phase__meta">Depends on Phases 2, 3 and 4</p>

- Inter-AS routing and eBGP policy
- Route filtering and routing security
- Label exchange
- Intercarrier transport

Each pair of operators can start as soon as both networks are ready. The four NNIs are described in [Intercarrier Connectivity](lab/intercarrier.md).

</div>

<div class="mc-phase" markdown="1">

## Phase 6 — Service Delivery

<p class="mc-phase__meta">Inside an operator, depends on its transport. Between operators, on Phase 5</p>

- L3VPN
- VPWS and VPLS
- EVPN
- Carrier Ethernet and wholesale services

</div>

<div class="mc-phase" markdown="1">

## Phase 7 — Resiliency & Network Assurance

<p class="mc-phase__meta">Starts with the transport of each operator and continues with services</p>

- BFD
- Failure scenarios and redundancy validation
- Control-plane convergence and data-plane recovery
- Service troubleshooting

</div>

<div class="mc-phase" markdown="1">

## Phase 8 — Automation & Programmability

<p class="mc-phase__meta">Builds on validated configurations from earlier phases</p>

- NETCONF and YANG
- Telemetry
- Configuration automation
- Operational validation and reproducible testing

The inventory and deployment tooling of Phase 1 are the starting point.

</div>

## Future Research Areas

These topics are possible extensions and have no place in the sequence yet: SRv6, RPKI and BGP security, multicast, and advanced traffic engineering.
