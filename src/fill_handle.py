"""
Fill handle widget for table cells.
Provides Excel-like drag-to-fill functionality.
"""

from PySide6.QtWidgets import QWidget, QMenu
from PySide6.QtCore import Qt, Signal, QRect, QPoint
from PySide6.QtGui import QPainter, QColor, QCursor, QAction


class FillHandle(QWidget):
    """
    A small square handle at the bottom-right corner of selected cells
    for drag-to-fill operations.
    """

    # Signals
    fill_requested = Signal(int, int, int, int)  # start_row, start_col, end_row, end_col
    fill_option_changed = Signal(str)  # fill type

    # Fill types
    FILL_COPY = 'copy'
    FILL_SERIES = 'series'
    FILL_AUTO = 'auto'

    HANDLE_SIZE = 8

    def __init__(self, parent=None):
        super().__init__(parent)
        self._dragging = False
        self._start_pos = None
        self._current_fill_type = self.FILL_AUTO
        self._selection_start = (0, 0)
        self._selection_end = (0, 0)

        # Widget setup
        self.setFixedSize(self.HANDLE_SIZE, self.HANDLE_SIZE)
        self.setCursor(QCursor(Qt.CrossCursor))
        self.setToolTip("拖动以填充序列")

        # Context menu
        self._setup_context_menu()

    def _setup_context_menu(self):
        """Setup the context menu for fill options."""
        self._menu = QMenu(self)

        auto_action = QAction("自动填充", self)
        auto_action.triggered.connect(lambda: self._set_fill_type(self.FILL_AUTO))
        self._menu.addAction(auto_action)

        copy_action = QAction("复制单元格", self)
        copy_action.triggered.connect(lambda: self._set_fill_type(self.FILL_COPY))
        self._menu.addAction(copy_action)

        series_action = QAction("填充序列", self)
        series_action.triggered.connect(lambda: self._set_fill_type(self.FILL_SERIES))
        self._menu.addAction(series_action)

    def _set_fill_type(self, fill_type: str):
        """Set the current fill type."""
        self._current_fill_type = fill_type
        self.fill_option_changed.emit(fill_type)

    def get_fill_type(self) -> str:
        """Get the current fill type."""
        return self._current_fill_type

    def set_selection(self, start_row: int, start_col: int,
                      end_row: int, end_col: int):
        """Set the current selection range."""
        self._selection_start = (min(start_row, end_row), min(start_col, end_col))
        self._selection_end = (max(start_row, end_row), max(start_col, end_col))

    def paintEvent(self, event):
        """Draw the fill handle."""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Draw the handle square
        color = QColor(0, 120, 215) if self._dragging else QColor(0, 100, 180)
        painter.fillRect(self.rect(), color)

        # Draw a slight border
        painter.setPen(QColor(255, 255, 255))
        painter.drawRect(self.rect().adjusted(0, 0, -1, -1))

    def mousePressEvent(self, event):
        """Handle mouse press for drag start."""
        if event.button() == Qt.LeftButton:
            self._dragging = True
            self._start_pos = event.pos()
            self.update()
        elif event.button() == Qt.RightButton:
            self._show_context_menu(event.pos())

    def mouseMoveEvent(self, event):
        """Handle mouse move for drag operation."""
        if self._dragging:
            # Let parent handle the visual feedback
            pass

    def mouseReleaseEvent(self, event):
        """Handle mouse release for drag end."""
        if event.button() == Qt.LeftButton and self._dragging:
            self._dragging = False
            self.update()

    def _show_context_menu(self, pos):
        """Show the context menu."""
        self._menu.exec_(self.mapToGlobal(pos))

    def is_dragging(self) -> bool:
        """Check if currently in a drag operation."""
        return self._dragging

    def start_drag(self):
        """Start a drag operation."""
        self._dragging = True
        self.update()

    def end_drag(self):
        """End a drag operation."""
        self._dragging = False
        self.update()
