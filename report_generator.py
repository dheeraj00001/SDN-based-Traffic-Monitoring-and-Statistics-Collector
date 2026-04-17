import csv
import os
import datetime
from collections import defaultdict


def generate_summary(input_file='traffic_report.csv', output_file='summary_report.txt'):
    if not os.path.exists(input_file):
        print(f'[ERROR] File not found: {input_file}')
        return

    per_dp = defaultdict(lambda: {
        'packets': 0, 'bytes': 0,
        'flow_count': 0, 'src_macs': set(), 'dst_macs': set()
    })
    per_flow = []

    with open(input_file, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            dpid = row['Datapath_ID']
            try:
                pkts = int(row['Packet_Count'])
                byt = int(row['Byte_Count'])
            except ValueError:
                pkts, byt = 0, 0
            per_dp[dpid]['packets'] += pkts
            per_dp[dpid]['bytes'] += byt
            per_dp[dpid]['flow_count'] += 1
            if row['Eth_Src'] != '*':
                per_dp[dpid]['src_macs'].add(row['Eth_Src'])
            if row['Eth_Dst'] != '*':
                per_dp[dpid]['dst_macs'].add(row['Eth_Dst'])
            per_flow.append(row)

    per_flow_sorted = sorted(per_flow, key=lambda x: int(x['Packet_Count']) if x['Packet_Count'].isdigit() else 0, reverse=True)
    top5 = per_flow_sorted[:5]

    lines = []
    lines.append('=' * 60)
    lines.append('   SDN TRAFFIC MONITORING - SUMMARY REPORT')
    lines.append(f'   Generated : {datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
    lines.append('=' * 60)

    for dpid, data in per_dp.items():
        kb = data['bytes'] / 1024
        mb = kb / 1024
        lines.append(f'\n[Datapath {dpid}]')
        lines.append(f'  Flow Entries Recorded : {data["flow_count"]}')
        lines.append(f'  Total Packets         : {data["packets"]}')
        lines.append(f'  Total Bytes           : {data["bytes"]} ({kb:.2f} KB / {mb:.4f} MB)')
        lines.append(f'  Unique Source MACs    : {len(data["src_macs"])}')
        lines.append(f'  Unique Dest MACs      : {len(data["dst_macs"])}')

    lines.append('\n' + '-' * 60)
    lines.append('  TOP 5 FLOWS BY PACKET COUNT')
    lines.append('-' * 60)
    lines.append(f'{"#":<4} {"Src MAC":<20} {"Dst MAC":<20} {"Packets":<10} {"Bytes":<10}')
    lines.append('-' * 60)
    for i, row in enumerate(top5, 1):
        lines.append(f'{i:<4} {row["Eth_Src"]:<20} {row["Eth_Dst"]:<20} {row["Packet_Count"]:<10} {row["Byte_Count"]:<10}')

    lines.append('\n' + '=' * 60)
    output = '\n'.join(lines)

    with open(output_file, 'w') as f:
        f.write(output)

    print(output)
    print(f'\n[Report saved to: {output_file}]')


if __name__ == '__main__':
    generate_summary()
