# Enterprise Multi-Tier Network Infrastructure Lab

A simulated enterprise network architecture built with GNS3, featuring multi-layer switching, dynamic routing, perimeter security, high availability, and network automation via Python.

---

## Architecture Overview

  **Core / Distribution Layer:** Cisco L3 Multi-Layer Switches running HSRP and OSPFv2.
  **Access Layer:** Cisco L2 Switches with 802.1Q Trunks, EtherChannel (LACP), and Port-Security.
  **Perimeter & WAN:** Edge Routing / Firewall segmentation with NAT/PAT and IPsec Site-to-Site VPN.
  **Automation:** Python scripts using Netmiko for configuration backups and state auditing.

---

## Topology Diagram

*(Topology diagram will be added here)*

```text
       [ Edge / Firewall ]                |
     +----------+----------+
     |                     |
 [ Core/Dist-01 ] <=====> [ Core/Dist-02 ]  (HSRP / OSPF / LACP)
     |          \       /          |
     |           \     /           |
 [ Access-01 ] <=========> [ Access-02 ]    (Rapid-PVST+ / Trunking)
     |                                 |
 [ Endpoints / Servers ]      [ Management / IT ]


## Addressing Table & VLAN Segmentation

VLAN ID     | Name        | Subnet
--------------------------------------------
10          |  MAGMT      | 10.10.10.0/24
20          |  DATA_CORP  | 10.10.20.0/24
30          |  SERVERS    | 10.10.30.0/24
40          |  VoIP       | 10.10.40.0/24    
99          |  NATIVE     | N/A

## Key Implementations
[ ] Layer 2 Infrastructure: VLANs, 802.1Q Trunks, EtherChannel (LACP), Rapid-PVST+.

[ ] Layer 2 Hardening: DHCP Snooping, Dynamic ARP Inspection (DAI), Port-Security.

[ ] First-Hop Redundancy: HSRP active/standby setup with preemption and tracking.

[ ] Layer 3 Routing: OSPFv2 point-to-point interconnects and default-route propagation.

[ ] Perimeter & Security: Extended ACLs, NAT/PAT overload, and SSHv2 hardening.

[ ] Network Automation: Netmiko scripts to automate configuration backups and health checks.
    
## Author 
David Berumen Valdez

