"""
Table widget with Excel-like fill handle functionality.
"""

from PySide6.QtWidgets import (QTableWidget, QTableWidgetItem, QHeaderView,
                              QMenu, QAbstractItemView)
from PySide6.QtCore import Qt, QRect, Signal
from PySide6.QtGui import QColor, QAction, QPainter, QPen, QBrush, QCursor

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sequence_generator import SequenceGenerator


class TableWidgetWithFillHandle(QTableWidget):
    """QTableWidget with Excel-style fill handle."""

    # Signals
    data_changed = Signal()

    FILL_COPY = 'copy'
    FILL_SERIES = 'series'
    FILL_AUTO = 'auto'

    HANDLE_SIZE = 6

    def __init__(self, rows: int = 100, columns: int = 26, parent=None):
        super().__init__(rows, columns, parent)

        self._selected_range = None
        self._is_dragging = False
        self._drag_target_row = 0
        self._drag_target_col = 0
        self._fill_type = self.FILL_AUTO
        self._preview_values = []
        self._over_handle = False

        # Undo/Redo stacks
        self._undo_stack = []
        self._redo_stack = []
        self._max_undo_steps = 50

        self._setup_appearance()
        self._cross_cursor = QCursor(Qt.CrossCursor)

    def _setup_appearance(self):
        """Setup table appearance."""
        self.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.verticalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.horizontalHeader().setDefaultSectionSize(100)
        self.verticalHeader().setDefaultSectionSize(25)

        self.setSelectionMode(QAbstractItemView.SelectionMode.ContiguousSelection)
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectItems)

        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self._show_context_menu)

    def auto_resize_columns(self):
        """Auto resize columns to fit content."""
        self.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        # After resize, switch back to interactive for user adjustment
        QTimer = __import__('PySide6.QtCore', fromlist=['QTimer']).QTimer
        QTimer.singleShot(100, self._reset_column_mode)

    def _reset_column_mode(self):
        """Reset column resize mode to interactive."""
        self.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)

    def _save_state(self):
        """Save current state for undo."""
        state = {
            'data': [],
            'rows': self.rowCount(),
            'cols': self.columnCount()
        }

        for row in range(self.rowCount()):
            row_data = []
            for col in range(self.columnCount()):
                item = self.item(row, col)
                row_data.append(item.text() if item else '')
            state['data'].append(row_data)

        self._undo_stack.append(state)

        if len(self._undo_stack) > self._max_undo_steps:
            self._undo_stack.pop(0)

        self._redo_stack.clear()

    def undo(self):
        """Undo last action."""
        if not self._undo_stack:
            return False

        current_state = {
            'data': [],
            'rows': self.rowCount(),
            'cols': self.columnCount()
        }
        for row in range(self.rowCount()):
            row_data = []
            for col in range(self.columnCount()):
                item = self.item(row, col)
                row_data.append(item.text() if item else '')
            current_state['data'].append(row_data)
        self._redo_stack.append(current_state)

        state = self._undo_stack.pop()
        self._restore_state(state)

        return True

    def redo(self):
        """Redo last undone action."""
        if not self._redo_stack:
            return False

        current_state = {
            'data': [],
            'rows': self.rowCount(),
            'cols': self.columnCount()
        }
        for row in range(self.rowCount()):
            row_data = []
            for col in range(self.columnCount()):
                item = self.item(row, col)
                row_data.append(item.text() if item else '')
            current_state['data'].append(row_data)
        self._undo_stack.append(current_state)

        state = self._redo_stack.pop()
        self._restore_state(state)

        return True

    def _restore_state(self, state):
        """Restore table state."""
        self.setRowCount(state['rows'])
        self.setColumnCount(state['cols'])

        for row, row_data in enumerate(state['data']):
            for col, value in enumerate(row_data):
                if col < self.columnCount():
                    item = self.item(row, col)
                    if item is None:
                        item = QTableWidgetItem(value)
                        self.setItem(row, col, item)
                    else:
                        item.setText(value)

        self.data_changed.emit()

    def can_undo(self):
        """Check if undo is available."""
        return len(self._undo_stack) > 0

    def can_redo(self):
        """Check if redo is available."""
        return len(self._redo_stack) > 0

    def clear_undo_redo(self):
        """Clear undo/redo stacks."""
        self._undo_stack.clear()
        self._redo_stack.clear()

    def _get_selection_bounds(self):
        """Get current selection bounds."""
        selected = self.selectedItems()
        if not selected:
            return None

        rows = [item.row() for item in selected]
        cols = [item.column() for item in selected]
        return (min(rows), min(cols), max(rows), max(cols))

    def _is_over_fill_handle(self, pos):
        """Check if position is over fill handle."""
        sel = self._get_selection_bounds()
        if not sel:
            return False

        start_row, start_col, end_row, end_col = sel
        index = self.indexAt(pos)
        if not index.isValid():
            return False

        if index.row() != end_row or index.column() != end_col:
            return False

        cell_rect = self.visualRect(index)
        rel_x = pos.x() - cell_rect.left()
        rel_y = pos.y() - cell_rect.top()
        margin = 12

        return (rel_x >= cell_rect.width() - margin and
                rel_y >= cell_rect.height() - margin)

    def _get_selected_rows(self):
        """Get list of selected row indices."""
        selected = self.selectedItems()
        if not selected:
            return []
        return sorted(set(item.row() for item in selected))

    def _get_selected_columns(self):
        """Get list of selected column indices."""
        selected = self.selectedItems()
        if not selected:
            return []
        return sorted(set(item.column() for item in selected))

    def delete_selected_rows(self):
        """Delete selected rows."""
        rows = self._get_selected_rows()
        if not rows:
            return

        self._save_state()

        for row in reversed(rows):
            self.removeRow(row)

        self.data_changed.emit()

    def delete_selected_columns(self):
        """Delete selected columns."""
        cols = self._get_selected_columns()
        if not cols:
            return

        self._save_state()

        for col in reversed(cols):
            self.removeColumn(col)

        self.data_changed.emit()

    def insert_row_above(self):
        """Insert a row above the current selection."""
        rows = self._get_selected_rows()
        if not rows:
            return

        self._save_state()
        self.insertRow(min(rows))
        self.data_changed.emit()

    def insert_row_below(self):
        """Insert a row below the current selection."""
        rows = self._get_selected_rows()
        if not rows:
            return

        self._save_state()
        self.insertRow(max(rows) + 1)
        self.data_changed.emit()

    def insert_column_left(self):
        """Insert a column to the left of the current selection."""
        cols = self._get_selected_columns()
        if not cols:
            return

        self._save_state()
        self.insertColumn(min(cols))
        self.data_changed.emit()

    def insert_column_right(self):
        """Insert a column to the right of the current selection."""
        cols = self._get_selected_columns()
        if not cols:
            return

        self._save_state()
        self.insertColumn(max(cols) + 1)
        self.data_changed.emit()

    def mousePressEvent(self, event):
        """Handle mouse press."""
        if event.button() == Qt.LeftButton and self._is_over_fill_handle(event.pos()):
            self._is_dragging = True
            sel = self._get_selection_bounds()
            if sel:
                self._selected_range = sel
            self._drag_target_row = 0
            self._drag_target_col = 0
            self._preview_values = []
            return

        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        """Handle mouse move."""
        pos = event.pos()

        if self._is_dragging:
            index = self.indexAt(pos)
            if index.isValid():
                self._drag_target_row = index.row()
                self._drag_target_col = index.column()
                self._calculate_preview_values()
            self.viewport().update()
            return

        if self._is_over_fill_handle(pos):
            if not self._over_handle:
                self._over_handle = True
                self.setCursor(self._cross_cursor)
        else:
            if self._over_handle:
                self._over_handle = False
                self.setCursor(Qt.ArrowCursor)

        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        """Handle mouse release."""
        if self._is_dragging and event.button() == Qt.LeftButton:
            self._is_dragging = False
            self._over_handle = False
            self.setCursor(Qt.ArrowCursor)

            index = self.indexAt(event.pos())
            if index.isValid() and self._selected_range:
                self._perform_fill_to(index.row(), index.column())

            self._preview_values = []
            self.viewport().update()
            return

        super().mouseReleaseEvent(event)

    def _calculate_preview_values(self):
        """Calculate preview values for current drag position."""
        if not self._selected_range:
            return

        start_row, start_col, end_row, end_col = self._selected_range
        target_row = self._drag_target_row
        target_col = self._drag_target_col

        self._preview_values = []

        if target_row > end_row:
            count = target_row - end_row
            source_values = []
            for col in range(start_col, end_col + 1):
                for row in range(start_row, end_row + 1):
                    item = self.item(row, col)
                    source_values.append(item.text() if item else '')

            num_rows = end_row - start_row + 1
            num_cols = end_col - start_col + 1

            for col_offset in range(num_cols):
                col_source = source_values[col_offset * num_rows:(col_offset + 1) * num_rows]
                col_preview = SequenceGenerator.generate_fill_values(
                    col_source, count, self._fill_type
                )
                self._preview_values.extend(col_preview)

        elif target_col > end_col:
            count = target_col - end_col
            source_values = []
            for row in range(start_row, end_row + 1):
                for col in range(start_col, end_col + 1):
                    item = self.item(row, col)
                    source_values.append(item.text() if item else '')

            num_rows = end_row - start_row + 1
            num_cols = end_col - start_col + 1

            for row_offset in range(num_rows):
                row_source = source_values[row_offset * num_cols:(row_offset + 1) * num_cols]
                row_preview = SequenceGenerator.generate_fill_values(
                    row_source, count, self._fill_type
                )
                self._preview_values.extend(row_preview)

    def _perform_fill_to(self, target_row, target_col):
        """Perform fill to target position."""
        if not self._selected_range:
            return

        self._save_state()

        start_row, start_col, end_row, end_col = self._selected_range

        if target_row > end_row:
            self._fill_down(start_row, start_col, end_row, end_col, target_row - end_row)
        elif target_col > end_col:
            self._fill_right(start_row, start_col, end_row, end_col, target_col - end_col)

        self.data_changed.emit()

    def _fill_down(self, start_row, start_col, end_row, end_col, count):
        """Fill downward."""
        num_rows = end_row - start_row + 1
        num_cols = end_col - start_col + 1

        for col_offset in range(num_cols):
            source_values = []
            for row in range(start_row, end_row + 1):
                item = self.item(row, start_col + col_offset)
                source_values.append(item.text() if item else '')

            fill_values = SequenceGenerator.generate_fill_values(
                source_values, count, self._fill_type
            )

            for i, val in enumerate(fill_values):
                row = end_row + 1 + i
                self._set_cell(row, start_col + col_offset, val)

    def _fill_right(self, start_row, start_col, end_row, end_col, count):
        """Fill rightward."""
        num_rows = end_row - start_row + 1
        num_cols = end_col - start_col + 1

        for row_offset in range(num_rows):
            source_values = []
            for col in range(start_col, end_col + 1):
                item = self.item(start_row + row_offset, col)
                source_values.append(item.text() if item else '')

            fill_values = SequenceGenerator.generate_fill_values(
                source_values, count, self._fill_type
            )

            for i, val in enumerate(fill_values):
                col = end_col + 1 + i
                self._set_cell(start_row + row_offset, col, val)

    def _set_cell(self, row, col, value):
        """Set cell value."""
        item = self.item(row, col)
        if item is None:
            item = QTableWidgetItem(value)
            self.setItem(row, col, item)
        else:
            item.setText(value)

    def find_text(self, text, case_sensitive=False, whole_word=False):
        """Find text in table. Returns list of (row, col) positions."""
        results = []
        if not text:
            return results

        flags = Qt.MatchFlag.MatchContains
        if case_sensitive:
            flags |= Qt.MatchFlag.MatchCaseSensitive

        for row in range(self.rowCount()):
            for col in range(self.columnCount()):
                item = self.item(row, col)
                if item:
                    cell_text = item.text()
                    search_text = text

                    if not case_sensitive:
                        cell_text = cell_text.lower()
                        search_text = search_text.lower()

                    if whole_word:
                        if cell_text == search_text:
                            results.append((row, col))
                    else:
                        if search_text in cell_text:
                            results.append((row, col))

        return results

    def replace_text(self, old_text, new_text, case_sensitive=False, whole_word=False, all_occurrences=False):
        """Replace text in table. Returns count of replacements."""
        count = 0
        positions = self.find_text(old_text, case_sensitive, whole_word)

        if not positions:
            return 0

        if not all_occurrences:
            positions = [positions[0]]

        self._save_state()

        for row, col in positions:
            item = self.item(row, col)
            if item:
                old = item.text()
                if case_sensitive:
                    if whole_word:
                        if old == old_text:
                            item.setText(new_text)
                            count += 1
                    else:
                        item.setText(old.replace(old_text, new_text))
                        count += 1
                else:
                    if whole_word:
                        if old.lower() == old_text.lower():
                            item.setText(new_text)
                            count += 1
                    else:
                        import re
                        pattern = re.compile(re.escape(old_text), re.IGNORECASE)
                        item.setText(pattern.sub(new_text, old))
                        count += 1

        self.data_changed.emit()
        return count

    def paintEvent(self, event):
        """Paint event."""
        super().paintEvent(event)

        painter = QPainter(self.viewport())
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # 绘制填充柄
        sel = self._get_selection_bounds()
        if sel and not self._is_dragging:
            start_row, start_col, end_row, end_col = sel
            index = self.model().index(end_row, end_col)
            rect = self.visualRect(index)

            handle_size = self.HANDLE_SIZE
            x = rect.right() - handle_size + 1
            y = rect.bottom() - handle_size + 1

            painter.setBrush(QBrush(QColor(255, 255, 255)))
            painter.setPen(QPen(QColor(200, 200, 200), 1))
            painter.drawRect(x, y, handle_size, handle_size)

            painter.setBrush(QBrush(QColor(0, 120, 215)))
            painter.setPen(Qt.NoPen)
            painter.drawRect(x + 1, y + 1, handle_size - 2, handle_size - 2)

        # 拖动时绘制预览
        if self._is_dragging and self._selected_range:
            start_row, start_col, end_row, end_col = self._selected_range
            target_row = self._drag_target_row
            target_col = self._drag_target_col

            if target_row > end_row:
                top_left = self.visualRect(self.model().index(end_row + 1, start_col))
                bottom_right = self.visualRect(self.model().index(target_row, end_col))

                preview_rect = QRect(top_left.topLeft(), bottom_right.bottomRight())

                painter.setPen(QPen(QColor(0, 120, 215), 2, Qt.PenStyle.DashLine))
                painter.setBrush(Qt.NoBrush)
                painter.drawRect(preview_rect)

                painter.setPen(QColor(128, 128, 128))
                num_cols = end_col - start_col + 1

                for i, val in enumerate(self._preview_values):
                    cell_row = end_row + 1 + (i // num_cols)
                    cell_col = start_col + (i % num_cols)

                    if cell_row <= target_row and cell_col <= end_col:
                        cell_rect = self.visualRect(self.model().index(cell_row, cell_col))
                        painter.drawText(cell_rect, Qt.AlignmentFlag.AlignCenter, str(val))

            elif target_col > end_col:
                top_left = self.visualRect(self.model().index(start_row, end_col + 1))
                bottom_right = self.visualRect(self.model().index(end_row, target_col))

                preview_rect = QRect(top_left.topLeft(), bottom_right.bottomRight())

                painter.setPen(QPen(QColor(0, 120, 215), 2, Qt.PenStyle.DashLine))
                painter.setBrush(Qt.NoBrush)
                painter.drawRect(preview_rect)

                painter.setPen(QColor(128, 128, 128))
                num_new_cols = target_col - end_col
                num_rows = end_row - start_row + 1

                for i, val in enumerate(self._preview_values):
                    if num_new_cols > 0:
                        cell_row = start_row + (i // num_new_cols)
                        cell_col = end_col + 1 + (i % num_new_cols)

                        if cell_row <= end_row and cell_col <= target_col:
                            cell_rect = self.visualRect(self.model().index(cell_row, cell_col))
                            painter.drawText(cell_rect, Qt.AlignmentFlag.AlignCenter, str(val))

    def _show_context_menu(self, pos):
        """Show context menu."""
        menu = QMenu(self)

        # 填充选项
        fill_menu = menu.addMenu("填充选项")

        auto_action = fill_menu.addAction("自动填充")
        auto_action.triggered.connect(lambda: setattr(self, '_fill_type', self.FILL_AUTO))

        copy_action = fill_menu.addAction("复制")
        copy_action.triggered.connect(lambda: setattr(self, '_fill_type', self.FILL_COPY))

        series_action = fill_menu.addAction("序列")
        series_action.triggered.connect(lambda: setattr(self, '_fill_type', self.FILL_SERIES))

        menu.addSeparator()

        # 行操作
        rows = self._get_selected_rows()
        if rows:
            row_menu = menu.addMenu("行操作")

            insert_above = row_menu.addAction("在上方插入行")
            insert_above.triggered.connect(self.insert_row_above)

            insert_below = row_menu.addAction("在下方插入行")
            insert_below.triggered.connect(self.insert_row_below)

            row_menu.addSeparator()

            delete_rows = row_menu.addAction(f"删除选中的行 ({len(rows)}行)")
            delete_rows.triggered.connect(self.delete_selected_rows)

        # 列操作
        cols = self._get_selected_columns()
        if cols:
            col_menu = menu.addMenu("列操作")

            insert_left = col_menu.addAction("在左侧插入列")
            insert_left.triggered.connect(self.insert_column_left)

            insert_right = col_menu.addAction("在右侧插入列")
            insert_right.triggered.connect(self.insert_column_right)

            col_menu.addSeparator()

            delete_cols = col_menu.addAction(f"删除选中的列 ({len(cols)}列)")
            delete_cols.triggered.connect(self.delete_selected_columns)

        menu.addSeparator()

        # 列宽自适应
        auto_resize = menu.addAction("列宽自适应")
        auto_resize.triggered.connect(self.auto_resize_columns)

        menu.addSeparator()

        # 清空单元格
        clear_action = menu.addAction("清空单元格")
        clear_action.triggered.connect(self._clear_selected)

        menu.exec_(self.mapToGlobal(pos))

    def _clear_selected(self):
        """Clear selected cells."""
        selected = self.selectedItems()
        if selected:
            self._save_state()
            for item in selected:
                item.setText('')
            self.data_changed.emit()

    def load_data(self, data):
        """Load data into table."""
        if not data:
            return

        self._save_state()

        rows = len(data)
        cols = max(len(row) for row in data) if data else 0

        self.setRowCount(max(rows, 100))
        self.setColumnCount(max(cols, 26))

        for row_idx, row_data in enumerate(data):
            for col_idx, value in enumerate(row_data):
                item = QTableWidgetItem(str(value))
                self.setItem(row_idx, col_idx, item)

        self.clear_undo_redo()
        self.data_changed.emit()

    def get_data(self):
        """Get table data."""
        max_row = 0
        max_col = 0
        for row in range(self.rowCount()):
            for col in range(self.columnCount()):
                item = self.item(row, col)
                if item and item.text().strip():
                    max_row = max(max_row, row)
                    max_col = max(max_col, col)

        data = []
        for row in range(max_row + 1):
            row_data = []
            for col in range(max_col + 1):
                item = self.item(row, col)
                row_data.append(item.text() if item else '')
            data.append(row_data)

        return data
