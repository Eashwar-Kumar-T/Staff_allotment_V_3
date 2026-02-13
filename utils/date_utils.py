"""
Date manipulation and formatting utilities.

This module provides utility functions for working with dates in the Staff Allotment Application,
including date parsing, formatting, validation, and range generation.
"""

from datetime import datetime, timedelta
from typing import List, Optional, Tuple
import calendar


def parse_date(date_str: str, input_format: str = "%Y-%m-%d") -> Optional[datetime]:
    """
    Parse a date string into a datetime object.

    Args:
        date_str: The date string to parse
        input_format: The format of the input date string (default: "%Y-%m-%d")

    Returns:
        datetime object if parsing succeeds, None otherwise

    Examples:
        >>> parse_date("2024-03-15")
        datetime.datetime(2024, 3, 15, 0, 0)
        >>> parse_date("15-03-2024", "%d-%m-%Y")
        datetime.datetime(2024, 3, 15, 0, 0)
    """
    try:
        return datetime.strptime(date_str, input_format)
    except (ValueError, TypeError):
        return None


def format_date(
    date: datetime,
    output_format: str = "%Y-%m-%d"
) -> str:
    """
    Format a datetime object to a string.

    Args:
        date: The datetime object to format
        output_format: The desired output format (default: "%Y-%m-%d")

    Returns:
        Formatted date string

    Examples:
        >>> format_date(datetime(2024, 3, 15))
        '2024-03-15'
        >>> format_date(datetime(2024, 3, 15), "%d-%m-%Y")
        '15-03-2024'
    """
    return date.strftime(output_format)


def format_date_display(date: datetime) -> str:
    """
    Format a date for display purposes (e.g., "15 March 2024 (Friday)").

    Args:
        date: The datetime object to format

    Returns:
        Formatted date string with day name

    Examples:
        >>> format_date_display(datetime(2024, 3, 15))
        '15 March 2024 (Friday)'
    """
    return date.strftime("%d %B %Y (%A)")


def convert_date_format(
    date_str: str,
    input_format: str = "%Y-%m-%d",
    output_format: str = "%d-%m-%Y"
) -> Optional[str]:
    """
    Convert a date string from one format to another.

    Args:
        date_str: The date string to convert
        input_format: The format of the input date string
        output_format: The desired output format

    Returns:
        Converted date string, or None if parsing fails

    Examples:
        >>> convert_date_format("2024-03-15", "%Y-%m-%d", "%d-%m-%Y")
        '15-03-2024'
    """
    date_obj = parse_date(date_str, input_format)
    if date_obj:
        return format_date(date_obj, output_format)
    return None


def get_month_year(date_str: str, input_format: str = "%Y-%m-%d") -> Tuple[Optional[str], Optional[str]]:
    """
    Extract month name and year from a date string.

    Args:
        date_str: The date string to parse
        input_format: The format of the input date string

    Returns:
        Tuple of (month_name, year) or (None, None) if parsing fails

    Examples:
        >>> get_month_year("2024-03-15")
        ('March', '2024')
    """
    date_obj = parse_date(date_str, input_format)
    if date_obj:
        return (date_obj.strftime("%B"), date_obj.strftime("%Y"))
    return (None, None)


def generate_date_range(
    start_date: datetime,
    end_date: datetime,
    exclude_sundays: bool = True
) -> List[str]:
    """
    Generate a list of dates between start and end date.

    Args:
        start_date: The starting date
        end_date: The ending date
        exclude_sundays: Whether to exclude Sundays from the range (default: True)

    Returns:
        List of date strings in YYYY-MM-DD format

    Examples:
        >>> generate_date_range(datetime(2024, 3, 15), datetime(2024, 3, 18))
        ['2024-03-15', '2024-03-16', '2024-03-18']  # Excludes Sunday (17th)
    """
    dates = []
    current_date = start_date

    while current_date <= end_date:
        # weekday() returns 6 for Sunday
        if not exclude_sundays or current_date.weekday() != 6:
            dates.append(current_date.strftime("%Y-%m-%d"))
        current_date += timedelta(days=1)

    return dates


def validate_date_range(start_date: datetime, end_date: datetime) -> bool:
    """
    Validate that start date is not after end date.

    Args:
        start_date: The starting date
        end_date: The ending date

    Returns:
        True if the range is valid, False otherwise

    Examples:
        >>> validate_date_range(datetime(2024, 3, 15), datetime(2024, 3, 20))
        True
        >>> validate_date_range(datetime(2024, 3, 20), datetime(2024, 3, 15))
        False
    """
    return start_date <= end_date


def is_sunday(date: datetime) -> bool:
    """
    Check if a given date is a Sunday.

    Args:
        date: The datetime object to check

    Returns:
        True if the date is a Sunday, False otherwise

    Examples:
        >>> is_sunday(datetime(2024, 3, 17))  # Sunday
        True
        >>> is_sunday(datetime(2024, 3, 15))  # Friday
        False
    """
    return date.weekday() == 6


def get_day_name(date: datetime) -> str:
    """
    Get the name of the day for a given date.

    Args:
        date: The datetime object

    Returns:
        Day name (e.g., "Monday", "Tuesday")

    Examples:
        >>> get_day_name(datetime(2024, 3, 15))
        'Friday'
    """
    return date.strftime("%A")


def get_weekday_count(start_date: datetime, end_date: datetime, exclude_sundays: bool = True) -> int:
    """
    Count the number of weekdays between two dates.

    Args:
        start_date: The starting date
        end_date: The ending date
        exclude_sundays: Whether to exclude Sundays from the count

    Returns:
        Number of weekdays in the range

    Examples:
        >>> get_weekday_count(datetime(2024, 3, 15), datetime(2024, 3, 20))
        5  # Excludes Sunday
    """
    return len(generate_date_range(start_date, end_date, exclude_sundays))


def add_days(date: datetime, days: int) -> datetime:
    """
    Add a specified number of days to a date.

    Args:
        date: The starting date
        days: Number of days to add (can be negative)

    Returns:
        New datetime object

    Examples:
        >>> add_days(datetime(2024, 3, 15), 5)
        datetime.datetime(2024, 3, 20, 0, 0)
    """
    return date + timedelta(days=days)


def get_current_date_str(date_format: str = "%Y-%m-%d") -> str:
    """
    Get the current date as a formatted string.

    Args:
        date_format: The desired output format

    Returns:
        Current date formatted as string

    Examples:
        >>> get_current_date_str()
        '2024-03-15'
    """
    return datetime.now().strftime(date_format)


def parse_and_convert(
    date_str: str,
    input_format: str = "%Y-%m-%d",
    output_format: str = "%d-%m-%Y"
) -> str:
    """
    Parse a date string and convert it to a different format in one step.
    Commonly used for converting database format to display format.

    Args:
        date_str: The date string to convert
        input_format: The format of the input date string (default: "%Y-%m-%d")
        output_format: The desired output format (default: "%d-%m-%Y")

    Returns:
        Converted date string

    Raises:
        ValueError: If date parsing fails

    Examples:
        >>> parse_and_convert("2024-03-15")
        '15-03-2024'
    """
    date_obj = datetime.strptime(date_str, input_format)
    return date_obj.strftime(output_format)


def is_valid_date_string(date_str: str, date_format: str = "%Y-%m-%d") -> bool:
    """
    Check if a string represents a valid date in the specified format.

    Args:
        date_str: The date string to validate
        date_format: The expected format

    Returns:
        True if valid, False otherwise

    Examples:
        >>> is_valid_date_string("2024-03-15")
        True
        >>> is_valid_date_string("2024-13-45")
        False
    """
    return parse_date(date_str, date_format) is not None


def get_month_name(date: datetime) -> str:
    """
    Get the full month name from a datetime object.

    Args:
        date: The datetime object

    Returns:
        Full month name (e.g., "March")

    Examples:
        >>> get_month_name(datetime(2024, 3, 15))
        'March'
    """
    return date.strftime("%B")


def get_year(date: datetime) -> str:
    """
    Get the year from a datetime object as a string.

    Args:
        date: The datetime object

    Returns:
        Year as string (e.g., "2024")

    Examples:
        >>> get_year(datetime(2024, 3, 15))
        '2024'
    """
    return date.strftime("%Y")
