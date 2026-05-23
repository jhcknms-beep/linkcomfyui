"""QSS theme stylesheets for the ComfyUI desktop application.

Provides dark (Catppuccin Mocha) and light (Catppuccin Latte) themes
covering all major Qt widget types.
"""

from __future__ import annotations


# ---------------------------------------------------------------------------
# Dark theme -- Catppuccin Mocha palette
# ---------------------------------------------------------------------------

DARK_THEME = """
/* ===================================================================
   Global
   =================================================================== */

QWidget {
    background-color: #1e1e2e;
    color: #cdd6f4;
    font-family: "Segoe UI", "Inter", sans-serif;
    font-size: 13px;
    selection-background-color: #cba6f7;
    selection-color: #1e1e2e;
}

/* ===================================================================
   QMainWindow
   =================================================================== */

QMainWindow {
    background-color: #1e1e2e;
}

QMainWindow::separator {
    background-color: #45475a;
    width: 1px;
    height: 1px;
}

QMainWindow::separator:hover {
    background-color: #cba6f7;
}

/* ===================================================================
   QMenuBar
   =================================================================== */

QMenuBar {
    background-color: #181825;
    color: #cdd6f4;
    padding: 2px 6px;
    border-bottom: 1px solid #45475a;
    font-size: 13px;
}

QMenuBar::item {
    background-color: transparent;
    padding: 4px 12px;
    border-radius: 6px;
    margin: 2px 2px;
}

QMenuBar::item:selected,
QMenuBar::item:hover {
    background-color: #45475a;
    color: #cdd6f4;
}

QMenuBar::item:pressed {
    background-color: #313244;
}

/* ===================================================================
   QMenu
   =================================================================== */

QMenu {
    background-color: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 8px;
    padding: 4px;
    margin: 2px;
}

QMenu::item {
    padding: 6px 28px 6px 12px;
    border-radius: 6px;
    margin: 2px 4px;
}

QMenu::item:selected,
QMenu::item:hover {
    background-color: #cba6f7;
    color: #1e1e2e;
}

QMenu::item:disabled {
    color: #6c7086;
}

QMenu::separator {
    height: 1px;
    background-color: #45475a;
    margin: 4px 8px;
}

QMenu::indicator {
    width: 14px;
    height: 14px;
    margin-left: 6px;
}

/* ===================================================================
   QToolBar
   =================================================================== */

QToolBar {
    background-color: #181825;
    border-bottom: 1px solid #45475a;
    padding: 4px;
    spacing: 4px;
}

QToolBar::separator {
    background-color: #45475a;
    width: 1px;
    margin: 4px 6px;
}

QToolBar::separator:vertical {
    height: 1px;
    margin: 6px 4px;
}

/* ===================================================================
   QToolButton
   =================================================================== */

QToolButton {
    background-color: transparent;
    color: #cdd6f4;
    border: 1px solid transparent;
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 13px;
}

QToolButton:hover {
    background-color: #45475a;
    border-color: #6c7086;
}

QToolButton:pressed,
QToolButton:checked {
    background-color: #cba6f7;
    color: #1e1e2e;
}

QToolButton:disabled {
    color: #6c7086;
}

/* ===================================================================
   QPushButton
   =================================================================== */

QPushButton {
    background-color: #45475a;
    color: #cdd6f4;
    border: 1px solid #6c7086;
    border-radius: 8px;
    padding: 7px 18px;
    font-size: 13px;
    font-weight: 500;
    min-height: 20px;
}

QPushButton:hover {
    background-color: #6c7086;
    border-color: #a6adc8;
}

QPushButton:pressed {
    background-color: #cba6f7;
    color: #1e1e2e;
    border-color: #cba6f7;
}

QPushButton:checked {
    background-color: #b4befe;
    color: #1e1e2e;
    border-color: #b4befe;
}

QPushButton:disabled {
    background-color: #313244;
    color: #6c7086;
    border-color: #45475a;
}

QPushButton:default {
    border: 2px solid #cba6f7;
}

/* ===================================================================
   QLineEdit
   =================================================================== */

QLineEdit {
    background-color: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 8px;
    padding: 6px 12px;
    font-size: 13px;
    selection-background-color: #cba6f7;
    selection-color: #1e1e2e;
}

QLineEdit:hover {
    border-color: #6c7086;
}

QLineEdit:focus {
    border-color: #cba6f7;
    background-color: #1e1e2e;
}

QLineEdit:disabled {
    background-color: #181825;
    color: #6c7086;
}

/* ===================================================================
   QTextEdit / QPlainTextEdit
   =================================================================== */

QTextEdit,
QPlainTextEdit {
    background-color: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 8px;
    padding: 8px;
    font-size: 13px;
    selection-background-color: #cba6f7;
    selection-color: #1e1e2e;
}

QTextEdit:hover,
QPlainTextEdit:hover {
    border-color: #6c7086;
}

QTextEdit:focus,
QPlainTextEdit:focus {
    border-color: #cba6f7;
    background-color: #1e1e2e;
}

QTextEdit:disabled,
QPlainTextEdit:disabled {
    background-color: #181825;
    color: #6c7086;
}

/* ===================================================================
   QComboBox
   =================================================================== */

QComboBox {
    background-color: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 8px;
    padding: 6px 12px;
    font-size: 13px;
    min-height: 20px;
}

QComboBox:hover {
    border-color: #6c7086;
}

QComboBox:focus {
    border-color: #cba6f7;
}

QComboBox::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 28px;
    border-left: 1px solid #45475a;
    border-top-right-radius: 8px;
    border-bottom-right-radius: 8px;
    background-color: #313244;
}

QComboBox::down-arrow {
    width: 10px;
    height: 10px;
}

QComboBox QAbstractItemView {
    background-color: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 8px;
    padding: 4px;
    selection-background-color: #cba6f7;
    selection-color: #1e1e2e;
    outline: none;
}

QComboBox QAbstractItemView::item {
    padding: 6px 12px;
    border-radius: 6px;
    min-height: 24px;
}

QComboBox QAbstractItemView::item:hover {
    background-color: #cba6f7;
    color: #1e1e2e;
}

QComboBox:disabled {
    background-color: #181825;
    color: #6c7086;
}

/* ===================================================================
   QSpinBox
   =================================================================== */

QSpinBox,
QDoubleSpinBox {
    background-color: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 8px;
    padding: 6px 12px;
    font-size: 13px;
    padding-right: 24px;
}

QSpinBox:hover,
QDoubleSpinBox:hover {
    border-color: #6c7086;
}

QSpinBox:focus,
QDoubleSpinBox:focus {
    border-color: #cba6f7;
}

QSpinBox::up-button,
QDoubleSpinBox::up-button {
    subcontrol-origin: border;
    subcontrol-position: top right;
    width: 20px;
    border-left: 1px solid #45475a;
    border-top-right-radius: 8px;
    background-color: #45475a;
}

QSpinBox::up-button:hover,
QDoubleSpinBox::up-button:hover {
    background-color: #6c7086;
}

QSpinBox::down-button,
QDoubleSpinBox::down-button {
    subcontrol-origin: border;
    subcontrol-position: bottom right;
    width: 20px;
    border-left: 1px solid #45475a;
    border-bottom-right-radius: 8px;
    background-color: #45475a;
}

QSpinBox::down-button:hover,
QDoubleSpinBox::down-button:hover {
    background-color: #6c7086;
}

QSpinBox:disabled,
QDoubleSpinBox:disabled {
    background-color: #181825;
    color: #6c7086;
}

/* ===================================================================
   QTableWidget
   =================================================================== */

QTableWidget {
    background-color: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 8px;
    gridline-color: #45475a;
    font-size: 13px;
    selection-background-color: #cba6f7;
    selection-color: #1e1e2e;
    outline: none;
}

QTableWidget::item {
    padding: 6px 10px;
    border: none;
}

QTableWidget::item:hover {
    background-color: #45475a;
}

QTableWidget::item:selected {
    background-color: #cba6f7;
    color: #1e1e2e;
}

QTableWidget::item:focus {
    outline: none;
    border: 1px solid #cba6f7;
}

/* ===================================================================
   QHeaderView
   =================================================================== */

QHeaderView {
    background-color: #181825;
    border: none;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
}

QHeaderView::section {
    background-color: #181825;
    color: #a6adc8;
    padding: 8px 12px;
    border: none;
    border-bottom: 2px solid #45475a;
    font-weight: 600;
    font-size: 12px;
}

QHeaderView::section:hover {
    background-color: #313244;
    color: #cdd6f4;
}

QHeaderView::section:pressed {
    background-color: #45475a;
}

QHeaderView::down-arrow,
QHeaderView::up-arrow {
    width: 8px;
    height: 8px;
    margin-left: 4px;
}

/* ===================================================================
   QListWidget
   =================================================================== */

QListWidget {
    background-color: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 8px;
    padding: 4px;
    font-size: 13px;
    outline: none;
}

QListWidget::item {
    padding: 8px 12px;
    border-radius: 6px;
    margin: 2px 4px;
}

QListWidget::item:hover {
    background-color: #45475a;
}

QListWidget::item:selected {
    background-color: #cba6f7;
    color: #1e1e2e;
}

QListWidget::item:focus {
    outline: none;
}

QListWidget:disabled {
    background-color: #181825;
    color: #6c7086;
}

/* ===================================================================
   QTabWidget / QTabBar
   =================================================================== */

QTabWidget {
    background-color: #1e1e2e;
}

QTabWidget::pane {
    border: 1px solid #45475a;
    border-radius: 8px;
    background-color: #313244;
    padding: 8px;
    top: -1px;
}

QTabBar {
    background-color: transparent;
}

QTabBar::tab {
    background-color: #313244;
    color: #a6adc8;
    border: 1px solid #45475a;
    border-bottom: none;
    padding: 8px 20px;
    margin-right: 2px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    font-size: 13px;
}

QTabBar::tab:hover {
    background-color: #45475a;
    color: #cdd6f4;
}

QTabBar::tab:selected {
    background-color: #313244;
    color: #cba6f7;
    border-bottom: 2px solid #cba6f7;
    font-weight: 600;
}

QTabBar::tab:disabled {
    color: #6c7086;
}

QTabBar::close-button {
    border-radius: 4px;
    padding: 2px;
    margin-left: 6px;
}

QTabBar::close-button:hover {
    background-color: #cba6f7;
}

/* ===================================================================
   QSplitter
   =================================================================== */

QSplitter::handle {
    background-color: #45475a;
}

QSplitter::handle:horizontal {
    width: 3px;
}

QSplitter::handle:vertical {
    height: 3px;
}

QSplitter::handle:hover {
    background-color: #cba6f7;
}

/* ===================================================================
   QScrollBar
   =================================================================== */

QScrollBar:vertical {
    background-color: #1e1e2e;
    width: 10px;
    margin: 0;
    border-radius: 5px;
}

QScrollBar::handle:vertical {
    background-color: #45475a;
    min-height: 30px;
    border-radius: 5px;
    margin: 2px;
}

QScrollBar::handle:vertical:hover {
    background-color: #6c7086;
}

QScrollBar::handle:vertical:pressed {
    background-color: #cba6f7;
}

QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical {
    height: 0;
    background: none;
    border: none;
}

QScrollBar::add-page:vertical,
QScrollBar::sub-page:vertical {
    background: none;
}

QScrollBar:horizontal {
    background-color: #1e1e2e;
    height: 10px;
    margin: 0;
    border-radius: 5px;
}

QScrollBar::handle:horizontal {
    background-color: #45475a;
    min-width: 30px;
    border-radius: 5px;
    margin: 2px;
}

QScrollBar::handle:horizontal:hover {
    background-color: #6c7086;
}

QScrollBar::handle:horizontal:pressed {
    background-color: #cba6f7;
}

QScrollBar::add-line:horizontal,
QScrollBar::sub-line:horizontal {
    width: 0;
    background: none;
    border: none;
}

QScrollBar::add-page:horizontal,
QScrollBar::sub-page:horizontal {
    background: none;
}

/* ===================================================================
   QStatusBar
   =================================================================== */

QStatusBar {
    background-color: #181825;
    color: #a6adc8;
    border-top: 1px solid #45475a;
    padding: 4px 10px;
    font-size: 12px;
}

QStatusBar::item {
    border: none;
}

/* ===================================================================
   QProgressBar
   =================================================================== */

QProgressBar {
    background-color: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 8px;
    text-align: center;
    font-size: 12px;
    font-weight: 600;
    min-height: 14px;
}

QProgressBar::chunk {
    background-color: #cba6f7;
    border-radius: 6px;
    margin: 2px;
}

/* ===================================================================
   QGroupBox
   =================================================================== */

QGroupBox {
    background-color: #1e1e2e;
    color: #cdd6f4;
    border: 1px solid #45475a;
    border-radius: 10px;
    margin-top: 12px;
    padding: 16px 12px 12px 12px;
    font-weight: 600;
    font-size: 13px;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 4px 12px;
    background-color: #313244;
    border: 1px solid #45475a;
    border-radius: 6px;
    color: #cba6f7;
    margin-left: 16px;
}
"""


# ---------------------------------------------------------------------------
# Light theme -- Catppuccin Latte palette
# ---------------------------------------------------------------------------

LIGHT_THEME = """
/* ===================================================================
   Global
   =================================================================== */

QWidget {
    background-color: #eff1f5;
    color: #4c4f69;
    font-family: "Segoe UI", "Inter", sans-serif;
    font-size: 13px;
    selection-background-color: #8839ef;
    selection-color: #eff1f5;
}

/* ===================================================================
   QMainWindow
   =================================================================== */

QMainWindow {
    background-color: #eff1f5;
}

QMainWindow::separator {
    background-color: #bcc0cc;
    width: 1px;
    height: 1px;
}

QMainWindow::separator:hover {
    background-color: #8839ef;
}

/* ===================================================================
   QMenuBar
   =================================================================== */

QMenuBar {
    background-color: #ccd0da;
    color: #4c4f69;
    padding: 2px 6px;
    border-bottom: 1px solid #bcc0cc;
    font-size: 13px;
}

QMenuBar::item {
    background-color: transparent;
    padding: 4px 12px;
    border-radius: 6px;
    margin: 2px 2px;
}

QMenuBar::item:selected,
QMenuBar::item:hover {
    background-color: #bcc0cc;
    color: #4c4f69;
}

QMenuBar::item:pressed {
    background-color: #ccd0da;
}

/* ===================================================================
   QMenu
   =================================================================== */

QMenu {
    background-color: #ccd0da;
    color: #4c4f69;
    border: 1px solid #bcc0cc;
    border-radius: 8px;
    padding: 4px;
    margin: 2px;
}

QMenu::item {
    padding: 6px 28px 6px 12px;
    border-radius: 6px;
    margin: 2px 4px;
}

QMenu::item:selected,
QMenu::item:hover {
    background-color: #8839ef;
    color: #eff1f5;
}

QMenu::item:disabled {
    color: #9ca0b0;
}

QMenu::separator {
    height: 1px;
    background-color: #bcc0cc;
    margin: 4px 8px;
}

QMenu::indicator {
    width: 14px;
    height: 14px;
    margin-left: 6px;
}

/* ===================================================================
   QToolBar
   =================================================================== */

QToolBar {
    background-color: #ccd0da;
    border-bottom: 1px solid #bcc0cc;
    padding: 4px;
    spacing: 4px;
}

QToolBar::separator {
    background-color: #bcc0cc;
    width: 1px;
    margin: 4px 6px;
}

QToolBar::separator:vertical {
    height: 1px;
    margin: 6px 4px;
}

/* ===================================================================
   QToolButton
   =================================================================== */

QToolButton {
    background-color: transparent;
    color: #4c4f69;
    border: 1px solid transparent;
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 13px;
}

QToolButton:hover {
    background-color: #bcc0cc;
    border-color: #9ca0b0;
}

QToolButton:pressed,
QToolButton:checked {
    background-color: #8839ef;
    color: #eff1f5;
}

QToolButton:disabled {
    color: #9ca0b0;
}

/* ===================================================================
   QPushButton
   =================================================================== */

QPushButton {
    background-color: #bcc0cc;
    color: #4c4f69;
    border: 1px solid #9ca0b0;
    border-radius: 8px;
    padding: 7px 18px;
    font-size: 13px;
    font-weight: 500;
    min-height: 20px;
}

QPushButton:hover {
    background-color: #9ca0b0;
    border-color: #6c7086;
    color: #4c4f69;
}

QPushButton:pressed {
    background-color: #8839ef;
    color: #eff1f5;
    border-color: #8839ef;
}

QPushButton:checked {
    background-color: #8839ef;
    color: #eff1f5;
    border-color: #8839ef;
}

QPushButton:disabled {
    background-color: #ccd0da;
    color: #9ca0b0;
    border-color: #bcc0cc;
}

QPushButton:default {
    border: 2px solid #8839ef;
}

/* ===================================================================
   QLineEdit
   =================================================================== */

QLineEdit {
    background-color: #ccd0da;
    color: #4c4f69;
    border: 1px solid #bcc0cc;
    border-radius: 8px;
    padding: 6px 12px;
    font-size: 13px;
    selection-background-color: #8839ef;
    selection-color: #eff1f5;
}

QLineEdit:hover {
    border-color: #9ca0b0;
}

QLineEdit:focus {
    border-color: #8839ef;
    background-color: #eff1f5;
}

QLineEdit:disabled {
    background-color: #eff1f5;
    color: #9ca0b0;
}

/* ===================================================================
   QTextEdit / QPlainTextEdit
   =================================================================== */

QTextEdit,
QPlainTextEdit {
    background-color: #ccd0da;
    color: #4c4f69;
    border: 1px solid #bcc0cc;
    border-radius: 8px;
    padding: 8px;
    font-size: 13px;
    selection-background-color: #8839ef;
    selection-color: #eff1f5;
}

QTextEdit:hover,
QPlainTextEdit:hover {
    border-color: #9ca0b0;
}

QTextEdit:focus,
QPlainTextEdit:focus {
    border-color: #8839ef;
    background-color: #eff1f5;
}

QTextEdit:disabled,
QPlainTextEdit:disabled {
    background-color: #eff1f5;
    color: #9ca0b0;
}

/* ===================================================================
   QComboBox
   =================================================================== */

QComboBox {
    background-color: #ccd0da;
    color: #4c4f69;
    border: 1px solid #bcc0cc;
    border-radius: 8px;
    padding: 6px 12px;
    font-size: 13px;
    min-height: 20px;
}

QComboBox:hover {
    border-color: #9ca0b0;
}

QComboBox:focus {
    border-color: #8839ef;
}

QComboBox::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 28px;
    border-left: 1px solid #bcc0cc;
    border-top-right-radius: 8px;
    border-bottom-right-radius: 8px;
    background-color: #ccd0da;
}

QComboBox::down-arrow {
    width: 10px;
    height: 10px;
}

QComboBox QAbstractItemView {
    background-color: #ccd0da;
    color: #4c4f69;
    border: 1px solid #bcc0cc;
    border-radius: 8px;
    padding: 4px;
    selection-background-color: #8839ef;
    selection-color: #eff1f5;
    outline: none;
}

QComboBox QAbstractItemView::item {
    padding: 6px 12px;
    border-radius: 6px;
    min-height: 24px;
}

QComboBox QAbstractItemView::item:hover {
    background-color: #8839ef;
    color: #eff1f5;
}

QComboBox:disabled {
    background-color: #eff1f5;
    color: #9ca0b0;
}

/* ===================================================================
   QSpinBox
   =================================================================== */

QSpinBox,
QDoubleSpinBox {
    background-color: #ccd0da;
    color: #4c4f69;
    border: 1px solid #bcc0cc;
    border-radius: 8px;
    padding: 6px 12px;
    font-size: 13px;
    padding-right: 24px;
}

QSpinBox:hover,
QDoubleSpinBox:hover {
    border-color: #9ca0b0;
}

QSpinBox:focus,
QDoubleSpinBox:focus {
    border-color: #8839ef;
}

QSpinBox::up-button,
QDoubleSpinBox::up-button {
    subcontrol-origin: border;
    subcontrol-position: top right;
    width: 20px;
    border-left: 1px solid #bcc0cc;
    border-top-right-radius: 8px;
    background-color: #e6e9ef;
}

QSpinBox::up-button:hover,
QDoubleSpinBox::up-button:hover {
    background-color: #9ca0b0;
}

QSpinBox::down-button,
QDoubleSpinBox::down-button {
    subcontrol-origin: border;
    subcontrol-position: bottom right;
    width: 20px;
    border-left: 1px solid #bcc0cc;
    border-bottom-right-radius: 8px;
    background-color: #e6e9ef;
}

QSpinBox::down-button:hover,
QDoubleSpinBox::down-button:hover {
    background-color: #9ca0b0;
}

QSpinBox:disabled,
QDoubleSpinBox:disabled {
    background-color: #eff1f5;
    color: #9ca0b0;
}

/* ===================================================================
   QTableWidget
   =================================================================== */

QTableWidget {
    background-color: #ccd0da;
    color: #4c4f69;
    border: 1px solid #bcc0cc;
    border-radius: 8px;
    gridline-color: #bcc0cc;
    font-size: 13px;
    selection-background-color: #8839ef;
    selection-color: #eff1f5;
    outline: none;
}

QTableWidget::item {
    padding: 6px 10px;
    border: none;
}

QTableWidget::item:hover {
    background-color: #bcc0cc;
}

QTableWidget::item:selected {
    background-color: #8839ef;
    color: #eff1f5;
}

QTableWidget::item:focus {
    outline: none;
    border: 1px solid #8839ef;
}

/* ===================================================================
   QHeaderView
   =================================================================== */

QHeaderView {
    background-color: #ccd0da;
    border: none;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
}

QHeaderView::section {
    background-color: #ccd0da;
    color: #6c7086;
    padding: 8px 12px;
    border: none;
    border-bottom: 2px solid #bcc0cc;
    font-weight: 600;
    font-size: 12px;
}

QHeaderView::section:hover {
    background-color: #bcc0cc;
    color: #4c4f69;
}

QHeaderView::section:pressed {
    background-color: #bcc0cc;
}

QHeaderView::down-arrow,
QHeaderView::up-arrow {
    width: 8px;
    height: 8px;
    margin-left: 4px;
}

/* ===================================================================
   QListWidget
   =================================================================== */

QListWidget {
    background-color: #ccd0da;
    color: #4c4f69;
    border: 1px solid #bcc0cc;
    border-radius: 8px;
    padding: 4px;
    font-size: 13px;
    outline: none;
}

QListWidget::item {
    padding: 8px 12px;
    border-radius: 6px;
    margin: 2px 4px;
}

QListWidget::item:hover {
    background-color: #bcc0cc;
}

QListWidget::item:selected {
    background-color: #8839ef;
    color: #eff1f5;
}

QListWidget::item:focus {
    outline: none;
}

QListWidget:disabled {
    background-color: #eff1f5;
    color: #9ca0b0;
}

/* ===================================================================
   QTabWidget / QTabBar
   =================================================================== */

QTabWidget {
    background-color: #eff1f5;
}

QTabWidget::pane {
    border: 1px solid #bcc0cc;
    border-radius: 8px;
    background-color: #ccd0da;
    padding: 8px;
    top: -1px;
}

QTabBar {
    background-color: transparent;
}

QTabBar::tab {
    background-color: #ccd0da;
    color: #6c7086;
    border: 1px solid #bcc0cc;
    border-bottom: none;
    padding: 8px 20px;
    margin-right: 2px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    font-size: 13px;
}

QTabBar::tab:hover {
    background-color: #bcc0cc;
    color: #4c4f69;
}

QTabBar::tab:selected {
    background-color: #ccd0da;
    color: #8839ef;
    border-bottom: 2px solid #8839ef;
    font-weight: 600;
}

QTabBar::tab:disabled {
    color: #9ca0b0;
}

QTabBar::close-button {
    border-radius: 4px;
    padding: 2px;
    margin-left: 6px;
}

QTabBar::close-button:hover {
    background-color: #8839ef;
}

/* ===================================================================
   QSplitter
   =================================================================== */

QSplitter::handle {
    background-color: #bcc0cc;
}

QSplitter::handle:horizontal {
    width: 3px;
}

QSplitter::handle:vertical {
    height: 3px;
}

QSplitter::handle:hover {
    background-color: #8839ef;
}

/* ===================================================================
   QScrollBar
   =================================================================== */

QScrollBar:vertical {
    background-color: #eff1f5;
    width: 10px;
    margin: 0;
    border-radius: 5px;
}

QScrollBar::handle:vertical {
    background-color: #bcc0cc;
    min-height: 30px;
    border-radius: 5px;
    margin: 2px;
}

QScrollBar::handle:vertical:hover {
    background-color: #9ca0b0;
}

QScrollBar::handle:vertical:pressed {
    background-color: #8839ef;
}

QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical {
    height: 0;
    background: none;
    border: none;
}

QScrollBar::add-page:vertical,
QScrollBar::sub-page:vertical {
    background: none;
}

QScrollBar:horizontal {
    background-color: #eff1f5;
    height: 10px;
    margin: 0;
    border-radius: 5px;
}

QScrollBar::handle:horizontal {
    background-color: #bcc0cc;
    min-width: 30px;
    border-radius: 5px;
    margin: 2px;
}

QScrollBar::handle:horizontal:hover {
    background-color: #9ca0b0;
}

QScrollBar::handle:horizontal:pressed {
    background-color: #8839ef;
}

QScrollBar::add-line:horizontal,
QScrollBar::sub-line:horizontal {
    width: 0;
    background: none;
    border: none;
}

QScrollBar::add-page:horizontal,
QScrollBar::sub-page:horizontal {
    background: none;
}

/* ===================================================================
   QStatusBar
   =================================================================== */

QStatusBar {
    background-color: #ccd0da;
    color: #6c7086;
    border-top: 1px solid #bcc0cc;
    padding: 4px 10px;
    font-size: 12px;
}

QStatusBar::item {
    border: none;
}

/* ===================================================================
   QProgressBar
   =================================================================== */

QProgressBar {
    background-color: #ccd0da;
    color: #4c4f69;
    border: 1px solid #bcc0cc;
    border-radius: 8px;
    text-align: center;
    font-size: 12px;
    font-weight: 600;
    min-height: 14px;
}

QProgressBar::chunk {
    background-color: #8839ef;
    border-radius: 6px;
    margin: 2px;
}

/* ===================================================================
   QGroupBox
   =================================================================== */

QGroupBox {
    background-color: #eff1f5;
    color: #4c4f69;
    border: 1px solid #bcc0cc;
    border-radius: 10px;
    margin-top: 12px;
    padding: 16px 12px 12px 12px;
    font-weight: 600;
    font-size: 13px;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 4px 12px;
    background-color: #ccd0da;
    border: 1px solid #bcc0cc;
    border-radius: 6px;
    color: #8839ef;
    margin-left: 16px;
}
"""


def get_theme(theme_name: str) -> str:
    """Return the QSS stylesheet for the requested theme.

    Args:
        theme_name: Either ``"dark"`` or ``"light"`` (case-insensitive).

    Returns:
        The full QSS string for the requested theme.

    Raises:
        ValueError: If *theme_name* is not recognised.
    """
    name = theme_name.strip().lower()
    if name == "dark":
        return DARK_THEME
    elif name == "light":
        return LIGHT_THEME
    else:
        raise ValueError(
            f"Unknown theme: {theme_name!r}. "
            f"Expected 'dark' or 'light'."
        )
