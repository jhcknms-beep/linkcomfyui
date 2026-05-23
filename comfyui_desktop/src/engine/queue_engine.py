from __future__ import annotations
import json, copy, time, uuid, logging
from pathlib import Path
from datetime import datetime
from PySide6.QtCore import QThread, Signal
from src.engine.task_item import TaskItem, TaskStatus
from src.engine.comfyui_client import ComfyUIClient, ComfyUIError
from src.utils.config import AppConfig

logger = logging.getLogger(__name__)


def inject_prompt_into_workflow(workflow: dict, prompt: str, negative_prompt: str) -> dict:
    wf = copy.deepcopy(workflow)
    clip_nodes = sorted(
        [(nid, nd) for nid, nd in wf.items() if nd.get("class_type") == "CLIPTextEncode"],
        key=lambda x: x[0],
    )
    if not clip_nodes:
        raise ValueError("No CLIPTextEncode node found in workflow")
    if len(clip_nodes) >= 2:
        clip_nodes[0][1]["inputs"]["text"] = prompt
        clip_nodes[1][1]["inputs"]["text"] = negative_prompt
    else:
        clip_nodes[0][1]["inputs"]["text"] = prompt
    return wf


class QueueEngine(QThread):
    task_started = Signal(int, TaskItem)
    task_progress = Signal(int, float)
    task_completed = Signal(int, TaskItem)
    task_failed = Signal(int, str)
    all_done = Signal()
    log_message = Signal(str)

    def __init__(self, config: AppConfig, parent=None):
        super().__init__(parent)
        self.config = config
        self._tasks: list[TaskItem] = []
        self._paused = False
        self._stopped = False

    def set_tasks(self, tasks: list[TaskItem]): self._tasks = tasks
    def tasks(self) -> list[TaskItem]: return self._tasks
    def pause(self): self._paused = True
    def resume(self): self._paused = False
    def stop(self): self._stopped = True

    def run(self):
        client = ComfyUIClient(self.config)
        self.log_message.emit("检查 ComfyUI 连接...")
        if not client.check_connection():
            self.log_message.emit("错误: 无法连接 ComfyUI")
            self.all_done.emit(); client.close(); return
        self.log_message.emit("ComfyUI 已连接，开始处理队列")
        for i, task in enumerate(self._tasks):
            if self._stopped: break
            while self._paused and not self._stopped: self.msleep(200)
            if task.status in (TaskStatus.COMPLETED, TaskStatus.RUNNING): continue
            self._run_task(i, task, client)
        self.log_message.emit("队列处理完毕")
        self.all_done.emit(); client.close()

    def _run_task(self, index: int, task: TaskItem, client: ComfyUIClient):
        task.status = TaskStatus.RUNNING
        self.task_started.emit(index, task)
        self.log_message.emit(f"[{index+1}] 开始: {task.prompt_summary()}")
        t0 = time.time()
        try:
            wf_path = task.workflow_path
            if not wf_path or not Path(wf_path).is_file():
                raise ComfyUIError(f"工作流文件不存在: {wf_path}")
            with open(wf_path, "r", encoding="utf-8") as f:
                workflow = json.load(f)
            workflow = inject_prompt_into_workflow(workflow, task.prompt, task.negative_prompt)
            for k, v in task.parameter_overrides.items():
                for nd in workflow.values():
                    if k in nd.get("inputs", {}): nd["inputs"][k] = v
            cid = str(uuid.uuid4())
            pid = client.submit_prompt(workflow, cid)
            def on_progress(cur, mx, frac):
                task.progress = frac; self.task_progress.emit(index, frac)
            client.watch_progress(pid, cid, on_progress)
            images = client.fetch_result(pid)
            if not images: raise ComfyUIError("ComfyUI 未返回图片")
            out_base = task.output_dir or self.config.output_directory or "./output"
            fp = (task.filename_pattern or "{date}/{prompt_20}_{index}")
            fp = fp.replace("{date}", datetime.now().strftime("%Y-%m-%d"))
            fp = fp.replace("{prompt_20}", task.prompt[:20].replace("/", "_"))
            fp = fp.replace("{workflow}", Path(wf_path).stem)
            task.result_images = []
            for ii, img in enumerate(images):
                dest = str(Path(out_base) / f"{fp.format(i=ii+1)}{Path(img['filename']).suffix or '.png'}")
                client.download_image(img["filename"], dest)
                task.result_images.append(dest)
            task.status = TaskStatus.COMPLETED; task.progress = 1.0
            task.elapsed_seconds = time.time() - t0
            self.task_completed.emit(index, task)
            self.log_message.emit(f"[{index+1}] 完成 ({task.elapsed_seconds:.1f}s)")
        except ComfyUIError as e:
            task.status = TaskStatus.FAILED; task.error_message = str(e)
            task.elapsed_seconds = time.time() - t0
            self.task_failed.emit(index, str(e))
            self.log_message.emit(f"[{index+1}] 失败: {e}")
        except Exception as e:
            task.status = TaskStatus.FAILED; task.error_message = str(e)
            task.elapsed_seconds = time.time() - t0
            self.task_failed.emit(index, str(e))
            self.log_message.emit(f"[{index+1}] 错误: {e}")

    def queue_data(self) -> dict:
        return {"tasks": [t.to_dict() for t in self._tasks]}

    def load_queue_data(self, data: dict) -> None:
        self._tasks = [TaskItem.from_dict(d) for d in data.get("tasks", [])]
