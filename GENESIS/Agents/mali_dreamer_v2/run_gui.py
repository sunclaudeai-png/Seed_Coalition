"""
Convenience run wrapper for Mali GUI

Run from project root with: python run_gui.py
or: python -m mali_dreamer.interface.mali_gui
"""
from pathlib import Path
import sys

project_root = Path(__file__).parent.resolve()
sys.path.insert(0, str(project_root))

def main():
    from mali_dreamer.interface.mali_gui import main as run_main
    run_main()

if __name__ == '__main__':
    main()
