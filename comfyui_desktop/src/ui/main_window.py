from __future__ import annotations
import json, logging, os, subprocess
from pathlib import Path
from datetime import datetime

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QSplitter,
    QToolBar, QStatusBar, QMenuBar, QMenu, QDialog,
    QFormLayout, QLineEdit, QSpinBox, QComboBox, QDialogButtonBox,
    QLabel, QPushButton, QPlainTextEdit, QFileDialog, QMessageBox,
    QApplication, QScrollArea,
)
from PySide6.QtCore import Qt, QSettings, QTimer
from PySide6.QtGui import QAction, QPixmap

from src.ui.styles import get_theme
from src.ui.prompt_panel import PromptPanel
from src.ui.workflow_panel import WorkflowPanel
from src.ui.queue_panel import QueuePanel
from src.engine.queue_engine import QueueEngine
from src.engine.task_item import TaskItem, TaskStatus
from src.engine.comfyui_client import ComfyUIClient
from src.utils.config import AppConfig

logger = logging.getLogger(__name__)


class ImagePreviewDialog(QDialog):
    def __init__(self, image_paths: list[str], title: str = "", parent=None):
        super().__init__(parent)
        self._paths = image_paths
        self._idx = 0
        self.setWindowTitle(title or "图片预览")
        self.resize(900, 700)
        self._setup_ui()
        if image_paths:
            self._show_image(0)

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setMinimumSize(400, 300)
        self.image_label.setScaledContents(False)
        self.scroll = QScrollArea()
        self.scroll.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.scroll.setWidgetResizable(True)
        self.scroll.setWidget(self.image_label)
        layout.addWidget(self.scroll, 1)

        nav = QHBoxLayout()
        nav.addStretch()
        self.prev_btn = QPushButton("< 上一张")
        self.prev_btn.clicked.connect(self._prev)
        nav.addWidget(self.prev_btn)
        self.count_label = QLabel()
        nav.addWidget(self.count_label)
        self.next_btn = QPushButton("下一张 >")
        self.next_btn.clicked.connect(self._next)
        nav.addWidget(self.next_btn)
        nav.addStretch()

        open_btn = QPushButton("打开所在文件夹")
        open_btn.clicked.connect(self._open_folder)
        nav.addWidget(open_btn)
        layout.addLayout(nav)

        self._update_nav()

    def _show_image(self, idx: int):
        if not self._paths or idx < 0 or idx >= len(self._paths):
            return
        self._idx = idx
        path = self._paths[idx]
        if not Path(path).is_file():
            self.image_label.setText(f"文件不存在:\n{path}")
            self._update_nav()
            return
        pix = QPixmap(path)
        if pix.isNull():
            self.image_label.setText(f"无法加载图片（格式不支持或文件损坏）:\n{path}")
            self._update_nav()
            return
        self.image_label.setPixmap(pix)
        self.image_label.setScaledContents(False)
        self.setWindowTitle(f"{Path(path).name} — 图片预览")
        self._update_nav()

    def _prev(self):
        if self._idx > 0:
            self._show_image(self._idx - 1)

    def _next(self):
        if self._idx < len(self._paths) - 1:
            self._show_image(self._idx + 1)

    def _update_nav(self):
        n = len(self._paths)
        self.prev_btn.setEnabled(self._idx > 0)
        self.next_btn.setEnabled(self._idx < n - 1)
        self.count_label.setText(f" {self._idx + 1} / {n} " if n > 0 else "")

    def _open_folder(self):
        if self._paths:
            d = str(Path(self._paths[self._idx]).parent)
            if os.name == "nt":
                os.startfile(d)
            else:
                subprocess.Popen(["xdg-open", d])


class SettingsDialog(QDialog):
    def __init__(self, config: AppConfig, parent=None):
        super().__init__(parent)
        self.config = config
        self.setWindowTitle("设置")
        self.setMinimumWidth(480)
        self._setup_ui()
        self._load_config()

    def _setup_ui(self):
        layout = QFormLayout(self)

        self.host_edit = QLineEdit()
        layout.addRow("ComfyUI 地址:", self.host_edit)

        self.port_spin = QSpinBox()
        self.port_spin.setRange(1, 65535)
        layout.addRow("ComfyUI 端口:", self.port_spin)

        self.timeout_spin = QSpinBox()
        self.timeout_spin.setRange(10, 3600)
        self.timeout_spin.setSuffix(" 秒")
        layout.addRow("超时时间:", self.timeout_spin)

        self.retries_spin = QSpinBox()
        self.retries_spin.setRange(0, 10)
        layout.addRow("最大重试次数:", self.retries_spin)

        wf_row = QHBoxLayout()
        self.wf_dir_edit = QLineEdit()
        wf_row.addWidget(self.wf_dir_edit)
        wf_browse = QPushButton("浏览...")
        wf_browse.clicked.connect(self._browse_wf_dir)
        wf_row.addWidget(wf_browse)
        layout.addRow("工作流目录:", wf_row)

        out_row = QHBoxLayout()
        self.out_dir_edit = QLineEdit()
        out_row.addWidget(self.out_dir_edit)
        out_browse = QPushButton("浏览...")
        out_browse.clicked.connect(self._browse_out_dir)
        out_row.addWidget(out_browse)
        layout.addRow("默认输出目录:", out_row)

        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["dark", "light"])
        layout.addRow("主题:", self.theme_combo)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok
            | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._save_and_accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def _browse_wf_dir(self):
        d = QFileDialog.getExistingDirectory(self, "选择工作流目录")
        if d:
            self.wf_dir_edit.setText(d)

    def _browse_out_dir(self):
        d = QFileDialog.getExistingDirectory(self, "选择输出目录")
        if d:
            self.out_dir_edit.setText(d)

    def _load_config(self):
        self.host_edit.setText(self.config.comfyui_host)
        self.port_spin.setValue(self.config.comfyui_port)
        self.timeout_spin.setValue(self.config.timeout_seconds)
        self.retries_spin.setValue(self.config.max_retries)
        self.wf_dir_edit.setText(self.config.workflow_directory)
        self.out_dir_edit.setText(self.config.output_directory)
        idx = self.theme_combo.findText(self.config.theme)
        if idx >= 0:
            self.theme_combo.setCurrentIndex(idx)

    def _save_and_accept(self):
        self.config.comfyui_host = self.host_edit.text().strip()
        self.config.comfyui_port = self.port_spin.value()
        self.config.timeout_seconds = self.timeout_spin.value()
        self.config.max_retries = self.retries_spin.value()
        self.config.workflow_directory = self.wf_dir_edit.text()
        self.config.output_directory = self.out_dir_edit.text()
        self.config.theme = self.theme_combo.currentText()
        self.accept()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.config = AppConfig()
        self._all_tasks: list[TaskItem] = []
        self.engine: QueueEngine | None = None

        self._load_settings()
        self.setWindowTitle("AI 生图桌面")
        self.resize(1280, 800)
        self._center_on_screen()
        self._apply_theme()

        self._setup_menu_bar()
        self._setup_toolbar()
        self._setup_status_bar()
        self._setup_central()
        self._setup_log_panel()

        # Load workflows if directory configured
        if self.config.workflow_directory:
            self.workflow_panel.load_workflows(self.config.workflow_directory)

        # Restore queue backup
        self._restore_queue()

        # Connection check timer
        self._conn_timer = QTimer(self)
        self._conn_timer.timeout.connect(self._check_connection)
        self._conn_timer.start(10000)
        self._check_connection()

    def _center_on_screen(self):
        screen = QApplication.primaryScreen()
        if screen:
            center = screen.availableGeometry().center()
            frame = self.frameGeometry()
            frame.moveCenter(center)
            self.move(frame.topLeft())

    def _apply_theme(self):
        self.setStyleSheet(get_theme(self.config.theme))

    def closeEvent(self, event):
        if self.engine and self.engine.tasks():
            pending = [t for t in self.engine.tasks()
                       if t.status in (TaskStatus.PENDING, TaskStatus.RUNNING)]
            if pending:
                try:
                    Path("queue_backup.json").write_text(
                        json.dumps(self.engine.queue_data(), ensure_ascii=False, indent=2),
                        encoding="utf-8",
                    )
                except Exception:
                    pass
        self._save_settings()
        super().closeEvent(event)

    # === Menu Bar ===

    def _setup_menu_bar(self):
        mb = self.menuBar()

        file_menu = mb.addMenu("文件(&F)")
        load_act = QAction("恢复队列...", self)
        load_act.triggered.connect(self._load_queue)
        file_menu.addAction(load_act)
        save_act = QAction("保存队列...", self)
        save_act.triggered.connect(self._save_queue)
        file_menu.addAction(save_act)
        file_menu.addSeparator()
        exit_act = QAction("退出(&X)", self)
        exit_act.triggered.connect(self.close)
        file_menu.addAction(exit_act)

        settings_menu = mb.addMenu("设置(&S)")
        pref_act = QAction("偏好设置...", self)
        pref_act.triggered.connect(self._open_settings)
        settings_menu.addAction(pref_act)

        help_menu = mb.addMenu("帮助(&H)")
        about_act = QAction("关于", self)
        about_act.triggered.connect(
            lambda: QMessageBox.about(self, "关于", "AI 生图桌面 v1.0\n基于 ComfyUI 的批量生图工具")
        )
        help_menu.addAction(about_act)

    # === Toolbar ===

    def _setup_toolbar(self):
        tb = self.addToolBar("主工具栏")
        tb.setMovable(False)

        self.start_btn = QAction("▶ 开始队列", self)
        self.start_btn.triggered.connect(self._start_queue)
        tb.addAction(self.start_btn)

        self.pause_btn = QAction("⏸ 暂停", self)
        self.pause_btn.triggered.connect(self._pause_queue)
        self.pause_btn.setEnabled(False)
        tb.addAction(self.pause_btn)

        tb.addSeparator()

        clear_act = QAction("清空已完成", self)
        clear_act.triggered.connect(self._clear_completed)
        tb.addAction(clear_act)

        tb.addSeparator()

        settings_act = QAction("⚙ 设置", self)
        settings_act.triggered.connect(self._open_settings)
        tb.addAction(settings_act)

    # === Status Bar ===

    def _setup_status_bar(self):
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.conn_label = QLabel("ComfyUI: 检测中...")
        self.status_bar.addWidget(self.conn_label)
        self.queue_label = QLabel("队列空闲")
        self.status_bar.addPermanentWidget(self.queue_label)

    # === Central Layout ===

    def _setup_central(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(8, 8, 8, 8)

        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Left panel
        self.workflow_panel = WorkflowPanel()
        self.workflow_panel.setMinimumWidth(200)
        self.workflow_panel.workflow_selected.connect(self._on_workflow_selected)
        splitter.addWidget(self.workflow_panel)

        # Right panel
        self._right_panel = QWidget()
        right_layout = QVBoxLayout(self._right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)

        self.prompt_panel = PromptPanel()
        self.prompt_panel.tasks_added.connect(self._on_tasks_added)
        right_layout.addWidget(self.prompt_panel, 1)

        self.queue_panel = QueuePanel()
        self.queue_panel.retry_task.connect(self._retry_task)
        self.queue_panel.remove_task.connect(self._remove_task)
        self.queue_panel.task_double_clicked.connect(self._on_preview_task)
        right_layout.addWidget(self.queue_panel, 2)

        splitter.addWidget(self._right_panel)
        splitter.setSizes([240, 1000])
        root.addWidget(splitter)

    # === Log Panel ===

    def _setup_log_panel(self):
        self.log_widget = QPlainTextEdit()
        self.log_widget.setReadOnly(True)
        self.log_widget.setMaximumBlockCount(500)
        self.log_widget.setMaximumHeight(120)
        self._right_panel.layout().addWidget(self.log_widget)

    def _append_log(self, msg: str):
        ts = datetime.now().strftime("%H:%M:%S")
        self.log_widget.appendPlainText(f"[{ts}] {msg}")

    # === Slots ===

    def _on_workflow_selected(self, path: str):
        self._append_log(f"选中工作流: {Path(path).name}")

    def _on_tasks_added(self, tasks: list[TaskItem]):
        wf_path = self.workflow_panel.current_workflow_path()
        output_dir = self.config.output_directory
        for t in tasks:
            t.workflow_path = wf_path
            if not t.output_dir:
                t.output_dir = output_dir
        self._all_tasks.extend(tasks)
        self.queue_panel.set_tasks(self._all_tasks)
        self._append_log(f"添加 {len(tasks)} 个任务到队列")

    def _start_queue(self):
        if not self._all_tasks:
            QMessageBox.information(self, "提示", "队列为空，请先添加任务")
            return

        pending = [t for t in self._all_tasks if t.status != TaskStatus.COMPLETED]
        if not pending:
            QMessageBox.information(self, "提示", "所有任务已完成")
            return

        self.engine = QueueEngine(self.config)
        self.engine.set_tasks(pending)

        self.engine.task_started.connect(self._on_task_started)
        self.engine.task_progress.connect(self._on_task_progress)
        self.engine.task_completed.connect(self._on_task_completed)
        self.engine.task_failed.connect(self._on_task_failed)
        self.engine.all_done.connect(self._on_all_done)
        self.engine.log_message.connect(self._append_log)

        self.engine.start()
        self.start_btn.setEnabled(False)
        self.pause_btn.setEnabled(True)
        self._append_log("队列开始执行")

    def _pause_queue(self):
        if self.engine:
            if self.engine.is_paused():
                self.engine.resume()
                self.pause_btn.setText("⏸ 暂停")
                self._append_log("队列已恢复")
            else:
                self.engine.pause()
                self.pause_btn.setText("▶ 继续")
                self._append_log("队列已暂停")

    def _on_task_started(self, index: int, task: TaskItem):
        self._all_tasks[index] = task
        self.queue_panel.update_task(index, task)
        self.queue_label.setText(f"进行中: {index+1}/{len(self._all_tasks)}")

    def _on_task_progress(self, index: int, progress: float):
        self._all_tasks[index].progress = progress
        self.queue_panel.update_task(index, self._all_tasks[index])

    def _on_task_completed(self, index: int, task: TaskItem):
        self._all_tasks[index] = task
        self.queue_panel.update_task(index, task)

    def _on_task_failed(self, index: int, error: str):
        self._all_tasks[index].status = TaskStatus.FAILED
        self._all_tasks[index].error_message = error
        self.queue_panel.update_task(index, self._all_tasks[index])

    def _on_all_done(self):
        self.start_btn.setEnabled(True)
        self.pause_btn.setEnabled(False)
        self.pause_btn.setText("⏸ 暂停")
        self.queue_label.setText("队列空闲")

    def _retry_task(self, row: int):
        if row < len(self._all_tasks):
            task = self._all_tasks[row]
            task.status = TaskStatus.PENDING
            task.progress = 0.0
            task.error_message = ""
            task.elapsed_seconds = 0.0
            self.queue_panel.update_task(row, task)
            self._append_log(f"重试任务 #{row+1}")

    def _remove_task(self, row: int):
        if row < len(self._all_tasks):
            del self._all_tasks[row]
            self.queue_panel.set_tasks(self._all_tasks)
            self._append_log(f"移除任务 #{row+1}")

    def _on_preview_task(self, row: int):
        if row >= len(self._all_tasks):
            return
        task = self._all_tasks[row]
        if task.status == TaskStatus.COMPLETED and task.result_images:
            dlg = ImagePreviewDialog(
                task.result_images,
                title=f"{task.prompt_summary()} — 图片预览",
                parent=self,
            )
            dlg.exec()

    def _clear_completed(self):
        self._all_tasks = [t for t in self._all_tasks if t.status != TaskStatus.COMPLETED]
        self.queue_panel.set_tasks(self._all_tasks)
        self._append_log("已清空已完成的任务")

    def _check_connection(self):
        client = ComfyUIClient(self.config)
        if client.check_connection():
            self.conn_label.setText("ComfyUI: ● 已连接")
            self.conn_label.setStyleSheet("color: #a6e3a1;")
        else:
            self.conn_label.setText("ComfyUI: ● 未连接")
            self.conn_label.setStyleSheet("color: #f38ba8;")
        client.close()

    def _open_settings(self):
        dlg = SettingsDialog(self.config, self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            self._apply_theme()
            self._save_settings()
            self.workflow_panel.load_workflows(self.config.workflow_directory)
            self.prompt_panel.set_output_dir(self.config.output_directory)
            self._append_log("设置已更新")

    # === Queue Persistence ===

    def _load_queue(self):
        path, _ = QFileDialog.getOpenFileName(self, "加载队列", "", "JSON (*.json)")
        if not path:
            return
        try:
            data = json.loads(Path(path).read_text(encoding="utf-8"))
            self._all_tasks = [TaskItem.from_dict(d) for d in data.get("tasks", [])]
            self.queue_panel.set_tasks(self._all_tasks)
            self._append_log(f"从文件加载了 {len(self._all_tasks)} 个任务")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"队列加载失败: {e}")

    def _save_queue(self):
        if not self._all_tasks:
            QMessageBox.information(self, "提示", "队列为空")
            return
        path, _ = QFileDialog.getSaveFileName(self, "保存队列", "queue.json", "JSON (*.json)")
        if not path:
            return
        try:
            data = {"tasks": [t.to_dict() for t in self._all_tasks]}
            Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            self._append_log(f"队列已保存到 {path}")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"保存失败: {e}")

    def _restore_queue(self):
        backup = Path("queue_backup.json")
        if backup.is_file():
            try:
                data = json.loads(backup.read_text(encoding="utf-8"))
                self._all_tasks = [TaskItem.from_dict(d) for d in data.get("tasks", [])]
                self.queue_panel.set_tasks(self._all_tasks)
                self._append_log(f"恢复了 {len(self._all_tasks)} 个未完成的任务")
                backup.unlink()
            except Exception:
                pass

    # === Settings Persistence ===

    def _load_settings(self):
        s = QSettings("ComfyUI-Desktop", "AIImageGen")
        self.config.comfyui_host = s.value("comfyui_host", "127.0.0.1")
        self.config.comfyui_port = int(s.value("comfyui_port", 8188))
        self.config.timeout_seconds = int(s.value("timeout", 300))
        self.config.max_retries = int(s.value("retries", 2))
        self.config.workflow_directory = s.value("workflow_dir", "")
        self.config.output_directory = s.value("output_dir", "")
        self.config.theme = s.value("theme", "dark")

    def _save_settings(self):
        s = QSettings("ComfyUI-Desktop", "AIImageGen")
        s.setValue("comfyui_host", self.config.comfyui_host)
        s.setValue("comfyui_port", self.config.comfyui_port)
        s.setValue("timeout", self.config.timeout_seconds)
        s.setValue("retries", self.config.max_retries)
        s.setValue("workflow_dir", self.config.workflow_directory)
        s.setValue("output_dir", self.config.output_directory)
        s.setValue("theme", self.config.theme)
