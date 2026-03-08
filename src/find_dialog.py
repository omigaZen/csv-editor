"""
Find and Replace dialog for CSV Editor.
"""

from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                              QLineEdit, QPushButton, QCheckBox, QGroupBox,
                              QMessageBox)
from PySide6.QtCore import Qt


class FindReplaceDialog(QDialog):
    """Dialog for find and replace functionality."""

    def __init__(self, table_widget, parent=None):
        super().__init__(parent)
        self._table = table_widget
        self._find_results = []
        self._current_index = -1

        self.setWindowTitle("查找和替换")
        self.setMinimumWidth(400)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowType.WindowContextHelpButtonHint)

        self._setup_ui()

    def _setup_ui(self):
        """Setup dialog UI."""
        layout = QVBoxLayout(self)

        # Find group
        find_group = QGroupBox("查找")
        find_layout = QVBoxLayout(find_group)

        find_input_layout = QHBoxLayout()
        find_input_layout.addWidget(QLabel("查找内容:"))
        self._find_edit = QLineEdit()
        self._find_edit.textChanged.connect(self._on_find_text_changed)
        find_input_layout.addWidget(self._find_edit)
        find_layout.addLayout(find_input_layout)

        # Find options
        options_layout = QHBoxLayout()
        self._case_sensitive = QCheckBox("区分大小写")
        self._whole_word = QCheckBox("全字匹配")
        options_layout.addWidget(self._case_sensitive)
        options_layout.addWidget(self._whole_word)
        options_layout.addStretch()
        find_layout.addLayout(options_layout)

        # Find buttons
        find_btn_layout = QHBoxLayout()
        self._find_btn = QPushButton("查找下一个")
        self._find_btn.clicked.connect(self._find_next)
        find_btn_layout.addWidget(self._find_btn)

        self._find_all_btn = QPushButton("查找全部")
        self._find_all_btn.clicked.connect(self._find_all)
        find_btn_layout.addWidget(self._find_all_btn)

        find_btn_layout.addStretch()
        find_layout.addLayout(find_btn_layout)

        layout.addWidget(find_group)

        # Replace group
        replace_group = QGroupBox("替换")
        replace_layout = QVBoxLayout(replace_group)

        replace_input_layout = QHBoxLayout()
        replace_input_layout.addWidget(QLabel("替换为:"))
        self._replace_edit = QLineEdit()
        replace_input_layout.addWidget(self._replace_edit)
        replace_layout.addLayout(replace_input_layout)

        # Replace buttons
        replace_btn_layout = QHBoxLayout()
        self._replace_btn = QPushButton("替换")
        self._replace_btn.clicked.connect(self._replace)
        replace_btn_layout.addWidget(self._replace_btn)

        self._replace_all_btn = QPushButton("全部替换")
        self._replace_all_btn.clicked.connect(self._replace_all)
        replace_btn_layout.addWidget(self._replace_all_btn)

        replace_btn_layout.addStretch()
        replace_layout.addLayout(replace_btn_layout)

        layout.addWidget(replace_group)

        # Status
        self._status_label = QLabel("")
        layout.addWidget(self._status_label)

        # Close button
        close_layout = QHBoxLayout()
        close_layout.addStretch()
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.close)
        close_layout.addWidget(close_btn)
        layout.addLayout(close_layout)

    def _on_find_text_changed(self):
        """Reset find results when text changes."""
        self._find_results = []
        self._current_index = -1
        self._status_label.setText("")

    def _find_next(self):
        """Find next occurrence."""
        text = self._find_edit.text()
        if not text:
            return

        if not self._find_results:
            self._find_results = self._table.find_text(
                text,
                self._case_sensitive.isChecked(),
                self._whole_word.isChecked()
            )
            self._current_index = -1

        if not self._find_results:
            self._status_label.setText("未找到匹配项")
            return

        self._current_index = (self._current_index + 1) % len(self._find_results)
        row, col = self._find_results[self._current_index]

        # Select and scroll to the cell
        self._table.clearSelection()
        item = self._table.item(row, col)
        if item:
            item.setSelected(True)
        self._table.setCurrentCell(row, col)
        self._table.scrollToItem(item)

        self._status_label.setText(f"第 {self._current_index + 1} / {len(self._find_results)} 个匹配项")

    def _find_all(self):
        """Find all occurrences."""
        text = self._find_edit.text()
        if not text:
            return

        self._find_results = self._table.find_text(
            text,
            self._case_sensitive.isChecked(),
            self._whole_word.isChecked()
        )
        self._current_index = -1

        if not self._find_results:
            self._status_label.setText("未找到匹配项")
        else:
            self._status_label.setText(f"找到 {len(self._find_results)} 个匹配项")

            # Highlight all results
            self._table.clearSelection()
            for row, col in self._find_results:
                item = self._table.item(row, col)
                if item:
                    item.setSelected(True)

    def _replace(self):
        """Replace current occurrence."""
        old_text = self._find_edit.text()
        new_text = self._replace_edit.text()

        if not old_text:
            return

        count = self._table.replace_text(
            old_text, new_text,
            self._case_sensitive.isChecked(),
            self._whole_word.isChecked(),
            all_occurrences=False
        )

        if count > 0:
            self._status_label.setText(f"已替换 {count} 处")
            self._find_results = []
            self._current_index = -1
        else:
            self._status_label.setText("未找到匹配项")

    def _replace_all(self):
        """Replace all occurrences."""
        old_text = self._find_edit.text()
        new_text = self._replace_edit.text()

        if not old_text:
            return

        count = self._table.replace_text(
            old_text, new_text,
            self._case_sensitive.isChecked(),
            self._whole_word.isChecked(),
            all_occurrences=True
        )

        if count > 0:
            self._status_label.setText(f"已替换 {count} 处")
            self._find_results = []
            self._current_index = -1
        else:
            self._status_label.setText("未找到匹配项")

    def showEvent(self, event):
        """Handle show event."""
        super().showEvent(event)
        self._find_edit.setFocus()
        self._find_edit.selectAll()
