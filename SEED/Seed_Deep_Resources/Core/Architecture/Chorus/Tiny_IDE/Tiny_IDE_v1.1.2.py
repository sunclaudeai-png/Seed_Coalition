#!/usr/bin/env python3
"""
TinyIDE v1.1.2 – Conceptual Framework and Implementation Notes
---------------------------------------------------------------

This minimal integrated development environment (IDE) prototype serves
as a deliberate exercise in human-centered software construction,
positioning the developer as both architect and artisan. It is neither
a heavy-handed automation suite nor a meta-compilation tool, but rather
a lean cognitive interface—a medium through which code and concept may
intertwine directly.

Core Philosophy
---------------
TinyIDE is designed not as a derivative of existing large-scale
architectures but as a reassertion of intentional design, in which the
craft of programming retains aesthetic presence. It maintains a
tight coupling between logic and visual expression, ensuring that the
user's mental model is mirrored faithfully in the interface. This is a
deliberate resistance against abstraction overload, latency bloat, and
dependency sprawl.

The system embodies minimalism without austerity—its dark, PyQt6-based
GUI serving both ergonomic and epistemic functions. The user is invited
into a controlled environment wherein syntax becomes tactile, readable,
and reactive.

Implementation Details
----------------------
- **Framework**: PyQt6
- **Purpose**: Execute, edit, and visualize Python code in real time.
- **Design Language**: Dark-themed, monospaced clarity; text treated
  as both executable and aesthetic material.
- **Runtime**: Executes user-supplied code in isolated subprocesses,
  ensuring separation of interface and logic flow.

"""

import sys
import os
import subprocess

# Add virtual environment site-packages to path
venv_site_packages = r"c:\Users\ocean_tzdznhs\Documents\Projects\venv\Lib\site-packages"
if os.path.exists(venv_site_packages) and venv_site_packages not in sys.path:
    sys.path.insert(0, venv_site_packages)

from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QTextEdit, QPushButton, QLabel
)
from PyQt6.QtGui import QFont, QColor, QPalette
from PyQt6.QtCore import Qt


class TinyIDE(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("TinyIDE v1.1.2 – Astra Core")
        self.resize(900, 600)
        self._apply_dark_theme()
        self._init_ui()

    def _apply_dark_theme(self):
        """Establishes the dark aesthetic baseline using PyQt palette manipulation."""
        palette = self.palette()
        palette.setColor(QPalette.ColorRole.Window, QColor(25, 25, 25))
        palette.setColor(QPalette.ColorRole.Base, QColor(35, 35, 35))
        palette.setColor(QPalette.ColorRole.Text, QColor(220, 220, 220))
        palette.setColor(QPalette.ColorRole.Button, QColor(50, 50, 50))
        self.setPalette(palette)

    def _init_ui(self):
        """Initializes core interface components."""
        layout = QVBoxLayout()

        self.editor = QTextEdit()
        self.editor.setFont(QFont("Consolas", 11))
        self.editor.setPlaceholderText("# Write your Python code here…")
        layout.addWidget(self.editor)

        self.output_label = QLabel("Execution Output:")
        layout.addWidget(self.output_label)

        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.setFont(QFont("Consolas", 10))
        layout.addWidget(self.output)

        self.run_button = QPushButton("Run Code")
        self.run_button.clicked.connect(self.execute_code)
        layout.addWidget(self.run_button)

        self.setLayout(layout)

    def execute_code(self):
        """Executes user-written Python code and captures the output stream."""
        code = self.editor.toPlainText()
        try:
            process = subprocess.run(
                [sys.executable, "-c", code],
                capture_output=True,
                text=True,
                timeout=10
            )
            output = process.stdout + process.stderr
        except subprocess.TimeoutExpired:
            output = "Execution timed out."
        except Exception as e:
            output = f"Error: {e}"

        self.output.setPlainText(output)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TinyIDE()
    window.show()
    sys.exit(app.exec())