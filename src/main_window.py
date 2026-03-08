"""
Main window for the CSV Editor application.
"""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PySide6.QtWidgets import (QMainWindow, QMenuBar, QMenu, QFileDialog,
                              QToolBar, QMessageBox, QStatusBar, QLabel,
                              QTabWidget, QWidget, QVBoxLayout)
from PySide6.QtCore import Qt, QSize, Signal
from PySide6.QtGui import QIcon, QKeySequence, QAction

from table_widget import TableWidgetWithFillHandle
from csv_handler import CSVHandler
from find_dialog import FindReplaceDialog


class TabWidget(QWidget):
    """Widget containing a table and its associated data."""

    # Signal for modification changes
    modification_changed = Signal(bool)

    def __init__(self, filepath=None, parent=None):
        super().__init__(parent)
        self._filepath = filepath
        self._modified = False
        self._csv_handler = CSVHandler()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self._table = TableWidgetWithFillHandle()
        layout.addWidget(self._table)

        self._table.itemChanged.connect(self._on_data_changed)
        self._table.data_changed.connect(self._on_data_changed)

    @property
    def table(self):
        return self._table

    @property
    def filepath(self):
        return self._filepath

    @filepath.setter
    def filepath(self, value):
        self._filepath = value

    @property
    def modified(self):
        return self._modified

    @modified.setter
    def modified(self, value):
        self._modified = value

    @property
    def csv_handler(self):
        return self._csv_handler

    @csv_handler.setter
    def csv_handler(self, value):
        self._csv_handler = value

    def _on_data_changed(self):
        if not self._modified:
            self._modified = True
            self.modification_changed.emit(True)


class MainWindow(QMainWindow):
    """Main application window for CSV Editor."""

    def __init__(self):
        super().__init__()

        self._find_dialog = None

        self._setup_ui()
        self._setup_menus()
        self._setup_toolbar()
        self._setup_statusbar()

        # Create initial tab
        self._new_tab()

    def _setup_ui(self):
        """Setup the main UI components."""
        self.setWindowTitle("CSV 编辑器")
        self.setMinimumSize(800, 600)
        self.resize(1024, 768)

        # Central widget - tab widget
        self._tab_widget = QTabWidget()
        self._tab_widget.setTabsClosable(True)
        self._tab_widget.setMovable(True)
        self._tab_widget.tabCloseRequested.connect(self._close_tab)
        self._tab_widget.currentChanged.connect(self._on_tab_changed)
        self.setCentralWidget(self._tab_widget)

    def _setup_menus(self):
        """Setup menu bar."""
        menubar = self.menuBar()

        # File menu
        file_menu = menubar.addMenu("文件(&F)")

        new_action = QAction("新建(&N)", self)
        new_action.setShortcut(QKeySequence.StandardKey.New)
        new_action.triggered.connect(self._new_file)
        file_menu.addAction(new_action)

        open_action = QAction("打开(&O)...", self)
        open_action.setShortcut(QKeySequence.StandardKey.Open)
        open_action.triggered.connect(self._open_file)
        file_menu.addAction(open_action)

        file_menu.addSeparator()

        save_action = QAction("保存(&S)", self)
        save_action.setShortcut(QKeySequence.StandardKey.Save)
        save_action.triggered.connect(self._save_file)
        file_menu.addAction(save_action)

        save_as_action = QAction("另存为(&A)...", self)
        save_as_action.setShortcut(QKeySequence.StandardKey.SaveAs)
        save_as_action.triggered.connect(self._save_file_as)
        file_menu.addAction(save_as_action)

        file_menu.addSeparator()

        exit_action = QAction("退出(&X)", self)
        exit_action.setShortcut(QKeySequence.StandardKey.Quit)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # Edit menu
        edit_menu = menubar.addMenu("编辑(&E)")

        self._undo_action = QAction("撤回(&U)", self)
        self._undo_action.setShortcut(QKeySequence.StandardKey.Undo)
        self._undo_action.triggered.connect(self._undo)
        self._undo_action.setEnabled(False)
        edit_menu.addAction(self._undo_action)

        self._redo_action = QAction("前进(&R)", self)
        self._redo_action.setShortcut(QKeySequence.StandardKey.Redo)
        self._redo_action.triggered.connect(self._redo)
        self._redo_action.setEnabled(False)
        edit_menu.addAction(self._redo_action)

        edit_menu.addSeparator()

        cut_action = QAction("剪切(&X)", self)
        cut_action.setShortcut(QKeySequence.StandardKey.Cut)
        cut_action.triggered.connect(self._cut)
        edit_menu.addAction(cut_action)

        copy_action = QAction("复制(&C)", self)
        copy_action.setShortcut(QKeySequence.StandardKey.Copy)
        copy_action.triggered.connect(self._copy)
        edit_menu.addAction(copy_action)

        paste_action = QAction("粘贴(&V)", self)
        paste_action.setShortcut(QKeySequence.StandardKey.Paste)
        paste_action.triggered.connect(self._paste)
        edit_menu.addAction(paste_action)

        edit_menu.addSeparator()

        delete_action = QAction("删除(&D)", self)
        delete_action.setShortcut(QKeySequence.StandardKey.Delete)
        delete_action.triggered.connect(self._delete)
        edit_menu.addAction(delete_action)

        edit_menu.addSeparator()

        find_action = QAction("查找和替换(&F)...", self)
        find_action.setShortcut(QKeySequence.StandardKey.Find)
        find_action.triggered.connect(self._show_find_dialog)
        edit_menu.addAction(find_action)

        edit_menu.addSeparator()

        select_all_action = QAction("全选(&A)", self)
        select_all_action.setShortcut(QKeySequence.StandardKey.SelectAll)
        select_all_action.triggered.connect(self._select_all)
        edit_menu.addAction(select_all_action)

        # View menu
        view_menu = menubar.addMenu("视图(&V)")

        auto_resize_action = QAction("列宽自适应", self)
        auto_resize_action.triggered.connect(self._auto_resize_columns)
        view_menu.addAction(auto_resize_action)

        # Help menu
        help_menu = menubar.addMenu("帮助(&H)")

        about_action = QAction("关于(&A)", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)

    def _setup_toolbar(self):
        """Setup toolbar."""
        toolbar = self.addToolBar("主工具栏")
        toolbar.setMovable(False)

        toolbar.addAction("新建", self._new_file)
        toolbar.addAction("打开", self._open_file)
        toolbar.addAction("保存", self._save_file)
        toolbar.addSeparator()

        self._toolbar_undo = toolbar.addAction("撤回", self._undo)
        self._toolbar_redo = toolbar.addAction("前进", self._redo)

        toolbar.addSeparator()
        toolbar.addAction("剪切", self._cut)
        toolbar.addAction("复制", self._copy)
        toolbar.addAction("粘贴", self._paste)
        toolbar.addSeparator()
        toolbar.addAction("查找", self._show_find_dialog)

    def _setup_statusbar(self):
        """Setup status bar."""
        self._statusbar = QStatusBar()
        self.setStatusBar(self._statusbar)

        self._status_label = QLabel("就绪")
        self._statusbar.addWidget(self._status_label)

    def _current_tab(self):
        """Get current tab widget."""
        return self._tab_widget.currentWidget()

    def _on_tab_changed(self, index):
        """Handle tab change."""
        self._update_title()
        self._update_undo_redo_actions()

    def _new_tab(self, filepath=None):
        """Create a new tab."""
        tab = TabWidget(filepath)
        tab.modification_changed.connect(lambda m: self._on_tab_modified(tab))
        self._tab_widget.addTab(tab, self._get_tab_name(filepath, False))
        self._tab_widget.setCurrentWidget(tab)
        return tab

    def _on_tab_modified(self, tab):
        """Handle tab modification."""
        self._update_tab_name(tab)
        # Update window title if this is the current tab
        if self._tab_widget.currentWidget() == tab:
            self._update_title()

    def _get_tab_name(self, filepath, modified):
        """Get tab name from filepath."""
        if filepath:
            name = os.path.basename(filepath)
        else:
            name = "未命名"
        return f"*{name}" if modified else name

    def _update_tab_name(self, tab):
        """Update tab name based on filepath and modified state."""
        index = self._tab_widget.indexOf(tab)
        if index >= 0:
            name = self._get_tab_name(tab.filepath, tab.modified)
            self._tab_widget.setTabText(index, name)

    def _update_undo_redo_actions(self):
        """Update undo/redo action states."""
        tab = self._current_tab()
        if tab:
            self._undo_action.setEnabled(tab.table.can_undo())
            self._redo_action.setEnabled(tab.table.can_redo())

            if self._toolbar_undo:
                self._toolbar_undo.setEnabled(tab.table.can_undo())
            if self._toolbar_redo:
                self._toolbar_redo.setEnabled(tab.table.can_redo())

    def _undo(self):
        """Undo last action."""
        tab = self._current_tab()
        if tab and tab.table.undo():
            tab.modified = True
            self._update_tab_name(tab)

    def _redo(self):
        """Redo last undone action."""
        tab = self._current_tab()
        if tab and tab.table.redo():
            tab.modified = True
            self._update_tab_name(tab)

    def _new_file(self):
        """Create a new file."""
        self._new_tab()
        self._status_label.setText("新建文件")

    def _open_file(self):
        """Open a CSV file."""
        filepath, _ = QFileDialog.getOpenFileName(
            self, "打开 CSV 文件", "",
            "CSV 文件 (*.csv);;所有文件 (*.*)"
        )

        if filepath:
            # Check if file is already open
            for i in range(self._tab_widget.count()):
                tab = self._tab_widget.widget(i)
                if tab.filepath == filepath:
                    self._tab_widget.setCurrentIndex(i)
                    return

            self._load_file(filepath)

    def _load_file(self, filepath: str):
        """Load a file into a new tab."""
        # Detect delimiter
        delimiter = CSVHandler().detect_delimiter(filepath)
        csv_handler = CSVHandler(delimiter=delimiter)

        data, success = csv_handler.read_file(filepath)

        if success:
            tab = self._new_tab(filepath)
            tab.csv_handler = csv_handler
            tab.table.load_data(data)
            tab.modified = False
            self._update_tab_name(tab)
            self._update_title()
            self._status_label.setText(f"已加载: {os.path.basename(filepath)}")
        else:
            QMessageBox.warning(self, "错误", "无法打开文件")

    def _save_file(self):
        """Save the current file."""
        tab = self._current_tab()
        if not tab:
            return

        if tab.filepath:
            self._save_to_file(tab, tab.filepath)
        else:
            self._save_file_as()

    def _save_file_as(self):
        """Save the file with a new name."""
        tab = self._current_tab()
        if not tab:
            return

        filepath, _ = QFileDialog.getSaveFileName(
            self, "保存 CSV 文件", "",
            "CSV 文件 (*.csv);;所有文件 (*.*)"
        )

        if filepath:
            self._save_to_file(tab, filepath)

    def _save_to_file(self, tab, filepath: str):
        """Save data to a file."""
        data = tab.table.get_data()
        success = tab.csv_handler.write_file(filepath, data)

        if success:
            tab.filepath = filepath
            tab.modified = False
            self._update_tab_name(tab)
            self._update_title()
            self._status_label.setText(f"已保存: {os.path.basename(filepath)}")
        else:
            QMessageBox.warning(self, "错误", "无法保存文件")

    def _close_tab(self, index):
        """Close a tab."""
        tab = self._tab_widget.widget(index)
        if not tab:
            return

        if tab.modified:
            reply = QMessageBox.question(
                self, "保存更改",
                f"是否保存 '{self._get_tab_name(tab.filepath, False)}' 的更改?",
                QMessageBox.StandardButton.Save | QMessageBox.StandardButton.Discard | QMessageBox.StandardButton.Cancel
            )

            if reply == QMessageBox.StandardButton.Save:
                if tab.filepath:
                    self._save_to_file(tab, tab.filepath)
                else:
                    filepath, _ = QFileDialog.getSaveFileName(
                        self, "保存 CSV 文件", "",
                        "CSV 文件 (*.csv);;所有文件 (*.*)"
                    )
                    if filepath:
                        self._save_to_file(tab, filepath)
                    else:
                        return
            elif reply == QMessageBox.StandardButton.Cancel:
                return

        self._tab_widget.removeTab(index)
        tab.deleteLater()

        # Create new tab if all tabs are closed
        if self._tab_widget.count() == 0:
            self._new_tab()

    def _update_title(self):
        """Update window title."""
        tab = self._current_tab()
        if tab:
            filename = os.path.basename(tab.filepath) if tab.filepath else "未命名"
            modified_marker = "*" if tab.modified else ""
            self.setWindowTitle(f"{filename}{modified_marker} - CSV 编辑器")
        else:
            self.setWindowTitle("CSV 编辑器")

    def _cut(self):
        """Cut selected cells."""
        self._copy()
        self._delete()

    def _copy(self):
        """Copy selected cells to clipboard."""
        tab = self._current_tab()
        if not tab:
            return

        selected = tab.table.selectedItems()
        if not selected:
            return

        rows = [item.row() for item in selected]
        cols = [item.column() for item in selected]
        min_row, max_row = min(rows), max(rows)
        min_col, max_col = min(cols), max(cols)

        lines = []
        for row in range(min_row, max_row + 1):
            row_values = []
            for col in range(min_col, max_col + 1):
                item = tab.table.item(row, col)
                row_values.append(item.text() if item else '')
            lines.append('\t'.join(row_values))

        from PySide6.QtWidgets import QApplication
        clipboard = QApplication.clipboard()
        clipboard.setText('\n'.join(lines))

    def _paste(self):
        """Paste from clipboard."""
        tab = self._current_tab()
        if not tab:
            return

        from PySide6.QtWidgets import QApplication, QTableWidgetItem
        clipboard = QApplication.clipboard()
        text = clipboard.text()

        if not text:
            return

        lines = text.split('\n')
        data = [line.split('\t') for line in lines]

        current = tab.table.currentItem()
        start_row = current.row() if current else 0
        start_col = current.column() if current else 0

        for row_offset, row_data in enumerate(data):
            for col_offset, value in enumerate(row_data):
                row = start_row + row_offset
                col = start_col + col_offset
                if row < tab.table.rowCount() and col < tab.table.columnCount():
                    item = tab.table.item(row, col)
                    if item is None:
                        item = QTableWidgetItem(value)
                        tab.table.setItem(row, col, item)
                    else:
                        item.setText(value)

    def _delete(self):
        """Delete selected cell contents."""
        tab = self._current_tab()
        if tab:
            tab.table._clear_selected()

    def _select_all(self):
        """Select all cells."""
        tab = self._current_tab()
        if tab:
            tab.table.selectAll()

    def _auto_resize_columns(self):
        """Auto resize columns."""
        tab = self._current_tab()
        if tab:
            tab.table.auto_resize_columns()

    def _show_find_dialog(self):
        """Show find and replace dialog."""
        tab = self._current_tab()
        if not tab:
            return

        if self._find_dialog is None:
            self._find_dialog = FindReplaceDialog(tab.table, self)
        else:
            self._find_dialog._table = tab.table

        self._find_dialog.show()
        self._find_dialog.raise_()
        self._find_dialog.activateWindow()

    def _show_about(self):
        """Show about dialog."""
        QMessageBox.about(
            self, "关于 CSV 编辑器",
            "CSV 编辑器 v1.0\n\n"
            "一个简单的 CSV 文件编辑器，\n"
            "支持 Excel 风格的填充柄功能。\n\n"
            "功能特点:\n"
            "- 打开和保存 CSV 文件\n"
            "- 多文件页签切换\n"
            "- 拖动填充柄复制或生成序列\n"
            "- 支持数字、日期、月份等序列\n"
            "- 撤回/前进操作\n"
            "- 插入/删除行列\n"
            "- 查找和替换\n"
            "- 列宽自适应"
        )

    def closeEvent(self, event):
        """Handle window close event."""
        # Check for unsaved changes in all tabs
        for i in range(self._tab_widget.count()):
            tab = self._tab_widget.widget(i)
            if tab and tab.modified:
                self._tab_widget.setCurrentIndex(i)

                reply = QMessageBox.question(
                    self, "保存更改",
                    f"是否保存 '{self._get_tab_name(tab.filepath, False)}' 的更改?",
                    QMessageBox.StandardButton.Save | QMessageBox.StandardButton.Discard | QMessageBox.StandardButton.Cancel
                )

                if reply == QMessageBox.StandardButton.Save:
                    if tab.filepath:
                        self._save_to_file(tab, tab.filepath)
                    else:
                        filepath, _ = QFileDialog.getSaveFileName(
                            self, "保存 CSV 文件", "",
                            "CSV 文件 (*.csv);;所有文件 (*.*)"
                        )
                        if filepath:
                            self._save_to_file(tab, filepath)
                        else:
                            event.ignore()
                            return
                elif reply == QMessageBox.StandardButton.Cancel:
                    event.ignore()
                    return

        event.accept()
