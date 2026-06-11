#!/usr/bin/env python

from mininet.net import Mininet
from mininet.node import RemoteController, OVSKernelSwitch
from mininet.cli import CLI
from mininet.log import setLogLevel, info
from mininet.link import TCLink


def create_telemed_topology():

    net = Mininet(topo=None, build=False, ipBase='10.0.0.0/24')

    info('*** Adding Remote Controller\n')
    c0 = net.addController(
        name='c0',
        controller=RemoteController,
        ip='127.0.0.1',
        port=6633
    )

    info('*** Adding Switches\n')
    s1 = net.addSwitch('s1', cls=OVSKernelSwitch, protocols='OpenFlow13')
    s2 = net.addSwitch('s2', cls=OVSKernelSwitch, protocols='OpenFlow13')

    info('*** Adding Hosts\n')
    h1 = net.addHost('h1', ip='10.0.0.1/24')
    h2 = net.addHost('h2', ip='10.0.0.2/24')

    info('*** Adding Links\n')

    # Host links
    net.addLink(h1, s1, port1=1, port2=1)
    net.addLink(h2, s2, port1=1, port2=1)

    # ONLY ONE WAN LINK (simplified)
    net.addLink(
        s1, s2,
        port1=2, port2=2,
        cls=TCLink,
        bw=100,
        delay='5ms'
    )

    info('*** Building Network\n')
    net.build()

    c0.start()
    s1.start([c0])
    s2.start([c0])

    info('*** Running CLI\n')
    CLI(net)

    net.stop()


if __name__ == '__main__':
    setLogLevel('info')
    create_telemed_topology()