from unittest.mock import Mock

import pytest
import requests

from app import webpage
from app.errors import UserError


def test_web_response_closed_on_success_and_read_failure(monkeypatch):
    monkeypatch.setattr(webpage, "assert_public_url", lambda url: url)
    response = requests.Response()
    response.status_code = 200
    response.headers["Content-Type"] = "text/plain"
    response.encoding = "utf-8"
    response.close = Mock()
    response.iter_content = Mock(return_value=iter([b"hello"]))
    monkeypatch.setattr(webpage.requests, "get", lambda *args, **kwargs: response)
    assert webpage.fetch("https://example.com")[0] == b"hello"
    response.close.assert_called_once()

    response.close.reset_mock()
    response.iter_content = Mock(side_effect=requests.ConnectionError("read failed"))
    with pytest.raises(UserError, match="Couldn't reach that link"):
        webpage.fetch("https://example.com")
    response.close.assert_called_once()
