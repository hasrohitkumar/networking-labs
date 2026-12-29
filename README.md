# Networking Labs

A growing collection of hands-on networking practice focused on CCNA fundamentals: IPv4 addressing, switching, routing, and troubleshooting. The exercises are designed for a local simulator; they are study resources, not a record of production networking experience.

## Lab 01 — IPv4 subnetting

**Objective:** Divide a private /24 network into four equal subnets and assign valid host addresses without overlap.

### Scenario

A small office has four network segments. Each needs a gateway and at least 50 usable addresses. Start with `192.168.10.0/24`.

Borrow two host bits: `2² = 4` subnets. The new prefix is `/26`, mask `255.255.255.192`, with a block size of 64 and 62 usable addresses per subnet.

| Segment | Network | Example gateway | Usable host range | Broadcast |
| --- | --- | --- | --- | --- |
| Admin | 192.168.10.0/26 | 192.168.10.1 | .1–.62 | .63 |
| Sales | 192.168.10.64/26 | 192.168.10.65 | .65–.126 | .127 |
| Support | 192.168.10.128/26 | 192.168.10.129 | .129–.190 | .191 |
| Guest | 192.168.10.192/26 | 192.168.10.193 | .193–.254 | .255 |

All abbreviated addresses share the prefix `192.168.10`. The gateway consumes one usable address; 61 others remain.

### Practice in a simulator

1. Connect two PCs to a switch. Set PC-A to `192.168.10.10/26` and PC-B to `192.168.10.20/26`.
2. Ping PC-B from PC-A. They should communicate on the same subnet.
3. Change PC-B to `192.168.10.70/26`. The PCs now belong to different subnets and need routing to communicate.
4. Restore PC-B and verify the configuration. Record the observed result separately from the expected behavior.

### Check your understanding

Split `192.168.20.0/24` into eight equal subnets. How many usable hosts does each provide? What are the network and broadcast addresses of the third subnet?

<details>
<summary>Answer</summary>

A `/27` provides 32 addresses, of which 30 are usable. The third subnet is `192.168.20.64/27`, with broadcast `192.168.20.95`.

</details>

## Notes

These starter materials are AI-assisted practice resources. The simulator steps above have not yet been executed; their expected results are included so they can be checked during study. As the portfolio grows, each lab will include its actual verification status.

## Tool 01 — Offline IPv4 subnet calculator

Use Python 3 (no third-party packages or network access needed):

```bash
python3 subnet_calc.py 192.168.10.70/26
```

Expected output:

```text
Network           192.168.10.64/26
Subnet mask       255.255.255.192
Wildcard mask     0.0.0.63
Broadcast         192.168.10.127
Usable range      192.168.10.65 - 192.168.10.126
Usable addresses  62
```

The calculator accepts a host address with an IPv4 prefix and finds its subnet. It handles /31 point-to-point links and /32 host routes separately and avoids enumerating hosts, so even /0 is quick.

Run the five automated tests (including invalid input):

```bash
python3 -m unittest -v
```

All five tests passed, and the example, /31, /32 and invalid-prefix CLI behavior were checked on Dec 28, 2026. This is an AI-assisted study utility, not a claim of personal project completion.


## Lab 02 — Troubleshooting an access VLAN

**Objective:** Diagnose a failed ping between two hosts in the same IPv4 subnet.

This builds on the Admin subnet from Lab 01. It is a simulated fault case; the switch output below is illustrative, not captured from a running device.

### Topology

```text
PC-A (.10/26) ---- Fa0/1 [ S1 ] Fa0/2 ---- PC-B (.20/26)
                         VLAN 10 intended
```

| Device | IPv4 address | Subnet mask | Intended VLAN |
| --- | --- | --- | --- |
| PC-A | 192.168.10.10 | 255.255.255.192 | 10 |
| PC-B | 192.168.10.20 | 255.255.255.192 | 10 |

Both links are assumed up. No router or default gateway is required for communication within this subnet.

### Fault case

PC-A cannot ping PC-B. Their IP addresses and subnet masks are correct. Inspect the switch's VLAN membership.

Sample output (abridged):

```text
S1# show vlan brief

VLAN Name                             Status    Ports
---- -------------------------------- --------- ----------------
10   Admin                            active    Fa0/1
20   Sales                            active    Fa0/2
```

What is the likely cause? Which port should be corrected?

<details>
<summary>Diagnosis and suggested fix</summary>

Fa0/2 is assigned to VLAN 20 rather than VLAN 10. Hosts share an IP subnet but are in separate Layer 2 broadcast domains; ARP requests cannot reach the other host.

On a Cisco IOS-style lab switch with VLAN 10 already created:

```text
S1# configure terminal
S1(config)# interface FastEthernet0/2
S1(config-if)# switchport mode access
S1(config-if)# switchport access vlan 10
S1(config-if)# end
S1# show vlan brief
```

Expected: both Fa0/1 and Fa0/2 appear in VLAN 10. Repeat the ping from PC-A to 192.168.10.20. It should succeed once ARP resolves, provided the links and host configurations are correct.

Hinglish: Dono PCs ka subnet same hai, lekin switch par alag VLAN mein hain. Pehle ports ki VLAN membership check karo, IP address badalne ki zarurat nahi hai.

</details>

### Verification checklist

- Check that both switch ports are up.
- Confirm both hosts have the correct /26 mask.
- Check `show vlan brief` and `show interfaces fa0/2 switchport`.
- Verify Fa0/2's access VLAN is 10 after the change.
- Repeat the ping and record the actual result.

**Verification status:** Configuration and results are proposed for practice; no simulator or physical switch execution is claimed.

**Interview takeaway:** When two hosts on the same subnet cannot communicate, verify their access VLANs before changing IP settings.
