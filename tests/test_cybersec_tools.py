"""Pruebas básicas para cybersec_tools.py"""

import pytest

from cybersec_tools import system_health, scan_ports, vt_query_ip, parse_pcap


def test_system_health_returns_dict():
    stats = system_health()
    assert isinstance(stats, dict)
    assert "cpu_percent" in stats


def test_scan_ports_invalid_raises_no_error():
    # nmap puede no existir en CI; la función debe manejarlo
    result = scan_ports("127.0.0.1", [65535])
    assert isinstance(result, dict)


def test_vt_query_ip_no_key():
    result = vt_query_ip("8.8.8.8")
    assert isinstance(result, dict)
    assert "error" in result


@pytest.mark.skip("Requiere PCAP local e IP layer")
def test_parse_pcap_file():
    events = parse_pcap("/tmp/test.pcap", proto="tcp")
    assert isinstance(events, list)
