import pytest
import requests

from src.telegram_alert import send_telegram_message


def test_http_error_does_not_log_bot_token(monkeypatch, capsys):
    dummy = "fictional-test-credential"
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", dummy)
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "123")
    response = requests.Response()
    response.status_code = 401
    response.url = f"https://api.telegram.org/bot{dummy}/sendMessage"
    monkeypatch.setattr("src.telegram_alert.requests.post", lambda *a, **kw: response)

    send_telegram_message("test")

    output = capsys.readouterr().out
    assert dummy not in output
    assert "HTTP 401" in output


def test_empty_credentials_skip_http(monkeypatch):
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "")
    monkeypatch.setattr(
        "src.telegram_alert.requests.post",
        lambda *a, **kw: pytest.fail("HTTP must be skipped"),
    )

    send_telegram_message("test")
