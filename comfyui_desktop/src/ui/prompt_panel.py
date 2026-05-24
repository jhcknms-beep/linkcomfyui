from __future__ import annotations
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTabWidget, QTextEdit, QPushButton,
    QLabel, QLineEdit, QSpinBox, QComboBox, QTableWidget, QTableWidgetItem,
    QFileDialog, QGroupBox, QHeaderView, QMessageBox,
)
from PySide6.QtCore import Signal
from src.engine.task_item import TaskItem
from src.utils.parser import parse_file, parse_text_lines

SIZE_PRESETS = ["512x512", "768x512", "512x768", "1024x1024", "自定义"]
NAME_PATTERNS = [
    "{date}/{prompt_20}_{index}",
    "{date}/{workflow}/{index}",
    "{workflow}/{prompt_20}_{index}",
    "{index}",
]


class PromptPanel(QWidget):
    tasks_added = Signal(list)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._preview_data: list[dict[str, str]] = []
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self); layout.setContentsMargins(0, 0, 0, 0)
        self.tabs = QTabWidget(); layout.addWidget(self.tabs)

        # Tab 1: Manual
        t1 = QWidget(); l1 = QVBoxLayout(t1)
        l1.addWidget(QLabel("正向 Prompt:"))
        self.man_pos = QTextEdit(); self.man_pos.setMaximumHeight(100)
        self.man_pos.setPlaceholderText("输入正向提示词..."); l1.addWidget(self.man_pos)
        l1.addWidget(QLabel("负向 Prompt:"))
        self.man_neg = QTextEdit(); self.man_neg.setMaximumHeight(60)
        self.man_neg.setPlaceholderText("输入负向提示词（可选）..."); l1.addWidget(self.man_neg)
        l1.addStretch()
        self.tabs.addTab(t1, "手动输入")

        # Tab 2: Text list
        t2 = QWidget(); l2 = QVBoxLayout(t2)
        l2.addWidget(QLabel("粘贴提示词列表（每行一个，用 | 分隔负向词）:"))
        self.txt_edit = QTextEdit()
        self.txt_edit.setPlaceholderText("a beautiful landscape | bad quality\na cute cat")
        l2.addWidget(self.txt_edit)
        self.tabs.addTab(t2, "文本列表")

        # Tab 3: CSV/Excel
        t3 = QWidget(); l3 = QVBoxLayout(t3)
        fr = QHBoxLayout()
        self.csv_label = QLabel("未选择文件"); self.csv_label.setStyleSheet("color: #6c7086;")
        fr.addWidget(self.csv_label)
        b = QPushButton("选择文件"); b.clicked.connect(self._browse_file); fr.addWidget(b)
        l3.addLayout(fr)
        l3.addWidget(QLabel("预览 (前10行):"))
        self.preview_table = QTableWidget(); self.preview_table.setMaximumHeight(150)
        l3.addWidget(self.preview_table)
        mr = QHBoxLayout()
        mr.addWidget(QLabel("Prompt 列:")); self.pcol = QComboBox(); mr.addWidget(self.pcol)
        mr.addWidget(QLabel("负向词列:")); self.ncol = QComboBox()
        self.ncol.addItem("(无)", ""); mr.addWidget(self.ncol)
        l3.addLayout(mr)
        self.tabs.addTab(t3, "CSV/Excel")

        # Shared params
        gp = QGroupBox("生成参数"); gl = QVBoxLayout(gp)
        r1 = QHBoxLayout()
        r1.addWidget(QLabel("图片尺寸:"))
        self.size_combo = QComboBox(); self.size_combo.addItems(SIZE_PRESETS)
        self.size_combo.currentTextChanged.connect(self._on_size_change)
        r1.addWidget(self.size_combo)
        self.w_spin = QSpinBox(); self.w_spin.setRange(64, 4096); self.w_spin.setValue(512)
        self.w_spin.setPrefix("W:"); r1.addWidget(self.w_spin)
        self.h_spin = QSpinBox(); self.h_spin.setRange(64, 4096); self.h_spin.setValue(512)
        self.h_spin.setPrefix("H:"); r1.addWidget(self.h_spin)
        self.w_spin.hide(); self.h_spin.hide()
        r1.addStretch(); gl.addLayout(r1)

        r2 = QHBoxLayout()
        r2.addWidget(QLabel("生成数量:"))
        self.count_spin = QSpinBox(); self.count_spin.setRange(1, 100); self.count_spin.setValue(1)
        r2.addWidget(self.count_spin)
        r2.addWidget(QLabel("输出目录:"))
        self.out_edit = QLineEdit(); r2.addWidget(self.out_edit)
        ob = QPushButton("浏览"); ob.clicked.connect(lambda: self._browse_out()); r2.addWidget(ob)
        gl.addLayout(r2)

        r3 = QHBoxLayout()
        r3.addWidget(QLabel("命名规则:"))
        self.name_combo = QComboBox(); self.name_combo.addItems(NAME_PATTERNS); self.name_combo.setEditable(True)
        r3.addWidget(self.name_combo, 1); gl.addLayout(r3)
        layout.addWidget(gp)

        # Add button
        self.add_btn = QPushButton("添加到队列")
        self.add_btn.clicked.connect(self._add_tasks); layout.addWidget(self.add_btn)

    def _on_size_change(self, txt):
        if txt == "自定义":
            self.w_spin.show(); self.h_spin.show()
        else:
            self.w_spin.hide(); self.h_spin.hide()

    def _browse_out(self):
        d = QFileDialog.getExistingDirectory(self, "选择输出目录")
        if d: self.out_edit.setText(d)

    def _browse_file(self):
        p, _ = QFileDialog.getOpenFileName(self, "选择文件", "", "表格 (*.csv *.xlsx *.xls);;CSV (*.csv);;Excel (*.xlsx)")
        if not p: return
        try:
            self._preview_data = parse_file(p)
        except Exception as e:
            QMessageBox.critical(self, "错误", str(e)); return
        self.csv_label.setText(p)
        if self._preview_data:
            cols = list(self._preview_data[0].keys())
            preview = self._preview_data[:10]
            self.preview_table.setColumnCount(len(cols))
            self.preview_table.setHorizontalHeaderLabels(cols)
            self.preview_table.setRowCount(len(preview))
            for ri, row in enumerate(preview):
                for ci, cn in enumerate(cols):
                    self.preview_table.setItem(ri, ci, QTableWidgetItem(str(row[cn])))
            self.preview_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
            self.pcol.clear(); self.pcol.addItems(cols)
            self.ncol.clear(); self.ncol.addItem("(无)", "")
            for c in cols: self.ncol.addItem(c, c)

    def _add_tasks(self):
        tab = self.tabs.currentIndex()
        rows: list[dict[str, str]] = []
        if tab == 0:
            p = self.man_pos.toPlainText().strip()
            if not p: QMessageBox.warning(self, "提示", "请输入 Prompt"); return
            rows = [{"prompt": p, "negative_prompt": self.man_neg.toPlainText().strip()}]
        elif tab == 1:
            rows = parse_text_lines(self.txt_edit.toPlainText())
        elif tab == 2:
            pc = self.pcol.currentText()
            nc = self.ncol.currentData() or ""
            for row in self._preview_data:
                p = row.get(pc, "").strip()
                if p: rows.append({"prompt": p, "negative_prompt": row.get(nc, "").strip()})
        if not rows:
            QMessageBox.warning(self, "提示", "没有有效的 Prompt"); return

        tasks = []
        for r in rows:
            sz_txt = self.size_combo.currentText()
            if sz_txt == "自定义":
                sz = (self.w_spin.value(), self.h_spin.value())
            else:
                parts = sz_txt.split("x"); sz = (int(parts[0]), int(parts[1]))
            t = TaskItem(
                prompt=r["prompt"], negative_prompt=r.get("negative_prompt", ""),
                workflow_path="", output_dir=self.out_edit.text(),
                image_count=self.count_spin.value(), image_size=sz,
                filename_pattern=self.name_combo.currentText(),
            )
            tasks.append(t)
        self.tasks_added.emit(tasks)

    def set_output_dir(self, d: str):
        if not self.out_edit.text():
            self.out_edit.setText(d)
