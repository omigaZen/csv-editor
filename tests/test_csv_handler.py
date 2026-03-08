"""
Unit tests for CSVHandler class.
"""

import pytest
import os
import tempfile
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from csv_handler import CSVHandler


class TestCSVHandlerRead:
    """Tests for CSV reading functionality."""

    def test_read_simple_csv(self):
        """Test reading a simple CSV file."""
        handler = CSVHandler()
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False,
                                         newline='', encoding='utf-8') as f:
            f.write('a,b,c\n1,2,3\n')
            filepath = f.name

        try:
            data, success = handler.read_file(filepath)
            assert success is True
            assert data == [['a', 'b', 'c'], ['1', '2', '3']]
        finally:
            os.unlink(filepath)

    def test_read_nonexistent_file(self):
        """Test reading a file that doesn't exist."""
        handler = CSVHandler()
        data, success = handler.read_file('/nonexistent/path/file.csv')
        assert success is False
        assert data == []

    def test_read_csv_with_quotes(self):
        """Test reading CSV with quoted fields."""
        handler = CSVHandler()
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False,
                                         newline='', encoding='utf-8') as f:
            f.write('"a,b",c\n"hello world",test\n')
            filepath = f.name

        try:
            data, success = handler.read_file(filepath)
            assert success is True
            assert data[0][0] == 'a,b'
        finally:
            os.unlink(filepath)

    def test_read_csv_with_different_delimiter(self):
        """Test reading CSV with semicolon delimiter."""
        handler = CSVHandler(delimiter=';')
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False,
                                         newline='', encoding='utf-8') as f:
            f.write('a;b;c\n1;2;3\n')
            filepath = f.name

        try:
            data, success = handler.read_file(filepath)
            assert success is True
            assert data == [['a', 'b', 'c'], ['1', '2', '3']]
        finally:
            os.unlink(filepath)


class TestCSVHandlerWrite:
    """Tests for CSV writing functionality."""

    def test_write_simple_csv(self):
        """Test writing a simple CSV file."""
        handler = CSVHandler()
        data = [['a', 'b', 'c'], ['1', '2', '3']]

        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False,
                                         newline='', encoding='utf-8') as f:
            filepath = f.name

        try:
            success = handler.write_file(filepath, data)
            assert success is True

            # Verify content
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            assert 'a,b,c' in content
            assert '1,2,3' in content
        finally:
            os.unlink(filepath)

    def test_write_csv_with_quotes(self):
        """Test writing CSV with fields containing delimiter."""
        handler = CSVHandler()
        data = [['a,b', 'c'], ['hello, world', 'test']]

        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False,
                                         newline='', encoding='utf-8') as f:
            filepath = f.name

        try:
            success = handler.write_file(filepath, data)
            assert success is True

            # Verify quoting
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            assert '"a,b"' in content
        finally:
            os.unlink(filepath)


class TestCSVHandlerString:
    """Tests for string-based CSV operations."""

    def test_read_string(self):
        """Test parsing CSV from string."""
        handler = CSVHandler()
        content = 'a,b,c\n1,2,3\n'
        data = handler.read_string(content)
        assert data == [['a', 'b', 'c'], ['1', '2', '3']]

    def test_write_string(self):
        """Test converting data to CSV string."""
        handler = CSVHandler()
        data = [['a', 'b', 'c'], ['1', '2', '3']]
        result = handler.write_string(data)
        assert 'a,b,c' in result
        assert '1,2,3' in result

    def test_roundtrip(self):
        """Test that write->read preserves data."""
        handler = CSVHandler()
        original = [['a', 'b', 'c'], ['1', '2', '3']]
        csv_string = handler.write_string(original)
        parsed = handler.read_string(csv_string)
        assert parsed == original


class TestCSVHandlerDimensions:
    """Tests for dimension calculations."""

    def test_get_dimensions(self):
        """Test getting data dimensions."""
        handler = CSVHandler()
        data = [['a', 'b', 'c'], ['1', '2', '3', '4'], ['x', 'y']]
        rows, cols = handler.get_dimensions(data)
        assert rows == 3
        assert cols == 4  # Max column count

    def test_get_dimensions_empty(self):
        """Test dimensions of empty data."""
        handler = CSVHandler()
        rows, cols = handler.get_dimensions([])
        assert rows == 0
        assert cols == 0


class TestCSVHandlerNormalize:
    """Tests for data normalization."""

    def test_normalize_columns(self):
        """Test normalizing to consistent column count."""
        handler = CSVHandler()
        data = [['a', 'b'], ['1', '2', '3'], ['x']]
        result = handler.normalize_data(data)
        assert len(result) == 3
        assert all(len(row) == 3 for row in result)
        assert result[0] == ['a', 'b', '']
        assert result[1] == ['1', '2', '3']
        assert result[2] == ['x', '', '']

    def test_normalize_with_target_dimensions(self):
        """Test normalizing to specific dimensions."""
        handler = CSVHandler()
        data = [['a', 'b'], ['1', '2', '3']]
        result = handler.normalize_data(data, rows=4, cols=5)
        assert len(result) == 4
        assert all(len(row) == 5 for row in result)

    def test_normalize_empty_data(self):
        """Test normalizing empty data."""
        handler = CSVHandler()
        result = handler.normalize_data([])
        assert result == []


class TestCSVHandlerDetectDelimiter:
    """Tests for delimiter detection."""

    def test_detect_comma(self):
        """Test detecting comma delimiter."""
        handler = CSVHandler()
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False,
                                         newline='', encoding='utf-8') as f:
            f.write('a,b,c\n1,2,3\n')
            filepath = f.name

        try:
            delimiter = handler.detect_delimiter(filepath)
            assert delimiter == ','
        finally:
            os.unlink(filepath)

    def test_detect_semicolon(self):
        """Test detecting semicolon delimiter."""
        handler = CSVHandler()
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False,
                                         newline='', encoding='utf-8') as f:
            f.write('a;b;c\n1;2;3\n')
            filepath = f.name

        try:
            delimiter = handler.detect_delimiter(filepath)
            assert delimiter == ';'
        finally:
            os.unlink(filepath)

    def test_detect_tab(self):
        """Test detecting tab delimiter."""
        handler = CSVHandler()
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False,
                                         newline='', encoding='utf-8') as f:
            f.write('a\tb\tc\n1\t2\t3\n')
            filepath = f.name

        try:
            delimiter = handler.detect_delimiter(filepath)
            assert delimiter == '\t'
        finally:
            os.unlink(filepath)
