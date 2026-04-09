"""
CLI para cybersec_tools.py
Uso:
  python cybersec_tools_cli.py sniff --iface eth0 --count 5
  python cybersec_tools_cli.py health
  python cybersec_tools_cli.py nmap --target 192.168.1.1 --ports 22 80 443
  python cybersec_tools_cli.py vt --ip 8.8.8.8
"""

import argparse
from cybersec_tools import network_sniffer, scan_ports, system_health, vt_query_ip, parse_pcap


def main() -> None:
    parser = argparse.ArgumentParser(description="Herramientas de ciberseguridad (CLI)")
    sub = parser.add_subparsers(dest="command", required=True)

    sniff = sub.add_parser("sniff", help="Sniffer de paquetes")
    sniff.add_argument("--iface", type=str, default=None, help="Interfaz de red")
    sniff.add_argument("--count", type=int, default=0, help="Cantidad de paquetes")
    sniff.add_argument("--timeout", type=int, default=None, help="Timeout en segundos")
    sniff.add_argument("--filter", dest="bpf_filter", default=None, help="Filtro BPF")

    nmap = sub.add_parser("nmap", help="Escaneo de puertos con nmap")
    nmap.add_argument("--target", required=True, help="IP/host")
    nmap.add_argument("--ports", type=int, nargs="+", required=True, help="Puertos")
    nmap.add_argument("--args", default="-sS -Pn", help="Argumentos nmap")

    sub.add_parser("health", help="Estado del sistema")

    vt = sub.add_parser("vt", help="Consulta VirusTotal")
    vt.add_argument("--ip", help="IP o hash")

    pcap = sub.add_parser("pcap", help="Parsear PCAP")
    pcap.add_argument("--path", required=True, help="Ruta a archivo pcap")
    pcap.add_argument("--proto", choices=["tcp", "udp", "icmp"], default=None, help="Protocolo")
    pcap.add_argument("--port", type=int, default=None, help="Puerto")

    args = parser.parse_args()

    if args.command == "sniff":
        network_sniffer(iface=args.iface, count=args.count, timeout=args.timeout, bpf_filter=args.bpf_filter)

    elif args.command == "nmap":
        result = scan_ports(args.target, args.ports, args.args)
        print(result)

    elif args.command == "health":
        print(system_health())

    elif args.command == "vt":
        print(vt_query_ip(args.ip))

    elif args.command == "pcap":
        print(parse_pcap(args.path, proto=args.proto, port=args.port))


if __name__ == "__main__":
    main()
