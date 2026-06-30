import requests

from src.checks import http_check


class Response:
    def __init__(self, status_code):
        self.status_code = status_code


def test_check_url_marks_successful_status_as_up(monkeypatch):
    monkeypatch.setattr(http_check.requests, "get", lambda url, timeout: Response(204))

    assert http_check.check_url("https://example.com") == "UP"


def test_check_url_marks_bad_status(monkeypatch):
    monkeypatch.setattr(http_check.requests, "get", lambda url, timeout: Response(500))

    assert http_check.check_url("https://example.com") == "BAD_STATUS"


def test_check_url_marks_request_exception_as_down(monkeypatch):
    def raise_timeout(url, timeout):
        raise requests.exceptions.Timeout

    monkeypatch.setattr(http_check.requests, "get", raise_timeout)

    assert http_check.check_url("https://example.com") == "DOWN"


def test_http_main_returns_warning_report_for_empty_config(monkeypatch):
    monkeypatch.setattr(http_check, "load_config", lambda: {"http": []})

    assert http_check.main() == {
        "name": "http",
        "health": "WARNING",
        "details": {},
        "error": "No URLs configured",
    }
