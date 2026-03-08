"""
Sequence generator for fill handle functionality.
Supports numbers, dates, months, weekdays, and custom patterns.
"""

import re
from datetime import datetime, timedelta
from typing import List, Optional, Tuple


class SequenceGenerator:
    """Generate sequences for fill handle operations."""

    # Month names in Chinese and English
    MONTHS_CN = ['一月', '二月', '三月', '四月', '五月', '六月',
                 '七月', '八月', '九月', '十月', '十一月', '十二月']
    MONTHS_EN = ['January', 'February', 'March', 'April', 'May', 'June',
                 'July', 'August', 'September', 'October', 'November', 'December']
    MONTHS_EN_SHORT = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                       'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

    # Weekday names
    WEEKDAYS_CN = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日']
    WEEKDAYS_EN = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    WEEKDAYS_EN_SHORT = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']

    # Common date formats to detect
    DATE_FORMATS = [
        '%Y-%m-%d',      # 2024-01-15
        '%Y/%m/%d',      # 2024/01/15
        '%d-%m-%Y',      # 15-01-2024
        '%d/%m/%Y',      # 15/01/2024
        '%m-%d-%Y',      # 01-15-2024
        '%m/%d/%Y',      # 01/15/2024
        '%Y%m%d',        # 20240115
    ]

    @classmethod
    def detect_sequence_type(cls, values: List[str]) -> str:
        """
        Detect the type of sequence from a list of values.

        Args:
            values: List of string values from selected cells

        Returns:
            Type identifier: 'number', 'date', 'month_cn', 'month_en',
                            'month_en_short', 'weekday_cn', 'weekday_en',
                            'weekday_en_short', 'text', 'unknown'
        """
        if not values:
            return 'unknown'

        # Check for month names
        if all(v in cls.MONTHS_CN for v in values):
            return 'month_cn'
        if all(v in cls.MONTHS_EN for v in values):
            return 'month_en'
        if all(v in cls.MONTHS_EN_SHORT for v in values):
            return 'month_en_short'

        # Check for weekdays
        if all(v in cls.WEEKDAYS_CN for v in values):
            return 'weekday_cn'
        if all(v in cls.WEEKDAYS_EN for v in values):
            return 'weekday_en'
        if all(v in cls.WEEKDAYS_EN_SHORT for v in values):
            return 'weekday_en_short'

        # Check for dates
        if cls._try_parse_date(values[0]):
            return 'date'

        # Check for numbers
        if cls._is_number_sequence(values):
            return 'number'

        return 'text'

    @classmethod
    def _is_number_sequence(cls, values: List[str]) -> bool:
        """Check if all values can be parsed as numbers."""
        try:
            for v in values:
                float(v.replace(',', ''))
            return True
        except (ValueError, AttributeError):
            return False

    @classmethod
    def _try_parse_date(cls, value: str) -> Optional[datetime]:
        """Try to parse a date string using known formats."""
        for fmt in cls.DATE_FORMATS:
            try:
                return datetime.strptime(value, fmt)
            except ValueError:
                continue
        return None

    @classmethod
    def _get_date_format(cls, value: str) -> Optional[str]:
        """Get the date format string for a date value."""
        for fmt in cls.DATE_FORMATS:
            try:
                datetime.strptime(value, fmt)
                return fmt
            except ValueError:
                continue
        return None

    @classmethod
    def generate_sequence(cls, values: List[str], count: int) -> List[str]:
        """
        Generate a sequence continuation based on input values.

        Args:
            values: Initial values to base the sequence on
            count: Number of new values to generate

        Returns:
            List of generated string values
        """
        if count <= 0:
            return []

        seq_type = cls.detect_sequence_type(values)

        if seq_type == 'number':
            return cls._generate_number_sequence(values, count)
        elif seq_type == 'date':
            return cls._generate_date_sequence(values, count)
        elif seq_type == 'month_cn':
            return cls._generate_month_sequence(values, count, cls.MONTHS_CN)
        elif seq_type == 'month_en':
            return cls._generate_month_sequence(values, count, cls.MONTHS_EN)
        elif seq_type == 'month_en_short':
            return cls._generate_month_sequence(values, count, cls.MONTHS_EN_SHORT)
        elif seq_type == 'weekday_cn':
            return cls._generate_weekday_sequence(values, count, cls.WEEKDAYS_CN)
        elif seq_type == 'weekday_en':
            return cls._generate_weekday_sequence(values, count, cls.WEEKDAYS_EN)
        elif seq_type == 'weekday_en_short':
            return cls._generate_weekday_sequence(values, count, cls.WEEKDAYS_EN_SHORT)
        else:
            # Default: copy the last value
            return [values[-1]] * count

    @classmethod
    def _generate_number_sequence(cls, values: List[str], count: int) -> List[str]:
        """Generate a numeric sequence."""
        # Parse numbers
        numbers = []
        has_decimals = False
        for v in values:
            try:
                num = float(v.replace(',', ''))
                numbers.append(num)
                if '.' in v:
                    has_decimals = True
            except ValueError:
                pass

        if len(numbers) < 1:
            return [values[-1]] * count

        # Determine step
        if len(numbers) >= 2:
            step = numbers[-1] - numbers[-2]
        else:
            step = 1

        # Generate new values
        result = []
        current = numbers[-1]
        for _ in range(count):
            current += step
            if has_decimals:
                result.append(str(current))
            else:
                result.append(str(int(current)))

        return result

    @classmethod
    def _generate_date_sequence(cls, values: List[str], count: int) -> List[str]:
        """Generate a date sequence."""
        dates = []
        date_format = None

        for v in values:
            date_format = cls._get_date_format(v)
            if date_format:
                dates.append(datetime.strptime(v, date_format))

        if len(dates) < 1:
            return [values[-1]] * count

        # Determine step (in days)
        if len(dates) >= 2:
            delta = dates[-1] - dates[-2]
            step_days = delta.days
        else:
            step_days = 1

        # Generate new values
        result = []
        current = dates[-1]
        for _ in range(count):
            current = current + timedelta(days=step_days)
            result.append(current.strftime(date_format))

        return result

    @classmethod
    def _generate_month_sequence(cls, values: List[str], count: int,
                                  month_list: List[str]) -> List[str]:
        """Generate a month name sequence."""
        indices = [month_list.index(v) for v in values if v in month_list]

        if len(indices) < 1:
            return [values[-1]] * count

        # Determine step
        if len(indices) >= 2:
            step = indices[-1] - indices[-2]
        else:
            step = 1

        # Generate new values
        result = []
        current_idx = indices[-1]
        for _ in range(count):
            current_idx = (current_idx + step) % 12
            result.append(month_list[current_idx])

        return result

    @classmethod
    def _generate_weekday_sequence(cls, values: List[str], count: int,
                                    weekday_list: List[str]) -> List[str]:
        """Generate a weekday name sequence."""
        indices = [weekday_list.index(v) for v in values if v in weekday_list]

        if len(indices) < 1:
            return [values[-1]] * count

        # Determine step
        if len(indices) >= 2:
            step = indices[-1] - indices[-2]
        else:
            step = 1

        # Generate new values
        result = []
        current_idx = indices[-1]
        for _ in range(count):
            current_idx = (current_idx + step) % 7
            result.append(weekday_list[current_idx])

        return result

    @classmethod
    def generate_fill_values(cls, values: List[str], count: int,
                              fill_type: str = 'auto') -> List[str]:
        """
        Generate fill values with specified fill type.

        Args:
            values: Source values
            count: Number of values to generate
            fill_type: 'auto', 'copy', 'series'

        Returns:
            List of generated values
        """
        if fill_type == 'copy':
            # Simply copy the last value
            return [values[-1]] * count
        elif fill_type == 'series':
            return cls.generate_sequence(values, count)
        else:  # auto
            seq_type = cls.detect_sequence_type(values)
            if seq_type == 'text':
                return [values[-1]] * count
            else:
                return cls.generate_sequence(values, count)
