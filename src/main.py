#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
CSV Editor - A simple CSV editor with Excel-like fill handle.

Usage:
    python main.py [filename]

Arguments:
    filename    Optional CSV file to open on startup
"""

import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Use PySide6 (more reliable on Windows)
from PySide6.QtWidgets import QApplication
from main_window import MainWindow


def main():
    """Main entry point."""
    app = QApplication(sys.argv)
    app.setApplicationName("CSV Editor")
    app.setApplicationVersion("1.0")

    # Create and show main window
    window = MainWindow()
    window.show()

    # Open file if provided as argument
    if len(sys.argv) > 1:
        filepath = sys.argv[1]
        if os.path.exists(filepath):
            window._load_file(filepath)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
