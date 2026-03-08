"""
UI tests for fill handle functionality using pytest-qt.

Note: These tests require a display environment.
Run with: pytest tests/test_fill_handle.py -v

To skip UI tests: pytest tests/ -m "not gui"
"""

import pytest
import sys
import os
import tempfile

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from PyQt5.QtWidgets import QApplication, QTableWidgetItem, QTableWidgetSelectionRange
from PyQt5.QtCore import Qt, QPoint
from PyQt5.QtTest import QTest

from table_widget import TableWidgetWithFillHandle
from fill_handle import FillHandle
from main_window import MainWindow


# Check if display is available
def has_display():
    """Check if a display is available for GUI tests."""
    try:
        from PyQt5.QtWidgets import QApplication
        app = QApplication.instance()
        if app is None:
            return False
        return True
    except:
        return False


# Marker for GUI tests
gui_test = pytest.mark.skipif(
    not os.environ.get('DISPLAY') and sys.platform != 'win32',
    reason="No display available for GUI tests"
)


# pytest-qt provides the qtbot fixture automatically
# Use function scope to ensure clean state for each test


class TestFillHandleWidget:
    """Tests for FillHandle widget."""

    def test_fill_handle_creation(self, qtbot):
        """Test that FillHandle can be created."""
        handle = FillHandle()
        qtbot.addWidget(handle)
        assert handle is not None
        assert handle.HANDLE_SIZE == 8

    def test_fill_handle_size(self, qtbot):
        """Test fill handle size."""
        handle = FillHandle()
        qtbot.addWidget(handle)
        assert handle.width() == FillHandle.HANDLE_SIZE
        assert handle.height() == FillHandle.HANDLE_SIZE

    def test_fill_type_default(self, qtbot):
        """Test default fill type is auto."""
        handle = FillHandle()
        qtbot.addWidget(handle)
        assert handle.get_fill_type() == FillHandle.FILL_AUTO

    def test_fill_handle_drag_state(self, qtbot):
        """Test fill handle drag state."""
        handle = FillHandle()
        qtbot.addWidget(handle)
        assert handle.is_dragging() is False

        handle.start_drag()
        assert handle.is_dragging() is True

        handle.end_drag()
        assert handle.is_dragging() is False


class TestTableWidget:
    """Tests for TableWidgetWithFillHandle."""

    def test_table_creation(self, qtbot):
        """Test that table widget can be created."""
        table = TableWidgetWithFillHandle()
        qtbot.addWidget(table)
        assert table is not None
        assert table.rowCount() == 100
        assert table.columnCount() == 26

    def test_fill_handle_visibility(self, qtbot):
        """Test that fill handle is shown when cells are selected."""
        table = TableWidgetWithFillHandle()
        qtbot.addWidget(table)
        table.show()

        # Initially hidden
        assert not table._fill_handle.isVisible()

        # Select a cell
        item = QTableWidgetItem("test")
        table.setItem(0, 0, item)
        table.setCurrentItem(item)

        qtbot.wait(50)

        # Should be visible after selection
        assert table._fill_handle.isVisible()

    def test_load_data(self, qtbot):
        """Test loading data into table."""
        table = TableWidgetWithFillHandle()
        qtbot.addWidget(table)
        data = [
            ['a', 'b', 'c'],
            ['1', '2', '3']
        ]
        table.load_data(data)

        assert table.item(0, 0).text() == 'a'
        assert table.item(1, 2).text() == '3'

    def test_get_data(self, qtbot):
        """Test getting data from table."""
        table = TableWidgetWithFillHandle()
        qtbot.addWidget(table)

        # Set some cells
        table.setItem(0, 0, QTableWidgetItem('x'))
        table.setItem(0, 1, QTableWidgetItem('y'))
        table.setItem(1, 0, QTableWidgetItem('z'))

        data = table.get_data()

        assert len(data) == 2
        assert data[0] == ['x', 'y']
        assert data[1] == ['z']

    def test_selection_tracking(self, qtbot):
        """Test that selection is properly tracked."""
        table = TableWidgetWithFillHandle()
        qtbot.addWidget(table)

        # Select cells
        for row in range(2):
            for col in range(2):
                item = QTableWidgetItem(f"{row},{col}")
                table.setItem(row, col, item)

        # Select a range
        table.setItem(0, 0, QTableWidgetItem("a"))
        table.setItem(0, 1, QTableWidgetItem("b"))
        table.setItem(1, 0, QTableWidgetItem("c"))
        table.setItem(1, 1, QTableWidgetItem("d"))

        table.setRangeSelected(QTableWidgetSelectionRange(0, 0, 1, 1), True)

        qtbot.wait(50)

        assert table._selected_range is not None
        assert table._selected_range == (0, 0, 1, 1)


class TestFillOperation:
    """Tests for fill operations."""

    def test_set_cell_value(self, qtbot):
        """Test setting cell values."""
        table = TableWidgetWithFillHandle()
        qtbot.addWidget(table)

        table._set_cell_value(0, 0, 'test')
        assert table.item(0, 0).text() == 'test'

        # Update existing cell
        table._set_cell_value(0, 0, 'updated')
        assert table.item(0, 0).text() == 'updated'

    def test_clear_selected_cells(self, qtbot):
        """Test clearing selected cells."""
        table = TableWidgetWithFillHandle()
        qtbot.addWidget(table)

        # Set up cells
        table.setItem(0, 0, QTableWidgetItem('a'))
        table.setItem(0, 1, QTableWidgetItem('b'))

        # Select cells
        table.setRangeSelected(QTableWidgetSelectionRange(0, 0, 0, 1), True)

        # Clear
        table._clear_selected_cells()

        for item in table.selectedItems():
            assert item.text() == ''

    def test_fill_type_setting(self, qtbot):
        """Test fill type can be set."""
        table = TableWidgetWithFillHandle()
        qtbot.addWidget(table)

        table._set_fill_type(FillHandle.FILL_COPY)
        assert table._fill_type == FillHandle.FILL_COPY

        table._set_fill_type(FillHandle.FILL_SERIES)
        assert table._fill_type == FillHandle.FILL_SERIES


class TestMainWindow:
    """Tests for main window functionality."""

    def test_main_window_creation(self, qtbot):
        """Test that main window can be created."""
        window = MainWindow()
        qtbot.addWidget(window)
        assert window is not None
        assert window.windowTitle().startswith("CSV")

    def test_main_window_has_table(self, qtbot):
        """Test that main window has table widget."""
        window = MainWindow()
        qtbot.addWidget(window)
        assert hasattr(window, '_table')
        assert isinstance(window._table, TableWidgetWithFillHandle)

    def test_main_window_has_menus(self, qtbot):
        """Test that main window has menus."""
        window = MainWindow()
        qtbot.addWidget(window)
        menubar = window.menuBar()
        assert menubar is not None

        menus = [action.text() for action in menubar.actions()]
        assert any("文件" in m for m in menus)

    def test_new_file(self, qtbot):
        """Test creating new file clears table."""
        window = MainWindow()
        qtbot.addWidget(window)
        window.show()

        # Add some data
        window._table.setItem(0, 0, QTableWidgetItem('test'))
        window._modified = True

        # Create new file (discard changes)
        window._modified = False  # Skip save prompt
        window._new_file()

        qtbot.wait(50)

        # Table should be empty
        assert window._table.item(0, 0) is None or window._table.item(0, 0).text() == ''

    def test_save_and_load_file(self, qtbot):
        """Test saving and loading a CSV file."""
        window = MainWindow()
        qtbot.addWidget(window)
        window.show()

        # Add test data
        data = [['a', 'b', 'c'], ['1', '2', '3']]
        window._table.load_data(data)

        # Save to temp file
        with tempfile.NamedTemporaryFile(suffix='.csv', delete=False) as f:
            filepath = f.name

        try:
            window._save_to_file(filepath)

            # Clear and reload
            window._table.clearContents()
            window._load_file(filepath)

            # Verify data
            assert window._table.item(0, 0).text() == 'a'
            assert window._table.item(1, 2).text() == '3'
        finally:
            os.unlink(filepath)


class TestCopyPaste:
    """Tests for copy/paste functionality."""

    def test_copy_paste(self, qtbot):
        """Test copy and paste operations."""
        window = MainWindow()
        qtbot.addWidget(window)
        window.show()

        # Set up source data
        window._table.setItem(0, 0, QTableWidgetItem('a'))
        window._table.setItem(0, 1, QTableWidgetItem('b'))

        # Select cells
        window._table.setRangeSelected(QTableWidgetSelectionRange(0, 0, 0, 1), True)

        # Copy
        window._copy()

        # Move selection and paste
        window._table.setCurrentCell(1, 0)
        window._paste()

        # Verify
        assert window._table.item(1, 0).text() == 'a'
        assert window._table.item(1, 1).text() == 'b'
