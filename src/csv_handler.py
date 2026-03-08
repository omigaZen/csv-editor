"""
CSV file handler for reading and writing CSV files.
"""

import csv
import os
from typing import List, Optional, Tuple
from io import StringIO


class CSVHandler:
    """Handle CSV file operations."""

    def __init__(self, delimiter: str = ',', quotechar: str = '"'):
        """
        Initialize CSV handler.

        Args:
            delimiter: CSV field delimiter
            quotechar: CSV quote character
        """
        self.delimiter = delimiter
        self.quotechar = quotechar

    def read_file(self, filepath: str, encoding: str = 'utf-8') -> Tuple[List[List[str]], bool]:
        """
        Read a CSV file and return data as 2D list.

        Args:
            filepath: Path to the CSV file
            encoding: File encoding

        Returns:
            Tuple of (data, success)
        """
        try:
            # Try utf-8 first, then gbk for Chinese
            try:
                with open(filepath, 'r', newline='', encoding=encoding) as f:
                    reader = csv.reader(f, delimiter=self.delimiter, quotechar=self.quotechar)
                    data = [row for row in reader]
                return data, True
            except UnicodeDecodeError:
                with open(filepath, 'r', newline='', encoding='gbk') as f:
                    reader = csv.reader(f, delimiter=self.delimiter, quotechar=self.quotechar)
                    data = [row for row in reader]
                return data, True
        except FileNotFoundError:
            return [], False
        except Exception as e:
            return [], False

    def write_file(self, filepath: str, data: List[List[str]],
                   encoding: str = 'utf-8') -> bool:
        """
        Write 2D data to a CSV file.

        Args:
            filepath: Path to the CSV file
            data: 2D list of string values
            encoding: File encoding

        Returns:
            True if successful, False otherwise
        """
        try:
            # Ensure directory exists
            dir_path = os.path.dirname(filepath)
            if dir_path and not os.path.exists(dir_path):
                os.makedirs(dir_path, exist_ok=True)

            with open(filepath, 'w', newline='', encoding=encoding) as f:
                writer = csv.writer(f, delimiter=self.delimiter, quotechar=self.quotechar)
                writer.writerows(data)
            return True
        except Exception as e:
            print(f"Save error: {e}")
            return False

    def read_string(self, content: str) -> List[List[str]]:
        """
        Parse CSV content from a string.

        Args:
            content: CSV formatted string

        Returns:
            2D list of string values
        """
        reader = csv.reader(StringIO(content), delimiter=self.delimiter,
                           quotechar=self.quotechar)
        return [row for row in reader]

    def write_string(self, data: List[List[str]]) -> str:
        """
        Convert 2D data to CSV formatted string.

        Args:
            data: 2D list of string values

        Returns:
            CSV formatted string
        """
        output = StringIO()
        writer = csv.writer(output, delimiter=self.delimiter, quotechar=self.quotechar)
        writer.writerows(data)
        return output.getvalue()

    def get_dimensions(self, data: List[List[str]]) -> Tuple[int, int]:
        """
        Get the dimensions of CSV data.

        Args:
            data: 2D list of string values

        Returns:
            Tuple of (rows, columns)
        """
        if not data:
            return 0, 0
        rows = len(data)
        cols = max(len(row) for row in data) if data else 0
        return rows, cols

    def normalize_data(self, data: List[List[str]],
                       rows: Optional[int] = None,
                       cols: Optional[int] = None) -> List[List[str]]:
        """
        Normalize data to have consistent row lengths.

        Args:
            data: 2D list of string values
            rows: Target number of rows (None to keep current)
            cols: Target number of columns (None to use max)

        Returns:
            Normalized 2D list
        """
        if not data:
            return []

        # Determine target dimensions
        max_cols = max(len(row) for row in data) if data else 0
        target_cols = cols if cols is not None else max_cols
        target_rows = rows if rows is not None else len(data)

        # Normalize rows
        result = []
        for i in range(target_rows):
            if i < len(data):
                row = data[i]
            else:
                row = []

            # Normalize columns
            if len(row) < target_cols:
                row = row + [''] * (target_cols - len(row))
            elif len(row) > target_cols:
                row = row[:target_cols]

            result.append(row)

        return result

    def detect_delimiter(self, filepath: str, encoding: str = 'utf-8') -> str:
        """
        Attempt to detect the delimiter used in a CSV file.

        Args:
            filepath: Path to the CSV file
            encoding: File encoding

        Returns:
            Detected delimiter character
        """
        try:
            with open(filepath, 'r', newline='', encoding=encoding) as f:
                sample = f.read(4096)
        except UnicodeDecodeError:
            try:
                with open(filepath, 'r', newline='', encoding='gbk') as f:
                    sample = f.read(4096)
            except:
                return ','
        except Exception:
            return ','

        # Count potential delimiters
        delimiters = [',', ';', '\t', '|']
        counts = {}

        for d in delimiters:
            counts[d] = sample.count(d)

        # Return the most common delimiter
        return max(counts, key=counts.get)
