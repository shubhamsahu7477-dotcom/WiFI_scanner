#!/usr/bin/env python3
"""
WiFi Network Scanner
Apne local network ke devices scan karne ke liye
"""

import socket
import subprocess
import platform
import threading
import ipaddress
import json
import csv
import os
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
    from rich.text import Text
    from rich import box
    RICH = True
except ImportError:
    RICH = False

console = Console() if RICH else None

RESULTS = []
LOCK = threading.Lock()

# ─── Common ports & service names ──────────────────────────────────────────────
COMMON_PORTS = {
    21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP",
    53: "DNS", 80: "HTTP", 110: "POP3", 139: "NetBIOS",
    143: "IMAP", 443: "HTTPS", 445: "SMB", 3389: "RDP",
    8080: "HTTP-Alt", 8443: "HTTPS-Alt", 5000: "Flask",
    5900: "VNC", 1883: "MQTT", 554: "RTSP"
}

def banner():
    b = """
╔══════════════════════════════════════════════════╗
║   ██╗    ██╗██╗███████╗██╗    ███████╗ ██████╗  ║
║   ██║    ██║██║██╔════╝██║    ██╔════╝██╔════╝  ║
║   ██║ █╗ ██║██║█████╗  ██║    ███████╗██║       ║
║   ██║███╗██║██║██╔══╝  ██║    ╚════██║██║       ║
║   ╚███╔███╔╝██║██║     ██║    ███████║╚██████╗  ║
║    ╚══╝╚══╝ ╚═╝╚═╝     ╚═╝    ╚══════╝ ╚═════╝  ║
║                                                  ║
║        WiFi Network Scanner v1.0                 ║
║     Apne Network ke Devices Discover Karo        ║
╚══════════════════════════════════════════════════╝
    """
    print(b)

def get_local_ip():
    """Apna local IP address pata karo"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

def get_network_range(local_ip):
    """Network range calculate karo (e.g. 192.168.1.0/24)"""
    parts = local_ip.rsplit('.', 1)
    return parts[0] + '.0/24'

def ping_host(ip):
    """Single host ko ping karo"""
    param = '-n' if platform.system().lower() == 'windows' else '-c'
    timeout = '-w' if platform.system().lower() == 'windows' else '-W'
    cmd = ['ping', param, '1', timeout, '1', str(ip)]
    try:
        result = subprocess.run(cmd, stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL, timeout=2)
        return result.returncode == 0
    except Exception:
        return False

def get_hostname(ip):
    """IP se hostname resolve karo"""
    try:
        return socket.gethostbyaddr(str(ip))[0]
    except Exception:
        return "Unknown"

def get_mac_address(ip):
    """ARP table se MAC address nikalo"""
    try:
        if platform.system().lower() == 'windows':
            out = subprocess.check_output(['arp', '-a', str(ip)],
                                          stderr=subprocess.DEVNULL, timeout=3).decode()
            for line in out.split('\n'):
                if str(ip) in line:
                    parts = line.split()
                    if len(parts) >= 2:
                        return parts[1].replace('-', ':').upper()
        else:
            out = subprocess.check_output(['arp', '-n', str(ip)],
                                          stderr=subprocess.DEVNULL, timeout=3).decode()
            for line in out.split('\n'):
                if str(ip) in line:
                    parts = line.split()
                    if len(parts) >= 3:
                        mac = parts[2]
                        if ':' in mac and mac != '00:00:00:00:00:00':
                            return mac.upper()
    except Exception:
        pass
    return "N/A"

def get_vendor(mac):
    """MAC se vendor guess karo (first 3 octets)"""
    vendors = {
        "00:50:56": "VMware", "08:00:27": "VirtualBox",
        "B8:27:EB": "Raspberry Pi", "DC:A6:32": "Raspberry Pi",
        "00:1A:11": "Google", "F0:18:98": "Apple",
        "AC:BC:32": "Apple", "00:17:F2": "Apple",
        "00:1E:64": "Dell", "00:21:70": "Dell",
        "00:23:AE": "Cisco", "00:1B:54": "Cisco",
        "FC:EC:DA": "Ubiquiti", "00:27:22": "Ubiquiti",
        "00:90:F5": "Samsung", "8C:77:12": "Samsung",
    }
    if mac == "N/A":
        return "Unknown"
    prefix = mac[:8].upper()
    return vendors.get(prefix, "Unknown Vendor")

def scan_ports(ip, ports=None):
    """Common ports scan karo"""
    if ports is None:
        ports = list(COMMON_PORTS.keys())
    open_ports = []
    for port in ports:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(0.5)
            if s.connect_ex((str(ip), port)) == 0:
                service = COMMON_PORTS.get(port, "Unknown")
                open_ports.append(f"{port}/{service}")
            s.close()
        except Exception:
            pass
    return open_ports

def classify_device(hostname, mac, open_ports, vendor):
    """Device type guess karo"""
    h = hostname.lower()
    v = vendor.lower()
    ports_nums = [int(p.split('/')[0]) for p in open_ports]

    if any(x in h for x in ['router', 'gateway', 'modem', 'ap-']):
        return "📡 Router/Gateway"
    if any(x in h for x in ['android', 'phone', 'mobile']):
        return "📱 Mobile Device"
    if any(x in h for x in ['iphone', 'ipad']):
        return "🍎 Apple Device"
    if 'raspberry' in v or 'raspberry' in h:
        return "🔵 Raspberry Pi"
    if any(x in v for x in ['apple']):
        return "🍎 Apple Device"
    if any(x in v for x in ['samsung']):
        return "📱 Samsung Device"
    if 22 in ports_nums:
        return "🖥️  Linux/Server"
    if 3389 in ports_nums:
        return "🪟 Windows PC"
    if 80 in ports_nums or 443 in ports_nums:
        return "🌐 Web Server"
    if 554 in ports_nums:
        return "📷 IP Camera"
    if 1883 in ports_nums:
        return "🔌 IoT Device"
    return "💻 Device"

def scan_single(ip, do_ports=False):
    """Single IP ko scan karo"""
    if not ping_host(ip):
        return None

    hostname = get_hostname(ip)
    mac = get_mac_address(ip)
    vendor = get_vendor(mac)
    open_ports = scan_ports(ip) if do_ports else []
    device_type = classify_device(hostname, mac, open_ports, vendor)

    return {
        'ip': str(ip),
        'hostname': hostname,
        'mac': mac,
        'vendor': vendor,
        'device_type': device_type,
        'open_ports': open_ports,
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }

def print_results_table(results):
    """Results print karo"""
    if not results:
        print("\n[!] Koi device nahi mila.")
        return

    if RICH:
        table = Table(title=f"🔍 Network Scan Results — {len(results)} devices found",
                      box=box.ROUNDED, border_style="cyan",
                      header_style="bold cyan")
        table.add_column("IP Address", style="green bold", min_width=15)
        table.add_column("Hostname", style="white", min_width=20)
        table.add_column("MAC Address", style="yellow", min_width=18)
        table.add_column("Vendor", style="blue", min_width=15)
        table.add_column("Type", min_width=18)
        table.add_column("Open Ports", style="magenta")

        for r in results:
            ports_str = ', '.join(r['open_ports']) if r['open_ports'] else '—'
            table.add_row(
                r['ip'], r['hostname'], r['mac'],
                r['vendor'], r['device_type'], ports_str
            )
        console.print(table)
    else:
        print("\n" + "="*90)
        print(f"{'IP':<16} {'Hostname':<22} {'MAC':<19} {'Type':<20} {'Ports'}")
        print("="*90)
        for r in results:
            ports_str = ', '.join(r['open_ports']) if r['open_ports'] else '—'
            print(f"{r['ip']:<16} {r['hostname'][:20]:<22} {r['mac']:<19} {r['device_type'][:18]:<20} {ports_str}")
        print("="*90)
        print(f"\n  Total: {len(results)} devices found")

def export_json(results, filename=None):
    if not filename:
        filename = f"scan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(filename, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"[+] JSON saved: {filename}")
    return filename

def export_csv(results, filename=None):
    if not filename:
        filename = f"scan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    if not results:
        return
    with open(filename, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=results[0].keys())
        writer.writeheader()
        for r in results:
            row = r.copy()
            row['open_ports'] = ', '.join(r['open_ports'])
            writer.writerow(row)
    print(f"[+] CSV saved: {filename}")
    return filename

def main():
    banner()

    local_ip = get_local_ip()
    network = get_network_range(local_ip)

    print(f"[*] Aapka IP    : {local_ip}")
    print(f"[*] Network     : {network}")
    print(f"[*] Scan time   : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    # Options
    print("Options:")
    print("  [1] Quick Scan  — sirf active devices (fast)")
    print("  [2] Full Scan   — devices + open ports (slow)")
    print("  [3] Custom IP   — ek specific IP scan karo")
    print()

    choice = input("Choice (1/2/3): ").strip()

    do_ports = False
    ips_to_scan = []

    if choice == '3':
        target = input("Target IP daalo: ").strip()
        ips_to_scan = [target]
        do_ports = True
    else:
        if choice == '2':
            do_ports = True
            print("\n[!] Full scan mein zyada time lagega...")

        custom = input(f"\nNetwork range [{network}]: ").strip()
        if custom:
            network = custom

        try:
            net_obj = ipaddress.IPv4Network(network, strict=False)
            ips_to_scan = list(net_obj.hosts())
        except Exception as e:
            print(f"[!] Invalid network: {e}")
            return

    print(f"\n[*] Scanning {len(ips_to_scan)} IP addresses...")
    print("[*] Yeh kuch seconds lag sakta hai...\n")

    results = []
    completed = 0
    total = len(ips_to_scan)

    def scan_and_collect(ip):
        nonlocal completed
        r = scan_single(ip, do_ports=do_ports)
        with LOCK:
            completed += 1
            if r:
                results.append(r)
                status = f"[+] FOUND: {r['ip']:<16} {r['hostname'][:25]:<26} {r['device_type']}"
                if RICH:
                    console.print(status, style="green")
                else:
                    print(status)
            else:
                if completed % 20 == 0:
                    pct = int(completed / total * 100)
                    print(f"    Progress: {completed}/{total} ({pct}%)", end='\r')

    workers = 50 if do_ports else 100
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futures = [ex.submit(scan_and_collect, ip) for ip in ips_to_scan]
        for f in as_completed(futures):
            pass

    results.sort(key=lambda x: list(map(int, x['ip'].split('.'))))

    print("\n")
    print_results_table(results)

    if not results:
        return

    print("\nExport options:")
    print("  [j] JSON")
    print("  [c] CSV")
    print("  [b] Dono (JSON + CSV)")
    print("  [n] Skip")
    exp = input("\nExport? (j/c/b/n): ").strip().lower()

    if exp in ('j', 'b'):
        export_json(results)
    if exp in ('c', 'b'):
        export_csv(results)

    print("\n[*] Scan complete! Apne network ko safe rakho.\n")

if __name__ == '__main__':
    main()
