"""Tests para auditoría de seguridad."""

import os
from app.utils import audit


def test_audit_decorators_exist():
    assert callable(audit.audit_login)
    assert callable(audit.audit_net_action)


def test_audit_log_file_creation(tmp_path):
    log_file = tmp_path / "security.log"
    # convertir logger a un archivo temporal para evitar escribir en raíz
    handler = audit.logging.FileHandler(str(log_file))
    audit.audit_logger.handlers = [handler]

    @audit.audit_login
    def fake_login(username):
        return True

    assert fake_login("tester") is True
    assert log_file.exists()
    content = log_file.read_text()
    assert "LOGIN attempt username=tester" in content
    assert "LOGIN success username=tester" in content
