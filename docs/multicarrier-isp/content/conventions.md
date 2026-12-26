---
title: Engineering Methodology
description: How each function in the Multicarrier ISP project is designed, implemented, validated and documented.
---

# Engineering Methodology

A configuration that commits is not a result. Every function in this project goes through the same six stages, and the work moves forward only when the current stage explains what the network is doing.

<figure id="figure-01" class="mc-diagram" markdown="1">
<figcaption><small>Figure 01</small>Engineering workflow</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
[![Six stages in sequence: architecture and requirements, implementation, control-plane validation, data-plane validation, failure and recovery testing, and technical documentation. Findings go back to refine the design.](assets/methodology.svg)](assets/methodology.svg){ .mc-zoom }
</div>
</figure>

## 1. Architecture & Requirements

I start with what the network has to do and how it should behave: domains, addressing, metrics, expected neighbors and expected paths. The [inventory](setup.md#inventory-and-directory-structure) fixes nodes, links and addresses, so every later check has something to be compared with.

The output is a prediction. For SAPPHIRE's IS-IS it was concrete: 11 routers, 16 links, three domains, and no routes between them.

## 2. Implementation

I implement each function on both vendors and keep the repeated part in configuration groups. Before trusting a group, I expand its inheritance on the router. A group that matches nothing does not produce an error, as the [migration of ISP1-PE1](lab/sapphire/isis/troubleshooting.md#case-4-group-inheritance-after-migrating-pe1) showed.

## 3. Control-Plane Validation

Here I compare the design with what the protocols report:

- Operational adjacencies against the links in the topology.
- Capabilities and topologies negotiated on each adjacency, for IPv4 and IPv6.
- LSDB contents: who is present, what they advertise and with which metrics.
- Routes installed in each table, their metric and their next hop.

An adjacency that is up is the first check, not the last. In SAPPHIRE, IPv4 worked while [IPv6 had no routes](lab/sapphire/isis/troubleshooting.md#case-1-ipv6-routes-missing-on-ios-xr) over the same adjacency.

## 4. Data-Plane Validation

Next I check that packets follow the control plane:

- Reachability with an explicit source address, normally the loopback, so the return route is tested too.
- Both address families, separately.
- The observed path compared with the one calculated from the metrics.

That comparison is where the interesting results appear. IPv4 and IPv6 took [different paths to the same router](lab/sapphire/isis/multi-topology.md#one-destination-two-paths), and the metrics in the LSDB explained why.

## 5. Failure & Recovery Testing

A design with two paths is only redundant if the second one works. This stage introduces controlled failures and measures detection, convergence and restoration, for each address family and in both directions.

I have not reached this stage with any function yet. It starts in [Phase 7](roadmap.md#phase-7-resiliency-network-assurance), with the transport of each operator.

## 6. Technical Documentation

I document the design, the configuration in use, the output that supports each result and the problems along the way. When the network does something different from the plan, I record the difference instead of hiding it. The [IPv4 metric on IOS XR](lab/sapphire/isis/index.md#metrics) is an example: the configured value is not the planned one, and the page shows both.

Some findings go back to stage 1 and change the design.

## Status Terminology

| Status | Meaning |
|---|---|
| **Designed** | The architecture or behavior is defined |
| **Implemented** | The configuration is applied |
| **Lab-validated** | A specific behavior was verified, and the page includes the evidence |
| **In progress** | Implementation or validation is underway |
| **Planned** | Future engineering work |

Lab-validated applies to the function that was tested and not to the architecture around it. A working IS-IS domain does not validate Unified MPLS.

## Scope & Limitations

- **Virtual platforms.** The routers are containers on one host. They are suitable for control-plane behavior and functional forwarding tests. Throughput, QoS, hardware convergence and scale are outside the scope.
- **One administrator.** The three operators are independent by design, but I run all of them.
- **Independent project.** It is not affiliated with Cisco, Juniper or MEF, and it is a controlled engineering environment, not a production or commercial network.
- **Published information.** Lab loopbacks, link addresses and interfaces are published. Management addresses, credentials, router images and licenses are not. Terminal captures are cropped and the username is masked.
