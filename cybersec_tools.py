"""
cybersec_tools.py

Colección de utilidades para ciberseguridad (red, sistema y análisis).
Incluye: sniffing (scapy), nmap (subprocess), monitoreo (psutil), VirusTotal (requests), pcap parser.

Uso:
    python -m cybersec_tools --help  # si se agrega CLI adicional
"""

import logging
import os
import subprocess
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional

import psutil
import requests
from scapy.all import ICMP, IP, Raw, TCP, UDP, rdpcap, sniff
from app.utils.audit import audit_net_action

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

VT_API_URL = "https://www.virustotal.com/api/v3"
VT_API_KEY = os.getenv("VT_API_KEY", "")


def _admin_check() -> None:
    """Confirma y advierte si no se ejecuta como root/administrador."""
    if os.name == "nt":
        try:
            import ctypes

            if not ctypes.windll.shell32.IsUserAnAdmin():
                logger.warning("Se recomienda ejecutar como administrador para sniffing de red.")
        except Exception:
            logger.warning("No se pudo verificar privilegios en Windows.")
    else:
        if os.geteuid() != 0:
            logger.warning("Se recomienda ejecutar como root para sniffing de red.")


@audit_net_action("sniff")
def network_sniffer(
    iface: Optional[str] = None,
    count: int = 0,
    timeout: Optional[int] = None,
    bpf_filter: Optional[str] = None,
    callback: Optional[Callable[[Any], None]] = None,
) -> None:
    """Sniffer de paquetes con scapy, filtro BPF y callback personalizable."""
    _admin_check()

    def _default_callback(packet: Any) -> None:
        try:
            src = packet[IP].src if packet.haslayer(IP) else "?"
            dst = packet[IP].dst if packet.haslayer(IP) else "?"
            proto = packet[IP].proto if packet.haslayer(IP) else "?"
            info = f"{datetime.now().isoformat()} | {src}->{dst} | proto={proto}"

            if packet.haslayer(TCP):
                info += f" | TCP src={packet[TCP].sport} dst={packet[TCP].dport}"
            if packet.haslayer(UDP):
                info += f" | UDP src={packet[UDP].sport} dst={packet[UDP].dport}"
            if packet.haslayer(ICMP):
                info += f" | ICMP type={packet[ICMP].type} code={packet[ICMP].code}"
            if packet.haslayer(Raw):
                rawdata = packet[Raw].load[:64]
                info += f" | Raw={rawdata!r}"

            logger.info(info)
        except Exception as exc:
            logger.error("Error procesando paquete: %s", exc, exc_info=True)

    sniff_callback = callback if callback is not None else _default_callback

    try:
        sniff(iface=iface, filter=bpf_filter, prn=sniff_callback, count=count, timeout=timeout)
    except PermissionError as exc:
        logger.error("Permisos insuficientes para sniffing: %s", exc)
    except Exception as exc:
        logger.error("Error en network_sniffer: %s", exc, exc_info=True)


@audit_net_action("nmap_scan")
def scan_ports(target: str, ports: List[int], nmap_args: str = "-sS -Pn") -> Dict[int, str]:
    """Ejecuta nmap sobre target y puertos retornando estado por puerto."""
    result: Dict[int, str] = {}
    args = ["nmap", *nmap_args.split(), "-p", ",".join(map(str, ports)), target, "-oN", "-"]

    try:
        output = subprocess.check_output(args, stderr=subprocess.STDOUT, text=True, timeout=120)
        for line in output.splitlines():
            if "/tcp" in line and ("open" in line or "closed" in line or "filtered" in line):
                parts = line.strip().split()
                if parts and "/tcp" in parts[0]:
                    port = int(parts[0].split("/")[0])
                    status = "open" if "open" in parts else "closed" if "closed" in parts else "filtered"
                    result[port] = status
    except FileNotFoundError:
        logger.error("nmap no está instalado en el sistema")
    except subprocess.CalledProcessError as exc:
        logger.error("nmap fallo: %s", exc.output if hasattr(exc, 'output') else exc)
    except Exception as exc:
        logger.error("Error en scan_ports: %s", exc, exc_info=True)

    return result


def system_health() -> Dict[str, Any]:
    """Retorna métricas de salud del sistema (CPU, memoria, disco, red)."""
    try:
        cpu = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage("/")
        net = psutil.net_io_counters(pernic=True)

        return {
            "cpu_percent": cpu,
            "memory": {
                "total": memory.total,
                "used": memory.used,
                "percent": memory.percent,
            },
            "disk": {
                "total": disk.total,
                "used": disk.used,
                "percent": disk.percent,
            },
            "connections": len(psutil.net_connections(kind="inet")),
            "network": {k: v._asdict() for k, v in net.items()},
        }
    except Exception as exc:
        logger.error("Error obteniendo health del sistema: %s", exc, exc_info=True)
        return {}


def vt_query_ip(ip_or_hash: str) -> Dict[str, Any]:
    """Consulta VirusTotal para una IP o hash de archivo."""
    if not VT_API_KEY:
        logger.warning("VT_API_KEY no configurada en el entorno")
        return {"error": "VT_API_KEY no configurada"}

    if "." in ip_or_hash:
        endpoint = f"{VT_API_URL}/ip_addresses/{ip_or_hash}"
    else:
        endpoint = f"{VT_API_URL}/files/{ip_or_hash}"

    try:
        resp = requests.get(endpoint, headers={"x-apikey": VT_API_KEY}, timeout=15)
        resp.raise_for_status()
        return resp.json()
    except requests.RequestException as exc:
        logger.error("Error al consultar VirusTotal: %s", exc)
        return {"error": str(exc)}


def parse_pcap(path: str, proto: Optional[str] = None, port: Optional[int] = None) -> List[Dict[str, Any]]:
    """Procesa un archivo PCAP y filtra por protocolo/puerto."""
    events: List[Dict[str, Any]] = []

    try:
        packets = rdpcap(path)
    except FileNotFoundError:
        logger.error("PCAP no encontrado: %s", path)
        return []
    except Exception as exc:
        logger.error("Error cargando PCAP: %s", exc, exc_info=True)
        return []

    for pkt in packets:
        if not pkt.haslayer(IP):
            continue

        if proto:
            lower = proto.lower()
            if lower == "tcp" and not pkt.haslayer(TCP):
                continue
            if lower == "udp" and not pkt.haslayer(UDP):
                continue
            if lower == "icmp" and not pkt.haslayer(ICMP):
                continue

        if port and pkt.haslayer(TCP):
            if pkt[TCP].sport != port and pkt[TCP].dport != port:
                continue

        if port and pkt.haslayer(UDP):
            if pkt[UDP].sport != port and pkt[UDP].dport != port:
                continue

        entry: Dict[str, Any] = {
            "time": float(pkt.time),
            "src": pkt[IP].src,
            "dst": pkt[IP].dst,
            "proto": pkt[IP].proto,
            "sport": pkt[TCP].sport if pkt.haslayer(TCP) else (pkt[UDP].sport if pkt.haslayer(UDP) else None),
            "dport": pkt[TCP].dport if pkt.haslayer(TCP) else (pkt[UDP].dport if pkt.haslayer(UDP) else None),
        }

        if pkt.haslayer(Raw):
            entry["raw"] = pkt[Raw].load.hex()[:256]

        events.append(entry)

    return events


if __name__ == "__main__":
    print("Módulo de herramientas de ciberseguridad. Importa las funciones y úsalas en tu flujo.")
