from __future__ import annotations
import json, uuid, logging
from pathlib import Path
from typing import Callable
import requests
from websocket import create_connection, WebSocketTimeoutException
from src.utils.config import AppConfig

logger = logging.getLogger(__name__)


class ComfyUIError(Exception):
    pass


class ComfyUIClient:
    def __init__(self, config: AppConfig):
        self.config = config
        self.session = requests.Session()

    def check_connection(self) -> bool:
        try:
            r = self.session.get(f"{self.config.comfyui_url}/api/system_stats", timeout=10)
            r.raise_for_status()
            return True
        except requests.RequestException:
            return False

    def submit_prompt(self, workflow: dict, client_id: str | None = None) -> str:
        if client_id is None:
            client_id = str(uuid.uuid4())
        try:
            r = self.session.post(
                f"{self.config.comfyui_url}/api/prompt",
                json={"prompt": workflow, "client_id": client_id}, timeout=30
            )
            r.raise_for_status()
            data = r.json()
            if "prompt_id" not in data:
                raise ComfyUIError(f"Unexpected response: {data}")
            return data["prompt_id"]
        except requests.RequestException as e:
            raise ComfyUIError(f"Failed to submit prompt: {e}") from e

    def watch_progress(self, prompt_id: str, client_id: str,
                       on_progress: Callable[[int, int, float], None]) -> None:
        try:
            ws = create_connection(f"{self.config.ws_url}?clientId={client_id}", timeout=10)
        except Exception as e:
            raise ComfyUIError(f"WebSocket connect failed: {e}") from e
        try:
            while True:
                try:
                    msg = ws.recv()
                except WebSocketTimeoutException:
                    continue
                except Exception:
                    break
                if not msg:
                    continue
                try:
                    data = json.loads(msg)
                except json.JSONDecodeError:
                    continue
                t = data.get("type", ""); d = data.get("data", {})
                if t == "progress":
                    cur, mx = d.get("value", 0), d.get("max", 1)
                    on_progress(cur, mx, cur / max(mx, 1))
                elif t == "executing":
                    if d.get("node") is None and d.get("prompt_id") == prompt_id:
                        break
                elif t == "execution_error":
                    raise ComfyUIError(f"Execution error: {d.get('exception_message', 'unknown')}")
        finally:
            try: ws.close()
            except Exception: pass

    def fetch_result(self, prompt_id: str) -> list[dict]:
        try:
            r = self.session.get(f"{self.config.comfyui_url}/api/history/{prompt_id}", timeout=30)
            r.raise_for_status()
            history = r.json()
            entry = history.get(prompt_id, {})
            images: list[dict] = []
            for node_output in entry.get("outputs", {}).values():
                for img in node_output.get("images", []):
                    images.append(img)
            return images
        except requests.RequestException as e:
            raise ComfyUIError(f"Failed to fetch result: {e}") from e

    def download_image(self, filename: str, output_path: str) -> str:
        try:
            r = self.session.get(
                f"{self.config.comfyui_url}/view",
                params={"filename": filename, "type": "output"}, timeout=60
            )
            r.raise_for_status()
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            Path(output_path).write_bytes(r.content)
            return output_path
        except requests.RequestException as e:
            raise ComfyUIError(f"Failed to download: {e}") from e

    def close(self):
        self.session.close()
