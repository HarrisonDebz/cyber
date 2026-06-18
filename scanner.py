import socket
import argparse
import sys
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor

def scan_port(target_ip, port, timeout=1):
    """
    Attempts to connect to a specific port on the target IP.
    Returns the port number if open, otherwise None.
    """
    try:
        # Create a socket object
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(timeout)
            # Try to connect
            result = s.connect_ex((target_ip, port))
            if result == 0:
                return port
    except Exception:
        pass
    return None

def main():
    parser = argparse.ArgumentParser(description="Custom Multi-threaded Port Scanner")
    parser.add_argument("target", help="Target IP address or hostname")
    parser.add_argument("ports", help="Port range to scan (e.g., 1-1024 or 80,443)")
    parser.add_argument("-t", "--threads", type=int, default=100, help="Number of threads (default: 100)")
    parser.add_argument("--timeout", type=float, default=1.0, help="Connection timeout in seconds (default: 1.0)")

    if len(sys.argv) == 1:
        parser.print_help()
        sys.exit(1)

    args = parser.parse_args()
    target_ip = args.target
    try:
        target_ip = socket.gethostbyname(target_ip)
    except socket.gaierror:
        print(f"Error: Could not resolve hostname '{target_ip}'")
        sys.exit(1)

    # Parse port range
    ports_to_scan = []
    if "-" in args.ports:
        try:
            start, end = map(int, args.ports.split("-"))
            ports_to_scan = range(start, end + 1)
        except ValueError:
            print("Error: Invalid port range format. Use 'start-end' (e.g., 1-1024).")
            sys.exit(1)
    elif "," in args.ports:
        try:
            ports_to_scan = [int(p.strip()) for p in args.ports.split(",")]
        except ValueError:
            print("Error: Invalid ports format. Use comma-separated values (e.g., 80,443).")
            sys.exit(1)
    else:
        try:
            ports_to_scan = [int(args.ports)]
        except ValueError:
            print("Error: Invalid port input.")
            sys.exit(1)

    print("-" * 50)
    print(f"Scanning Target: {target_ip}")
    print(f"Time Started: {datetime.now()}")
    print("-" * 50)

    open_ports = []
    
    # Use ThreadPoolExecutor for concurrent scanning
    with ThreadPoolExecutor(max_workers=args.threads) as executor:
        # Map scan_port over the ports
        futures = [executor.submit(scan_port, target_ip, port, args.timeout) for port in ports_to_scan]
        
        for future in futures:
            res = future.result()
            if res:
                print(f"Port {res} is OPEN")
                open_ports.append(res)

    print("-" * 50)
    if open_ports:
        print(f"Scan complete. Found {len(open_ports)} open ports.")
    else:
        print("Scan complete. No open ports found.")
    print("-" * 50)

if __name__ == "__main__":
    main()
