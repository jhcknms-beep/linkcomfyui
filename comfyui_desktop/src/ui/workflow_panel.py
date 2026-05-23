from __future__ import annotations
import json, logging
from pathlib import Path
from PySide6.QtWidgets import QWidget, QVBoxLayout, QListWidget, QListWidgetItem, QLabel, QTextEdit, QGroupBox
from PySide6.QtCore import Signal

logger = logging.getLogger(__name__)

KNOWN_TYPES = {
    "CheckpointLoaderSimple": "Checkpoint 加载器", "CLIPTextEncode": "CLIP 文本编码",
    "KSampler": "K 采样器", "VAEDecode": "VAE 解码", "VAEEncode": "VAE 编码",
    "SaveImage": "保存图片", "LoadImage": "加载图片", "LoraLoader": "LoRA 加载器",
    "ControlNetLoader": "ControlNet 加载器", "EmptyLatentImage": "空潜空间",
    "UpscaleModelLoader": "放大模型加载器", "ImageScale": "图片缩放",
}


class WorkflowPanel(QWidget):
    workflow_selected = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._workflows: dict[str, str] = {}
        layout = QVBoxLayout(self); layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(QLabel("<b>工作流列表</b>"))
        self.list_widget = QListWidget()
        self.list_widget.currentItemChanged.connect(self._on_select)
        layout.addWidget(self.list_widget, 1)
        grp = QGroupBox("节点摘要")
        self.info = QTextEdit(); self.info.setReadOnly(True); self.info.setMaximumHeight(200)
        gl = QVBoxLayout(grp); gl.addWidget(self.info); layout.addWidget(grp)

    def load_workflows(self, directory: str) -> None:
        self._workflows.clear(); self.list_widget.clear(); self.info.clear()
        p = Path(directory)
        if not p.is_dir(): return
        for f in sorted(p.glob("*.json")):
            self._workflows[f.stem] = str(f)
            self.list_widget.addItem(QListWidgetItem(f.stem))

    def current_workflow_path(self) -> str:
        it = self.list_widget.currentItem()
        return self._workflows.get(it.text(), "") if it else ""

    def _on_select(self, current, previous):
        if not current: self.info.clear(); return
        fp = self._workflows.get(current.text(), "")
        self.workflow_selected.emit(fp)
        try:
            data = json.loads(Path(fp).read_text(encoding="utf-8"))
        except Exception as e:
            self.info.setPlainText(f"加载失败: {e}"); return
        nodes: dict[str, list[str]] = {}
        for nid, nd in data.items():
            ct = nd.get("class_type", "Unknown")
            label = KNOWN_TYPES.get(ct, ct)
            nodes.setdefault(label, []).append(nd.get("_meta", {}).get("title", nid))
        lines = [f"* {n} ({len(ts)})" + "".join(f"\n  - {t}" for t in ts) for n, ts in nodes.items()]
        self.info.setPlainText("\n".join(lines) if lines else "未识别到已知节点")
