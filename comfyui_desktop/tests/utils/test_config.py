from src.utils.config import AppConfig


def test_defaults():
    c = AppConfig()
    assert c.comfyui_host == "127.0.0.1"
    assert c.comfyui_port == 8188
    assert c.timeout_seconds == 300
    assert c.max_retries == 2
    assert c.workflow_directory == ""
    assert c.output_directory == ""
    assert c.theme == "dark"


def test_comfyui_url():
    c = AppConfig()
    assert c.comfyui_url == "http://127.0.0.1:8188"
    c.comfyui_host = "192.168.0.1"; c.comfyui_port = 9999
    assert c.comfyui_url == "http://192.168.0.1:9999"


def test_ws_url():
    c = AppConfig()
    assert c.ws_url == "ws://127.0.0.1:8188/ws"


def test_serialization():
    c = AppConfig()
    c.comfyui_host = "h"; c.workflow_directory = "/wf"
    d = c.to_dict()
    c2 = AppConfig(); c2.from_dict(d)
    assert c2.comfyui_host == "h"
    assert c2.workflow_directory == "/wf"
