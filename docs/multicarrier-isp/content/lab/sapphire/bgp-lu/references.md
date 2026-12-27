---
title: BGP-LU References
description: Standards and vendor documentation used for the BGP Labeled Unicast chapter.
---

# BGP-LU References { .mc-heading--sapphire }

<p class="mc-subtitle">SAPPHIRE · AS65001</p>

I separate the sources by what they can prove. An RFC says how the protocol should behave. Vendor documentation says how a product does it. Neither of them says what happened in my lab, and only the captures do.

## Standards

| Document | Used for |
|---|---|
| [RFC 4271](https://www.rfc-editor.org/rfc/rfc4271) | BGP-4 and the decision process |
| [RFC 4760](https://www.rfc-editor.org/rfc/rfc4760) | Multiprotocol extensions, AFI and SAFI |
| [RFC 8277](https://www.rfc-editor.org/rfc/rfc8277) | Labels in BGP, and what happens to them when the next hop changes |
| [RFC 4456](https://www.rfc-editor.org/rfc/rfc4456) | Route reflection, Originator ID and Cluster List |
| [RFC 3031](https://www.rfc-editor.org/rfc/rfc3031) | MPLS architecture and penultimate hop popping |
| [RFC 3032](https://www.rfc-editor.org/rfc/rfc3032) | Label stack encoding and reserved labels |
| [RFC 3443](https://www.rfc-editor.org/rfc/rfc3443) | TTL processing in MPLS |
| [RFC 5036](https://www.rfc-editor.org/rfc/rfc5036) | LDP |
| [RFC 5443](https://www.rfc-editor.org/rfc/rfc5443) | LDP-IGP synchronization |

## Cisco

The configuration guides are for the NCS 5500, a hardware platform with the same operating system. I use them for IOS XR behavior and not for the limits of XRd.

| Document | Used for |
|---|---|
| [Implementing BGP, IOS XR 7.9.x](https://www.cisco.com/c/en/us/td/docs/iosxr/ncs5500/bgp/79x/b-bgp-cg-ncs5500-79x/implementing-bgp.html) | Neighbor groups, labeled unicast and route reflectors. Earlier release than the lab |
| [Configure Unified MPLS in Cisco IOS XR](https://www.cisco.com/c/en/us/support/docs/multiprotocol-label-switching-mpls/multiprotocol-label-switching-mpls/119191-config-unified-mpls-00.html) | Example of the same design, with `allocate-label` and `ibgp policy out enforce-modifications` |
| [Flexible CLI configuration groups, IOS XR 24.x](https://www.cisco.com/c/en/us/td/docs/iosxr/ncs5500/sysman/24xx/configuration/guide/b-system-management-cg-ncs5500-24xx/configuring-flex-cli.html) | `group` and `apply-group` |
| [Implementing MPLS LDP, IOS XR 24.x](https://www.cisco.com/c/en/us/td/docs/iosxr/ncs5500/mpls/24xx/configuration/guide/b-mpls-cg-ncs5500-24xx/implementing-mpls-ldp.html) | LDP and IGP synchronization |
| [Implementing Cisco Express Forwarding, IOS XR 7.9.x](https://www.cisco.com/c/en/us/td/docs/iosxr/ncs5500/ip-addresses/79x/b-ip-addresses-cg-ncs5500-79x/implementing-cisco-express-forwarding.html) | CEF and recursion. Earlier release than the lab |
| [IOS XR BGP with MPLS designs](https://www.cisco.com/c/en/us/support/docs/ios-nx-os-software/ios-xr-software/217202-cisco-ios-xr-bgp-with-mpls-designs.html) | `allocate-label` and label allocation |
| [Next-hop-self and `ibgp policy out enforce-modifications`](https://community.cisco.com/t5/xr-os-and-platforms/ios-xr-and-next-hop-self-with-quot-ibgp-policy-out-enforce/td-p/4720277) | Discussion in the Cisco community, not product documentation |
| [IOS XRd data sheet](https://www.cisco.com/c/en/us/products/collateral/routers/ios-xrd/ios-xrd-ds.html) | Scope of XRd Control Plane |

## Juniper

| Document | Used for |
|---|---|
| [advertise-inactive](https://www.juniper.net/documentation/us/en/software/junos/cli-reference/topics/ref/statement/advertise-inactive-edit-protocols-bgp.html) | Advertising the best BGP route when it is not active |
| [labeled-unicast](https://www.juniper.net/documentation/us/en/software/junos/cli-reference/topics/ref/statement/labeled-unicast-edit-protocols-bgp.html) | Address family and its options |
| [cluster](https://www.juniper.net/documentation/us/en/software/junos/cli-reference/topics/ref/statement/cluster-edit-protocols-bgp.html) | Route reflector clients and Cluster ID |
| [BGP Route Reflectors](https://www.juniper.net/documentation/us/en/software/junos/bgp/topics/topic-map/bgp-rr.html) | Reflection in Junos |
| [Basic BGP Routing Policies](https://www.juniper.net/documentation/us/en/software/junos/bgp/topics/topic-map/basic-routing-policies.html) | Export and default behavior |
| [LSP Routes](https://www.juniper.net/documentation/us/en/software/junos/mpls/topics/topic-map/lsp-routes.html) | `inet.3`, `mpls.0` and next-hop resolution |
| [LDP Configuration](https://www.juniper.net/documentation/us/en/software/junos/mpls/topics/topic-map/ldp-configuration.html) | LDP interfaces and labels |
| [LDP-IGP Synchronization](https://www.juniper.net/documentation/us/en/software/junos/is-is/topics/concept/ldp-igp-synchronization.html) | Metrics while LDP is not ready |
| [Route Preference Values](https://www.juniper.net/documentation/us/en/software/junos/routing-overview/bgp/topics/concept/routing-protocols-default-route-preference-values.html) | Default preference of each protocol |
| [commit](https://www.juniper.net/documentation/us/en/software/junos/cli-reference/topics/ref/command/commit.html) | `commit check`, `commit confirmed` and how to confirm |
| [Commit the Configuration](https://www.juniper.net/documentation/us/en/software/junos/cli/topics/topic-map/junos-configuration-commit.html) | Automatic rollback |
| [show system commit](https://www.juniper.net/documentation/us/en/software/junos/cli-reference/topics/ref/command/show-system-commit.html) | Commit history |
| [Configuration Groups](https://www.juniper.net/documentation/us/en/software/junos/cli/topics/topic-map/configuration-groups-usage.html) | Inheritance |
| [show route detail](https://www.juniper.net/documentation/us/en/software/junos/cli-reference/topics/ref/command/show-route-detail.html) | Output fields and inactive reasons |
| [show route advertising-protocol](https://www.juniper.net/documentation/us/en/software/junos/cli-reference/topics/ref/command/show-route-advertising-protocol.html) | Output fields |

## Platform requirements and limits

| Document | Used for |
|---|---|
| [What Is Containerized RPD?](https://www.juniper.net/documentation/us/en/software/crpd/crpd-deployment/topics/concept/understanding-crpd.html) | How cRPD programs the Linux kernel |
| [MPLS support on cRPD](https://www.juniper.net/documentation/us/en/software/crpd/crpd-deployment/topics/topic-map/mpls-support-crpd.html) | MPLS requirements on the host |
| [Day One: cRPD](https://www.juniper.net/documentation/en_US/day-one-books/DO_cRPD.pdf) | Practical introduction, PDF |
| [Linux kernel: MPLS sysfs variables](https://docs.kernel.org/networking/mpls-sysctl.html) | `platform_labels` and `input` |

## Laboratory observations

Everything else comes from the captures in this chapter. They are 57 screenshots from December 26 and 27, 2026 (UTC), some from before and some from after the corrections on RR2, ISP1-P3, ISP1-P2 and ISP1-ASBR2. They are cropped to the terminal window and not edited in any other way. Label values, timers and prefix counts belong to that moment.

The references for the whole project are in [References](../../../references.md).
