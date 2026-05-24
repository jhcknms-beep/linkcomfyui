from __future__ import annotations
import json, copy, time, uuid, logging
from pathlib import Path
from datetime import datetime
from PySide6.QtCore import QThread, Signal, QMutex, QMutexLocker
from src.engine.task_item import TaskItem, TaskStatus
from src.engine.comfyui_client import ComfyUIClient, ComfyUIError
from src.utils.config import AppConfig

UI_ONLY_TYPES = {"MarkdownNote", "Note", "PreviewAny"}


def convert_to_api_format(workflow: dict) -> dict:
    """Convert ComfyUI new UI export format to old API format (dict of node_id -> node_data).

    The new format has ``nodes`` as an array and ``links`` as a separate array.
    The old API format has node data keyed by string node_id at the top level.
    """
    nodes = workflow.get("nodes")
    if not isinstance(nodes, list):
        return copy.deepcopy(workflow)

    links = workflow.get("links", [])

    link_lookup: dict[tuple[int, int], list] = {}
    for link in links:
        # Format: [link_id, src_node_id, src_slot, tgt_node_id, tgt_slot, type]
        if len(link) >= 5:
            src_id, src_slot, tgt_id, tgt_slot = link[1], link[2], link[3], link[4]
        else:
            src_id, src_slot, tgt_id, tgt_slot = link[0], link[1], link[2], link[3]
        link_lookup[(tgt_id, tgt_slot)] = [str(src_id), src_slot]

    result: dict = {}
    for node in nodes:
        node_type = node["type"]
        if node_type in UI_ONLY_TYPES:
            continue
        node_id = str(node["id"])
        node_data: dict = {
            "class_type": node_type,
            "inputs": {},
            "_meta": {"title": node.get("title", "")},
        }
        widget_idx = 0
        values = node.get("widgets_values", [])
        for slot_idx, inp in enumerate(node.get("inputs", [])):
            name = inp["name"]
            link_val = inp.get("link")
            if link_val is not None:
                source = link_lookup.get((node["id"], slot_idx))
                if source is not None:
                    node_data["inputs"][name] = source
            elif "widget" in inp:
                if widget_idx < len(values):
                    node_data["inputs"][name] = values[widget_idx]
                # Composite widgets (seed, etc.) consume 2+ values in widgets_values.
                # The seed widget stores [seed_number, control_mode].
                if name == "seed":
                    widget_idx += 2
                else:
                    widget_idx += 1
        result[node_id] = node_data
    return result


def inject_prompt_into_workflow(workflow: dict, prompt: str, negative_prompt: str) -> dict:
    wf = copy.deepcopy(workflow)
    clip_nodes = sorted(
        [(nid, nd) for nid, nd in wf.items()
         if isinstance(nd, dict) and nd.get("class_type") == "CLIPTextEncode"],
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
        self._mutex = QMutex()

    def set_tasks(self, tasks: list[TaskItem]):
        with QMutexLocker(self._mutex):
            self._tasks = tasks

    def tasks(self) -> list[TaskItem]:
        with QMutexLocker(self._mutex):
            return list(self._tasks)

    def pause(self):
        with QMutexLocker(self._mutex):
            self._paused = True

    def resume(self):
        with QMutexLocker(self._mutex):
            self._paused = False

    def is_paused(self) -> bool:
        with QMutexLocker(self._mutex):
            return self._paused

    def stop(self):
        with QMutexLocker(self._mutex):
            self._stopped = True

    def run(self):
        client = ComfyUIClient(self.config)
        self.log_message.emit("检查 ComfyUI 连接...")
        if not client.check_connection():
            self.log_message.emit("错误: 无法连接 ComfyUI")
            self.all_done.emit(); client.close(); return
        self.log_message.emit("ComfyUI 已连接，开始处理队列")
        for i, task in enumerate(self._tasks):
            with QMutexLocker(self._mutex):
                if self._stopped:
                    break
            while True:
                with QMutexLocker(self._mutex):
                    if self._stopped or not self._paused:
                        break
                self.msleep(200)
            with QMutexLocker(self._mutex):
                if self._stopped:
                    break
                if task.status in (TaskStatus.COMPLETED, TaskStatus.RUNNING):
                    continue
            self._run_task(i, task, client)
        self.log_message.emit("队列处理完毕")
        self.all_done.emit(); client.close()

    def _run_task(self, index: int, task: TaskItem, client: ComfyUIClient):
        with QMutexLocker(self._mutex):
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
            workflow = convert_to_api_format(workflow)
            workflow = inject_prompt_into_workflow(workflow, task.prompt, task.negative_prompt)
            for k, v in task.parameter_overrides.items():
                for nd in workflow.values():
                    if isinstance(nd, dict) and k in nd.get("inputs", {}):
                        nd["inputs"][k] = v
            cid = str(uuid.uuid4())
            pid = client.submit_prompt(workflow, cid)
            def on_progress(cur, mx, frac):
                with QMutexLocker(self._mutex):
                    task.progress = frac
                self.task_progress.emit(index, frac)
            client.watch_progress(pid, cid, on_progress)
            images = client.fetch_result(pid)
            if not images: raise ComfyUIError("ComfyUI 未返回图片")
            out_base = task.output_dir or self.config.output_directory or "./output"
            fp = (task.filename_pattern or "{date}/{prompt_20}_{index}")
            fp = fp.replace("{date}", datetime.now().strftime("%Y-%m-%d"))
            fp = fp.replace("{prompt_20}", task.prompt[:20].replace("/", "_"))
            fp = fp.replace("{workflow}", Path(wf_path).stem)
            result_images = []
            for ii, img in enumerate(images):
                dest = str(Path(out_base) / f"{fp.format(index=ii+1)}{Path(img['filename']).suffix or '.png'}")
                client.download_image(img["filename"], dest)
                result_images.append(dest)
            with QMutexLocker(self._mutex):
                task.result_images = result_images
                task.status = TaskStatus.COMPLETED
                task.progress = 1.0
                task.elapsed_seconds = time.time() - t0
            self.task_completed.emit(index, task)
            self.log_message.emit(f"[{index+1}] 完成 ({task.elapsed_seconds:.1f}s)")
        except ComfyUIError as e:
            with QMutexLocker(self._mutex):
                task.status = TaskStatus.FAILED
                task.error_message = str(e)
                task.elapsed_seconds = time.time() - t0
            self.task_failed.emit(index, str(e))
            self.log_message.emit(f"[{index+1}] 失败: {e}")
        except Exception as e:
            with QMutexLocker(self._mutex):
                task.status = TaskStatus.FAILED
                task.error_message = str(e)
                task.elapsed_seconds = time.time() - t0
            self.task_failed.emit(index, str(e))
            self.log_message.emit(f"[{index+1}] 错误: {e}")

    def queue_data(self) -> dict:
        with QMutexLocker(self._mutex):
            return {"tasks": [t.to_dict() for t in self._tasks]}

    def load_queue_data(self, data: dict) -> None:
        with QMutexLocker(self._mutex):
            self._tasks = [TaskItem.from_dict(d) for d in data.get("tasks", [])]
