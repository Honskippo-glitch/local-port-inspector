# local-port-inspector
Localhost-only TCP port scanner with service labels and safety guardrails (CodeNova Cybersecurity Task 2).
# Authorized Local Port & Service Inspector

A defensive network auditing tool written in Python that scans TCP ports **only on localhost (127.0.0.1)** and reports which ports are open and which standard service each one is associated with.

Built for the CodeNova Internship Program (Batch 02), Cybersecurity Domain, Task 2.

**Author:** Oseni Olayemi Solomon, Department of Cybersecurity, School of Computing, FUTA 

---

## Features

- Scans user-specified ports or port ranges using TCP socket connections
- Restricted to the loopback address (`127.0.0.1` / `localhost`) by a safety guardrail
- Identifies standard service names (e.g. 80/http, 443/https, 22/ssh)
- Configurable timeout so closed or filtered ports never hang the scan
- Handles errors gracefully: no uncaught socket exceptions
- Scans many ports in parallel (threads) for fast results
- Clean tabular summary of open ports, protocol, state and service

---

## Requirements

- Python 3.8 or newer
- No third-party libraries (standard library only)

---

## Usage

```bash
python port_inspector.py [--host HOST] [--ports PORTS] [--timeout SECONDS]
```

| Option      | Default     | Description                                              |
|-------------|-------------|----------------------------------------------------------|
| `--host`    | `127.0.0.1` | Must be `127.0.0.1` or `localhost`. Anything else is blocked. |
| `--ports`   | `1-1024`    | Ports to scan, e.g. `80`, `22,80,443`, `1-1024`, `80,8000-8100` |
| `--timeout` | `0.5`       | Seconds to wait for each port before giving up           |

> On Windows use `python` (or `py`). On Linux/macOS use `python3`.

### Examples

```bash
# Scan common ports
python port_inspector.py

# Scan a specific range with a short timeout
python port_inspector.py --ports 1-9000 --timeout 0.3

# Scan chosen ports only
python port_inspector.py --ports 22,80,443,8080
```

---

## Demonstration

To demonstrate the tool, two local test services were started:

```bash
python -m http.server 8080
python -m http.server 8000
```

Then the scanner was run against localhost:

```bash
python port_inspector.py --ports 1-9000 --timeout 0.3
```

### Sample output

```
Scanning 127.0.0.1 | 101 ports | timeout 0.3s

PORT    PROTOCOL  STATE   SERVICE
------------------------------------
8000    TCP       open    unknown
8080    TCP       open    unknown

Done: 2 open port(s) found.
(see scan_log.txt for the full execution log)
```

### Safety guardrail test

```bash
python port_inspector.py --host 8.8.8.8
```

```
[BLOCKED] '8.8.8.8' is not allowed. This tool only scans 127.0.0.1 (localhost).
```

### Invalid input test

```bash
python port_inspector.py --ports abc
```

```
[ERROR] Invalid port range: ...
```

Screenshots of these runs are in the `screenshots/` folder.

---

## How It Works

1. **Read options:** `argparse` reads the host, port list and timeout.
2. **Safety check:** if the host is not `127.0.0.1` or `localhost`, the program prints `[BLOCKED]` and exits before any network activity.
3. **Parse ports:** text such as `1-9000` is converted into a list of port numbers, and invalid input is rejected with a clear message.
4. **Scan:** for each port, the tool creates a TCP socket, sets the timeout, and calls `connect_ex()`. A return value of `0` means the port is open.
5. **Label services:** `socket.getservbyport()` looks up the standard service name for each open port, or returns `unknown`.
6. **Report:** results are printed as an aligned table.

---

## Socket Programming Fundamentals

- **IP address:** identifies a machine on a network. `127.0.0.1` is the loopback address and always refers to the local machine; traffic sent to it never leaves the computer.
- **Port:** a number from 0 to 65535 that identifies a specific service on a machine. A program that offers a service *listens* on a port.
- **Socket:** an endpoint for network communication. In Python it is created with `socket.socket()`.
- **TCP (`SOCK_STREAM`):** a connection-oriented protocol. A connection is only established if something is listening on the port, which is what makes port scanning possible.
- **Port states:**
  - *Open:* a service is listening and accepts the connection.
  - *Closed:* nothing is listening, so the connection is refused.
  - *Filtered:* a firewall silently drops the traffic, so no reply comes back. This is why timeouts are essential.
- **`connect_ex()`:** attempts a connection and returns an error code instead of raising an exception. `0` means success.
- **Timeout:** `settimeout()` limits how long the program waits, so one unresponsive port cannot freeze the whole scan.
- **Threading:** most of a scan is spent waiting for replies. Checking many ports at the same time greatly reduces total scan time.

---

## Ethical and Legal Boundaries

Port scanning is a standard defensive technique, but scanning systems you do not own or have no permission to test can be illegal and may be treated as the first step of an attack.

This tool is deliberately limited:

- It **only** scans `127.0.0.1`, your own machine.
- Any other IP address or domain is refused before a single packet is sent.
- The connection code itself uses a fixed loopback address, so the restriction cannot be bypassed through the command line.

Responsible use principles:

- Only scan systems you own or have **explicit written permission** to test.
- Use findings to **reduce** your attack surface: close unused ports, patch exposed services, and review firewall rules.
- Do not modify this tool to scan external networks.

---

## Limitations

- Scans TCP only (no UDP).
- Service names come from the operating system's standard port list, so they show what a port is *conventionally* used for, not necessarily what is actually running on it.
- Restricted to localhost by design.

---

## Project Structure

```
local-port-inspector/
├── port_inspector.py   # the scanner
├── README.md           # this file
├── scan_log.txt        # terminal execution log
└── screenshots/        # screenshots of the demonstration
```
