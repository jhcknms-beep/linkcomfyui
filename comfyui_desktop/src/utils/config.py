from __future__ import annotations
from dataclasses import dataclass


@dataclass
class AppConfig:
    comfyui_host: str = "127.0.0.1"
    comfyui_port: int = 8188
    timeout_seconds: int = 300
    max_retries: int = 2
    workflow_directory: str = ""
    output_directory: str = ""
    theme: str = "dark"

    @property
    def comfyui_url(self) -> str:
        return f"http://{self.comfyui_host}:{self.comfyui_port}"

    @property
    def ws_url(self) -> str:
        return f"ws://{self.comfyui_host}:{self.comfyui_port}/ws"

    def to_dict(self) -> dict:
        return {
            "comfyui_host": self.comfyui_host,
            "comfyui_port": self.comfyui_port,
            "timeout_seconds": self.timeout_seconds,
            "max_retries": self.max_retries,
            "workflow_directory": self.workflow_directory,
            "output_directory": self.output_directory,
            "theme": self.theme,
        }

    def from_dict(self, d: dict) -> None:
        self.comfyui_host = d.get("comfyui_host", self.comfyui_host)
        self.comfyui_port = d.get("comfyui_port", self.comfyui_port)
        self.timeout_seconds = d.get("timeout_seconds", self.timeout_seconds)
        self.max_retries = d.get("max_retries", self.max_retries)
        self.workflow_directory = d.get("workflow_directory", self.workflow_directory)
        self.output_directory = d.get("output_directory", self.output_directory)
        self.theme = d.get("theme", self.theme)
