from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum


class TaskStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class TaskItem:
    prompt: str
    workflow_path: str
    output_dir: str
    negative_prompt: str = ""
    image_count: int = 1
    image_size: tuple[int, int] = (512, 512)
    filename_pattern: str = "{date}/{prompt_20}_{index}"
    parameter_overrides: dict = field(default_factory=dict)
    status: TaskStatus = TaskStatus.PENDING
    progress: float = 0.0
    error_message: str = ""
    result_images: list[str] = field(default_factory=list)
    elapsed_seconds: float = 0.0

    def prompt_summary(self) -> str:
        if len(self.prompt) <= 40:
            return self.prompt
        return self.prompt[:40] + "..."

    def to_dict(self) -> dict:
        return {
            "prompt": self.prompt,
            "negative_prompt": self.negative_prompt,
            "workflow_path": self.workflow_path,
            "output_dir": self.output_dir,
            "image_count": self.image_count,
            "image_size": list(self.image_size),
            "filename_pattern": self.filename_pattern,
            "parameter_overrides": self.parameter_overrides,
            "status": self.status.value,
            "progress": self.progress,
            "error_message": self.error_message,
            "result_images": self.result_images,
            "elapsed_seconds": self.elapsed_seconds,
        }

    @classmethod
    def from_dict(cls, d: dict) -> TaskItem:
        return cls(
            prompt=d["prompt"],
            negative_prompt=d.get("negative_prompt", ""),
            workflow_path=d["workflow_path"],
            output_dir=d["output_dir"],
            image_count=d.get("image_count", 1),
            image_size=tuple(d.get("image_size", [512, 512])),
            filename_pattern=d.get("filename_pattern", "{date}/{prompt_20}_{index}"),
            parameter_overrides=d.get("parameter_overrides", {}),
            status=TaskStatus(d.get("status", "pending")),
            progress=d.get("progress", 0.0),
            error_message=d.get("error_message", ""),
            result_images=d.get("result_images", []),
            elapsed_seconds=d.get("elapsed_seconds", 0.0),
        )
