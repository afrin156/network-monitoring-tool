import socket

import pytest

import netcheck as n


@pytest.mark.parametrize("host", ["localhost", "example.com", "192.168.1.1", "::1", "my-pc"])
def test_valid_hosts(host):
    assert n.valid_host(host)


@pytest.mark.parametrize("host", ["", "-bad", "bad-", "a b", "host;rm", "999.1.1.1", "a..b", "x" * 300])
def test_invalid_hosts(host):
    assert not n.valid_host(host)


@pytest.mark.parametrize("text,expected", [("80", [80]), ("443,80", [80, 443]), ("22,22", [22])])
def test_parse_ports(text, expected):
    assert n.parse_ports(text) == expected


@pytest.mark.parametrize("text", ["0", "65536", "abc", ""])
def test_bad_ports(text):
    with pytest.raises(ValueError):
        n.parse_ports(text)


@pytest.mark.parametrize("ip,up,ports,word", [
    (None, False, {}, "DNS"), ("1.1.1.1", False, {80: False}, "Unreachable"),
    ("1.1.1.1", False, {80: True}, "ICMP"), ("1.1.1.1", True, {80: False}, "closed"),
    ("1.1.1.1", True, {80: True, 81: False}, "Partly"), ("1.1.1.1", True, {80: True}, "OK")])
def test_diagnose(ip, up, ports, word):
    assert word in n.diagnose(ip, up, ports)


def test_open_and_closed_port():
    server = socket.socket()
    server.bind(("127.0.0.1", 0))
    server.listen()
    port = server.getsockname()[1]
    assert n.port_open("127.0.0.1", port)
    server.close()
    assert not n.port_open("127.0.0.1", port)


def test_resolve_localhost():
    assert n.resolve("localhost") == "127.0.0.1"


def test_check_rejects_invalid_host():
    with pytest.raises(ValueError):
        n.check("bad host", [80])


def test_check_report(monkeypatch):
    monkeypatch.setattr(n, "resolve", lambda h: "10.0.0.1")
    monkeypatch.setattr(n, "ping", lambda h: True)
    monkeypatch.setattr(n, "port_open", lambda h, p: p == 80)
    result = n.check("server", [80, 443])
    assert result["open_ports"] == "80" and "Partly" in result["diagnosis"]
