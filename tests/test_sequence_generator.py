"""
Unit tests for SequenceGenerator class.
"""

import pytest
from datetime import datetime, timedelta
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from sequence_generator import SequenceGenerator


class TestSequenceGeneratorDetect:
    """Tests for sequence type detection."""

    def test_detect_number_sequence(self):
        """Test detection of numeric sequences."""
        assert SequenceGenerator.detect_sequence_type(['1', '2', '3']) == 'number'
        assert SequenceGenerator.detect_sequence_type(['10', '20', '30']) == 'number'
        assert SequenceGenerator.detect_sequence_type(['1.5', '2.5', '3.5']) == 'number'

    def test_detect_date_sequence(self):
        """Test detection of date sequences."""
        assert SequenceGenerator.detect_sequence_type(['2024-01-01', '2024-01-02']) == 'date'
        assert SequenceGenerator.detect_sequence_type(['2024/01/01', '2024/01/02']) == 'date'

    def test_detect_month_cn_sequence(self):
        """Test detection of Chinese month sequences."""
        assert SequenceGenerator.detect_sequence_type(['一月', '二月', '三月']) == 'month_cn'

    def test_detect_month_en_sequence(self):
        """Test detection of English month sequences."""
        assert SequenceGenerator.detect_sequence_type(['January', 'February']) == 'month_en'
        assert SequenceGenerator.detect_sequence_type(['Jan', 'Feb', 'Mar']) == 'month_en_short'

    def test_detect_weekday_sequence(self):
        """Test detection of weekday sequences."""
        assert SequenceGenerator.detect_sequence_type(['星期一', '星期二']) == 'weekday_cn'
        assert SequenceGenerator.detect_sequence_type(['Monday', 'Tuesday']) == 'weekday_en'
        assert SequenceGenerator.detect_sequence_type(['Mon', 'Tue', 'Wed']) == 'weekday_en_short'

    def test_detect_text_sequence(self):
        """Test detection of plain text."""
        assert SequenceGenerator.detect_sequence_type(['Hello', 'World']) == 'text'
        assert SequenceGenerator.detect_sequence_type(['Apple']) == 'text'

    def test_detect_empty_list(self):
        """Test detection with empty list."""
        assert SequenceGenerator.detect_sequence_type([]) == 'unknown'


class TestSequenceGeneratorNumbers:
    """Tests for numeric sequence generation."""

    def test_simple_increment(self):
        """Test simple +1 increment."""
        values = ['1', '2', '3']
        result = SequenceGenerator.generate_sequence(values, 3)
        assert result == ['4', '5', '6']

    def test_custom_step(self):
        """Test custom step value."""
        values = ['10', '20', '30']
        result = SequenceGenerator.generate_sequence(values, 3)
        assert result == ['40', '50', '60']

    def test_negative_step(self):
        """Test negative step value."""
        values = ['10', '8', '6']
        result = SequenceGenerator.generate_sequence(values, 3)
        assert result == ['4', '2', '0']

    def test_decimal_numbers(self):
        """Test decimal number sequence."""
        values = ['1.5', '2.5', '3.5']
        result = SequenceGenerator.generate_sequence(values, 2)
        assert result == ['4.5', '5.5']

    def test_single_value_defaults_to_step_one(self):
        """Test that single value defaults to +1 increment."""
        values = ['5']
        result = SequenceGenerator.generate_sequence(values, 3)
        assert result == ['6', '7', '8']


class TestSequenceGeneratorDates:
    """Tests for date sequence generation."""

    def test_daily_increment(self):
        """Test daily date increment."""
        values = ['2024-01-01', '2024-01-02', '2024-01-03']
        result = SequenceGenerator.generate_sequence(values, 3)
        assert result == ['2024-01-04', '2024-01-05', '2024-01-06']

    def test_weekly_increment(self):
        """Test weekly date increment."""
        values = ['2024-01-01', '2024-01-08']
        result = SequenceGenerator.generate_sequence(values, 2)
        assert result == ['2024-01-15', '2024-01-22']

    def test_monthly_increment(self):
        """Test monthly date increment (30 days)."""
        values = ['2024-01-01', '2024-01-31']
        result = SequenceGenerator.generate_sequence(values, 1)
        assert result == ['2024-03-01']

    def test_single_date_defaults_to_daily(self):
        """Test that single date defaults to +1 day."""
        values = ['2024-01-01']
        result = SequenceGenerator.generate_sequence(values, 3)
        assert result == ['2024-01-02', '2024-01-03', '2024-01-04']


class TestSequenceGeneratorMonths:
    """Tests for month name sequence generation."""

    def test_chinese_months(self):
        """Test Chinese month sequence."""
        values = ['一月', '二月', '三月']
        result = SequenceGenerator.generate_sequence(values, 3)
        assert result == ['四月', '五月', '六月']

    def test_english_months(self):
        """Test English month sequence."""
        values = ['January', 'February']
        result = SequenceGenerator.generate_sequence(values, 2)
        assert result == ['March', 'April']

    def test_month_wraparound(self):
        """Test month sequence wraps around at year end."""
        values = ['November', 'December']
        result = SequenceGenerator.generate_sequence(values, 2)
        assert result == ['January', 'February']

    def test_short_month_names(self):
        """Test short English month names."""
        values = ['Jan', 'Feb', 'Mar']
        result = SequenceGenerator.generate_sequence(values, 2)
        assert result == ['Apr', 'May']


class TestSequenceGeneratorWeekdays:
    """Tests for weekday sequence generation."""

    def test_chinese_weekdays(self):
        """Test Chinese weekday sequence."""
        values = ['星期一', '星期二']
        result = SequenceGenerator.generate_sequence(values, 3)
        assert result == ['星期三', '星期四', '星期五']

    def test_english_weekdays(self):
        """Test English weekday sequence."""
        values = ['Monday', 'Tuesday', 'Wednesday']
        result = SequenceGenerator.generate_sequence(values, 2)
        assert result == ['Thursday', 'Friday']

    def test_weekday_wraparound(self):
        """Test weekday sequence wraps around at week end."""
        values = ['Saturday', 'Sunday']
        result = SequenceGenerator.generate_sequence(values, 2)
        assert result == ['Monday', 'Tuesday']

    def test_short_weekday_names(self):
        """Test short English weekday names."""
        values = ['Mon', 'Tue', 'Wed']
        result = SequenceGenerator.generate_sequence(values, 2)
        assert result == ['Thu', 'Fri']


class TestSequenceGeneratorFillValues:
    """Tests for fill values generation with different modes."""

    def test_copy_mode(self):
        """Test copy mode duplicates last value."""
        values = ['1', '2', '3']
        result = SequenceGenerator.generate_fill_values(values, 3, fill_type='copy')
        assert result == ['3', '3', '3']

    def test_series_mode(self):
        """Test series mode generates sequence."""
        values = ['1', '2', '3']
        result = SequenceGenerator.generate_fill_values(values, 3, fill_type='series')
        assert result == ['4', '5', '6']

    def test_auto_mode_with_numbers(self):
        """Test auto mode detects and generates number sequence."""
        values = ['1', '2', '3']
        result = SequenceGenerator.generate_fill_values(values, 3, fill_type='auto')
        assert result == ['4', '5', '6']

    def test_auto_mode_with_text(self):
        """Test auto mode copies text values."""
        values = ['Hello', 'World']
        result = SequenceGenerator.generate_fill_values(values, 3, fill_type='auto')
        assert result == ['World', 'World', 'World']

    def test_zero_count_returns_empty(self):
        """Test that count of 0 returns empty list."""
        values = ['1', '2', '3']
        result = SequenceGenerator.generate_sequence(values, 0)
        assert result == []
