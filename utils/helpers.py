"""
Common helper functions for the Staff Allotment Application.

This module provides general-purpose utility functions for string manipulation,
data validation, file operations, and other common tasks.
"""

from typing import Any, Dict, List, Optional, Union
import os
import json


def normalize_gender(gender: str) -> str:
    """
    Normalize gender input to a standard format.

    Args:
        gender: Gender string (accepts "M", "Male", "F", "Female", etc.)

    Returns:
        Normalized gender string: "Male" or "Female"

    Examples:
        >>> normalize_gender("M")
        'Male'
        >>> normalize_gender("female")
        'Female'
        >>> normalize_gender("F")
        'Female'
    """
    gender_upper = str(gender).strip().upper()
    if gender_upper in ['M', 'MALE']:
        return 'Male'
    elif gender_upper in ['F', 'FEMALE']:
        return 'Female'
    return gender


def is_female(gender: str) -> bool:
    """
    Check if gender represents female.

    Args:
        gender: Gender string

    Returns:
        True if gender is female, False otherwise

    Examples:
        >>> is_female("F")
        True
        >>> is_female("Male")
        False
    """
    return str(gender).strip().upper() in ['F', 'FEMALE']


def is_male(gender: str) -> bool:
    """
    Check if gender represents male.

    Args:
        gender: Gender string

    Returns:
        True if gender is male, False otherwise

    Examples:
        >>> is_male("M")
        True
        >>> is_male("Female")
        False
    """
    return str(gender).strip().upper() in ['M', 'MALE']


def clean_string(text: Any) -> str:
    """
    Clean and normalize a string by stripping whitespace.

    Args:
        text: Input text (will be converted to string)

    Returns:
        Cleaned string with leading/trailing whitespace removed

    Examples:
        >>> clean_string("  John Doe  ")
        'John Doe'
        >>> clean_string(123)
        '123'
    """
    return str(text).strip()


def safe_get(dictionary: Dict, key: str, default: Any = '') -> Any:
    """
    Safely get a value from a dictionary with cleaning.

    Args:
        dictionary: The dictionary to retrieve from
        key: The key to look up
        default: Default value if key not found

    Returns:
        Cleaned value or default

    Examples:
        >>> safe_get({'name': '  John  '}, 'name')
        'John'
        >>> safe_get({'name': 'John'}, 'age', 0)
        0
    """
    value = dictionary.get(key, default)
    if isinstance(value, str):
        return value.strip()
    return value


def ensure_directory(directory_path: str) -> bool:
    """
    Ensure a directory exists, create it if it doesn't.

    Args:
        directory_path: Path to the directory

    Returns:
        True if directory exists or was created successfully

    Examples:
        >>> ensure_directory('data/output')
        True
    """
    try:
        os.makedirs(directory_path, exist_ok=True)
        return True
    except Exception as e:
        print(f"Error creating directory {directory_path}: {str(e)}")
        return False


def load_json_file(file_path: str, default: Any = None) -> Any:
    """
    Load data from a JSON file.

    Args:
        file_path: Path to the JSON file
        default: Default value to return if file doesn't exist or is invalid

    Returns:
        Loaded data or default value

    Examples:
        >>> load_json_file('data/staff.json', [])
        [...]  # Returns list from file or empty list
    """
    try:
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return default if default is not None else []
    except json.JSONDecodeError:
        return default if default is not None else []
    except Exception as e:
        print(f"Error loading JSON file {file_path}: {str(e)}")
        return default if default is not None else []


def save_json_file(file_path: str, data: Any, indent: int = 4) -> bool:
    """
    Save data to a JSON file.

    Args:
        file_path: Path to the JSON file
        data: Data to save (must be JSON serializable)
        indent: Indentation level for pretty printing

    Returns:
        True if save was successful, False otherwise

    Examples:
        >>> save_json_file('data/staff.json', [{'name': 'John'}])
        True
    """
    try:
        # Ensure parent directory exists
        parent_dir = os.path.dirname(file_path)
        if parent_dir:
            ensure_directory(parent_dir)

        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, indent=indent, fp=f)
        return True
    except Exception as e:
        print(f"Error saving JSON file {file_path}: {str(e)}")
        return False


def filter_by_gender(
    items: List[Dict],
    gender: str,
    gender_key: str = 'staff_gender'
) -> List[Dict]:
    """
    Filter a list of items by gender.

    Args:
        items: List of dictionaries containing staff data
        gender: Gender to filter by ("M", "Male", "F", "Female")
        gender_key: Key name for gender field in dictionaries

    Returns:
        Filtered list of items matching the gender

    Examples:
        >>> staff = [{'name': 'John', 'staff_gender': 'M'}, {'name': 'Jane', 'staff_gender': 'F'}]
        >>> filter_by_gender(staff, 'Female')
        [{'name': 'Jane', 'staff_gender': 'F'}]
    """
    gender_upper = str(gender).strip().upper()
    if gender_upper in ['M', 'MALE']:
        return [item for item in items if is_male(item.get(gender_key, ''))]
    elif gender_upper in ['F', 'FEMALE']:
        return [item for item in items if is_female(item.get(gender_key, ''))]
    return []


def count_by_gender(
    items: List[Dict],
    gender_key: str = 'staff_gender'
) -> Dict[str, int]:
    """
    Count items by gender.

    Args:
        items: List of dictionaries containing staff data
        gender_key: Key name for gender field in dictionaries

    Returns:
        Dictionary with counts: {'male': count, 'female': count}

    Examples:
        >>> staff = [{'staff_gender': 'M'}, {'staff_gender': 'F'}, {'staff_gender': 'M'}]
        >>> count_by_gender(staff)
        {'male': 2, 'female': 1}
    """
    male_count = len([item for item in items if is_male(item.get(gender_key, ''))])
    female_count = len([item for item in items if is_female(item.get(gender_key, ''))])
    return {'male': male_count, 'female': female_count}


def is_empty(value: Any) -> bool:
    """
    Check if a value is empty (None, empty string, empty list, etc.).

    Args:
        value: Value to check

    Returns:
        True if value is empty, False otherwise

    Examples:
        >>> is_empty("")
        True
        >>> is_empty([])
        True
        >>> is_empty("test")
        False
    """
    if value is None:
        return True
    if isinstance(value, str):
        return len(value.strip()) == 0
    if isinstance(value, (list, dict, tuple)):
        return len(value) == 0
    return False


def capitalize_name(name: str) -> str:
    """
    Properly capitalize a person's name.

    Args:
        name: Name to capitalize

    Returns:
        Capitalized name

    Examples:
        >>> capitalize_name("john doe")
        'John Doe'
        >>> capitalize_name("JANE SMITH")
        'Jane Smith'
    """
    return ' '.join(word.capitalize() for word in name.split())


def truncate_text(text: str, max_length: int, suffix: str = '...') -> str:
    """
    Truncate text to a maximum length, adding a suffix if truncated.

    Args:
        text: Text to truncate
        max_length: Maximum length of the result
        suffix: Suffix to add when truncating (default: '...')

    Returns:
        Truncated text

    Examples:
        >>> truncate_text("This is a very long text", 10)
        'This is...'
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def extract_unique_values(
    items: List[Dict],
    key: str,
    clean: bool = True
) -> List[str]:
    """
    Extract unique values for a specific key from a list of dictionaries.

    Args:
        items: List of dictionaries
        key: Key to extract values from
        clean: Whether to clean and strip values

    Returns:
        List of unique values

    Examples:
        >>> items = [{'dept': 'CS'}, {'dept': 'IT'}, {'dept': 'CS'}]
        >>> extract_unique_values(items, 'dept')
        ['CS', 'IT']
    """
    values = set()
    for item in items:
        value = item.get(key, '')
        if clean:
            value = clean_string(value)
        if value:
            values.add(value)
    return sorted(list(values))


def sort_by_key(
    items: List[Dict],
    key: str,
    reverse: bool = False
) -> List[Dict]:
    """
    Sort a list of dictionaries by a specific key.

    Args:
        items: List of dictionaries to sort
        key: Key to sort by
        reverse: Whether to sort in descending order

    Returns:
        Sorted list

    Examples:
        >>> items = [{'name': 'John'}, {'name': 'Alice'}]
        >>> sort_by_key(items, 'name')
        [{'name': 'Alice'}, {'name': 'John'}]
    """
    return sorted(items, key=lambda x: x.get(key, ''), reverse=reverse)


def group_by_key(
    items: List[Dict],
    key: str
) -> Dict[str, List[Dict]]:
    """
    Group items by a specific key value.

    Args:
        items: List of dictionaries to group
        key: Key to group by

    Returns:
        Dictionary mapping key values to lists of items

    Examples:
        >>> items = [{'dept': 'CS', 'name': 'John'}, {'dept': 'IT', 'name': 'Jane'}]
        >>> group_by_key(items, 'dept')
        {'CS': [{'dept': 'CS', 'name': 'John'}], 'IT': [{'dept': 'IT', 'name': 'Jane'}]}
    """
    groups = {}
    for item in items:
        group_key = item.get(key, '')
        if group_key not in groups:
            groups[group_key] = []
        groups[group_key].append(item)
    return groups


def merge_dicts(*dicts: Dict) -> Dict:
    """
    Merge multiple dictionaries into one.

    Args:
        *dicts: Variable number of dictionaries to merge

    Returns:
        Merged dictionary (later dicts override earlier ones)

    Examples:
        >>> merge_dicts({'a': 1}, {'b': 2}, {'a': 3})
        {'a': 3, 'b': 2}
    """
    result = {}
    for d in dicts:
        result.update(d)
    return result


def file_exists(file_path: str) -> bool:
    """
    Check if a file exists.

    Args:
        file_path: Path to the file

    Returns:
        True if file exists, False otherwise

    Examples:
        >>> file_exists('data/staff.json')
        True
    """
    return os.path.exists(file_path) and os.path.isfile(file_path)


def get_file_size(file_path: str) -> int:
    """
    Get the size of a file in bytes.

    Args:
        file_path: Path to the file

    Returns:
        File size in bytes, or 0 if file doesn't exist

    Examples:
        >>> get_file_size('data/staff.json')
        1024
    """
    try:
        return os.path.getsize(file_path) if file_exists(file_path) else 0
    except Exception:
        return 0


def validate_required_fields(
    data: Dict,
    required_fields: List[str]
) -> tuple[bool, List[str]]:
    """
    Validate that a dictionary contains all required fields with non-empty values.

    Args:
        data: Dictionary to validate
        required_fields: List of required field names

    Returns:
        Tuple of (is_valid, missing_fields)

    Examples:
        >>> validate_required_fields({'name': 'John', 'age': 30}, ['name', 'age'])
        (True, [])
        >>> validate_required_fields({'name': 'John'}, ['name', 'age'])
        (False, ['age'])
    """
    missing_fields = []
    for field in required_fields:
        if field not in data or is_empty(data[field]):
            missing_fields.append(field)
    return (len(missing_fields) == 0, missing_fields)


def clean_staff_data(staff: Dict) -> Dict:
    """
    Clean staff data by stripping whitespace from string fields.

    Args:
        staff: Staff dictionary

    Returns:
        Cleaned staff dictionary

    Examples:
        >>> clean_staff_data({'staff_name': '  John  ', 'staff_dept': ' CS '})
        {'staff_name': 'John', 'staff_dept': 'CS'}
    """
    cleaned = {}
    for key, value in staff.items():
        if isinstance(value, str):
            cleaned[key] = value.strip()
        else:
            cleaned[key] = value
    return cleaned


def format_list_display(items: List[str], separator: str = ', ') -> str:
    """
    Format a list of items as a comma-separated string.

    Args:
        items: List of items to format
        separator: Separator to use between items

    Returns:
        Formatted string

    Examples:
        >>> format_list_display(['Apple', 'Banana', 'Cherry'])
        'Apple, Banana, Cherry'
    """
    return separator.join(str(item) for item in items)
