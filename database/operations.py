"""
Database operations module for Staff Allotment System
Handles all JSON file read/write operations
"""

import json
import os
from typing import List, Dict, Optional, Any
from database.models import Staff, Room, Hall, DateConfiguration, Allotment
from config import DB_FILES


def ensure_file_exists(filepath: str, default_content: Any = None):
    """
    Ensure a JSON file exists with default content

    Args:
        filepath: Path to the JSON file
        default_content: Default content to write if file doesn't exist
    """
    if not os.path.exists(filepath):
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'w') as f:
            if default_content is None:
                default_content = [] if 'excluded' not in filepath and 'squad' not in filepath and 'subject' not in filepath else []
            json.dump(default_content, f)


def load_json(filepath: str, default: Any = None) -> Any:
    """
    Load data from JSON file

    Args:
        filepath: Path to the JSON file
        default: Default value if file doesn't exist or is invalid

    Returns:
        Loaded data or default value
    """
    if default is None:
        default = []

    ensure_file_exists(filepath, default)

    try:
        with open(filepath, 'r') as f:
            return json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        return default


def save_json(filepath: str, data: Any) -> bool:
    """
    Save data to JSON file

    Args:
        filepath: Path to the JSON file
        data: Data to save

    Returns:
        True if successful, False otherwise
    """
    try:
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=4)
        return True
    except Exception as e:
        print(f"Error saving to {filepath}: {str(e)}")
        return False


# ============================================================================
# STAFF OPERATIONS
# ============================================================================

def load_staff() -> List[Staff]:
    """Load all staff members"""
    data = load_json(DB_FILES['staff'], [])
    return [Staff.from_dict(s) for s in data if isinstance(s, dict)]


def save_staff(staff_list: List[Staff]) -> bool:
    """Save staff list"""
    data = [s.to_dict() for s in staff_list]
    return save_json(DB_FILES['staff'], data)


def get_staff_by_name(name: str) -> Optional[Staff]:
    """Get staff member by name"""
    staff_list = load_staff()
    for staff in staff_list:
        if staff.staff_name.strip().lower() == name.strip().lower():
            return staff
    return None


# ============================================================================
# EXCLUDED STAFF OPERATIONS
# ============================================================================

def load_excluded_staff() -> set:
    """Load excluded staff names as a set"""
    data = load_json(DB_FILES['excluded_staff'], [])
    return {name.strip().lower() for name in data if isinstance(name, str)}


def save_excluded_staff(excluded_names: set) -> bool:
    """Save excluded staff names"""
    data = sorted(list(excluded_names))
    return save_json(DB_FILES['excluded_staff'], data)


def add_excluded_staff(name: str) -> bool:
    """Add a staff member to exclusion list"""
    excluded = load_excluded_staff()
    excluded.add(name.strip().lower())
    return save_excluded_staff(excluded)


def remove_excluded_staff(name: str) -> bool:
    """Remove a staff member from exclusion list"""
    excluded = load_excluded_staff()
    excluded.discard(name.strip().lower())
    return save_excluded_staff(excluded)


def is_staff_excluded(name: str) -> bool:
    """Check if a staff member is excluded"""
    excluded = load_excluded_staff()
    return name.strip().lower() in excluded


# ============================================================================
# ROOM/CLASS OPERATIONS
# ============================================================================

def load_halls() -> List[Hall]:
    """Load all halls"""
    data = load_json(DB_FILES['halls'], [])
    return [Hall.from_dict(h) for h in data if isinstance(h, dict)]


def save_halls(halls: List[Hall]) -> bool:
    """Save halls list"""
    data = [h.to_dict() for h in halls]
    return save_json(DB_FILES['halls'], data)


def get_hall_by_name(hall_name: str) -> Optional[Hall]:
    """Get hall by name"""
    halls = load_halls()
    for hall in halls:
        if hall.hall_name == hall_name:
            return hall
    return None


def add_hall(hall: Hall) -> bool:
    """Add a new hall"""
    halls = load_halls()
    # Check if hall already exists
    for existing_hall in halls:
        if existing_hall.hall_name == hall.hall_name:
            return False
    halls.append(hall)
    return save_halls(halls)


def delete_hall(hall_name: str) -> bool:
    """Delete a hall by name"""
    halls = load_halls()
    halls = [h for h in halls if h.hall_name != hall_name]
    return save_halls(halls)


def update_hall(hall: Hall) -> bool:
    """Update an existing hall"""
    halls = load_halls()
    for i, existing_hall in enumerate(halls):
        if existing_hall.hall_name == hall.hall_name:
            halls[i] = hall
            return save_halls(halls)
    return False


# ============================================================================
# ALLOTMENT OPERATIONS
# ============================================================================

def load_allotments() -> Dict[str, List[Allotment]]:
    """
    Load all allotments
    Returns: Dictionary mapping date to list of allotments
    """
    data = load_json(DB_FILES['allotment'], {})
    result = {}

    for date, allotments in data.items():
        if isinstance(allotments, list):
            result[date] = [Allotment.from_dict(a) for a in allotments if isinstance(a, dict)]

    return result


def save_allotments(allotments: Dict[str, List[Allotment]]) -> bool:
    """Save allotments"""
    data = {}
    for date, allot_list in allotments.items():
        data[date] = [a.to_dict() for a in allot_list]
    return save_json(DB_FILES['allotment'], data)


def get_allotment_for_date(date: str) -> List[Allotment]:
    """Get allotments for a specific date"""
    allotments = load_allotments()
    return allotments.get(date, [])


# ============================================================================
# SQUAD MEMBERS OPERATIONS
# ============================================================================

def load_squad_members() -> List[Staff]:
    """Load squad members"""
    data = load_json(DB_FILES['squad_members'], [])
    result = []
    for item in data:
        if isinstance(item, dict):
            result.append(Staff.from_dict(item))
        elif isinstance(item, str):
            # Legacy format: just names
            staff = get_staff_by_name(item)
            if staff:
                result.append(staff)
    return result


def save_squad_members(squad_list: List[Staff]) -> bool:
    """Save squad members"""
    data = [s.to_dict() for s in squad_list]
    return save_json(DB_FILES['squad_members'], data)


# ============================================================================
# SUBJECT EXPERTS OPERATIONS
# ============================================================================

def load_subject_experts() -> List[Staff]:
    """Load subject experts"""
    data = load_json(DB_FILES['subject_experts'], [])
    result = []
    for item in data:
        if isinstance(item, dict):
            result.append(Staff.from_dict(item))
        elif isinstance(item, str):
            # Legacy format: just names
            staff = get_staff_by_name(item)
            if staff:
                result.append(staff)
    return result


def save_subject_experts(experts_list: List[Staff]) -> bool:
    """Save subject experts"""
    data = [s.to_dict() for s in experts_list]
    return save_json(DB_FILES['subject_experts'], data)


# ============================================================================
# SUBJECT MAPPING OPERATIONS
# ============================================================================

def load_subject_classes() -> Dict[str, List[str]]:
    """Load subject to classes mapping"""
    return load_json(DB_FILES['subject_classes'], {})


def save_subject_classes(mapping: Dict[str, List[str]]) -> bool:
    """Save subject to classes mapping"""
    return save_json(DB_FILES['subject_classes'], mapping)


def load_subject_handlers() -> Dict[str, List[Staff]]:
    """Load subject to staff mapping"""
    data = load_json(DB_FILES['subject_handlers'], {})
    result = {}

    for subject_code, staff_list in data.items():
        result[subject_code] = []
        for staff_data in staff_list:
            if isinstance(staff_data, dict):
                result[subject_code].append(Staff.from_dict(staff_data))

    return result


def save_subject_handlers(mapping: Dict[str, List[Staff]]) -> bool:
    """Save subject to staff mapping"""
    data = {}
    for subject_code, staff_list in mapping.items():
        data[subject_code] = [s.to_dict() for s in staff_list]
    return save_json(DB_FILES['subject_handlers'], data)


# ============================================================================
# SETTINGS OPERATIONS
# ============================================================================

def load_settings() -> Dict:
    """Load application settings"""
    return load_json(DB_FILES['settings'], {})


def save_settings(settings: Dict) -> bool:
    """Save application settings"""
    return save_json(DB_FILES['settings'], settings)


def get_setting(key: str, default=None):
    """Get a specific setting"""
    settings = load_settings()
    return settings.get(key, default)


def set_setting(key: str, value):
    """Set a specific setting"""
    settings = load_settings()
    settings[key] = value
    return save_settings(settings)


# ============================================================================
# INITIALIZATION
# ============================================================================

def initialize_database():
    """Initialize all database files with default content"""
    # Initialize list-based files
    for key in ['staff', 'allotment', 'halls', 'squad_members', 'subject_experts', 'excluded_staff']:
        ensure_file_exists(DB_FILES[key], [])

    # Initialize dict-based files
    for key in ['classes', 'settings', 'subject_classes', 'subject_handlers']:
        ensure_file_exists(DB_FILES[key], {})


# Auto-initialize on import
initialize_database()
