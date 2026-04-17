#!/bin/bash

echo "============================================"
echo "  SDN Traffic Monitor - Test Scenarios"
echo "============================================"

echo ""
echo "[SCENARIO 1] Basic Connectivity (pingall)"
echo "--------------------------------------------"
sudo mn --topo linear,2 --controller remote,ip=127.0.0.1,port=6633 \
        --switch ovsk,protocols=OpenFlow13 \
        --test pingall

echo ""
echo "[SCENARIO 2] Throughput Measurement (iperf)"
echo "--------------------------------------------"
sudo mn --topo linear,2 --controller remote,ip=127.0.0.1,port=6633 \
        --switch ovsk,protocols=OpenFlow13 \
        --test iperf

echo ""
echo "[SCENARIO 3] Flow Table Dump (ovs-ofctl)"
echo "--------------------------------------------"
sudo ovs-ofctl -O OpenFlow13 dump-flows s1 2>/dev/null || echo "Start topology first to see flow tables."

echo ""
echo "[SCENARIO 4] Generate Summary Report"
echo "--------------------------------------------"
python3 report_generator.py

echo ""
echo "============================================"
echo "  All tests complete."
echo "============================================"
