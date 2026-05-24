import pytest
from unittest.mock import patch, MagicMock
import requests
from src.engine.comfyui_client import ComfyUIClient, ComfyUIError
from src.utils.config import AppConfig


@pytest.fixture
def client():
    return ComfyUIClient(AppConfig())


@patch("src.engine.comfyui_client.requests.Session.get")
def test_check_connection_ok(mock_get, client):
    mock_get.return_value.json.return_value = {"system": {}}
    mock_get.return_value.raise_for_status.return_value = None
    assert client.check_connection() is True


@patch("src.engine.comfyui_client.requests.Session.get")
def test_check_connection_fail(mock_get, client):
    mock_get.side_effect = requests.ConnectionError("refused")
    assert client.check_connection() is False


@patch("src.engine.comfyui_client.requests.Session.post")
def test_submit_prompt(mock_post, client):
    mock_post.return_value.json.return_value = {"prompt_id": "abc"}
    mock_post.return_value.raise_for_status.return_value = None
    assert client.submit_prompt({"1": {}}) == "abc"


@patch("src.engine.comfyui_client.requests.Session.post")
def test_submit_prompt_error(mock_post, client):
    mock_post.side_effect = requests.ConnectionError("boom")
    with pytest.raises(ComfyUIError, match="Failed to submit"):
        client.submit_prompt({})


@patch("src.engine.comfyui_client.requests.Session.get")
def test_fetch_result(mock_get, client):
    mock_get.return_value.json.return_value = {
        "abc": {"outputs": {"9": {"images": [{"filename": "x.png"}]}}}
    }
    mock_get.return_value.raise_for_status.return_value = None
    images = client.fetch_result("abc")
    assert len(images) == 1
    assert images[0]["filename"] == "x.png"


@patch("src.engine.comfyui_client.requests.Session.get")
def test_download_image(mock_get, client, tmp_path):
    mock_get.return_value.content = b"img"
    mock_get.return_value.raise_for_status.return_value = None
    dest = str(tmp_path / "out.png")
    assert client.download_image("test.png", dest) == dest
