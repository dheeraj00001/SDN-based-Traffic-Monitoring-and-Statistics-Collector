# SDN Traffic Monitoring and Statistics Collector

> **Course:** Computer Networks — UE24CS252B
> **Controller:** Ryu (OpenFlow 1.3)
> **Emulator:** Mininet
> **Type:** Individual Project

---

## Problem Statement

In traditional networks, traffic visibility requires dedicated hardware probes. In an SDN environment, the controller has a global view of the network and can query every switch for flow-level statistics at any time.

This project builds a Ryu controller module that acts as both a **learning switch** and a **traffic statistics engine**. It periodically polls every connected OpenFlow switch for flow statistics, prints a formatted live report to the console, writes all data to a CSV log, and generates a human-readable summary report — all without any manual intervention after startup.

---

## Architecture

```
┌──────────────────────────────────────────────────────┐
│                   Ryu Controller                     │
│  ┌─────────────────┐   ┌──────────────────────────┐  │
│  │  Learning Switch │   │   Stats Monitor Thread   │  │
│  │  (packet_in)     │   │   (every 10 seconds)     │  │
│  │  Match+Action    │   │   FlowStatsRequest →     │  │
│  │  Flow Rules      │   │   FlowStatsReply Handler │  │
│  └─────────────────┘   └──────────────────────────┘  │
│            │                        │                 │
│            └──────────┬─────────────┘                 │
│                       ▼                               │
│             traffic_report.csv + Console Output       │
└──────────────────────────┬───────────────────────────┘
                           │ OpenFlow 1.3 (TCP 6633)
        ┌──────────────────┴──────────────────┐
        ▼                                     ▼
   ┌─────────┐   100 Mbps link          ┌─────────┐
   │   s1    │──────────────────────────│   s2    │
   └────┬────┘                          └────┬────┘
     ┌──┴──┐                             ┌───┴──┐
   h1(10ms) h2(10ms)               h3(10ms) h4(10ms)
  10.0.0.1 10.0.0.2              10.0.0.3  10.0.0.4
```

---

## Project Files

```
.
├── traffic_monitor.py     # Ryu controller: learning switch + periodic stats collection
├── topology.py            # Custom Mininet topology: 2 switches, 4 hosts
├── report_generator.py    # Reads CSV and prints summary report
├── run_tests.sh           # Automated test runner (Scenario 1 & 2)
├── traffic_report.csv     # Auto-generated raw flow stats log (created at runtime)
├── summary_report.txt     # Auto-generated summary report (created at runtime)
└── README.md
```

---

## Setup & Installation

> Tested on Ubuntu 20.04 / 22.04 inside a VM (VMware / VirtualBox)

### Step 1 — System Preparation

```bash
sudo apt update && sudo apt upgrade -y
```

### Step 2 — Install Mininet & Open vSwitch

```bash
sudo apt install mininet openvswitch-switch -y
```

### Step 3 — Install Python Dependencies

```bash
sudo apt install python3-pip iperf3 wireshark -y
pip3 install ryu --break-system-packages
```

### Step 4 — Verify Mininet

```bash
sudo mn --test pingall
```

Expected: `*** Results: 0% dropped`

### Step 5 — Clone This Repository

```bash
git clone https://github.com/<your-username>/<your-repo>.git
cd <your-repo>
```

---

## Execution Steps

> Run each step in a **separate terminal window**

### Terminal 1 — Start the Ryu Controller

```bash
ryu-manager traffic_monitor.py
```

You should see the controller start and wait for switch connections:

```
loading app traffic_monitor.py
instantiating app traffic_monitor.py of TrafficMonitor
```

### Terminal 2 — Launch the Mininet Topology

```bash
sudo python3 topology.py
```

Once the topology is up, you will see the `mininet>` CLI prompt.

### Terminal 3 — Dump Flow Tables (Optional, Live View)

```bash
sudo ovs-ofctl -O OpenFlow13 dump-flows s1
sudo ovs-ofctl -O OpenFlow13 dump-flows s2
```

---

## Test Scenarios

### Scenario 1 — Normal Connectivity (Allowed Traffic)

Inside the Mininet CLI:

```
mininet> pingall
```

Expected output:

```
*** Results: 0% dropped (12/12 received)
```

Generate traffic for iperf measurement:

```
mininet> h1 iperf -s &
mininet> h3 iperf -c 10.0.0.1 -t 10
```

### Scenario 2 — Simulated Flow Failure (Blocked Traffic)

In Terminal 3, delete all flows for a specific source MAC to simulate a block:

```bash
sudo ovs-ofctl -O OpenFlow13 del-flows s1 "eth_src=00:00:00:00:00:01"
```

Then back in Mininet CLI:

```
mininet> h1 ping -c 4 h3
```

Expected: 100% packet loss from h1 — demonstrating **blocked vs allowed** traffic behavior.

Restore flows by re-running `pingall` or restarting the topology.

---

## Expected Controller Output (every 10 seconds)

```
================================================================================
  Flow Statistics Report  |  Datapath: 1  |  2025-01-01 12:00:10
================================================================================
Priority   In_Port    Eth_Src              Eth_Dst              Pkts       Bytes        Dur(s)
--------------------------------------------------------------------------------
1          1          00:00:00:00:00:01    00:00:00:00:00:02    14         1176         30
1          2          00:00:00:00:00:02    00:00:00:00:00:01    14         1176         30
0          *          *                    *                    3          238          60
--------------------------------------------------------------------------------
  Total Flow Entries: 3  |  Total Packets: 31  |  Total Bytes: 2590
================================================================================
```

---

## Generate Summary Report

After running your test session, in any terminal:

```bash
python3 report_generator.py
```

This reads `traffic_report.csv` and outputs both to the console and `summary_report.txt`:

```
============================================================
   SDN TRAFFIC MONITORING - SUMMARY REPORT
   Generated : 2025-01-01 12:05:00
============================================================

[Datapath 1]
  Flow Entries Recorded : 9
  Total Packets         : 84
  Total Bytes           : 7056 (6.89 KB / 0.0067 MB)
  Unique Source MACs    : 2
  Unique Dest MACs      : 2

------------------------------------------------------------
  TOP 5 FLOWS BY PACKET COUNT
------------------------------------------------------------
#    Src MAC              Dst MAC              Packets    Bytes
------------------------------------------------------------
1    00:00:00:00:00:01    00:00:00:00:00:02    28         2352
...
```

---

## Cleanup

```bash
sudo mn -c
```

---

## Performance Metrics

| Metric | Tool | How to Measure |
|---|---|---|
| Latency (RTT) | `ping` | `h1 ping -c 10 h3` inside Mininet CLI |
| Throughput | `iperf3` | `h1 iperf -s &` then `h3 iperf -c 10.0.0.1 -t 10` |
| Flow table state | `ovs-ofctl` | `sudo ovs-ofctl -O OpenFlow13 dump-flows s1` |
| Packet/byte counts | Ryu Stats | Printed every 10s to console + written to CSV |

---

## SDN Concepts Demonstrated

**Controller–Switch Interaction:** The controller registers each switch via `EventOFPStateChange` and maintains a live dictionary of active datapaths.

**Packet-In Handling:** When a packet arrives at a switch with no matching flow entry, it is forwarded to the controller. The controller learns the source MAC and port, then installs a bidirectional flow rule.

**Match–Action Flow Rules:** Flow rules match on `in_port + eth_src + eth_dst` with priority 1, idle timeout of 30 seconds, and hard timeout of 60 seconds. The table-miss entry (priority 0) forwards to the controller.

**Periodic Statistics Collection:** A dedicated `hub.spawn` thread wakes every 10 seconds and sends `OFPFlowStatsRequest` to every registered datapath. Replies are handled by `EventOFPFlowStatsReply`.

**Flow Table Eviction:** Idle and hard timeouts ensure stale flows are automatically removed, keeping the flow table clean and reflecting actual active traffic.

---

## Troubleshooting

| Issue | Fix |
|---|---|
| `ryu-manager: command not found` | `pip3 install ryu --break-system-packages` |
| `sudo mn` fails | `sudo mn -c` to clean up, then retry |
| Controller not receiving stats | Ensure switches use `protocols=OpenFlow13` |
| Open vSwitch errors | `sudo apt install openvswitch-switch -y` |
| Permission denied on Mininet | Always run topology with `sudo python3 topology.py` |

---

## References

1. Mininet Overview — https://mininet.org/overview/
2. Mininet Walkthrough — https://mininet.org/walkthrough/
3. Ryu SDN Framework Documentation — https://ryu.readthedocs.io/en/latest/
4. OpenFlow 1.3 Specification — https://opennetworking.org/wp-content/uploads/2014/10/openflow-spec-v1.3.0.pdf
5. Mininet GitHub Repository — https://github.com/mininet/mininet
6. Ryu GitHub Repository — https://github.com/faucetsdn/ryu
7. Open vSwitch Documentation — https://docs.openvswitch.org/
