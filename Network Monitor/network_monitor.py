"""
Network Monitoring & Automation Tool

A lightweight Python tool that checks connectivity to multiple hosts,
records latency when available, and logs results for review.

Designed for Linux Environments

"""
import argparse
import csv
import datetime as dt
import platform
import re
import subprocess
from pathlib import Path
from typing import Optional, Tuple

DEFAULT_TARGETS_FILE = "targets.txt"     
DEFAULT_LOG_FILE = "network_monitor_log.csv"

def get_ping_command(host: str, timeout: int) -> list[str]:
    """Return a platform-appropriate ping command."""
    system = platform.system().lower()

    if system == "windows":
        return["ping", "-n", "1", "-w", str(timeout * 1000), host]
    
    return["ping", "-n", "1", "-w", str(timeout), host]

def parse_latency(output: str) -> Optional[float]:
    """Extract latency from ping output when available"""
    patterns = [
        r"time[=<]([0-9.]+)\s*ms",
        r"average = ([0-9+])ms"
    ]

    for pattern in patterns:
        match = re.search(pattern, output)
        if match:
            return float(match.group(1))
        
    return None

def check_host(host: str, timeout: int) -> Tuple[str, bool, Optional[float], str]:
    """Ping a single host and return the information"""
    command = get_ping_command(host, timeout)

    try: 
        result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        timeout=timeout + 2,
        )

        output = result.stdout + result.stderr
        is_up = result.returncode == 0 
        latency_ms = parse_latency(output) if is_up else None
        status = "UP" if is_up else "DOWN"

        return host, is_up, latency_ms, status
    
    except subprocess.TimeoutExpired:   
        return host, False, None, "TIMEOUT"
    except Exception as error:
        return host, False, None, f"ERROR: {error}"
    

def load_targets(file_path: str) -> list[str]:
    """Load host/IPs from text file, ignors blanks and comments."""
    path = Path(file_path)

    if not path.exists():
        raise FileExistsError(f"Targets file not foundL: {file_path}")
    
    targets = []
    for line in path.read_text().splitlines():
        cleaned = line.strip()
        if cleaned and not cleaned.startswith("#"):
            targets.append(cleaned)

    return targets

def write_log(log_file: str, rows: list[dict]) -> None:
    """Append monitoring results to a CSV log file."""
    path = Path(log_file)
    file_exists = path.exists()

    with path.open("a", newline="", encoding="utf-8") as csvfile:
        fieldnames = ["timestamp", "host", "status", "latency_ms"]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        if not file_exists:
            writer.writeheader()

        writer.writerows(rows)
      
def run_monitor(target_file: str, log_file: str, timeout: int) -> None:
    """Run one monitoring pass against all targets."""
    targets = load_targets(target_file)
    timestamp = dt.datetime.now().isoformat(timespec="seconds")
    log_rows = []
    latency_values = []
    up_count = 0
    down_count = 0

    print(f"Network Monitoring Report - {timestamp}")
    print("-" * 55)

    for host in targets:
        host, is_up, latency_ms, status = check_host(host, timeout)
        latency_display= f"{latency_ms:.2f} ms" if latency_ms is not None else "N/A"

        print(f"{host:<25} {status:<8} latency={latency_display}")

        if is_up:
            up_count += 1
            if latency_ms is not None:
                latency_values.append(latency_ms)
        else:
            down_count += 1


        log_rows.append(
            {
            "timestamp": timestamp, 
            "host": host, 
            "status": status, 
            "latency_ms": latency_ms if latency_ms is not None else "",
            }
        )
    total_hosts = len(targets)
    average_latency = sum(latency_values) / len(latency_values) if latency_values else None
    average_latency_display = (f"{average_latency:.2f} ms" if average_latency is not None else "N/A")
    print("-" * 55)
    print("Summary")
    print(f"Total hosts checked: {total_hosts}")
    print(f"Hosts online:        {up_count}")
    print(f"Hosts offline:       {down_count}")
    print(f"Average latency:     {average_latency_display}")
    
    write_log(log_file, log_rows)
    print(f"Results saved to: {log_file}")


def main()-> None:
    parser = argparse.ArgumentParser(
        description="Automate connectivity checks for multple network targets"
    )
    parser.add_argument(
        "-t",
        "--targets",
        default=DEFAULT_TARGETS_FILE,
        help=f"Path to targets file. Default: {DEFAULT_TARGETS_FILE}",
    )
    parser.add_argument(
        "-o",
        "--output",
        default=DEFAULT_LOG_FILE,
        help=f"CSV log output file. Default: {DEFAULT_LOG_FILE}",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=2,
        help="Ping timeout in seconds. Default: 2",
    )

    args = parser.parse_args()

    try:
        run_monitor(args.targets, args.output, args.timeout)
    except FileNotFoundError as error:
        print(f"Error: {error}")
        print("Create a targets.txt file with one host or IP address per line.")

if __name__ == "__main__":
    main()
