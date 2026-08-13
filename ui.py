import os
from pathlib import Path
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QFileDialog, QLineEdit,
    QTableWidget, QTableWidgetItem, QHeaderView,
    QProgressBar, QMessageBox, QAbstractItemView,
    QFrame, QSizePolicy, QStatusBar, QApplication
)
from PyQt5.QtCore import (
    Qt, QThread, pyqtSignal, QMimeData, QUrl,
    QPropertyAnimation, QEasingCurve, QSize
)
from PyQt5.QtGui import (
    QColor, QPalette, QFont, QDragEnterEvent,
    QDropEvent, QIcon, QPainter, QBrush, QPen, QLinearGradient
)
from converter import convert_file


# ── Palette ──────────────────────────────────────────────────────────────────
BG_DARK   = "#0f1117"
BG_PANEL  = "#181c27"
BG_CARD   = "#1e2236"
ACCENT    = "#4f8ef7"
ACCENT2   = "#7c5ff5"
SUCCESS   = "#34d399"
WARNING   = "#fbbf24"
DANGER    = "#f87171"
TEXT_PRI  = "#e8ecf4"
TEXT_SEC  = "#7a83a0"
BORDER    = "#2a2f45"


STYLESHEET = f"""
QMainWindow, QWidget {{
    background-color: {BG_DARK};
    color: {TEXT_PRI};
    font-family: 'Segoe UI', 'Consolas', monospace;
    font-size: 13px;
}}

QLabel {{
    color: {TEXT_PRI};
    background: transparent;
}}

QLabel#subtitle {{
    color: {TEXT_SEC};
    font-size: 12px;
}}

QLabel#section {{
    color: {TEXT_SEC};
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 1.5px;
    text-transform: uppercase;
}}

QPushButton {{
    background-color: {BG_CARD};
    color: {TEXT_PRI};
    border: 1px solid {BORDER};
    border-radius: 8px;
    padding: 8px 18px;
    font-size: 13px;
    font-weight: 500;
}}

QPushButton:hover {{
    background-color: #252a3f;
    border-color: {ACCENT};
    color: {ACCENT};
}}

QPushButton:pressed {{
    background-color: #1a1f30;
}}

QPushButton#btn_primary {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 {ACCENT}, stop:1 {ACCENT2});
    color: white;
    border: none;
    border-radius: 10px;
    padding: 12px 32px;
    font-size: 14px;
    font-weight: 700;
    letter-spacing: 0.5px;
}}

QPushButton#btn_primary:hover {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #6ba3ff, stop:1 #9478f7);
    color: white;
    border: none;
}}

QPushButton#btn_primary:pressed {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #3a7ae8, stop:1 #6a4fe0);
}}

QPushButton#btn_primary:disabled {{
    background: {BORDER};
    color: {TEXT_SEC};
}}

QPushButton#btn_danger:hover {{
    border-color: {DANGER};
    color: {DANGER};
}}

QLineEdit {{
    background-color: {BG_CARD};
    color: {TEXT_PRI};
    border: 1px solid {BORDER};
    border-radius: 8px;
    padding: 8px 12px;
    font-size: 13px;
    selection-background-color: {ACCENT};
}}

QLineEdit:focus {{
    border-color: {ACCENT};
    outline: none;
}}

QLineEdit::placeholder {{
    color: {TEXT_SEC};
}}

QTableWidget {{
    background-color: {BG_PANEL};
    color: {TEXT_PRI};
    border: 1px solid {BORDER};
    border-radius: 10px;
    gridline-color: {BORDER};
    selection-background-color: #252a3f;
    outline: none;
}}

QTableWidget::item {{
    padding: 8px 12px;
    border-bottom: 1px solid {BORDER};
}}

QTableWidget::item:selected {{
    background-color: #252a3f;
    color: {ACCENT};
}}

QHeaderView::section {{
    background-color: {BG_CARD};
    color: {TEXT_SEC};
    padding: 8px 12px;
    border: none;
    border-bottom: 1px solid {BORDER};
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 1px;
    text-transform: uppercase;
}}

QScrollBar:vertical {{
    background: {BG_PANEL};
    width: 8px;
    border-radius: 4px;
}}

QScrollBar::handle:vertical {{
    background: {BORDER};
    border-radius: 4px;
    min-height: 30px;
}}

QScrollBar::handle:vertical:hover {{
    background: {ACCENT};
}}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}

QScrollBar:horizontal {{
    background: {BG_PANEL};
    height: 8px;
    border-radius: 4px;
}}

QScrollBar::handle:horizontal {{
    background: {BORDER};
    border-radius: 4px;
}}

QProgressBar {{
    background-color: {BG_CARD};
    border: none;
    border-radius: 6px;
    height: 8px;
    text-align: center;
    color: transparent;
}}

QProgressBar::chunk {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 {ACCENT}, stop:1 {ACCENT2});
    border-radius: 6px;
}}

QStatusBar {{
    background-color: {BG_PANEL};
    color: {TEXT_SEC};
    border-top: 1px solid {BORDER};
    font-size: 12px;
    padding: 0 12px;
}}

QFrame#separator {{
    background-color: {BORDER};
    max-height: 1px;
}}

QFrame#drop_zone {{
    background-color: {BG_PANEL};
    border: 2px dashed {BORDER};
    border-radius: 12px;
}}

QFrame#drop_zone[drag=true] {{
    border-color: {ACCENT};
    background-color: #1a2035;
}}
"""


# ── Worker Thread ─────────────────────────────────────────────────────────────
class ConversionWorker(QThread):
    progress     = pyqtSignal(int, int)          # current, total
    file_done    = pyqtSignal(int, bool, str)    # row, success, message
    all_done     = pyqtSignal()

    def __init__(self, tasks):
        super().__init__()
        # tasks: list of (row_index, input_path, output_path)
        self.tasks = tasks
        self._abort = False

    def abort(self):
        self._abort = True

    def run(self):
        total = len(self.tasks)
        for i, (row, inp, out) in enumerate(self.tasks):
            if self._abort:
                break
            self.progress.emit(i, total)
            ok, msg = convert_file(inp, out)
            self.file_done.emit(row, ok, msg)
        self.progress.emit(total, total)
        self.all_done.emit()


# ── Drop Zone ─────────────────────────────────────────────────────────────────
class DropZone(QFrame):
    files_dropped = pyqtSignal(list)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("drop_zone")
        self.setAcceptDrops(True)
        self.setMinimumHeight(90)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(4)

        icon = QLabel("⬆")
        icon.setAlignment(Qt.AlignCenter)
        icon.setStyleSheet(f"font-size: 28px; color: {TEXT_SEC}; background: transparent;")

        label = QLabel("Drop .docx or .pdf files here")
        label.setAlignment(Qt.AlignCenter)
        label.setStyleSheet(f"color: {TEXT_SEC}; font-size: 13px; background: transparent;")

        sub = QLabel("or use the Add Files button below")
        sub.setAlignment(Qt.AlignCenter)
        sub.setObjectName("subtitle")

        layout.addWidget(icon)
        layout.addWidget(label)
        layout.addWidget(sub)

    def dragEnterEvent(self, e: QDragEnterEvent):
        if e.mimeData().hasUrls():
            urls = e.mimeData().urls()
            valid = any(
                u.toLocalFile().lower().endswith((".docx", ".pdf")) for u in urls
            )
            if valid:
                e.acceptProposedAction()
                self.setProperty("drag", True)
                self.setStyleSheet(
                    f"QFrame#drop_zone {{ border: 2px dashed {ACCENT}; border-radius: 12px; background-color: #1a2035; }}"
                )

    def dragLeaveEvent(self, e):
        self.setProperty("drag", False)
        self.setStyleSheet("")

    def dropEvent(self, e: QDropEvent):
        self.setProperty("drag", False)
        self.setStyleSheet("")
        paths = []
        for url in e.mimeData().urls():
            p = url.toLocalFile()
            if p.lower().endswith((".docx", ".pdf")):
                paths.append(p)
        if paths:
            self.files_dropped.emit(paths)


# ── Main Window ───────────────────────────────────────────────────────────────
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DocToMD — Document to Markdown Converter")
        self.setMinimumSize(900, 680)
        self.resize(1050, 750)
        self.setStyleSheet(STYLESHEET)

        self._worker = None
        self._file_data = []   # list of {"input": path, "output_name": stem}

        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Header ────────────────────────────────────────────────────────────
        header = QWidget()
        header.setStyleSheet(f"background-color: {BG_PANEL}; border-bottom: 1px solid {BORDER};")
        header.setFixedHeight(70)
        hl = QHBoxLayout(header)
        hl.setContentsMargins(28, 0, 28, 0)

        title_lbl = QLabel("DocToMD")
        title_lbl.setStyleSheet(
            f"font-size: 22px; font-weight: 800; color: {TEXT_PRI}; "
            f"letter-spacing: -0.5px; background: transparent;"
        )

        badge = QLabel("PANDOC POWERED")
        badge.setStyleSheet(
            f"font-size: 9px; font-weight: 700; color: {ACCENT}; "
            f"background: transparent; letter-spacing: 2px; padding-top: 4px;"
        )

        title_col = QVBoxLayout()
        title_col.setSpacing(0)
        title_col.addWidget(title_lbl)
        title_col.addWidget(badge)

        hl.addLayout(title_col)
        hl.addStretch()

        version_lbl = QLabel("v1.0")
        version_lbl.setStyleSheet(f"color: {TEXT_SEC}; font-size: 11px; background: transparent;")
        hl.addWidget(version_lbl)

        root.addWidget(header)

        # ── Body ──────────────────────────────────────────────────────────────
        body = QWidget()
        body_layout = QVBoxLayout(body)
        body_layout.setContentsMargins(28, 22, 28, 16)
        body_layout.setSpacing(16)
        root.addWidget(body, 1)

        # Drop zone
        self.drop_zone = DropZone()
        self.drop_zone.files_dropped.connect(self.add_files_from_paths)
        body_layout.addWidget(self.drop_zone)

        # Action buttons row
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        self.btn_add = QPushButton("＋  Add Files")
        self.btn_add.setFixedHeight(38)
        self.btn_add.clicked.connect(self.browse_files)

        self.btn_remove = QPushButton("✕  Remove Selected")
        self.btn_remove.setObjectName("btn_danger")
        self.btn_remove.setFixedHeight(38)
        self.btn_remove.clicked.connect(self.remove_selected)

        self.btn_clear = QPushButton("⊘  Clear All")
        self.btn_clear.setFixedHeight(38)
        self.btn_clear.clicked.connect(self.clear_all)

        btn_row.addWidget(self.btn_add)
        btn_row.addWidget(self.btn_remove)
        btn_row.addWidget(self.btn_clear)
        btn_row.addStretch()

        lbl_count = QLabel("FILES")
        lbl_count.setObjectName("section")
        lbl_count.setAlignment(Qt.AlignVCenter)
        self.lbl_count = lbl_count
        btn_row.addWidget(lbl_count)

        body_layout.addLayout(btn_row)

        # File table
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["FILE NAME", "TYPE", "OUTPUT NAME", "STATUS"])
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.DoubleClicked | QAbstractItemView.SelectedClicked)
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(False)
        self.table.setAlternatingRowColors(False)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Fixed)
        self.table.setColumnWidth(1, 70)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Fixed)
        self.table.setColumnWidth(3, 110)
        self.table.setMinimumHeight(220)
        self.table.itemChanged.connect(self._on_item_changed)
        body_layout.addWidget(self.table, 1)

        # Separator
        sep = QFrame()
        sep.setObjectName("separator")
        sep.setFrameShape(QFrame.HLine)
        body_layout.addWidget(sep)

        # Save location
        save_label = QLabel("SAVE LOCATION")
        save_label.setObjectName("section")
        body_layout.addWidget(save_label)

        save_row = QHBoxLayout()
        save_row.setSpacing(10)

        self.save_path_edit = QLineEdit()
        self.save_path_edit.setPlaceholderText("Default: same folder as source file  (leave blank)")
        self.save_path_edit.setFixedHeight(38)

        self.btn_browse_save = QPushButton("Browse…")
        self.btn_browse_save.setFixedHeight(38)
        self.btn_browse_save.setFixedWidth(100)
        self.btn_browse_save.clicked.connect(self.browse_save)

        save_row.addWidget(self.save_path_edit, 1)
        save_row.addWidget(self.btn_browse_save)
        body_layout.addLayout(save_row)

        # Convert + progress row
        convert_row = QHBoxLayout()
        convert_row.setSpacing(14)

        self.btn_convert = QPushButton("Convert to Markdown")
        self.btn_convert.setObjectName("btn_primary")
        self.btn_convert.setFixedHeight(48)
        self.btn_convert.setFixedWidth(220)
        self.btn_convert.clicked.connect(self.start_conversion)

        self.progress_bar = QProgressBar()
        self.progress_bar.setFixedHeight(8)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(False)

        prog_col = QVBoxLayout()
        prog_col.setSpacing(6)
        self.lbl_progress = QLabel("Ready")
        self.lbl_progress.setObjectName("subtitle")
        prog_col.addWidget(self.lbl_progress)
        prog_col.addWidget(self.progress_bar)

        convert_row.addWidget(self.btn_convert)
        convert_row.addLayout(prog_col, 1)
        body_layout.addLayout(convert_row)

        # Status bar
        self.status_bar = QStatusBar()
        self.status_bar.showMessage("No files added. Use 'Add Files' or drag & drop to get started.")
        self.setStatusBar(self.status_bar)

        self._update_count()

    # ── File management ───────────────────────────────────────────────────────
    def browse_files(self):
        paths, _ = QFileDialog.getOpenFileNames(
            self, "Select Files", "",
            "Supported Files (*.docx *.pdf);;Word Documents (*.docx);;PDF Files (*.pdf)"
        )
        if paths:
            self.add_files_from_paths(paths)

    def browse_save(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Output Folder", "")
        if folder:
            self.save_path_edit.setText(folder)

    def add_files_from_paths(self, paths):
        existing = {d["input"] for d in self._file_data}
        added = 0
        for p in paths:
            if p not in existing:
                stem = Path(p).stem
                self._file_data.append({
                    "input": p,
                    "output_name": stem,
                    "status": "Pending"
                })
                added += 1
        if added:
            self._refresh_table()
            self.status_bar.showMessage(f"Added {added} file(s). Total: {len(self._file_data)}")

    def remove_selected(self):
        rows = sorted(
            set(idx.row() for idx in self.table.selectedIndexes()),
            reverse=True
        )
        for r in rows:
            del self._file_data[r]
        self._refresh_table()
        self._update_count()
        self.status_bar.showMessage(f"Removed {len(rows)} file(s).")

    def clear_all(self):
        self._file_data.clear()
        self._refresh_table()
        self.status_bar.showMessage("File list cleared.")

    def _refresh_table(self):
        self.table.itemChanged.disconnect(self._on_item_changed)
        self.table.setRowCount(0)
        for i, d in enumerate(self._file_data):
            self.table.insertRow(i)

            name_item = QTableWidgetItem(Path(d["input"]).name)
            name_item.setFlags(name_item.flags() & ~Qt.ItemIsEditable)
            name_item.setToolTip(d["input"])
            self.table.setItem(i, 0, name_item)

            ext = Path(d["input"]).suffix.upper().lstrip(".")
            ext_item = QTableWidgetItem(ext)
            ext_item.setFlags(ext_item.flags() & ~Qt.ItemIsEditable)
            ext_item.setTextAlignment(Qt.AlignCenter)
            ext_color = QColor("#4f8ef7") if ext == "DOCX" else QColor("#f5a623")
            ext_item.setForeground(ext_color)
            self.table.setItem(i, 1, ext_item)

            out_item = QTableWidgetItem(d["output_name"])
            out_item.setToolTip("Double-click to edit output filename (without extension)")
            self.table.setItem(i, 2, out_item)

            status_item = QTableWidgetItem(d["status"])
            status_item.setFlags(status_item.flags() & ~Qt.ItemIsEditable)
            status_item.setTextAlignment(Qt.AlignCenter)
            self._apply_status_color(status_item, d["status"])
            self.table.setItem(i, 3, status_item)

        self.table.itemChanged.connect(self._on_item_changed)
        self._update_count()

    def _apply_status_color(self, item: QTableWidgetItem, status: str):
        colors = {
            "Pending":    TEXT_SEC,
            "Processing": WARNING,
            "Done":       SUCCESS,
            "Failed":     DANGER,
        }
        item.setForeground(QColor(colors.get(status, TEXT_PRI)))

    def _on_item_changed(self, item: QTableWidgetItem):
        if item.column() == 2:
            row = item.row()
            if 0 <= row < len(self._file_data):
                new_name = item.text().strip()
                if not new_name:
                    new_name = Path(self._file_data[row]["input"]).stem
                    item.setText(new_name)
                self._file_data[row]["output_name"] = new_name

    def _update_count(self):
        n = len(self._file_data)
        self.lbl_count.setText(f"FILES  ·  {n}")

    # ── Conversion ────────────────────────────────────────────────────────────
    def start_conversion(self):
        if not self._file_data:
            QMessageBox.warning(self, "No Files", "Please add at least one file to convert.")
            return

        save_folder = self.save_path_edit.text().strip()

        tasks = []
        for i, d in enumerate(self._file_data):
            out_dir = save_folder if save_folder else str(Path(d["input"]).parent)
            out_path = os.path.join(out_dir, d["output_name"] + ".md")
            tasks.append((i, d["input"], out_path))
            d["status"] = "Pending"

        self._refresh_table()
        self.progress_bar.setValue(0)
        self.progress_bar.setMaximum(len(tasks))
        self.btn_convert.setEnabled(False)
        self.btn_add.setEnabled(False)

        self._worker = ConversionWorker(tasks)
        self._worker.progress.connect(self._on_progress)
        self._worker.file_done.connect(self._on_file_done)
        self._worker.all_done.connect(self._on_all_done)
        self._worker.start()

    def _on_progress(self, current, total):
        self.progress_bar.setValue(current)
        if current < len(self._file_data):
            self._file_data[current]["status"] = "Processing"
            self._refresh_table()
        self.lbl_progress.setText(f"Converting {current + 1} of {total}…" if current < total else "Finishing…")

    def _on_file_done(self, row, success, message):
        self._file_data[row]["status"] = "Done" if success else "Failed"
        self._file_data[row]["message"] = message
        self._refresh_table()
        self.status_bar.showMessage(message)

    def _on_all_done(self):
        self.btn_convert.setEnabled(True)
        self.btn_add.setEnabled(True)
        self.progress_bar.setValue(self.progress_bar.maximum())

        done_count   = sum(1 for d in self._file_data if d["status"] == "Done")
        failed_items = [d for d in self._file_data if d["status"] == "Failed"]

        summary = "Conversion complete — " + str(done_count) + " succeeded"
        if failed_items:
            summary += ", " + str(len(failed_items)) + " failed"
        self.lbl_progress.setText(summary)
        self.status_bar.showMessage(summary)

        if failed_items:
            details = []
            for d in failed_items:
                fname = Path(d["input"]).name
                msg   = d.get("message", "Unknown error")
                details.append("• " + fname + "\n  " + msg)
            full_msg = "\n\n".join(details)
            QMessageBox.critical(
                self,
                "Conversion Failed",
                str(len(failed_items)) + " file(s) failed:\n\n" + full_msg
            )
        else:
            QMessageBox.information(
                self,
                "All Done!",
                "Successfully converted " + str(done_count) + " file(s) to Markdown. ✓"
            )
