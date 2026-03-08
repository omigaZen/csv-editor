"""
Pytest configuration for CSV editor tests.
"""

import pytest
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))


def pytest_configure(config):
    """Configure custom markers."""
    config.addinivalue_line(
        "markers", "gui: mark test as requiring GUI (deselect with '-m \"not gui\"')"
    )
