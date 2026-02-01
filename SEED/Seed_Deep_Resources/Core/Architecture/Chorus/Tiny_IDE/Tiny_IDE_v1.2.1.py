# Tiny_IDE_v1.2.1.py
import sys, os, subprocess, html, logging, json
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QSplitter,
    QPlainTextEdit, QTextEdit, QPushButton, QLabel,
    QFileDialog, QListWidget, QListWidgetItem, QSizePolicy, QTabWidget, QComboBox, QMenu
)
from PyQt6.QtGui import QFont, QColor, QPalette, QPainter, QTextCharFormat, QSyntaxHighlighter, QAction
from PyQt6.QtCore import Qt, QRect, QSize, QRegularExpression, QSettings

# Import the Ollama client
import requests
import time
from typing import List

# Try to import jedi for code completion
try:
    import jedi
    JEDI_AVAILABLE = True
except ImportError:
    JEDI_AVAILABLE = False

LOG = logging.getLogger("OllamaClient")

class OllamaClient:
    def __init__(self, url: str = "http://127.0.0.1:11434", default_model: str = "codegemma:2b", connect_retries: int = 2, retry_delay: float = 1.0):
        """Lightweight Ollama HTTP client with safe initialization."""
        self.url = url.rstrip('/')
        self.model = default_model
        self.available = False

        # Try a quick connection to mark availability (do not raise)
        for attempt in range(connect_retries + 1):
            try:
                LOG.debug("Attempting to contact Ollama server (%s), attempt %d", self.url, attempt + 1)
                models = self.get_models(timeout=5)
                if models:
                    self.available = True
                    # adopt first model if default is not present
                    if self.model not in models:
                        self.model = models[0]
                    LOG.info("Ollama available, %d models found. Using model: %s", len(models), self.model)
                else:
                    LOG.warning("Ollama replied but no models reported")
                    # still count as available (service up but empty)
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
            LOG.debug("Query requested but Ollama is not available; returning fallback message")
            return "Error: Ollama service unavailable (fallback)."

        try:
            resp = requests.post(f"{self.url}/api/chat", json={
                "model": self.model,
                "messages": [{"role": "user", "content": prompt}],
                "stream": False
            }, timeout=timeout)
            resp.raise_for_status()
            data = resp.json()
            # Defensive access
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
            # Ollama's API may vary; try a few common shapes
            models = []
            if isinstance(payload, dict):
                # preferred key 'models'
                for item in payload.get('models', []):
                    name = item.get('name') if isinstance(item, dict) else None
                    if name:
                        models.append(name)
                # fallback: payload might be a list of strings
                if not models:
                    if isinstance(payload.get('models'), list) and all(isinstance(x, str) for x in payload.get('models')):
                        models = payload.get('models')
            # Final fallback if API shape unexpected
            return models
        except Exception:
            LOG.debug("get_models failed or Ollama unreachable", exc_info=True)
            # Do not raise here; return empty list for callers to interpret
            return []

    def set_model(self, model: str):
        self.model = model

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
    """Enhanced Python syntax highlighter"""
    keywords = [
        'False', 'None', 'True', 'and', 'as', 'assert', 'async', 'await',
        'break', 'class', 'continue', 'def', 'del', 'elif', 'else', 'except',
        'finally', 'for', 'from', 'global', 'if', 'import', 'in', 'is',
        'lambda', 'nonlocal', 'not', 'or', 'pass', 'raise', 'return',
        'try', 'while', 'with', 'yield'
    ]
    builtin_types = [
        'int', 'str', 'float', 'bool', 'list', 'dict', 'set', 'tuple', 'complex', 'bytes'
    ]

    def __init__(self, document):
        super().__init__(document)
        self.rules = []

        keyword_format = QTextCharFormat()
        keyword_format.setForeground(QColor("#ff79c6"))  # Pink
        keyword_format.setFontWeight(QFont.Weight.Bold)

        for kw in self.keywords:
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

        function_format = QTextCharFormat()
        function_format.setForeground(QColor("#50fa7b"))  # Green
        function_format.setFontWeight(QFont.Weight.Bold)
        self.rules.append((QRegularExpression(r'\b[A-Za-z_][A-Za-z0-9_]*(?=\s*\()'), function_format))

        number_format = QTextCharFormat()
        number_format.setForeground(QColor("#bd93f9"))  # Purple
        self.rules.append((QRegularExpression(r'\b[0-9]+\b'), number_format))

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
        self.setWindowTitle("TinyIDE v1.2.1")
        self.resize(1400, 900)
        self.current_folder = os.getcwd()
        self.ollama_client = OllamaClient()
        self.settings = QSettings("TinyIDE", "v1.2.1")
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
        # Main vertical layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(5)

        # Top bar with menu and run button
        top_bar = QHBoxLayout()
        
        # Menu button
        self.menu_button = QPushButton("Menu")
        self.menu_button.setFixedWidth(100)
        self._create_menu()
        top_bar.addWidget(self.menu_button)
        
        # Spacer
        top_bar.addStretch()
        
        # Run button
        self.run_button = QPushButton("Run Code")
        self.run_button.setFixedWidth(100)
        self.run_button.clicked.connect(self.execute_code)
        top_bar.addWidget(self.run_button)
        
        main_layout.addLayout(top_bar)

        # Main vertical splitter (top content and bottom output)
        self.main_vertical_splitter = QSplitter(Qt.Orientation.Vertical)
        
        # Horizontal splitter for main content (left, middle, right)
        self.horizontal_splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # --- LEFT PANEL: File Explorer ---
        left_panel = QWidget()
        left_panel.setMinimumWidth(200)
        left_panel.setMaximumWidth(400)
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(5, 5, 5, 5)
        
        # File explorer header
        left_layout.addWidget(QLabel("File Explorer:"))
        
        # File list
        self.file_list = QListWidget()
        self.populate_file_list(self.current_folder)
        self.file_list.itemDoubleClicked.connect(self._on_file_clicked)
        left_layout.addWidget(self.file_list)
        
        # Buttons
        btn_layout = QHBoxLayout()
        self.save_button = QPushButton("Save File")
        self.save_button.clicked.connect(self.save_file)
        self.folder_button = QPushButton("Open Folder")
        self.folder_button.clicked.connect(self.select_folder)
        btn_layout.addWidget(self.save_button)
        btn_layout.addWidget(self.folder_button)
        left_layout.addLayout(btn_layout)
        self.horizontal_splitter.addWidget(left_panel)

        # --- MIDDLE PANEL: Code Editor ---
        editor_container = QWidget()
        editor_container.setMinimumWidth(600)
        editor_container.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        editor_layout = QVBoxLayout(editor_container)
        editor_layout.setContentsMargins(0, 0, 0, 0)
        
        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.tabs.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        editor_layout.addWidget(self.tabs)
        
        self.horizontal_splitter.addWidget(editor_container)

        # --- RIGHT PANEL: AI Assistant ---
        self.ai_panel = QWidget()
        self.ai_panel.setMinimumWidth(200)
        self.ai_panel.setMaximumWidth(400)
        ai_layout = QVBoxLayout(self.ai_panel)
        ai_layout.setContentsMargins(5, 5, 5, 5)
        
        # AI panel header
        ai_header = QHBoxLayout()
        ai_header.addWidget(QLabel("AI Assistant (Ollama):"))
        
        # Model selection
        self.model_selector = QComboBox()
        self.model_selector.currentTextChanged.connect(self.change_model)
        ai_header.addWidget(QLabel("Model:"))
        ai_header.addWidget(self.model_selector)
        ai_header.addStretch()
        
        ai_layout.addLayout(ai_header)
        
        # AI chat display
        self.ai_display = QTextEdit()
        self.ai_display.setReadOnly(True)
        self.ai_display.setFont(QFont("Consolas", 10))
        self.ai_display.setPlaceholderText("AI assistant output will appear here...")
        ai_layout.addWidget(self.ai_display)
        
        # AI input area
        self.ai_input = QPlainTextEdit()
        self.ai_input.setFont(QFont("Consolas", 10))
        self.ai_input.setMaximumHeight(100)
        self.ai_input.setPlaceholderText("Enter your prompt for the AI assistant...")
        ai_layout.addWidget(self.ai_input)
        
        # AI buttons
        ai_button_layout = QHBoxLayout()
        self.send_ai_button = QPushButton("Send to AI")
        self.send_ai_button.clicked.connect(self.send_to_ai)
        self.explain_code_button = QPushButton("Explain Code")
        self.explain_code_button.clicked.connect(self.explain_code)
        self.fix_code_button = QPushButton("Fix Code")
        self.fix_code_button.clicked.connect(self.fix_code)
        self.edit_code_button = QPushButton("Edit Code")
        self.edit_code_button.clicked.connect(self.edit_code)
        ai_button_layout.addWidget(self.send_ai_button)
        ai_button_layout.addWidget(self.explain_code_button)
        ai_button_layout.addWidget(self.fix_code_button)
        ai_button_layout.addWidget(self.edit_code_button)
        ai_layout.addLayout(ai_button_layout)
        
        self.horizontal_splitter.addWidget(self.ai_panel)

        # Set stretch factors for horizontal splitter
        self.horizontal_splitter.setStretchFactor(0, 1)  # Left panel
        self.horizontal_splitter.setStretchFactor(1, 3)  # Middle editor
        self.horizontal_splitter.setStretchFactor(2, 1)  # Right panel

        # Add horizontal splitter to vertical splitter
        self.main_vertical_splitter.addWidget(self.horizontal_splitter)

        # --- BOTTOM PANEL: Output and Terminal (Tabbed) ---
        bottom_panel = QWidget()
        bottom_layout = QVBoxLayout(bottom_panel)
        bottom_layout.setContentsMargins(0, 0, 0, 0)
        
        self.bottom_tabs = QTabWidget()
        self.bottom_tabs.setMaximumHeight(300)  # Set reasonable max height
        
        # Output tab
        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.setFont(QFont("Consolas", 10))
        self.bottom_tabs.addTab(self.output, "Output")
        
        # Terminal tab
        self.terminal = QTextEdit()
        self.terminal.setReadOnly(True)
        self.terminal.setFont(QFont("Consolas", 10))
        self.bottom_tabs.addTab(self.terminal, "Terminal")
        
        bottom_layout.addWidget(self.bottom_tabs)
        self.main_vertical_splitter.addWidget(bottom_panel)

        # Set stretch factors for vertical splitter
        self.main_vertical_splitter.setStretchFactor(0, 3)  # Main content
        self.main_vertical_splitter.setStretchFactor(1, 1)  # Bottom panel

        main_layout.addWidget(self.main_vertical_splitter)

        # Status bar
        jedi_status = "Jedi: Available" if JEDI_AVAILABLE else "Jedi: Not Available"
        self.status_bar = QLabel(f"Ready | Python 3.x | Ollama: Connected | {jedi_status}")
        self.status_bar.setStyleSheet("background-color: #1e1e1e; color: #cccccc; padding: 3px;")
        self.status_bar.setFixedHeight(25)
        main_layout.addWidget(self.status_bar)

        # Initialize model selector
        self.update_model_list()
        self.update_status()

    def _create_menu(self):
        """Create the main menu"""
        menu = QMenu(self.menu_button)
        
        # File actions
        new_action = QAction("New File", self)
        new_action.triggered.connect(self.new_file)
        menu.addAction(new_action)
        
        open_action = QAction("Open File", self)
        open_action.triggered.connect(self.open_file)
        menu.addAction(open_action)
        
        save_action = QAction("Save File", self)
        save_action.triggered.connect(self.save_file)
        menu.addAction(save_action)
        
        save_as_action = QAction("Save File As...", self)
        save_as_action.triggered.connect(self.save_file_as)
        menu.addAction(save_as_action)
        
        menu.addSeparator()
        
        # Edit actions
        lint_action = QAction("Lint Code (Jedi)", self)
        lint_action.triggered.connect(self.lint_code_jedi)
        menu.addAction(lint_action)
        
        pylint_action = QAction("Lint Code (Pylint)", self)
        pylint_action.triggered.connect(self.lint_code)
        menu.addAction(pylint_action)
        
        menu.addSeparator()
        
        # AI actions
        explain_action = QAction("Explain Code (AI)", self)
        explain_action.triggered.connect(self.explain_code)
        menu.addAction(explain_action)
        
        fix_action = QAction("Fix Code (AI)", self)
        fix_action.triggered.connect(self.fix_code)
        menu.addAction(fix_action)
        
        edit_action = QAction("Edit Code (AI)", self)
        edit_action.triggered.connect(self.edit_code)
        menu.addAction(edit_action)
        
        menu.addSeparator()
        
        # Exit
        exit_action = QAction("Exit", self)
        exit_action.triggered.connect(self.close)
        menu.addAction(exit_action)
        
        self.menu_button.setMenu(menu)

    def _load_settings(self):
        """Load persistent settings"""
        # Restore splitter positions
        h_state = self.settings.value("horizontal_splitter", None)
        if h_state:
            self.horizontal_splitter.restoreState(h_state)
        
        v_state = self.settings.value("vertical_splitter", None)
        if v_state:
            self.main_vertical_splitter.restoreState(v_state)

    def _save_settings(self):
        """Save persistent settings"""
        self.settings.setValue("horizontal_splitter", self.horizontal_splitter.saveState())
        self.settings.setValue("vertical_splitter", self.main_vertical_splitter.saveState())

    def closeEvent(self, event):
        """Override close event to save settings"""
        self._save_settings()
        event.accept()

    def update_status(self):
        """Update the status bar with current information"""
        ollama_status = "Connected" if self.ollama_client.available else "Disconnected"
        jedi_status = "Jedi: Available" if JEDI_AVAILABLE else "Jedi: Not Available"
        python_version = f"{sys.version_info.major}.{sys.version_info.minor}"
        self.status_bar.setText(f"Ready | Python {python_version} | Ollama: {ollama_status} | {jedi_status}")

    def lint_code_jedi(self):
        """Use Jedi for code analysis and linting"""
        if not JEDI_AVAILABLE:
            self.output.append("Jedi not available. Install with: pip install jedi\n")
            return
            
        editor_widget = self.tabs.currentWidget()
        if not editor_widget:
            return
            
        code = editor_widget.toPlainText()
        if not code.strip():
            self.output.append("No code to analyze.\n")
            return
            
        try:
            self.output.append("Running Jedi analysis...\n")
            script = jedi.Script(code=code)
            
            # Get syntax errors
            errors = script.get_syntax_errors()
            if errors:
                self.output.append("Syntax Errors:\n")
                for error in errors:
                    self.output.append(f"Line {error.start_pos[0]}: {error.get_message()}\n")
            else:
                self.output.append("No syntax errors found.\n")
                
            # Get completions at end of code for context
            completions = script.complete()
            if completions:
                self.output.append(f"Available completions: {len(completions)} items\n")
            
            self.update_status()
        except Exception as e:
            self.output.append(f"Jedi analysis error: {e}\n")

    def new_file(self):
        """Create a new empty file tab"""
        editor_widget = CodeEditor()
        self.tabs.addTab(editor_widget, "untitled.py")
        self.tabs.setCurrentWidget(editor_widget)

    def save_file_as(self):
        """Save current file with new name"""
        editor_widget = self.tabs.currentWidget()
        if not editor_widget:
            return
            
        path, _ = QFileDialog.getSaveFileName(self, "Save File As", self.current_folder, "Python Files (*.py)")
        if path:
            try:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(editor_widget.toPlainText())
                # Update tab title
                index = self.tabs.currentIndex()
                self.tabs.setTabText(index, os.path.basename(path))
                self.output.setPlainText(f"Saved: {path}")
                self.update_status()
            except Exception as e:
                self.output.setPlainText(f"Failed to save {path}: {e}")

    def update_model_list(self):
        """Update the model selector with available models"""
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
        """Change the current Ollama model"""
        if model_name and model_name != "Ollama Unavailable":
            self.ollama_client.set_model(model_name)
            self.ai_display.append(f"Switched to model: {model_name}\n")
            self.update_status()

    def send_to_ai(self):
        """Send user input to Ollama AI with current code context"""
        prompt = self.ai_input.toPlainText().strip()
        if not prompt:
            return
            
        # Get current editor content for context
        editor_widget = self.tabs.currentWidget()
        context_prompt = prompt
        if editor_widget:
            current_code = editor_widget.toPlainText().strip()
            if current_code:
                context_prompt = f"Current code in editor:\n```python\n{current_code}\n```\n\nUser question: {prompt}"
            
        self.ai_display.append(f"You: {prompt}\n")
        self.ai_input.clear()
        
        # Show that we're processing
        self.ai_display.append("AI: Thinking...\n")
        QApplication.processEvents()  # Update UI immediately
        
        response = self.ollama_client.query(context_prompt)
        self.ai_display.append(f"AI: {response}\n\n")
        self.update_status()

    def explain_code(self):
        """Ask AI to explain the current code"""
        editor_widget = self.tabs.currentWidget()
        if not editor_widget:
            self.ai_display.append("AI: No code to explain. Please open a file first.\n")
            return
            
        code = editor_widget.toPlainText()
        if not code.strip():
            self.ai_display.append("AI: Current file is empty.\n")
            return
            
        prompt = f"Please explain the following Python code in detail:\n\n```python\n{code}\n```"
        self.ai_display.append("AI: Analyzing code...\n")
        QApplication.processEvents()
        
        response = self.ollama_client.query(prompt)
        self.ai_display.append(f"AI: {response}\n\n")
        self.update_status()

    def fix_code(self):
        """Ask AI to identify and fix issues in the current code"""
        editor_widget = self.tabs.currentWidget()
        if not editor_widget:
            self.ai_display.append("AI: No code to fix. Please open a file first.\n")
            return
            
        code = editor_widget.toPlainText()
        if not code.strip():
            self.ai_display.append("AI: Current file is empty.\n")
            return
            
        prompt = f"Please analyze the following Python code for bugs, errors, and improvements. Provide specific fixes:\n\n```python\n{code}\n```"
        self.ai_display.append("AI: Checking code for issues...\n")
        QApplication.processEvents()
        
        response = self.ollama_client.query(prompt)
        self.ai_display.append(f"AI: {response}\n\n")
        self.update_status()

    def edit_code(self):
        """Ask AI to edit the current code based on user input"""
        editor_widget = self.tabs.currentWidget()
        if not editor_widget:
            self.ai_display.append("AI: No code to edit. Please open a file first.\n")
            return
            
        prompt = self.ai_input.toPlainText().strip()
        if not prompt:
            self.ai_display.append("AI: Please describe what changes you want to make in the input field above.\n")
            return
            
        code = editor_widget.toPlainText()
        edit_prompt = f"Please modify the following Python code based on this request: {prompt}\n\nCurrent code:\n```python\n{code}\n```\n\nReturn ONLY the modified code, no explanations."
        
        self.ai_display.append(f"You: Edit code - {prompt}\n")
        self.ai_input.clear()
        self.ai_display.append("AI: Editing code...\n")
        QApplication.processEvents()
        
        response = self.ollama_client.query(edit_prompt)
        
        # Extract code from response if wrapped in markdown
        if "```python" in response:
            start = response.find("```python") + 9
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
        
        # Apply the edited code to the editor
        if new_code and new_code != code.strip():
            editor_widget.setPlainText(new_code)
            self.ai_display.append("AI: Code has been updated in the editor.\n\n")
        else:
            self.ai_display.append(f"AI: {response}\n\n")
        
        self.update_status()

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
            self.update_status()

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
                self.update_status()
            except Exception as e:
                self.output.setPlainText(f"Failed to save {path}: {e}")

    def execute_code(self):
        editor_widget = self.tabs.currentWidget()
        if not editor_widget: return
        code = editor_widget.toPlainText()
        try:
            self.terminal.append(">>> Running code...\n")
            process = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=10)
            self.terminal.append(process.stdout + process.stderr)
            self.terminal.append(">>> Execution finished.\n")
            self.update_status()
        except Exception as e:
            self.terminal.append(f"Execution error: {e}\n")
            self.update_status()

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
            self.output.append("Running pylint...\n")
            process = subprocess.run(['pylint', tmp_path], capture_output=True, text=True, timeout=15)
            self.output.append(process.stdout + process.stderr)
            self.update_status()
        except Exception as e:
            self.output.append(f"Pylint error: {e}\n")
        finally:
            os.remove(tmp_path)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TinyIDE()
    window.show()
    sys.exit(app.exec())