"""Network connectivity checks. Use only on hosts you own or have permission to test."""
import argparse
import csv
import ipaddress
import platform
import re
import shutil
import socket
import subprocess
from datetime import datetime


def valid_host(host):
    if not isinstance(host, str) or not host or len(host) > 253:
        return False
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        pass
    if re.fullmatch(r"[\d.]+", host):
        return False
    return all(re.fullmatch(r"(?!-)[A-Za-z0-9-]{1,63}(?<!-)", p) for p in host.split("."))


def parse_ports(text):
    ports = sorted({int(p) for p in text.split(",")})
    if not all(1 <= p <= 65535 for p in ports):
        raise ValueError("Ports must be between 1 and 65535")
    return ports


def resolve(host):
    try:
        return socket.gethostbyname(host)
    except OSError:
        return None


def ping(host):
    flag = "-n" if platform.system() == "Windows" else "-c"
    try:
        return subprocess.run(["ping", flag, "2", host], capture_output=True, timeout=10).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def port_open(host, port, timeout=2.0):
    try:
        with socket.create_connection((host, port), timeout):
            return True
    except OSError:
        return False


def diagnose(ip, reachable, ports):
    if ip is None:
        return "DNS failure: check the hostname and DNS server"
    if not reachable and not any(ports.values()):
        return "Unreachable: check cable/Wi-Fi, IP settings, gateway and firewall"
    if not reachable:
        return "Host is up but ping failed: ICMP may be blocked"
    if ports and not any(ports.values()):
        return "Host reachable but ports closed: check the service and firewall"
    if not all(ports.values()):
        return "Partly available: some ports are closed"
    return "OK"


def check(host, ports):
    if not valid_host(host):
        raise ValueError(f"Invalid host: {host}")
    ip = resolve(host)
    reachable = ping(ip) if ip else False
    states = {p: port_open(ip, p) for p in ports} if ip else {}
    return {"time": datetime.now().isoformat(timespec="seconds"), "host": host, "ip": ip or "",
            "ping": reachable, "open_ports": " ".join(str(p) for p, s in states.items() if s),
            "diagnosis": diagnose(ip, reachable, states)}


def nmap_scan(host, ports):
    if not valid_host(host):
        raise ValueError(f"Invalid host: {host}")
    if not shutil.which("nmap"):
        return "Nmap is not installed"
    command = ["nmap", "-sT", "-p", ",".join(map(str, ports)), host]
    return subprocess.run(command, capture_output=True, text=True, timeout=120).stdout


def main():
    parser = argparse.ArgumentParser(description="Network troubleshooting checks")
    parser.add_argument("hosts", nargs="+")
    parser.add_argument("--ports", type=parse_ports, default=[53, 80, 443])
    parser.add_argument("--nmap", action="store_true", help="also run an Nmap scan")
    args = parser.parse_args()

    results = []
    for host in args.hosts:
        try:
            result = check(host, args.ports)
        except ValueError as error:
            print(error)
            continue
        results.append(result)
        print(f"{host:20} ping={result['ping']!s:5} open=[{result['open_ports']}]  {result['diagnosis']}")
        if args.nmap:
            print(nmap_scan(host, args.ports))

    if results:
        with open("report.csv", "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=results[0].keys())
            writer.writeheader()
            writer.writerows(results)
        print("Saved report.csv")


if __name__ == "__main__":
    main()
