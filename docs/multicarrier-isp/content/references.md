---
title: Technical References
description: Standards and vendor documentation used in the Multicarrier ISP project, organized by subject.
---

# Technical References

The main documents behind the project, by subject. Chapters keep their own references for specific claims. Update and replacement information comes from the [RFC Editor](https://www.rfc-editor.org/) and was checked on December 25, 2026.

## IS-IS and IGP Architecture

| Document | Subject | Notes |
|---|---|---|
| [RFC 1195](https://www.rfc-editor.org/rfc/rfc1195) | Use of OSI IS-IS for routing in TCP/IP and dual environments | Integrated IS-IS. Updated by RFC 5302 and RFC 5304, among others |
| [RFC 5303](https://www.rfc-editor.org/rfc/rfc5303) | Three-way handshake for IS-IS point-to-point adjacencies | Replaces RFC 3373 |
| [RFC 5305](https://www.rfc-editor.org/rfc/rfc5305) | IS-IS extensions for Traffic Engineering | Wide metrics, TLVs 22 and 135. Replaces RFC 3784. Updated by RFC 5307 and RFC 8918 |
| [RFC 8202](https://www.rfc-editor.org/rfc/rfc8202) | IS-IS Multi-Instance | Replaces RFC 6822. Different from local instances with separate interfaces |

The base protocol is ISO/IEC 10589.

## IPv6 and Multi-Topology Routing

| Document | Subject | Notes |
|---|---|---|
| [RFC 5308](https://www.rfc-editor.org/rfc/rfc5308) | Routing IPv6 with IS-IS | TLVs 232 and 236. Updated by RFC 7775 |
| [RFC 5120](https://www.rfc-editor.org/rfc/rfc5120) | M-ISIS: Multi-Topology routing in IS-IS | TLVs 222, 229, 235 and 237 |
| [RFC 3021](https://www.rfc-editor.org/rfc/rfc3021) | 31-bit prefixes on IPv4 point-to-point links | Used on every link |
| [RFC 6164](https://www.rfc-editor.org/rfc/rfc6164) | 127-bit IPv6 prefixes on inter-router links | Used on every link. Updated by RFC 6547 |

## MPLS and LDP

| Document | Subject | Notes |
|---|---|---|
| [RFC 3031](https://www.rfc-editor.org/rfc/rfc3031) | MPLS architecture | Updated by RFC 6178 and RFC 6790 |
| [RFC 3032](https://www.rfc-editor.org/rfc/rfc3032) | MPLS label stack encoding | Several updates, including RFC 5462 |
| [RFC 3443](https://www.rfc-editor.org/rfc/rfc3443) | TTL processing in MPLS networks | Uniform and pipe models |
| [RFC 5036](https://www.rfc-editor.org/rfc/rfc5036) | LDP specification | Replaces RFC 3036. RFC 7552 updates it for IPv6 |
| [RFC 5443](https://www.rfc-editor.org/rfc/rfc5443) | LDP IGP synchronization | Informational. Updated by RFC 6138 for broadcast networks, and by RFC 10041 for OSPF |

## BGP and BGP Labeled Unicast

| Document | Subject | Notes |
|---|---|---|
| [RFC 4271](https://www.rfc-editor.org/rfc/rfc4271) | BGP-4 | Many updates, including RFC 7606 on error handling |
| [RFC 4760](https://www.rfc-editor.org/rfc/rfc4760) | Multiprotocol extensions for BGP-4 | Replaces RFC 2858. Updated by RFC 7606 |
| [RFC 4456](https://www.rfc-editor.org/rfc/rfc4456) | BGP route reflection | Replaces RFC 2796. Updated by RFC 7606 |
| [RFC 8277](https://www.rfc-editor.org/rfc/rfc8277) | Using BGP to bind MPLS labels to address prefixes | BGP Labeled Unicast. Replaces RFC 3107 |
| [RFC 8212](https://www.rfc-editor.org/rfc/rfc8212) | Default eBGP route propagation without policies | Relevant to every NNI |
| [RFC 7454](https://www.rfc-editor.org/rfc/rfc7454) | BGP operations and security | Best Current Practice |

## MPLS VPNs

| Document | Subject | Notes |
|---|---|---|
| [RFC 4364](https://www.rfc-editor.org/rfc/rfc4364) | BGP/MPLS IP VPNs | Section 10 covers multi-AS backbones. Replaces RFC 2547 |
| [RFC 4659](https://www.rfc-editor.org/rfc/rfc4659) | BGP-MPLS VPN extension for IPv6 | 6VPE |

## Segment Routing

| Document | Subject | Notes |
|---|---|---|
| [RFC 8402](https://www.rfc-editor.org/rfc/rfc8402) | Segment Routing architecture | Updated by RFC 9256 on SR policy |
| [RFC 8660](https://www.rfc-editor.org/rfc/rfc8660) | Segment Routing with the MPLS data plane | SR-MPLS |
| [RFC 8667](https://www.rfc-editor.org/rfc/rfc8667) | IS-IS extensions for Segment Routing | |
| [RFC 9855](https://www.rfc-editor.org/rfc/rfc9855) | Topology Independent Fast Reroute using Segment Routing | TI-LFA |

## EVPN and Ethernet Services

| Document | Subject | Notes |
|---|---|---|
| [RFC 7432](https://www.rfc-editor.org/rfc/rfc7432) | BGP MPLS-based Ethernet VPN | Updated by RFC 8584, RFC 9161, RFC 9572, RFC 9573 and RFC 9746 |
| [RFC 8214](https://www.rfc-editor.org/rfc/rfc8214) | Virtual Private Wire Service support in Ethernet VPN | EVPN-VPWS |
| [RFC 4761](https://www.rfc-editor.org/rfc/rfc4761) | VPLS with BGP auto-discovery and signaling | Several updates |
| [RFC 4762](https://www.rfc-editor.org/rfc/rfc4762) | VPLS with LDP signaling | |

## MEF Standards

MEF now publishes its standards as Mplify. The [standards catalog](https://www.mplify.net/learn/technical-standards-sdks/standard-type-view/) lists the current editions.

| Document | Subject | Notes |
|---|---|---|
| MEF 10.4 | Subscriber Ethernet service attributes | December 2018 |
| MEF 6.3 | Subscriber Ethernet service definitions | November 2019 |
| [MEF 26.2](https://www.mplify.net/resources/mef-26-2-external-network-network-interface-enni-and-operator-service-attributes/) | ENNI and operator service attributes | Replaces MEF 26.1 |

## Cisco Documentation

| Document | Notes |
|---|---|
| [Implementing IS-IS, IOS XR 24.x](https://www.cisco.com/c/en/us/td/docs/iosxr/ncs560/routing/24xx/b-routing-cg-24xx-ncs560/implementing-is-is.html) | Written for NCS 560, same IOS XR release family as the lab |
| [Flexible CLI configuration groups, IOS XR 24.x](https://www.cisco.com/c/en/us/td/docs/iosxr/ncs5500/sysman/24xx/configuration/guide/b-system-management-cg-ncs5500-24xx/configuring-flex-cli.html) | Written for NCS 5500 |
| [IOS XRd data sheet](https://www.cisco.com/c/en/us/products/collateral/routers/ios-xrd/ios-xrd-ds.html) | Host requirements |
| [XRdocs: virtual routing](https://xrdocs.io/virtual-routing/) | XRd tutorials from Cisco |

## Juniper Documentation

| Document | Notes |
|---|---|
| [cRPD Deployment Guide for Linux Server](https://www.juniper.net/documentation/us/en/software/crpd/crpd-deployment/index.html) | Installation and container management |
| [isis-instance](https://www.juniper.net/documentation/us/en/software/junos/cli-reference/topics/ref/statement/isis-instance.html) | Multiple IS-IS instances, from Junos OS 21.1R1 |
| [show isis database](https://www.juniper.net/documentation/us/en/software/junos/cli-reference/topics/ref/command/show-isis-database.html) | Output fields and the `igp-instance` option |
| [LDP-IGP synchronization](https://www.juniper.net/documentation/us/en/software/junos/is-is/topics/concept/ldp-igp-synchronization.html) | Behavior in Junos |
| [Configuration groups](https://www.juniper.net/documentation/us/en/software/junos/cli/topics/topic-map/configuration-groups-usage.html) | Wildcards and inheritance |

## Linux, Docker and Containerlab

| Document | Notes |
|---|---|
| [Docker Engine installation](https://docs.docker.com/engine/install/) | By distribution |
| [Docker resource constraints](https://docs.docker.com/engine/containers/resource_constraints/) | Memory and CPU limits, OOM behavior |
| [Containerlab installation](https://containerlab.dev/install/) | |
| [Containerlab topology definition](https://containerlab.dev/manual/topo-def-file/) | Nodes, kinds, links and management network |
| Containerlab kinds: [XRd](https://containerlab.dev/manual/kinds/xrd/), [cRPD](https://containerlab.dev/manual/kinds/crpd/), [IOL](https://containerlab.dev/manual/kinds/cisco_iol/) | Host settings and interface naming for each platform |
