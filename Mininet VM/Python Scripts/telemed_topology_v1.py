#!/usr/bin/env python
from mininet.net import Mininet
from mininet.node import Controller, RemoteController, OVSKernelSwitch
from mininet.cli import CLI
from mininet.log import setLogLevel, info
from mininet.link import TCLink

def create_telemed_topology():
    # Using a Remote Controller so your 'Supervisor' can run independently
    net = Mininet(topo=None, build=False, ipBase='10.0.0.0/24')

    info('*** Adding Remote Supervisor Controller\n')
    c0 = net.addController(name='c0',
                           controller=RemoteController,
                           ip='127.0.0.1', # Localhost for now; easily changed to hardware IP later
                           port=6633)

    info('*** Adding Network Switching Nodes\n')
    # s1 = Hospital Edge Router, s2 = Remote ICU Center Gateway
    s1 = net.addSwitch('s1', cls=OVSKernelSwitch, protocols='OpenFlow13')
    s2 = net.addSwitch('s2', cls=OVSKernelSwitch, protocols='OpenFlow13')

    info('*** Adding End-Host Placeholders\n')
    # h1 placeholder for the Patient Aggregator/Raspberry Pi
    h1 = net.addHost('h1', ip='10.0.0.1/24', defaultRoute='via 10.0.0.254')
    # h2 placeholder for the Remote ICU Monitoring Station/Laptop
    h2 = net.addHost('h2', ip='10.0.0.2/24', defaultRoute='via 10.0.0.254')

    info('*** Building Local Access Links\n')
    # High-speed local connections within the hospital and monitoring center
    net.addLink(h1, s1, port1=1, port2=1) # h1-eth0 to s1-eth1
    net.addLink(h2, s2, port1=1, port2=1) # h2-eth0 to s2-eth1

    info('*** Engineering the Multi-Provider WAN Fabric (4 Distinct Links)\n')
    
    # Path 1: Public Fiber Broadband (High bandwidth, low latency, vulnerable to drops)
    net.addLink(s1, s2, port1=2, port2=2, cls=TCLink, 
                bw=100, delay='5ms', loss=0, max_queue_size=1000)
                
    # Path 2: Private Dedicated MPLS (Low bandwidth, guaranteed fixed latency, rock solid)
    net.addLink(s1, s2, port1=3, port2=3, cls=TCLink, 
                bw=10, delay='20ms', loss=0, max_queue_size=500)
                
    # Path 3: Site-to-Site VPN Overlay (Medium bandwidth, encapsulation delay, lower MTU capability)
    net.addLink(s1, s2, port1=4, port2=4, cls=TCLink, 
                bw=30, delay='30ms', loss=0.1, max_queue_size=200)
                
    # Path 4: 5G Sliced Radio Network (High bandwidth, cellular jitter/fading simulation)
    net.addLink(s1, s2, port1=5, port2=5, cls=TCLink, 
                bw=50, delay='15ms', jitter='4ms', loss=0.05, max_queue_size=800)

    info('*** Instantiating the Telemedicine Network\n')
    net.build()
    c0.start()
    s1.start([c0])
    s2.start([c0])

    info('*** WAN Fabric successfully initialized.\n')
    CLI(net)
    net.stop()

if __name__ == '__main__':
    setLogLevel('info')
    create_telemed_topology()