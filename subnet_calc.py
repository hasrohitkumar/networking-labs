"""Calculate IPv4 subnet details without making any network requests.

Example:
    python3 subnet_calc.py 192.168.10.70/26
"""

import argparse
from dataclasses import dataclass
from ipaddress import IPv4Address, IPv4Network


@dataclass(frozen=True)
class Subnet:
    network: IPv4Network
    first_host: IPv4Address
    last_host: IPv4Address
    usable_hosts: int


def describe_subnet(cidr: str) -> Subnet:
    address, separator, prefix = cidr.partition("/")
    if not separator or not prefix.isdecimal():
        raise ValueError("Use IPv4 CIDR notation, e.g. 192.168.10.70/26.")

    network = IPv4Network(f"{address}/{prefix}", strict=False)

    # /31 point-to-point links use both addresses; /32 is one host route.
    if network.prefixlen >= 31:
        first_host = network.network_address
        last_host = network.broadcast_address
        usable_hosts = network.num_addresses
    else:
        first_host = network.network_address + 1
        last_host = network.broadcast_address - 1
        usable_hosts = network.num_addresses - 2

    return Subnet(network, first_host, last_host, usable_hosts)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("cidr", help="IPv4 address with prefix, e.g. 10.0.0.9/24")
    args = parser.parse_args()

    try:
        subnet = describe_subnet(args.cidr)
    except ValueError as error:
        parser.error(str(error))

    network = subnet.network
    broadcast = str(network.broadcast_address) if network.prefixlen < 31 else "N/A"
    fields = {
        "Network": str(network),
        "Subnet mask": str(network.netmask),
        "Wildcard mask": str(network.hostmask),
        "Broadcast": broadcast,
        "Usable range": f"{subnet.first_host} - {subnet.last_host}",
        "Usable addresses": str(subnet.usable_hosts),
    }
    for label, value in fields.items():
        print(f"{label:<17} {value}")


if __name__ == "__main__":
    main()
