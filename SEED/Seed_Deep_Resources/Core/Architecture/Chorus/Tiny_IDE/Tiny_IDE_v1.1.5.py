# Tiny_IDE_v1.1.5.py
import sys, os, subprocess, html
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QSplitter,
    QPlainTextEdit, QTextEdit, QPushButton, QLabel,
    QFileDialog, QListWidget, QListWidgetItem, QSizePolicy, QTabWidget
)
from PyQt6.QtGui import QFont, QColor, QPalette, QPainter, QTextCharFormat, QSyntaxHighlighter
from PyQt6.QtCore import Qt, QRect, QSize, QRegularExpression  # Changed from QRegExp to QRegularExpression

TAB_SIZE = 4

def sanitize_clipboard_text(text):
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
                rect = QRect(0, int(top), self.width()-4, int(bottom-top))
                painter.drawText(rect, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, str(number))
                text = block.text().strip()
                if text.startswith(("class ", "def ")):
                    painter.fillRect(rect, QColor(50,50,80,50))
            block = block.next()
            top = bottom
            bottom = top + self.editor.blockBoundingRect(block).height()
            number += 1

class PythonHighlighter(QSyntaxHighlighter):
    """Basic Python syntax highlighter"""
    keywords = [
        'def', 'class', 'if', 'else', 'elif', 'while', 'for', 'try',
        'except', 'finally', 'import', 'from', 'as', 'with', 'return',
        'yield', 'lambda', 'pass', 'break', 'continue', 'global', 'nonlocal'
    ]
    builtin_types = [
        'int', 'str', 'float', 'bool', 'list', 'dict', 'set', 'tuple'
    ]

    def __init__(self, document):
        super().__init__(document)
        self.rules = []

        keyword_format = QTextCharFormat()
        keyword_format.setForeground(QColor("orange"))
        keyword_format.setFontWeight(QFont.Weight.Bold)

        for kw in self.keywords:
            # Using QRegularExpression instead of QRegExp
            self.rules.append((QRegularExpression(r'\b' + kw + r'\b'), keyword_format))

        builtin_format = QTextCharFormat()
        builtin_format.setForeground(QColor("lightblue"))
        for b in self.builtin_types:
            self.rules.append((QRegularExpression(r'\b' + b + r'\b'), builtin_format))

        string_format = QTextCharFormat()
        string_format.setForeground(QColor("green"))
        self.rules.append((QRegularExpression(r'"[^"]*"'), string_format))
        self.rules.append((QRegularExpression(r"'[^']*'"), string_format))

        comment_format = QTextCharFormat()
        comment_format.setForeground(QColor("gray"))
        self.rules.append((QRegularExpression(r'#.*'), comment_format))

    def highlightBlock(self, text):
        for pattern, fmt in self.rules:
            # Using QRegularExpression matching
            matches = pattern.globalMatch(text)
            while matches.hasNext():
                match = matches.next()
                start, length = match.capturedStart(), match.capturedLength()
                self.setFormat(start, length, fmt)

class CodeEditor(QWidget):
    def __init__(self):
        super().__init__()
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0,0,0,0)

        self.editor = QPlainTextEdit()
        self.editor.setFont(QFont("Consolas", 11))
        self.editor.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.editor.setTabStopDistance(TAB_SIZE * self.editor.fontMetrics().horizontalAdvance(' '))

        self.line_number_area = LineNumberArea(self.editor)
        layout.addWidget(self.line_number_area)
        layout.addWidget(self.editor)

        self.highlighter = PythonHighlighter(self.editor.document())

        self.editor.blockCountChanged.connect(self.line_number_area.update_width)
        self.editor.updateRequest.connect(self.update_line_area)
        self.editor.verticalScrollBar().valueChanged.connect(self.line_number_area.update)
        self.editor.textChanged.connect(self.line_number_area.update)

    def update_line_area(self, rect, dy):
        if dy:
            self.line_number_area.scroll(0, dy)
        else:
            self.line_number_area.update()
        self.line_number_area.update_width()

    def toPlainText(self):
        return self.editor.toPlainText()

    def setPlainText(self, text):
        self.editor.setPlainText(text)

class TinyIDE(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("TinyIDE v1.1.5")
        self.resize(1300, 850)
        self.current_folder = os.getcwd()
        self._apply_dark_theme()
        self._init_ui()

    def _apply_dark_theme(self):
        palette = self.palette()
        palette.setColor(QPalette.ColorRole.Window, QColor(25,25,25))
        palette.setColor(QPalette.ColorRole.Base, QColor(35,35,35))
        palette.setColor(QPalette.ColorRole.Text, QColor(220,220,220))
        palette.setColor(QPalette.ColorRole.Button, QColor(50,50,50))
        self.setPalette(palette)

    def _init_ui(self):
        layout = QVBoxLayout(self)
        splitter = QSplitter(Qt.Orientation.Vertical)
        layout.addWidget(splitter)

        # --- Top: Tabbed editors ---
        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        splitter.addWidget(self.tabs)

        # --- Bottom: File list + output ---
        bottom_panel = QWidget()
        bottom_layout = QHBoxLayout(bottom_panel)
        bottom_layout.setContentsMargins(0,0,0,0)

        self.file_list = QListWidget()
        self.populate_file_list(self.current_folder)
        self.file_list.itemDoubleClicked.connect(self._on_file_clicked)
        bottom_layout.addWidget(self.file_list, 1)

        output_layout = QVBoxLayout()
        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.setFont(QFont("Consolas",10))
        output_layout.addWidget(QLabel("Execution / Lint Output:"))
        output_layout.addWidget(self.output)
        bottom_layout.addLayout(output_layout, 2)

        splitter.addWidget(bottom_panel)
        splitter.setStretchFactor(0,3)

        # --- Buttons ---
        btn_layout = QHBoxLayout()
        self.open_button = QPushButton("Open File")
        self.open_button.clicked.connect(self.open_file)
        self.save_button = QPushButton("Save File")
        self.save_button.clicked.connect(self.save_file)
        self.run_button = QPushButton("Run Code")
        self.run_button.clicked.connect(self.execute_code)
        self.lint_button = QPushButton("Lint Code")
        self.lint_button.clicked.connect(self.lint_code)
        self.folder_button = QPushButton("Select Folder")
        self.folder_button.clicked.connect(self.select_folder)
        btn_layout.addWidget(self.open_button)
        btn_layout.addWidget(self.save_button)
        btn_layout.addWidget(self.run_button)
        btn_layout.addWidget(self.lint_button)
        btn_layout.addWidget(self.folder_button)
        layout.addLayout(btn_layout)
        self.setLayout(layout)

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

        editor_widget = CodeEditor()
        try:
            with open(path, "r", encoding="utf-8") as f:
                editor_widget.setPlainText(f.read())
        except Exception as e:
            self.output.setPlainText(f"Failed to open {path}: {e}")

        self.tabs.addTab(editor_widget, os.path.basename(path))
        self.tabs.setCurrentWidget(editor_widget)

    def close_tab(self, index):
        self.tabs.removeTab(index)

    def open_file(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open Python File", self.current_folder, "Python Files (*.py);;All Files (*)")
        if path:
            self._open_in_tab(path)

    def save_file(self):
        editor_widget = self.tabs.currentWidget()
        if editor_widget:
            current_tab = self.tabs.tabText(self.tabs.currentIndex())
            path = os.path.join(self.current_folder, current_tab)
            try:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(editor_widget.toPlainText())
                self.output.setPlainText(f"Saved: {path}")
            except Exception as e:
                self.output.setPlainText(f"Failed to save {path}: {e}")

    def execute_code(self):
        editor_widget = self.tabs.currentWidget()
        if not editor_widget: return
        code = editor_widget.toPlainText()
        try:
            process = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=10)
            self.output.setPlainText(process.stdout + process.stderr)
        except Exception as e:
            self.output.setPlainText(f"Execution error: {e}")

    def lint_code(self):
        """Run pylint on current editor content (requires pylint installed)"""
        editor_widget = self.tabs.currentWidget()
        if not editor_widget: return
        code = editor_widget.toPlainText()
        import tempfile
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as tmp:
            tmp.write(code)
            tmp_path = tmp.name
        try:
            process = subprocess.run(['pylint', tmp_path], capture_output=True, text=True, timeout=15)
            self.output.setPlainText(process.stdout + process.stderr)
        except Exception as e:
            self.output.setPlainText(f"Pylint error: {e}")
        finally:
            os.remove(tmp_path)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TinyIDE()
    window.show()
    sys.exit(app.exec())
