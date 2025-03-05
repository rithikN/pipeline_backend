import psutil

def get_ip_addresses():
    """Get all IP addresses for the local machine, similar to ipconfig."""
    ip_addresses = {}

    # Get network interfaces and their corresponding IPs
    for interface, addrs in psutil.net_if_addrs().items():
        interface_ips = []
        for addr in addrs:
            if addr.family == psutil.AF_INET:  # Filter for IPv4 addresses
                interface_ips.append(addr.address)
            elif addr.family == psutil.AF_INET6:  # Filter for IPv6 addresses
                # Optionally handle IPv6 if needed
                interface_ips.append(addr.address)
        if interface_ips:
            ip_addresses[interface] = interface_ips

    return ip_addresses

# Example usage:
ip_addresses = get_ip_addresses()

# Print the results
for interface, ips in ip_addresses.items():
    print(f"Interface: {interface}")
    for ip in ips:
        print(f"  IP Address: {ip}")