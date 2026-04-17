from mininet.net import Mininet
from mininet.node import RemoteController, OVSKernelSwitch
from mininet.cli import CLI
from mininet.log import setLogLevel, info
from mininet.link import TCLink


def create_topology():
    net = Mininet(
        controller=RemoteController,
        switch=OVSKernelSwitch,
        link=TCLink,
        autoSetMacs=True
    )

    info('*** Adding Remote Controller\n')
    c0 = net.addController(
        'c0',
        controller=RemoteController,
        ip='127.0.0.1',
        port=6633
    )

    info('*** Adding Switches\n')
    s1 = net.addSwitch('s1', protocols='OpenFlow13')
    s2 = net.addSwitch('s2', protocols='OpenFlow13')

    info('*** Adding Hosts\n')
    h1 = net.addHost('h1', ip='10.0.0.1/24', mac='00:00:00:00:00:01')
    h2 = net.addHost('h2', ip='10.0.0.2/24', mac='00:00:00:00:00:02')
    h3 = net.addHost('h3', ip='10.0.0.3/24', mac='00:00:00:00:00:03')
    h4 = net.addHost('h4', ip='10.0.0.4/24', mac='00:00:00:00:00:04')

    info('*** Adding Links\n')
    net.addLink(h1, s1, bw=10, delay='5ms')
    net.addLink(h2, s1, bw=10, delay='5ms')
    net.addLink(h3, s2, bw=10, delay='5ms')
    net.addLink(h4, s2, bw=10, delay='5ms')
    net.addLink(s1, s2, bw=100, delay='1ms')

    info('*** Starting Network\n')
    net.build()
    c0.start()
    s1.start([c0])
    s2.start([c0])

    info('\n*** Topology Ready:\n')
    info('    h1 (10.0.0.1) ─┐\n')
    info('                   ├─ s1 ─── s2 ─┬─ h3 (10.0.0.3)\n')
    info('    h2 (10.0.0.2) ─┘             └─ h4 (10.0.0.4)\n\n')

    info('*** Starting Mininet CLI\n')
    CLI(net)

    info('*** Stopping Network\n')
    net.stop()


if __name__ == '__main__':
    setLogLevel('info')
    create_topology()
