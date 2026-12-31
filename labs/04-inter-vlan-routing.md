# Lab 04 — Inter-VLAN routing: a wrong default gateway

**Objective:** Configure router-on-a-stick and isolate a host gateway fault using a working peer.

This AI-assisted practice case continues [Lab 03](../README.md#lab-03--troubleshooting-an-8021q-trunk) after correcting the allowed VLAN list. All ping results are predicted, not observed.

## Topology

```text
                  R1 Gi0/0
                      |
                  S1 Gi0/2 (trunk)
                      |
Admin-A -- Fa0/1 [ S1 ] Fa0/2 -- Sales-A
                   Gi0/1
                     | (trunk)
                   Gi0/1
Admin-B -- Fa0/1 [ S2 ] Fa0/2 -- Sales-B
```

Both trunks carry VLAN 10 (Admin) and VLAN 20 (Sales). Access ports are assigned as in Lab 03.

| Host | VLAN | Address | Gateway |
| --- | --- | --- | --- |
| Admin-A | 10 | 192.168.10.10/26 | 192.168.10.1 |
| Admin-B | 10 | 192.168.10.20/26 | 192.168.10.1 |
| Sales-A | 20 | 192.168.10.70/26 | 192.168.10.65 |
| Sales-B | 20 | 192.168.10.80/26 | 192.168.10.66 (intentional fault) |

Use mask 255.255.255.192 on all hosts. Assume no ACLs and that .66 is unused.

## Configuration for the isolated lab

S1's spare port toward R1:

```text
interface GigabitEthernet0/2
 switchport mode trunk
 switchport trunk allowed vlan 10,20
```

R1's physical interface and tagged Layer 3 subinterfaces:

```text
interface GigabitEthernet0/0
 no ip address
 no shutdown
!
interface GigabitEthernet0/0.10
 encapsulation dot1Q 10
 ip address 192.168.10.1 255.255.255.192
!
interface GigabitEthernet0/0.20
 encapsulation dot1Q 20
 ip address 192.168.10.65 255.255.255.192
```

Use the equivalent port names on your simulator devices.

## Fault case

| Ping | Expected before fix |
| --- | --- |
| Sales-A → Sales-B | Pass |
| Sales-B → 192.168.10.65 | Pass |
| Admin-A → Sales-A | Pass |
| Admin-A → Sales-B | Fail |

Why can Sales-B reach the correct gateway and a local host, yet fail to reply to Admin-A?

<details>
<summary>Diagnosis and suggested fix</summary>

Sales-B can use ARP to reach peers in 192.168.10.64/26 directly. Admin-A belongs to 192.168.10.0/26, so an echo reply needs the default gateway. Sales-B tries to resolve .66 instead of .65. As .66 is unused, it cannot forward the reply.

Change only Sales-B's default gateway to 192.168.10.65. Do not change its IP or subnet mask.

Hinglish: Same subnet mein gateway ki zarurat nahi hoti. Doosre subnet mein reply bhejne ke liye sahi default gateway chahiye.

</details>

## Verification

- On both switches, check `show interfaces trunk` for VLANs 10 and 20.
- On R1, check `show ip interface brief` and `show ip route`. Both subnets should be directly connected.
- Check Sales-B's host gateway and correct it.
- Retest Admin-A ↔ Sales-B and Admin-A ↔ Sales-A. All should pass with correct settings and working links.
- Record actual ping results separately if you run the lab.

**Interview takeaway:** A host that reaches its local subnet may still fail to communicate remotely because of an incorrect gateway.

**Verification status:** Suggested configuration and illustrative outcomes; no hardware or simulator execution claimed.

[Back to Networking Labs](../README.md)
