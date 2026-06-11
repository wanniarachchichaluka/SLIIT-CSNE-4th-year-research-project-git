from ryu.base import app_manager
from ryu.controller import ofp_event
from ryu.controller.handler import CONFIG_DISPATCHER, set_ev_cls
from ryu.ofproto import ofproto_v1_3


class TelemedSupervisor(app_manager.RyuApp):
    OFP_VERSIONS = [ofproto_v1_3.OFP_VERSION]

    def __init__(self, *args, **kwargs):
        super(TelemedSupervisor, self).__init__(*args, **kwargs)
        self.datapaths = {}

    @set_ev_cls(ofp_event.EventOFPSwitchFeatures, CONFIG_DISPATCHER)
    def switch_features_handler(self, ev):

        datapath = ev.msg.datapath
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser

        self.datapaths[datapath.id] = datapath

        # Table-miss rule
        match = parser.OFPMatch()
        actions = [
            parser.OFPActionOutput(
                ofproto.OFPP_CONTROLLER,
                ofproto.OFPCML_NO_BUFFER
            )
        ]
        self.add_flow(datapath, 0, match, actions)

        # ARP flooding
        match_arp = parser.OFPMatch(eth_type=0x0806)
        actions_arp = [parser.OFPActionOutput(ofproto.OFPP_FLOOD)]
        self.add_flow(datapath, 20, match_arp, actions_arp)

        # Switch-specific IPv4 forwarding
        if datapath.id == 1:

            # Traffic destined for h2 goes across WAN
            match_h2 = parser.OFPMatch(
                eth_type=0x0800,
                ipv4_dst='10.0.0.2'
            )
            actions_h2 = [parser.OFPActionOutput(2)]
            self.add_flow(datapath, 10, match_h2, actions_h2)

            # Traffic destined for h1 goes to local host
            match_h1 = parser.OFPMatch(
                eth_type=0x0800,
                ipv4_dst='10.0.0.1'
            )
            actions_h1 = [parser.OFPActionOutput(1)]
            self.add_flow(datapath, 10, match_h1, actions_h1)

        elif datapath.id == 2:

            # Traffic destined for h1 goes across WAN
            match_h1 = parser.OFPMatch(
                eth_type=0x0800,
                ipv4_dst='10.0.0.1'
            )
            actions_h1 = [parser.OFPActionOutput(2)]
            self.add_flow(datapath, 10, match_h1, actions_h1)

            # Traffic destined for h2 goes to local host
            match_h2 = parser.OFPMatch(
                eth_type=0x0800,
                ipv4_dst='10.0.0.2'
            )
            actions_h2 = [parser.OFPActionOutput(1)]
            self.add_flow(datapath, 10, match_h2, actions_h2)

        self.logger.info(
            "*** Switch %s configured",
            datapath.id
        )

    def add_flow(self, datapath, priority, match, actions):

        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser

        inst = [
            parser.OFPInstructionActions(
                ofproto.OFPIT_APPLY_ACTIONS,
                actions
            )
        ]

        mod = parser.OFPFlowMod(
            datapath=datapath,
            priority=priority,
            match=match,
            instructions=inst
        )

        datapath.send_msg(mod)