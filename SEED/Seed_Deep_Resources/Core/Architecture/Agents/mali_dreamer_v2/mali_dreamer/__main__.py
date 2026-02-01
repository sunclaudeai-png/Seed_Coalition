"""
Run Mali Dreamer package as a module: python -m mali_dreamer

This will open the GUI by default. In the future this can be extended to
offer CLI options (start daemon, run tests, etc.).
"""
from __future__ import annotations

def main():
    # Import here to avoid import-time heavy dependencies for non-GUI runs
    from .interface.mali_gui import main as gui_main
    gui_main()

if __name__ == '__main__':
    main()
