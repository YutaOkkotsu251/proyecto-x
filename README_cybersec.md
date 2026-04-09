# Herramientas de Ciberseguridad para Neuro AI 2.0

## Archivos agregados
- `cybersec_tools.py`  // funciones de red, sistema y análisis
- `cybersec_tools_cli.py` // CLI (argparse)
- `tests/test_cybersec_tools.py` // pruebas pytest

## Requisitos
```bash
pip install scapy psutil requests python-dotenv python-magic
sudo apt install nmap  # opcional, para scan_ports
```

## Configuración de entorno
1. Copia `.env.example` a `.env`:
   ```bash
   cp .env.example .env
   ```
2. Ajusta `SECRET_KEY`, `DATABASE_URL`, `ACCESS_TOKEN_EXPIRE_HOURS` y otras variables.
3. No subas `.env` a git (ya está en `.gitignore`).

## Uso de la librería
```python
from cybersec_tools import network_sniffer, scan_ports, system_health, vt_query_ip, parse_pcap

print(system_health())
print(scan_ports('127.0.0.1',[22,80,443]))

# sniffing (requiere permisos root/admin)
network_sniffer(iface='eth0', count=10, bpf_filter='tcp port 80')

# VirusTotal (configurar VT_API_KEY)
import os
os.environ['VT_API_KEY'] = 'tu_api_key'
print(vt_query_ip('8.8.8.8'))

# PCAP
print(parse_pcap('capture.pcap', proto='tcp', port=80))
```

## Uso del CLI
```bash
python cybersec_tools_cli.py health
python cybersec_tools_cli.py nmap --target 192.168.1.1 --ports 22 80 443
python cybersec_tools_cli.py sniff --iface eth0 --count 5 --filter 'tcp'
python cybersec_tools_cli.py vt --ip 8.8.8.8
python cybersec_tools_cli.py pcap --path capture.pcap --proto tcp --port 80
```

## Seguridad
- Sniffing debe ejecutarse como root/administrador.
- Escaneos nmap deben tener autorización legal de red.
- La consulta a VirusTotal usa clave API con `VT_API_KEY`.

## Tests
```bash
pytest tests/test_cybersec_tools.py -q
```
