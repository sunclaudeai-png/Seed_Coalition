# Tiny_IDE_v1.1.4.py
import sys, os, subprocess, html
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QSplitter,
    QPlainTextEdit, QTextEdit, QPushButton, QLabel,
    QFileDialog, QListWidget, QListWidgetItem, QSizePolicy, QTabWidget
)
from PyQt6.QtGui import QFont, QColor, QPalette, QPainter, QKeySequence
from PyQt6.QtCore import Qt, QRect, QSize

TAB_SIZE = 4  # spaces per tab

def sanitize_clipboard_text(text):
    """Remove HTML entities and convert tabs to spaces."""
    return html.unescape(text).replace('\t', ' ' * TAB_SIZE)

class LineNumberArea(QWidget):
    def __init__(self, editor):
        super().__init__(editor)
        self.editor = editor
        self.setFixedWidth(50)

    def sizeHint(self):
        digits = len(str(max(1, self.editor.blockCount())))
        return QSize(10 + digits * 12, 0)

    def update_width(self):
        self.setFixedWidth(self.sizeHint().width())
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(event.rect(), QColor(30, 30, 30))
        block = self.editor.document().firstBlock()
        top = self.editor.blockBoundingGeometry(block).translated(self.editor.contentOffset()).top()
        bottom = top + self.editor.blockBoundingRect(block).height()
        number = 1

        while block.isValid():
            if block.isVisible():
                painter.setPen(QColor(200, 200, 200))
                rect = QRect(0, int(top), self.width() - 4, int(bottom - top))
                painter.drawText(rect, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, str(number))
                # Optional: highlight class/def lines
                text = block.text().strip()
                if text.startswith(("class ", "def ")):
                    painter.fillRect(rect, QColor(50, 50, 80, 50))
            block = block.next()
            top = bottom
            bottom = top + self.editor.blockBoundingRect(block).height()
            number += 1

class CodeEditor(QPlainTextEdit):
    """Wraps a QPlainTextEdit with line numbers and paste sanitizer."""
    def __init__(self):
        super().__init__()
        self.setFont(QFont("Consolas", 11))
        self.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.setTabStopDistance(TAB_SIZE * self.fontMetrics().horizontalAdvance(' '))
        self.line_number_area = LineNumberArea(self)
        self.blockCountChanged.connect(self.line_number_area.update_width)
        self.updateRequest.connect(self.update_line_area)
        self.verticalScrollBar().valueChanged.connect(self.line_number_area.update)
        self.textChanged.connect(self.line_number_area.update)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.line_number_area.update_width()

    def eventFilter(self, source, event):
        if source is self and event.type() == event.Type.KeyPress:
            if event.matches(QKeySequence.Paste):
                clipboard = QApplication.clipboard()
                text = sanitize_clipboard_text(clipboard.text())
                self.insertPlainText(text)
                return True
        return super().eventFilter(source, event)

    def update_line_area(self, rect, dy):
        if dy:
            self.line_number_area.scroll(0, dy)
        else:
            self.line_number_area.update()
        self.line_number_area.update_width()

class TinyIDE(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("TinyIDE v1.1.4")
        self.resize(1200, 800)
        self.current_folder = os.getcwd()
        self._apply_dark_theme()
        self._init_ui()

    def _apply_dark_theme(self):
        palette = self.palette()
        palette.setColor(QPalette.ColorRole.Window, QColor(25, 25, 25))
        palette.setColor(QPalette.ColorRole.Base, QColor(35, 35, 35))
        palette.setColor(QPalette.ColorRole.Text, QColor(220, 220, 220))
        palette.setColor(QPalette.ColorRole.Button, QColor(50, 50, 50))
        self.setPalette(palette)

    def _init_ui(self):
        layout = QVBoxLayout(self)

        splitter = QSplitter(Qt.Orientation.Vertical)
        layout.addWidget(splitter)

        # --- Top: Tabbed editors ---
        self.tabs = QTabWidget()
        splitter.addWidget(self.tabs)

        # --- Bottom: File list + output ---
        bottom_panel = QWidget()
        bottom_layout = QHBoxLayout(bottom_panel)
        bottom_layout.setContentsMargins(0, 0, 0, 0)

        # File list
        self.file_list = QListWidget()
        self.populate_file_list(self.current_folder)
        self.file_list.itemDoubleClicked.connect(self._on_file_clicked)
        bottom_layout.addWidget(self.file_list, 1)

        # Output
        output_container = QVBoxLayout()
        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.setFont(QFont("Consolas", 10))
        output_container.addWidget(QLabel("Execution Output:"))
        output_container.addWidget(self.output)
        bottom_layout.addLayout(output_container, 2)

        splitter.addWidget(bottom_panel)
        splitter.setStretchFactor(0, 3)

        # --- Buttons ---
        btn_layout = QHBoxLayout()
        self.open_button = QPushButton("Open File")
        self.open_button.clicked.connect(self.open_file)
        self.save_button = QPushButton("Save File")
        self.save_button.clicked.connect(self.save_file)
        self.run_button = QPushButton("Run Code")
        self.run_button.clicked.connect(self.execute_code)
        self.folder_button = QPushButton("Select Folder")
        self.folder_button.clicked.connect(self.select_folder)
        btn_layout.addWidget(self.open_button)
        btn_layout.addWidget(self.save_button)
        btn_layout.addWidget(self.run_button)
        btn_layout.addWidget(self.folder_button)
        layout.addLayout(btn_layout)

        self.setLayout(layout)

    # --- File operations ---
    def populate_file_list(self, folder):
        self.file_list.clear()
        try:
            for f in os.listdir(folder):
                if f.endswith(".py"):
                    self.file_list.addItem(QListWidgetItem(f))
        except Exception as e:
            self.output.setPlainText(f"Error reading folder: {e}")

    def select_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Folder", self.current_folder)
        if folder:
            self.current_folder = folder
            os.chdir(folder)
            self.populate_file_list(folder)

    def _on_file_clicked(self, item):
        path = os.path.join(self.current_folder, item.text())
        self._open_in_tab(path)

    def _open_in_tab(self, path):
        for i in range(self.tabs.count()):
            if self.tabs.tabText(i) == os.path.basename(path):
                self.tabs.setCurrentIndex(i)
                return

        editor = CodeEditor()
        try:
            with open(path, "r", encoding="utf-8") as f:
                editor.setPlainText(f.read())
        except Exception as e:
            self.output.setPlainText(f"Failed to open {path}: {e}")

        self.tabs.addTab(editor, os.path.basename(path))
        self.tabs.setCurrentWidget(editor)

    def open_file(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open Python File", self.current_folder, "Python Files (*.py);;All Files (*)")
        if path:
            self._open_in_tab(path)

    def save_file(self):
        editor = self.tabs.currentWidget()
        if editor:
            current_tab = self.tabs.tabText(self.tabs.currentIndex())
            path = os.path.join(self.current_folder, current_tab)
            try:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(editor.toPlainText())
                self.output.setPlainText(f"Saved: {path}")
            except Exception as e:
                self.output.setPlainText(f"Failed to save {path}: {e}")

    def execute_code(self):
        editor = self.tabs.currentWidget()
        if not editor:
            return
        code = editor.toPlainText()
        try:
            process = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=10)
            self.output.setPlainText(process.stdout + process.stderr)
        except Exception as e:
            self.output.setPlainText(f"Execution error: {e}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TinyIDE()
    window.show()
    sys.exit(app.exec())
