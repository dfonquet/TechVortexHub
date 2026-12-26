---
description: Addressing structure and out-of-band management model of the lab.
---

# Addressing & OOB Management

The lab is dual-stack. Every node has an IPv4 and an IPv6 loopback, and every link carries both address families.

## Addressing structure

| Use | IPv4 | IPv6 |
|---|---|---|
| Loopbacks | /32 | /128 |
| Point-to-point links | /31 | /127 |

All addresses come from private IPv4 space and IPv6 unique local space. A /31 or /127 leaves no unused addresses on a point-to-point link. [RFC 3021](https://www.rfc-editor.org/rfc/rfc3021) and [RFC 6164](https://www.rfc-editor.org/rfc/rfc6164) cover the two cases.

## Interface names

Interface names depend on the platform, and Containerlab can use a different form from the one shown in the router CLI. The inventory records both.

| Platform | Name on the router | Name in the topology |
|---|---|---|
| Cisco XRd | `GigabitEthernet0/0/0/0` | `Gi0-0-0-0` |
| Cisco IOL | `Ethernet0/1` | `eth1` |
| Juniper cRPD | `eth1` | `eth1` |

This is worth checking before opening a packet capture or comparing a configuration with the topology file.

## Out-of-band management

Management uses its own dual-stack network, separate from the 50 lab links. Two nodes support it: OOB-JUN-MGMT, which runs cRPD, and OOB-JUMP01, a Linux node for access and automation.

The [topology](topology.md) shows this reach as dashed lines, because it is logical and not one of the 50 links.

Management addresses and access details are not published.
