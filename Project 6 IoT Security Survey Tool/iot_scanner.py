import scapy.all as scapy
import argparse
import requests
import socket
import time
import sys

# Windows compatibility fix
from scapy.arch.windows import get_windows_if_list

def get_mac_vendor(mac_address):
    """
    Queries macvendors.co API to find the device manufacturer.
    """
    url = f"https://api.macvendors.co/v1/lookup/{mac_address}"
    try:
        response = requests.get(url, timeout=2)
        if response.status_code == 200:
            return response.json().get('company', 'Unknown Vendor')
    except:
        pass
    return "Unknown Vendor"

def scan_ports(ip):
    """
    Checks for common IoT ports (MQTT, RTSP, Telnet, HTTP).
    """
    target_ports = {
        23: "Telnet (High Risk)",
        80: "HTTP",
        554: "RTSP (Camera)",
        1883: "MQTT (Smart Home)"
    }
    open_ports = []
    
    for port, name in target_ports.items():
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(0.5) # Fast timeout
        result = sock.connect_ex((ip, port))
        if result == 0:
            open_ports.append(f"{port}/{name}")
        sock.close()
    
    return open_ports

def select_interface():
    """
    Helps the user pick the correct network interface (Wi-Fi vs Ethernet).
    """
    print("\n[*] Available Network Interfaces:")
    interfaces = get_windows_if_list()
    
    # Filter for interfaces that likely have an IP
    valid_ifaces = []
    for i, iface in enumerate(interfaces):
        # We look for interfaces with a 'name' (GUID) and description
        print(f"  [{i}] {iface['name']} - {iface['description']}")
        valid_ifaces.append(iface)

    try:
        choice = int(input("\n[*] Select Interface ID (e.g., 0, 1, 2) to scan with: "))
        selected = valid_ifaces[choice]
        print(f"[*] Selected: {selected['description']}")
        return selected['name'] # Scapy needs the GUID/Name
    except Exception as e:
        print("[!] Invalid selection. Using default.")
        return None

def scan_network(ip_range, iface=None):
    print(f"\n[*] Scanning network: {ip_range} ...")
    
    # 1. Create ARP Request
    arp_request = scapy.ARP(pdst=ip_range)
    broadcast = scapy.Ether(dst="ff:ff:ff:ff:ff:ff")
    arp_request_broadcast = broadcast/arp_request
    
    # 2. Send Packet (using the specific interface if provided)
    # retry=1 helps ensure we catch devices that are slow to reply
    answered_list = scapy.srp(arp_request_broadcast, timeout=2, iface=iface, retry=1, verbose=False)[0]
    
    devices_list = []
    print(f"[*] Found {len(answered_list)} devices. Analyzing...\n")
    
    print(f"{'IP Address':<18} | {'MAC Address':<20} | {'Vendor':<25} | {'Open Ports'}")
    print("-" * 90)

    for element in answered_list:
        ip = element[1].psrc
        mac = element[1].hwsrc
        vendor = get_mac_vendor(mac)
        ports = scan_ports(ip)
        
        ports_str = ", ".join(ports) if ports else "None"
        print(f"{ip:<18} | {mac:<20} | {vendor:<25} | {ports_str}")
        
        client_dict = {"ip": ip, "mac": mac, "vendor": vendor}
        devices_list.append(client_dict)

    return devices_list

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="IoT Security Scanner")
    parser.add_argument("--range", help="IP Range (e.g., 192.168.1.1/24)", required=True)
    args = parser.parse_args()

    # Step 1: Pick Interface
    chosen_iface = select_interface()
    
    # Step 2: Scan
    scan_network(args.range, iface=chosen_iface)