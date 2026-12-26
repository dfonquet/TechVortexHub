---
description: The six ASBRs and four NNIs that connect SAPPHIRE, GARNET and EMERALD.
---

# Intercarrier Connectivity

## Physical connectivity

Six ASBRs and four NNIs connect the three operators. All four links end on SAPPHIRE.

<figure id="figure-01" class="mc-diagram" markdown="1">
<figcaption><small>Figure 01</small>ASBRs and NNIs</figcaption>
<div class="mc-canvas" tabindex="0" markdown="1">
![GARNET on the left, SAPPHIRE in the center and EMERALD on the right. L047 and L048 connect GARNET to SAPPHIRE. L049 and L050 connect SAPPHIRE to EMERALD. Interfaces and addresses are shown at both ends.](../atlas/intercarrier.svg)
</div>
</figure>

| Link | SAPPHIRE | Neighbor | Vendor pairing |
|---|---|---|---|
| L047 | ISP1-ASBR1 | GARNET, ISP2-ASBR1 | Cisco to Juniper |
| L048 | ISP1-ASBR2 | GARNET, ISP2-ASBR2 | Juniper to Cisco |
| L049 | ISP1-ASBR1 | EMERALD, ISP3-ASBR1 | Cisco to Cisco |
| L050 | ISP1-ASBR2 | EMERALD, ISP3-ASBR2 | Juniper to Juniper |

Both GARNET links cross vendors, and each EMERALD link has the same vendor on both ends. If something works toward EMERALD but not toward GARNET, vendor behavior is one of the first things I would check.

The two ASBRs inside GARNET are directly connected, and so are the two inside EMERALD. The SAPPHIRE ASBRs reach each other through the core.

## Routing design

The cabling gives each neighbor two separate ASBR pairs. Losing one link or one ASBR leaves a physical path, but whether traffic uses it depends on routing policy.

GARNET and EMERALD can only reach each other through SAPPHIRE. That puts SAPPHIRE in the transit role, and its export policy decides what the other two can see.

These are the questions the routing design has to answer:

- Which routes and labels should cross each boundary?
- Which inter-AS model fits each service?
- How does each operator protect itself from a mistake made by its neighbor?
- What should each side be able to see when troubleshooting?

## Intercarrier services

No service is defined across these links yet. When one is, the page for that service will state its attributes at the boundary, and the interface becomes an **ENNI** in MEF terms. Until then they are NNIs, as in the inventory. [Project Overview](../purpose.md#carrier-ethernet-and-wholesale-services) explains the difference.
