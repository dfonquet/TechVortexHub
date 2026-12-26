---
description: Where the Multicarrier ISP topology came from and how it was adapted.
---

# Design Background

## Where the idea came from

The problems I wanted to work on come from my job as a Network Consulting Engineer: networks that connect to other networks, more than one vendor, and services that depend on somebody else's transport. A topology with a single operator could not represent them, so I designed one with three operators, three transport architectures and two vendors.

Some of the architectural concepts were also inspired by the [practice labs](https://learningnetwork.cisco.com/s/article/ccie-service-provider-practice-labs) that Cisco publishes on the Cisco Learning Network. The topology, addressing and implementation here are my own.

!!! note "Independent project"
    This is not official Cisco or Juniper material, and neither company endorses it. It does not reproduce Cisco's lab guides, tasks or solutions.

## Design choices

**Three transport architectures.** SAPPHIRE uses Unified MPLS, GARNET uses traditional MPLS and EMERALD uses Segment Routing. Networks like these connect to each other all the time, and the interesting problems are at the edges.

**Both vendors in the same role.** Every operator has one Cisco PE and one Juniper PE, and the same split for its ASBRs. I cannot finish a design in this lab without making both work.

**Two NNIs per neighbor.** SAPPHIRE has two links to GARNET and two to EMERALD, each on a different ASBR. That leaves room to study path selection and failure between carriers.

**Management out of band.** I can break an IGP or a BGP session and still reach the router to fix it.

## Trade-offs

SAPPHIRE is the only path between GARNET and EMERALD. That is what I want for studying transit, but it also makes SAPPHIRE a shared failure domain.

The routers are containers, so I can study the control plane but not hardware forwarding.

I run all three operators. Real carriers have separate teams, change windows and policies, and I have to impose those limits on myself.
