"""The local servers answer only requests addressed to this machine (DNS rebinding)."""
import http.client
import socket
from urllib.parse import urlsplit

import pytest

from je_web_runner.utils.dashboard.live_dashboard import LiveDashboard
from je_web_runner.utils.live_dashboard.server import DashboardConfig, DashboardServer
from je_web_runner.utils.socket_server.host_check import is_foreign_host


@pytest.mark.parametrize("header", [None, "", "localhost:80", "127.0.0.1:9", "[::1]:9", "10.0.0.5",
                                    "dash.test:80", socket.gethostname()])
def test_names_of_this_machine_are_accepted(header):
    assert not is_foreign_host(header, "dash.test")


@pytest.mark.parametrize("header", ["evil.example", "evil.example:80", "127.0.0.1.evil.example", "[bad"])
def test_other_names_are_foreign(header):
    assert is_foreign_host(header, "127.0.0.1")


def _status(url, path, host=None):
    address = urlsplit(url)
    connection = http.client.HTTPConnection(address.hostname, address.port, timeout=10)
    try:
        connection.request("GET", path, headers={"Host": host} if host else {})
        response = connection.getresponse()
        response.read()
        return response.status
    finally:
        connection.close()


@pytest.fixture(params=["records", "aggregated"])
def dashboard_url(request):
    server = LiveDashboard() if request.param == "records" else DashboardServer(DashboardConfig())
    yield server.start()
    server.stop()


@pytest.mark.parametrize("path", ["/", "/records", "/api/summary"])
def test_a_dashboard_refuses_a_foreign_host(dashboard_url, path):
    assert _status(dashboard_url, path, host="evil.example") == 403


def test_a_dashboard_answers_its_own_address(dashboard_url):
    assert _status(dashboard_url, "/") == 200
