---
title: Project Overview
description: Background, engineering objectives and architectural approach of the Multicarrier ISP project.
---

# Project Overview

## Project Background

This project comes from my daily work as a Network Consulting Engineer. After 14 years in networking, the questions that interest me most are rarely about one protocol. They are about how to choose between designs, how two vendors behave together, where a fault belongs, and how to change a network that is already carrying services.

Multicarrier ISP gives me a controlled environment to work on those questions. It is not a production network and contains no customer data. The requirements are inspired by real operations, and the design is my own.

Many Service Provider labs model one operator. That is enough to learn how a protocol works, but all the routers share one IGP, one policy and one administrator. Real carrier networks do not. A service often starts in one network, crosses a second and ends in a third, and each of them makes its own design decisions.

Multicarrier ISP models that situation with three operators. Each one is an independent administrative domain, which adds problems that a single-operator topology does not have:

- **Routing boundaries.** Every prefix that crosses an NNI does so because of a policy on both sides.
- **Transport architectures.** An end-to-end path can cross Unified MPLS, traditional MPLS and Segment Routing, and has to work across all three.
- **Service dependencies.** A service in one operator depends on the transport, addressing and maintenance of another.
- **Interoperability.** Cisco and Juniper routers share roles inside each operator and meet at the boundaries.
- **Operational responsibility.** A fault has to be located before anyone can fix it, usually with visibility of only one side.

## Engineering Objectives

These are the areas the project is designed to cover. The [Engineering Roadmap](roadmap.md) shows what is done and what is planned.

| Area | Objective |
|---|---|
| IP/MPLS transport | Build and compare complete transport designs, from the IGP to the label-switched path |
| Unified MPLS | Divide a network into independent IGP domains and join them with BGP Labeled Unicast |
| Traditional MPLS | Run LDP over a single IGP as the reference design |
| Segment Routing | Replace label distribution protocols with segments carried by the IGP |
| IPv4 and IPv6 control plane | Keep both families under control when their topologies or metrics differ |
| Cisco and Juniper interoperability | Identify the defaults and implementation differences that affect a mixed network |
| Inter-AS routing | Define and enforce what each operator accepts and advertises |
| Service provisioning | Deliver L2 and L3 services inside one operator, then between operators |
| Intercarrier and wholesale services | Define demarcation, handoff and responsibility at each boundary |
| Service assurance | Verify that a service works end to end, and show which side has the fault when it does not |
| Resiliency and convergence | Measure detection and recovery under controlled failures |
| Network evolution and migration | Plan and test the move from one design to another, with checks and a way back at each step |
| Security and troubleshooting | Protect the control plane and isolate faults across boundaries |
| Automation and programmability | Generate, deploy and validate configuration from a single inventory |

## Architectural Approach

Each operator uses a different transport architecture on purpose.

- <span class="mc-op mc-op--sapphire">SAPPHIRE</span> uses **Unified MPLS**. The IGP is split into small domains, which limits flooding and SPF. The cost is an additional layer, BGP Labeled Unicast, to join them.
- <span class="mc-op mc-op--garnet">GARNET</span> uses **traditional IP/MPLS**. One IGP and LDP cover the whole network. It has fewer moving parts, but every router holds the full topology, and the IGP and LDP have to stay synchronized.
- <span class="mc-op mc-op--emerald">EMERALD</span> uses **Segment Routing**. The IGP distributes the labels, so there is no LDP to synchronize, and the source router can choose an explicit path.

GARNET and EMERALD have cores of the same shape. The difference between them is the transport and not the topology, which makes the comparison fair.

## Technical Decisions and Validation

With the three in one topology I can ask the same questions of each design: how much state it needs, how it reacts to a failure, how it is operated, and what it needs from its neighbor to carry a service. [Design Background](lab/design-background.md) explains the topology decisions in more detail.

Each answer has to come from the network. I write down the expected behavior first, implement it on both vendors and compare the result, as described in [Engineering Methodology](conventions.md). Implementing the same function twice also separates how a protocol behaves from what one implementation does.

## Professional Development

The work also supports my technical development, including advanced Cisco and Juniper certifications. That is a secondary benefit. The topics and their order come from engineering dependencies, not from an exam blueprint.

## Carrier Ethernet and Wholesale Services

A carrier that has no network at a customer site can buy access from one that does. For that to work, both have to agree on where one network ends, what is delivered there and who is responsible for each part. MEF standards define the terms.

| Term | Meaning |
|---|---|
| UNI | User Network Interface: the demarcation point between the subscriber and the Service Provider |
| NNI | Network-to-Network Interface: the general term for an interface between two networks |
| ENNI | External NNI: the demarcation point between two operators, with service attributes defined by MEF 26.2 |

The four links between operators in this topology are IP/MPLS **NNIs**. They mark an administrative boundary, but they do not carry MEF services today. They would become ENNIs in the MEF sense when a wholesale Ethernet service defines its attributes at that boundary, which is part of the [service delivery phase](roadmap.md#phase-6-service-delivery).
