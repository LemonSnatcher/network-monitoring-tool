# Network Monitoring & Automation Tool

A lightweight Python tool that automates connectivity checks across multiple hosts, records latency, identifies unreachable devices, and logs results to CSV for troubleshooting and review.


## Features

* Checks multiple hosts or IP addresses from a target list
* Uses ICMP ping to determine whether each host is reachable
* Captures latency when available
* Logs results to a CSV file
* Generates a summary report with:

  * Total hosts checked
  * Hosts online
  * Hosts offline
  * Average latency
* Supports both Windows and Linux ping commands

## Technologies Used

* Python 3
* CSV logging
* ICMP ping
* Command-line arguments
* Windows/Linux terminal environments

## Project Structure

```text
network-monitor/
├── network_monitor.py
├── targets.txt
├── network_monitor_log.csv
└── README.md
```

## Example `targets.txt`

```text
8.8.8.8
google.com
192.168.1.1
```

## How to Run

From the project folder, run:

```bash
python network_monitor.py
```

On Linux, you may use:

```bash
python3 network_monitor.py
```

## Optional Arguments

Use a custom targets file:

```bash
python network_monitor.py --targets my_targets.txt
```

Use a custom output log file:

```bash
python network_monitor.py --output results.csv
```

Set a custom timeout:

```bash
python network_monitor.py --timeout 5
```

## Example Output

```text
Network Monitoring Report - 2026-04-28T01:12:17
-------------------------------------------------------
8.8.8.8                   UP       latency=24.00 ms
google.com                UP       latency=22.00 ms
192.168.1.1               DOWN     latency=N/A
-------------------------------------------------------
Summary
Total hosts checked: 3
Hosts online:        2
Hosts offline:       1
Average latency:     23.00 ms

Results saved to: network_monitor_log.csv
```

## Example CSV Log

```csv
timestamp,host,status,latency_ms
2026-04-28T01:12:17,8.8.8.8,UP,24.0
2026-04-28T01:12:17,google.com,UP,22.0
2026-04-28T01:12:17,192.168.1.1,DOWN,
```

## What I Learned

This project strengthened my understanding of basic network troubleshooting, automation, logging, and cross-platform scripting. It also reinforced how simple automation can make repetitive infrastructure checks faster, more consistent, and easier to document.


## Future Improvements

* Add continuous monitoring mode
* Add email or Discord alerts for failed hosts
* Add packet loss tracking
* Add configuration through YAML or JSON
* Add simple dashboard visualization for historical uptime trends
