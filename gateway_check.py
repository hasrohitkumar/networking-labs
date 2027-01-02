"""Offline IPv4 LAN gateway checker (AI-assisted networking practice utility).

Examples:
    python3 gateway_check.py 192.168.10.80/26 192.168.10.66
    python3 gateway_check.py 192.168.10.80/26 192.168.10.66 --expected 192.168.10.65

The first example is plausible but unverified; the second detects a mismatch.
Only ordinary LANs (/1 through /30) are supported, not /31 or /32 links.
No packets are sent and no reachability, ARP or routing table is checked.
Exit codes: 0 match, 1 invalid/mismatch, 2 input error, 3 unverified.
Run the embedded regression examples with:
    python3 -m doctest -v gateway_check.py
"""

import argparse
from ipaddress import IPv4Address, IPv4Interface


def unusable(address, network):
    """Reject reserved subnet endpoints and non-unicast LAN addresses."""
    return (
        address in (network.network_address, network.broadcast_address)
        or address.is_multicast
        or address.is_loopback
        or address.is_link_local
        or address.is_reserved
        or address.packed[0] == 0
    )


def check_gateway(host_cidr, gateway, expected=None):
    """Return (status, explanation) for a single host's configuration.

    >>> check_gateway("192.168.10.80/26", "192.168.10.65", "192.168.10.65")[0]
    'MATCH'
    >>> check_gateway("192.168.10.80/26", "192.168.10.66")[0]
    'UNVERIFIED'
    >>> check_gateway("192.168.10.80/26", "192.168.10.66", "192.168.10.65")[0]
    'MISMATCH'
    >>> check_gateway("192.168.10.80/26", "192.168.10.1")[0]
    'INVALID'
    >>> check_gateway("192.168.10.80/26", "192.168.10.64")[0]
    'INVALID'
    >>> check_gateway("192.168.10.80/26", "192.168.10.127")[0]
    'INVALID'
    >>> check_gateway("192.168.10.80/26", "192.168.10.80")[0]
    'INVALID'
    >>> check_gateway("192.168.10.64/26", "192.168.10.65")[0]
    'INVALID'
    >>> check_gateway("192.168.10.80/26", "192.168.10.65", "192.168.10.1")[0]
    'INVALID'
    >>> check_gateway("192.168.10.80/31", "192.168.10.81")
    Traceback (most recent call last):
        ...
    ValueError: Only /1 through /30 LAN prefixes are supported.
    >>> check_gateway("192.168.10.80/32", "192.168.10.81")
    Traceback (most recent call last):
        ...
    ValueError: Only /1 through /30 LAN prefixes are supported.
    >>> check_gateway("192.168.10.80", "192.168.10.65")
    Traceback (most recent call last):
        ...
    ValueError: Supply the host address with a prefix, for example 192.168.10.80/26.
    """
    if "/" not in host_cidr:
        raise ValueError("Supply the host address with a prefix, for example 192.168.10.80/26.")
    host = IPv4Interface(host_cidr)
    network = host.network
    if not 1 <= network.prefixlen <= 30:
        raise ValueError("Only /1 through /30 LAN prefixes are supported.")

    router = IPv4Address(gateway)
    planned = IPv4Address(expected) if expected is not None else None

    if unusable(host.ip, network):
        return "INVALID", f"Host {host.ip} is not a usable LAN address."
    for label, address in (("Gateway", router), ("Expected gateway", planned)):
        if address is None:
            continue
        if address not in network:
            return "INVALID", f"{label} {address} is outside {network}."
        if unusable(address, network):
            return "INVALID", f"{label} {address} is not a usable LAN address."
        if address == host.ip:
            return "INVALID", f"{label} equals the host address."

    if planned is None:
        return "UNVERIFIED", f"{router} is on-subnet, but no expected gateway was supplied."
    if router != planned:
        return "MISMATCH", f"Configured gateway {router}; expected {planned}."
    return "MATCH", f"Gateway matches the supplied plan ({planned}); reachability not tested."


def main():
    parser = argparse.ArgumentParser(description="Check an IPv4 LAN gateway offline.")
    parser.add_argument("host", help="host IPv4 address with prefix, e.g. 192.168.10.80/26")
    parser.add_argument("gateway", help="configured IPv4 default gateway")
    parser.add_argument("--expected", help="gateway from a trusted addressing plan")
    args = parser.parse_args()

    try:
        status, explanation = check_gateway(args.host, args.gateway, args.expected)
    except ValueError as error:
        parser.error(str(error))

    print(f"{status}: {explanation}")
    return {"MATCH": 0, "INVALID": 1, "MISMATCH": 1, "UNVERIFIED": 3}[status]


if __name__ == "__main__":
    raise SystemExit(main())
