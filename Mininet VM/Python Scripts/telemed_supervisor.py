from ryu.base import app_manager
from ryu.controller import ofp_event
from ryu.controller.handler import MAIN_DISPATCHER, set_ev_cls
from ryu.ofproto import ofproto_v1_3
from ryu.lib.packet import packet, ipv4
from ryu.lib.packet import hub

class TelemedSupervisor(app_manager.RyuApp):
    OFFPROTO_VERSION = [ofproto_v1_3.OFPROTO_VERSION]

    def __init__(self)