from __future__ import annotations
from pathlib import Path
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QHeaderView, QLabel, QProgressBar, QMenu,
)
from PySide6.QtCore import Qt, Signal
from src.engine.task_item import TaskItem, TaskStatus

STATUS_TEXT = {TaskStatus.PENDING: "排队中", TaskStatus.RUNNING: "进行中",
               TaskStatus.COMPLETED: "已完成", TaskStatus.FAILED: "失败"}


class QueuePanel(QWidget):
    retry_task = Signal(int)
    remove_task = Signal(int)
    task_double_clicked = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self); layout.setContentsMargins(0, 0, 0, 0)
        h = QHBoxLayout()
        h.addWidget(QLabel("<b>生成队列</b>")); h.addStretch()
        self.summary_label = QLabel(""); h.addWidget(self.summary_label); layout.addLayout(h)

        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["序号", "Prompt", "工作流", "状态", "进度", "耗时"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(0, 45)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(3, 70)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(4, 140)
        self.table.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(5, 70)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self._context_menu)
        self.table.doubleClicked.connect(self._on_double_click)
        layout.addWidget(self.table, 1)

    def set_tasks(self, tasks: list[TaskItem]):
        self.table.setRowCount(len(tasks))
        for i, t in enumerate(tasks): self._update_row(i, t)
        self._update_summary(tasks)

    def update_task(self, row: int, task: TaskItem):
        self._update_row(row, task)
        self._update_summary_from_table()

    def _update_row(self, row: int, t: TaskItem):
        self.table.setItem(row, 0, QTableWidgetItem(str(row + 1)))
        self.table.setItem(row, 1, QTableWidgetItem(t.prompt_summary()))
        wf = Path(t.workflow_path).stem if t.workflow_path else ""
        self.table.setItem(row, 2, QTableWidgetItem(wf))
        self.table.setItem(row, 3, QTableWidgetItem(STATUS_TEXT.get(t.status, "未知")))
        if t.status == TaskStatus.RUNNING:
            pb = QProgressBar(); pb.setRange(0, 100); pb.setValue(int(t.progress * 100))
            self.table.setCellWidget(row, 4, pb)
        elif t.status == TaskStatus.COMPLETED:
            self.table.setItem(row, 4, QTableWidgetItem("100%"))
        elif t.status == TaskStatus.FAILED:
            self.table.setItem(row, 4, QTableWidgetItem(f"失败: {t.error_message[:20]}"))
        else:
            self.table.setItem(row, 4, QTableWidgetItem("-"))
        self.table.setItem(row, 5, QTableWidgetItem(f"{t.elapsed_seconds:.1f}s" if t.elapsed_seconds > 0 else "-"))

    def _update_summary(self, tasks: list[TaskItem]):
        c = sum(1 for t in tasks if t.status == TaskStatus.COMPLETED)
        f = sum(1 for t in tasks if t.status == TaskStatus.FAILED)
        self.summary_label.setText(f"完成: {c} | 失败: {f} | 总计: {len(tasks)}")

    def _update_summary_from_table(self):
        c = f = 0
        for r in range(self.table.rowCount()):
            it = self.table.item(r, 3)
            if it:
                if it.text() == "已完成": c += 1
                elif it.text() == "失败": f += 1
        self.summary_label.setText(f"完成: {c} | 失败: {f} | 总计: {self.table.rowCount()}")

    def _context_menu(self, pos):
        row = self.table.rowAt(pos.y())
        if row < 0: return
        menu = QMenu(self)
        ra = menu.addAction("重试"); da = menu.addAction("移除此任务")
        menu.addSeparator()
        ca = menu.addAction("复制 Prompt")
        oa = menu.addAction("打开图片位置")
        act = menu.exec(self.table.viewport().mapToGlobal(pos))
        if act == ra: self.retry_task.emit(row)
        elif act == da: self.remove_task.emit(row)
        elif act == ca:
            it = self.table.item(row, 1)
            if it:
                from PySide6.QtWidgets import QApplication
                QApplication.clipboard().setText(it.text())
        elif act == oa:
            self.task_double_clicked.emit(row)

    def _on_double_click(self, index):
        row = index.row()
        it = self.table.item(row, 3)
        if it and it.text() == "已完成":
            self.task_double_clicked.emit(row)
