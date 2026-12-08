#!/usr/bin/env python3
"""Authorized Local Port & Service Inspector (loopback only)."""
import argparse
import socket
import sys

ALLOWED_HOSTS = {"127.0.0.1", "localhost"}
LOOPBACK_IP = "127.0.0.1"   # the ONLY address we ever connect to


def parse_ports(text):
    """Turn '22,80,8000-8100' into a sorted list of ints."""
    ports = set()
    for part in text.split(","):
        part = part.strip()
        if "-" in part:
            start, end = part.split("-", 1)
            ports.update(range(int(start), int(end) + 1))
        else:
            ports.add(int(part))
    if not ports or min(ports) < 1 or max(ports) > 65535:
        raise ValueError("ports must be between 1 and 65535")
    return sorted(ports)


def scan_port(port, timeout):
    """Return True if the port accepts a TCP connection."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(timeout)
            return s.connect_ex((LOOPBACK_IP, port)) == 0
    except (socket.timeout, OSError):
        return False   # never let a socket error crash the scan


def service_name(port):
    try:
        return socket.getservbyport(port, "tcp")
    except OSError:
        return "unknown"


def main():
    parser = argparse.ArgumentParser(
        description="Scan ports on localhost only (127.0.0.1).")
    parser.add_argument("--host", default="127.0.0.1",
                        help="must be 127.0.0.1 or localhost")
    parser.add_argument("--ports", default="1-1024",
                        help="e.g. 22,80,443 or 1-1024 or 80,8000-8100")
    parser.add_argument("--timeout", type=float, default=0.5,
                        help="seconds to wait per port (default 0.5)")
    args = parser.parse_args()

    # SAFETY GUARDRAIL
    if args.host not in ALLOWED_HOSTS:
        print(f"[BLOCKED] '{args.host}' is not allowed. "
              "This tool only scans 127.0.0.1 (localhost).")
        sys.exit(1)

    try:
        ports = parse_ports(args.ports)
    except ValueError as e:
        print(f"[ERROR] Invalid port range: {e}")
        sys.exit(2)

    print(f"Scanning {LOOPBACK_IP} | {len(ports)} ports | timeout {args.timeout}s\n")
    open_ports = [p for p in ports if scan_port(p, args.timeout)]

    print(f"{'PORT':<8}{'PROTOCOL':<10}{'STATE':<8}SERVICE")
    print("-" * 36)
    for p in open_ports:
        print(f"{p:<8}{'TCP':<10}{'open':<8}{service_name(p)}")
    print(f"\nDone: {len(open_ports)} open port(s) found.")


if __name__ == "__main__":
    main() 
