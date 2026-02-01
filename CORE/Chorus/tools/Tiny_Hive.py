#!/usr/bin/env python3
"""
Tiny_Hive.py - Merged Chorus IDE with Ollama AI Integration
Combines TinyIDE's AI capabilities with HiveIDE's Chorus compilation
"""

import sys, os, subprocess, html, logging, json, time
from pathlib import Path
from typing import List
import requests

from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QSplitter,
    QPlainTextEdit, QTextEdit, QPushButton, QLabel,
    QFileDialog, QListWidget, QListWidgetItem, QSizePolicy, QTabWidget, QComboBox, QMenu
)
from PyQt6.QtGui import QFont, QColor, QPalette, QPainter, QTextCharFormat, QSyntaxHighlighter, QAction
from PyQt6.QtCore import Qt, QRect, QSize, QRegularExpression, QSettings

LOG = logging.getLogger("OllamaClient")

class OllamaClient:
    def __init__(self, url: str = "http://127.0.0.1:11434", default_model: str = "codegemma:2b", connect_retries: int = 2, retry_delay: float = 1.0):
        """Lightweight Ollama HTTP client with safe initialization."""
        self.url = url.rstrip('/')
        self.model = default_model
        self.available = False

        for attempt in range(connect_retries + 1):
            try:
                LOG.debug("Attempting to contact Ollama server (%s), attempt %d", self.url, attempt + 1)
                models = self.get_models(timeout=5)
                if models:
                    self.available = True
                    if self.model not in models:
                        self.model = models[0]
                    LOG.info("Ollama available, %d models found. Using model: %s", len(models), self.model)
                else:
                    self.available = True
                break
            except Exception as e:
                LOG.warning("Ollama connection attempt %d failed: %s", attempt + 1, e)
                time.sleep(retry_delay)

        if not self.available:
            LOG.error("Ollama client unavailable at %s; falling back to defaults", self.url)

    def query(self, prompt: str, timeout: float = 60.0) -> str:
        """Send a chat request to Ollama."""
        if not self.available:
            return "Error: Ollama service unavailable (fallback)."

        try:
            resp = requests.post(f"{self.url}/api/chat", json={
                "model": self.model,
                "messages": [{"role": "user", "content": prompt}],
                "stream": False
            }, timeout=timeout)
            resp.raise_for_status()
            data = resp.json()
            return data.get("message", {}).get("content", "")
        except Exception as e:
            LOG.exception("Ollama query failed: %s", e)
            return f"Error: Ollama query failed: {e}"

    def get_models(self, timeout: float = 10.0) -> List[str]:
        """Return a list of available model names."""
        try:
            resp = requests.get(f"{self.url}/api/tags", timeout=timeout)
            resp.raise_for_status()
            payload = resp.json()
            models = []
            if isinstance(payload, dict):
                for item in payload.get('models', []):
                    name = item.get('name') if isinstance(item, dict) else None
                    if name:
                        models.append(name)
            return models
        except Exception:
            return []

    def set_model(self, model: str):
        self.model = model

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
                if text.startswith(("....voice ", "....cell ")):
                    painter.fillRect(rect, QColor(50,50,80,50))
            block = block.next()
            top = bottom
            bottom = top + self.editor.blockBoundingRect(block).height()
            number += 1

class ChorusHighlighter(QSyntaxHighlighter):
    """Chorus language syntax highlighter"""
    keywords = [
        'voice', 'cell', 'hum', 'echo', 'weave', 'version', 'author', 'temperament'
    ]

    def __init__(self, document):
        super().__init__(document)
        self.rules = []

        # Chorus keywords
        keyword_format = QTextCharFormat()
        keyword_format.setForeground(QColor("#ff79c6"))  # Pink
        keyword_format.setFontWeight(QFont.Weight.Bold)
        for kw in self.keywords:
            self.rules.append((QRegularExpression(r'\b' + kw + r'\b'), keyword_format))

        # Four-dot prefix
        prefix_format = QTextCharFormat()
        prefix_format.setForeground(QColor("#50fa7b"))  # Green
        self.rules.append((QRegularExpression(r'^\.{4,}'), prefix_format))

        # Strings
        string_format = QTextCharFormat()
        string_format.setForeground(QColor("#f1fa8c"))  # Yellow
        self.rules.append((QRegularExpression(r'"[^"]*"'), string_format))

        # Comments
        comment_format = QTextCharFormat()
        comment_format.setForeground(QColor("#6272a4"))  # Gray
        self.rules.append((QRegularExpression(r'//.*'), comment_format))

    def highlightBlock(self, text):
        for pattern, fmt in self.rules:
            matches = pattern.globalMatch(text)
            while matches.hasNext():
                match = matches.next()
                start, length = match.capturedStart(), match.capturedLength()
                self.setFormat(start, length, fmt)

class CodeEditor(QWidget):
    def __init__(self, file_type="chorus"):
        super().__init__()
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0,0,0,0)

        self.editor = QPlainTextEdit()
        self.editor.setFont(QFont("Consolas", 11))
        self.editor.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.editor.setTabStopDistance(4 * self.editor.fontMetrics().horizontalAdvance(' '))

        self.line_number_area = LineNumberArea(self.editor)
        layout.addWidget(self.line_number_area)
        layout.addWidget(self.editor)

        # Set appropriate highlighter
        if file_type == "chorus":
            self.highlighter = ChorusHighlighter(self.editor.document())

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

class TinyHive(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Tiny Hive - Chorus IDE with AI")
        self.resize(1600, 1000)
        self.current_folder = Path(__file__).parent.parent
        self.chorus_root = self.current_folder
        self.ollama_client = OllamaClient()
        self.settings = QSettings("TinyHive", "v1.0")
        self._apply_dark_theme()
        self._init_ui()
        self._load_settings()

    def _apply_dark_theme(self):
        palette = self.palette()
        palette.setColor(QPalette.ColorRole.Window, QColor(25,25,25))
        palette.setColor(QPalette.ColorRole.Base, QColor(35,35,35))
        palette.setColor(QPalette.ColorRole.Text, QColor(220,220,220))
        palette.setColor(QPalette.ColorRole.Button, QColor(50,50,50))
        self.setPalette(palette)

    def _init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(5)

        # Top bar
        top_bar = QHBoxLayout()
        
        self.menu_button = QPushButton("Menu")
        self.menu_button.setFixedWidth(100)
        self._create_menu()
        top_bar.addWidget(self.menu_button)
        
        top_bar.addStretch()
        
        # Chorus compilation buttons
        self.parse_button = QPushButton("Parse AST")
        self.parse_button.clicked.connect(self.parse_ast)
        top_bar.addWidget(self.parse_button)
        
        self.emit_button = QPushButton("Emit C")
        self.emit_button.clicked.connect(self.emit_c)
        top_bar.addWidget(self.emit_button)
        
        self.compile_button = QPushButton("Compile")
        self.compile_button.clicked.connect(self.compile_chorus)
        top_bar.addWidget(self.compile_button)
        
        self.run_button = QPushButton("Run")
        self.run_button.clicked.connect(self.run_program)
        top_bar.addWidget(self.run_button)
        
        self.self_compile_button = QPushButton("Self-Compile")
        self.self_compile_button.clicked.connect(self.compile_hive_ide)
        top_bar.addWidget(self.self_compile_button)
        
        main_layout.addLayout(top_bar)

        # Main vertical splitter
        self.main_vertical_splitter = QSplitter(Qt.Orientation.Vertical)
        
        # Horizontal splitter for main content
        self.horizontal_splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Left panel - File Explorer
        left_panel = QWidget()
        left_panel.setMinimumWidth(200)
        left_panel.setMaximumWidth(400)
        left_layout = QVBoxLayout(left_panel)
        
        left_layout.addWidget(QLabel("Chorus Files:"))
        
        self.file_list = QListWidget()
        self.populate_file_list()
        self.file_list.itemDoubleClicked.connect(self._on_file_clicked)
        left_layout.addWidget(self.file_list)
        
        btn_layout = QHBoxLayout()
        self.save_button = QPushButton("Save")
        self.save_button.clicked.connect(self.save_file)
        self.folder_button = QPushButton("Folder")
        self.folder_button.clicked.connect(self.select_folder)
        btn_layout.addWidget(self.save_button)
        btn_layout.addWidget(self.folder_button)
        left_layout.addLayout(btn_layout)
        self.horizontal_splitter.addWidget(left_panel)

        # Middle panel - Code Editor
        editor_container = QWidget()
        editor_container.setMinimumWidth(600)
        editor_layout = QVBoxLayout(editor_container)
        editor_layout.setContentsMargins(0, 0, 0, 0)
        
        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        editor_layout.addWidget(self.tabs)
        
        self.horizontal_splitter.addWidget(editor_container)

        # Right panel - AI Assistant
        self.ai_panel = QWidget()
        self.ai_panel.setMinimumWidth(300)
        self.ai_panel.setMaximumWidth(500)
        ai_layout = QVBoxLayout(self.ai_panel)
        
        # AI header
        ai_header = QHBoxLayout()
        ai_header.addWidget(QLabel("AI Assistant:"))
        
        self.model_selector = QComboBox()
        self.model_selector.currentTextChanged.connect(self.change_model)
        ai_header.addWidget(QLabel("Model:"))
        ai_header.addWidget(self.model_selector)
        ai_layout.addLayout(ai_header)
        
        # AI chat display
        self.ai_display = QTextEdit()
        self.ai_display.setReadOnly(True)
        self.ai_display.setFont(QFont("Consolas", 10))
        ai_layout.addWidget(self.ai_display)
        
        # AI input
        self.ai_input = QPlainTextEdit()
        self.ai_input.setFont(QFont("Consolas", 10))
        self.ai_input.setMaximumHeight(100)
        self.ai_input.setPlaceholderText("Ask AI about Chorus code...")
        ai_layout.addWidget(self.ai_input)
        
        # AI buttons
        ai_button_layout = QHBoxLayout()
        self.send_ai_button = QPushButton("Send")
        self.send_ai_button.clicked.connect(self.send_to_ai)
        self.explain_code_button = QPushButton("Explain")
        self.explain_code_button.clicked.connect(self.explain_code)
        self.fix_code_button = QPushButton("Fix")
        self.fix_code_button.clicked.connect(self.fix_code)
        self.edit_code_button = QPushButton("Edit")
        self.edit_code_button.clicked.connect(self.edit_code)
        ai_button_layout.addWidget(self.send_ai_button)
        ai_button_layout.addWidget(self.explain_code_button)
        ai_button_layout.addWidget(self.fix_code_button)
        ai_button_layout.addWidget(self.edit_code_button)
        ai_layout.addLayout(ai_button_layout)
        
        self.horizontal_splitter.addWidget(self.ai_panel)

        # Set stretch factors
        self.horizontal_splitter.setStretchFactor(0, 1)  # Left
        self.horizontal_splitter.setStretchFactor(1, 3)  # Middle
        self.horizontal_splitter.setStretchFactor(2, 1)  # Right

        self.main_vertical_splitter.addWidget(self.horizontal_splitter)

        # Bottom panel - Output
        bottom_panel = QWidget()
        bottom_layout = QVBoxLayout(bottom_panel)
        bottom_layout.setContentsMargins(0, 0, 0, 0)
        
        self.bottom_tabs = QTabWidget()
        self.bottom_tabs.setMaximumHeight(300)
        
        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.setFont(QFont("Consolas", 10))
        self.bottom_tabs.addTab(self.output, "Output")
        
        self.terminal = QTextEdit()
        self.terminal.setReadOnly(True)
        self.terminal.setFont(QFont("Consolas", 10))
        self.bottom_tabs.addTab(self.terminal, "Terminal")
        
        bottom_layout.addWidget(self.bottom_tabs)
        self.main_vertical_splitter.addWidget(bottom_panel)

        self.main_vertical_splitter.setStretchFactor(0, 3)
        self.main_vertical_splitter.setStretchFactor(1, 1)

        main_layout.addWidget(self.main_vertical_splitter)

        # Status bar
        self.status_bar = QLabel("Ready | Chorus IDE with AI")
        self.status_bar.setStyleSheet("background-color: #1e1e1e; color: #cccccc; padding: 3px;")
        self.status_bar.setFixedHeight(25)
        main_layout.addWidget(self.status_bar)

        self.update_model_list()
        self.update_status()

    def _create_menu(self):
        menu = QMenu(self.menu_button)
        
        # File actions
        new_action = QAction("New Chorus File", self)
        new_action.triggered.connect(self.new_file)
        menu.addAction(new_action)
        
        open_action = QAction("Open File", self)
        open_action.triggered.connect(self.open_file)
        menu.addAction(open_action)
        
        save_action = QAction("Save File", self)
        save_action.triggered.connect(self.save_file)
        menu.addAction(save_action)
        
        menu.addSeparator()
        
        # Chorus actions
        parse_action = QAction("Parse AST", self)
        parse_action.triggered.connect(self.parse_ast)
        menu.addAction(parse_action)
        
        compile_action = QAction("Full Compile", self)
        compile_action.triggered.connect(self.compile_chorus)
        menu.addAction(compile_action)
        
        self_compile_action = QAction("Self-Compile HiveIDE", self)
        self_compile_action.triggered.connect(self.compile_hive_ide)
        menu.addAction(self_compile_action)
        
        menu.addSeparator()
        
        # AI actions
        explain_action = QAction("Explain Code (AI)", self)
        explain_action.triggered.connect(self.explain_code)
        menu.addAction(explain_action)
        
        fix_action = QAction("Fix Code (AI)", self)
        fix_action.triggered.connect(self.fix_code)
        menu.addAction(fix_action)
        
        menu.addSeparator()
        
        exit_action = QAction("Exit", self)
        exit_action.triggered.connect(self.close)
        menu.addAction(exit_action)
        
        self.menu_button.setMenu(menu)

    def _load_settings(self):
        h_state = self.settings.value("horizontal_splitter", None)
        if h_state:
            self.horizontal_splitter.restoreState(h_state)
        
        v_state = self.settings.value("vertical_splitter", None)
        if v_state:
            self.main_vertical_splitter.restoreState(v_state)

    def _save_settings(self):
        self.settings.setValue("horizontal_splitter", self.horizontal_splitter.saveState())
        self.settings.setValue("vertical_splitter", self.main_vertical_splitter.saveState())

    def closeEvent(self, event):
        self._save_settings()
        event.accept()

    def update_status(self):
        ollama_status = "Connected" if self.ollama_client.available else "Disconnected"
        self.status_bar.setText(f"Ready | Chorus IDE | Ollama: {ollama_status}")

    def update_model_list(self):
        self.model_selector.clear()
        if self.ollama_client.available:
            models = self.ollama_client.get_models()
            self.model_selector.addItems(models)
            if self.ollama_client.model in models:
                self.model_selector.setCurrentText(self.ollama_client.model)
        else:
            self.model_selector.addItem("Ollama Unavailable")
            self.model_selector.setEnabled(False)

    def change_model(self, model_name):
        if model_name and model_name != "Ollama Unavailable":
            self.ollama_client.set_model(model_name)
            self.ai_display.append(f"Switched to model: {model_name}\\n")

    def populate_file_list(self):
        self.file_list.clear()
        try:
            for folder in ["examples", "hive", "apps", "scrolls"]:
                folder_path = self.chorus_root / folder
                if folder_path.exists():
                    for file_path in folder_path.rglob("*"):
                        if file_path.suffix in ['.chorus', '.c', '.py']:
                            relative_path = file_path.relative_to(self.chorus_root)
                            self.file_list.addItem(QListWidgetItem(str(relative_path)))
        except Exception as e:
            self.log_output(f"Error reading files: {e}")

    def select_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Folder", str(self.current_folder))
        if folder:
            self.current_folder = Path(folder)
            self.chorus_root = self.current_folder
            self.populate_file_list()

    def _on_file_clicked(self, item):
        file_path = self.chorus_root / item.text()
        self._open_in_tab(file_path)

    def _open_in_tab(self, file_path):
        file_path = Path(file_path)
        
        # Check if already open
        for i in range(self.tabs.count()):
            if self.tabs.tabText(i) == file_path.name:
                self.tabs.setCurrentIndex(i)
                return

        # Determine file type
        file_type = "chorus" if file_path.suffix == ".chorus" else "other"
        editor_widget = CodeEditor(file_type)
        
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                editor_widget.setPlainText(f.read())
        except Exception as e:
            self.log_output(f"Failed to open {file_path}: {e}")
            return

        self.tabs.addTab(editor_widget, file_path.name)
        self.tabs.setCurrentWidget(editor_widget)

    def close_tab(self, index):
        self.tabs.removeTab(index)

    def new_file(self):
        editor_widget = CodeEditor("chorus")
        editor_widget.setPlainText("""....// New Chorus Program
....cell NewProgram:
........version "1.0.0"
........author "Your Name"

....voice main():
........hum "Hello from Chorus!"
........echo 0
""")
        self.tabs.addTab(editor_widget, "untitled.chorus")
        self.tabs.setCurrentWidget(editor_widget)

    def open_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Open File", str(self.current_folder), 
            "Chorus Files (*.chorus);;Python Files (*.py);;All Files (*)"
        )
        if file_path:
            self._open_in_tab(file_path)

    def save_file(self):
        editor_widget = self.tabs.currentWidget()
        if not editor_widget:
            return
            
        current_tab = self.tabs.tabText(self.tabs.currentIndex())
        if current_tab.startswith("untitled"):
            file_path, _ = QFileDialog.getSaveFileName(
                self, "Save File", str(self.current_folder), 
                "Chorus Files (*.chorus);;Python Files (*.py);;All Files (*)"
            )
            if not file_path:
                return
        else:
            file_path = self.current_folder / current_tab
            
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(editor_widget.toPlainText())
            self.log_output(f"Saved: {file_path}")
            # Update tab title if it was untitled
            if current_tab.startswith("untitled"):
                index = self.tabs.currentIndex()
                self.tabs.setTabText(index, Path(file_path).name)
        except Exception as e:
            self.log_output(f"Failed to save: {e}")

    def log_output(self, message):
        self.output.append(message)

    def find_clang(self):
        """Find clang executable in common locations"""
        possible_paths = [
            "clang",
            "C:\\\\msys64\\\\clang64\\\\bin\\\\clang.exe",
            "C:\\\\msys64\\\\mingw64\\\\bin\\\\clang.exe", 
            "C:\\\\msys64\\\\ucrt64\\\\bin\\\\clang.exe",
        ]
        
        for path in possible_paths:
            try:
                result = subprocess.run([path, "--version"], 
                                      capture_output=True, text=True, timeout=5)
                if result.returncode == 0:
                    return path
            except:
                continue
        return None

    def run_command(self, cmd, cwd=None):
        try:
            result = subprocess.run(cmd, shell=True, cwd=cwd or self.chorus_root,
                                  capture_output=True, text=True, timeout=30)
            return result.returncode == 0, result.stdout, result.stderr
        except subprocess.TimeoutExpired:
            return False, "", "Command timed out"
        except Exception as e:
            return False, "", str(e)

    def get_current_file_path(self):
        """Get the file path for the current tab"""
        if self.tabs.count() == 0:
            return None
        current_tab = self.tabs.tabText(self.tabs.currentIndex())
        if current_tab.startswith("untitled"):
            return None
        return self.current_folder / current_tab

    def parse_ast(self):
        current_file = self.get_current_file_path()
        if not current_file or not current_file.exists():
            self.log_output("Please save the file first")
            return
            
        self.log_output("=== Parsing AST ===")
        ast_file = current_file.with_suffix('.ast.json')
        
        success, stdout, stderr = self.run_command(
            f"python tools/parser.py json \"{current_file}\" --out \"{ast_file}\""
        )
        
        if success:
            self.log_output("✓ AST generated successfully")
        else:
            self.log_output(f"✗ Parse failed: {stderr}")

    def emit_c(self):
        current_file = self.get_current_file_path()
        if not current_file:
            self.log_output("Please save the file first")
            return
            
        self.log_output("=== Emitting C Code ===")
        ast_file = current_file.with_suffix('.ast.json')
        c_file = current_file.with_suffix('.c')
        
        # Parse first
        success, _, stderr = self.run_command(
            f"python tools/parser.py json \"{current_file}\" --out \"{ast_file}\""
        )
        if not success:
            self.log_output(f"✗ Parse failed: {stderr}")
            return
            
        # Then emit C
        success, stdout, stderr = self.run_command(
            f"python tools/emit_c.py \"{ast_file}\" \"{c_file}\""
        )
        
        if success:
            self.log_output("✓ C code generated successfully")
        else:
            self.log_output(f"✗ C emission failed: {stderr}")

    def compile_chorus(self):
        current_file = self.get_current_file_path()
        if not current_file:
            self.log_output("Please save the file first")
            return
            
        self.log_output("=== Compiling Chorus ===")
        
        # First emit C
        self.emit_c()
        
        c_file = current_file.with_suffix('.c')
        exe_file = current_file.with_suffix('.exe')
        
        if not c_file.exists():
            self.log_output("✗ C file not found")
            return
            
        # Find compiler
        clang_path = self.find_clang()
        if not clang_path:
            self.log_output("✗ Clang not found")
            return
            
        compile_cmd = f"\"{clang_path}\" -o \"{exe_file}\" \"{c_file}\" -std=c99"
        success, stdout, stderr = self.run_command(compile_cmd)
        
        if success:
            self.log_output("✓ Compilation successful")
        else:
            self.log_output(f"✗ Compilation failed: {stderr}")

    def run_program(self):
        current_file = self.get_current_file_path()
        if not current_file:
            self.log_output("Please save the file first")
            return
            
        exe_file = current_file.with_suffix('.exe')
        if not exe_file.exists():
            self.log_output("✗ Executable not found. Compile first.")
            return
            
        self.log_output("=== Running Program ===")
        success, stdout, stderr = self.run_command(f"\"{exe_file}\"")
        
        if success:
            self.log_output("✓ Program executed successfully")
            self.log_output(f"Output: {stdout}")
        else:
            self.log_output(f"✗ Execution failed: {stderr}")

    def compile_hive_ide(self):
        """Compile HiveIDE.chorus to native executable"""
        self.log_output("=== 🎵 Self-Compiling HiveIDE ===")
        
        hive_ide_chorus = self.chorus_root / "apps" / "HiveIDE.chorus"
        if not hive_ide_chorus.exists():
            self.log_output("✗ HiveIDE.chorus not found in apps/")
            return
            
        # Parse, emit, compile
        ast_file = hive_ide_chorus.with_suffix('.ast.json')
        c_file = hive_ide_chorus.with_suffix('.c')
        exe_file = self.chorus_root / "HiveIDE_native.exe"
        
        # Parse
        success, _, stderr = self.run_command(
            f"python tools/parser.py json \"{hive_ide_chorus}\" --out \"{ast_file}\""
        )
        if not success:
            self.log_output(f"✗ Parse failed: {stderr}")
            return
            
        # Emit C
        success, _, stderr = self.run_command(
            f"python tools/emit_c.py \"{ast_file}\" \"{c_file}\""
        )
        if not success:
            self.log_output(f"✗ C emission failed: {stderr}")
            return
            
        # Compile
        clang_path = self.find_clang()
        if not clang_path:
            self.log_output("✗ Clang not available")
            return
            
        compile_cmd = f"\"{clang_path}\" -o \"{exe_file}\" \"{c_file}\" -std=c99 -O2"
        success, stdout, stderr = self.run_command(compile_cmd)
        
        if success:
            self.log_output("✓ HiveIDE compiled to native executable!")
            self.log_output("🎵 Self-compilation successful!")
        else:
            self.log_output(f"✗ Compilation failed: {stderr}")

    def send_to_ai(self):
        prompt = self.ai_input.toPlainText().strip()
        if not prompt:
            return
            
        editor_widget = self.tabs.currentWidget()
        context_prompt = prompt
        if editor_widget:
            current_code = editor_widget.toPlainText().strip()
            if current_code:
                context_prompt = f"Current Chorus code in editor:\\n```chorus\\n{current_code}\\n```\\n\\nUser question: {prompt}"
            
        self.ai_display.append(f"You: {prompt}\\n")
        self.ai_input.clear()
        
        self.ai_display.append("AI: Thinking...\\n")
        QApplication.processEvents()
        
        response = self.ollama_client.query(context_prompt)
        self.ai_display.append(f"AI: {response}\\n\\n")

    def explain_code(self):
        editor_widget = self.tabs.currentWidget()
        if not editor_widget:
            self.ai_display.append("AI: No code to explain.\\n")
            return
            
        code = editor_widget.toPlainText()
        if not code.strip():
            self.ai_display.append("AI: Current file is empty.\\n")
            return
            
        prompt = f"Please explain this Chorus programming language code. Chorus uses .... prefixes for indentation and musical terminology like 'voice' for functions, 'hum' for output, 'echo' for return:\\n\\n```chorus\\n{code}\\n```"
        self.ai_display.append("AI: Analyzing Chorus code...\\n")
        QApplication.processEvents()
        
        response = self.ollama_client.query(prompt)
        self.ai_display.append(f"AI: {response}\\n\\n")

    def fix_code(self):
        editor_widget = self.tabs.currentWidget()
        if not editor_widget:
            self.ai_display.append("AI: No code to fix.\\n")
            return
            
        code = editor_widget.toPlainText()
        if not code.strip():
            self.ai_display.append("AI: Current file is empty.\\n")
            return
            
        prompt = f"Please analyze this Chorus programming language code for bugs and improvements. Chorus uses .... prefixes, 'voice' for functions, 'hum' for output, 'echo' for return:\\n\\n```chorus\\n{code}\\n```"
        self.ai_display.append("AI: Checking Chorus code...\\n")
        QApplication.processEvents()
        
        response = self.ollama_client.query(prompt)
        self.ai_display.append(f"AI: {response}\\n\\n")

    def edit_code(self):
        editor_widget = self.tabs.currentWidget()
        if not editor_widget:
            self.ai_display.append("AI: No code to edit.\\n")
            return
            
        prompt = self.ai_input.toPlainText().strip()
        if not prompt:
            self.ai_display.append("AI: Please describe changes in the input field.\\n")
            return
            
        code = editor_widget.toPlainText()
        edit_prompt = f"Please modify this Chorus code based on: {prompt}\\n\\nChorus uses .... prefixes, 'voice' for functions, 'hum' for output, 'echo' for return.\\n\\nCurrent code:\\n```chorus\\n{code}\\n```\\n\\nReturn ONLY the modified code."
        
        self.ai_display.append(f"You: Edit - {prompt}\\n")
        self.ai_input.clear()
        self.ai_display.append("AI: Editing code...\\n")
        QApplication.processEvents()
        
        response = self.ollama_client.query(edit_prompt)
        
        # Extract code from response
        if "```chorus" in response:
            start = response.find("```chorus") + 9
            end = response.find("```", start)
            if end != -1:
                new_code = response[start:end].strip()
            else:
                new_code = response[start:].strip()
        elif "```" in response:
            start = response.find("```") + 3
            end = response.find("```", start)
            if end != -1:
                new_code = response[start:end].strip()
            else:
                new_code = response[start:].strip()
        else:
            new_code = response.strip()
        
        if new_code and new_code != code.strip():
            editor_widget.setPlainText(new_code)
            self.ai_display.append("AI: Code updated in editor.\\n\\n")
        else:
            self.ai_display.append(f"AI: {response}\\n\\n")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TinyHive()
    window.show()
    
    # Show startup message
    window.log_output("🎵 Tiny Hive - Chorus IDE with AI Integration")
    window.log_output("Ready for Chorus development with live compilation and AI assistance.")
    window.log_output("Use four-dot syntax (....voice, ....hum, ....echo) for Chorus code.\\n")
    
    sys.exit(app.exec())