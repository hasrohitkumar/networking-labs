import unittest
from ipaddress import IPv4Address

from subnet_calc import describe_subnet


class SubnetTests(unittest.TestCase):
    def test_host_address_resolves_to_subnet(self):
        result = describe_subnet("192.168.10.70/26")
        self.assertEqual(str(result.network), "192.168.10.64/26")
        self.assertEqual(result.first_host, IPv4Address("192.168.10.65"))
        self.assertEqual(result.last_host, IPv4Address("192.168.10.126"))
        self.assertEqual(result.usable_hosts, 62)

    def test_point_to_point_link(self):
        result = describe_subnet("10.0.0.1/31")
        self.assertEqual(result.first_host, IPv4Address("10.0.0.0"))
        self.assertEqual(result.last_host, IPv4Address("10.0.0.1"))
        self.assertEqual(result.usable_hosts, 2)

    def test_single_host_route(self):
        result = describe_subnet("10.0.0.7/32")
        self.assertEqual(result.first_host, result.last_host)
        self.assertEqual(result.usable_hosts, 1)

    def test_large_network_does_not_enumerate_hosts(self):
        result = describe_subnet("0.0.0.0/0")
        self.assertEqual(result.usable_hosts, 4_294_967_294)

    def test_invalid_cidrs(self):
        for address in ("10.0.0.1", "10.0.0.1/33", "300.0.0.1/24", "2001:db8::1/64"):
            with self.subTest(address=address):
                with self.assertRaises(ValueError):
                    describe_subnet(address)


if __name__ == "__main__":
    unittest.main()
