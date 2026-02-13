"""
Validation Module
Contains validation functions for data integrity in the Staff Allotment System
"""

from typing import Tuple, Dict, List, Optional
import pandas as pd


def validate_config(config: Dict) -> Tuple[bool, str]:
    """
    Validate a date configuration structure.

    Args:
        config: Dictionary containing room and settings configuration
               Expected structure: {
                   'rooms': [...],
                   'settings': {
                       'reporting_time': str,
                       'assessment_name': str,
                       'exam_time': str,
                       'exam_details': str
                   }
               }

    Returns:
        Tuple of (is_valid, message)
        - is_valid: Boolean indicating if configuration is valid
        - message: Success message or error description
    """
    try:
        # Check basic structure
        if not isinstance(config, dict):
            return False, "Invalid configuration format"
        if 'rooms' not in config:
            return False, "Missing rooms configuration"
        if 'settings' not in config:
            return False, "Missing settings configuration"

        # Validate rooms
        for room in config['rooms']:
            if not all(key in room for key in ['room_no', 'girls_only', 'single_staff']):
                return False, f"Invalid room configuration: {room}"

        # Validate settings
        required_settings = ['reporting_time', 'assessment_name', 'exam_time', 'exam_details']
        if not all(key in config['settings'] for key in required_settings):
            return False, "Missing required settings"

        return True, "Configuration is valid"
    except Exception as e:
        return False, f"Validation error: {str(e)}"


def validate_staff_data(staff_data: List[Dict]) -> Tuple[bool, str, List[Dict]]:
    """
    Validate staff data structure and content.

    Args:
        staff_data: List of staff dictionaries

    Returns:
        Tuple of (is_valid, message, validated_data)
        - is_valid: Boolean indicating if data is valid
        - message: Success message or error description
        - validated_data: Cleaned and validated staff data (empty list if invalid)
    """
    try:
        if not isinstance(staff_data, list):
            return False, "Staff data must be a list", []

        if len(staff_data) == 0:
            return False, "No staff data provided", []

        validated_staff = []
        required_fields = ['staff_name', 'staff_dept', 'staff_gender']

        for idx, staff in enumerate(staff_data):
            # Check required fields
            missing_fields = [field for field in required_fields if field not in staff]
            if missing_fields:
                return False, f"Staff member {idx + 1} missing fields: {', '.join(missing_fields)}", []

            # Validate name
            name = str(staff.get('staff_name', '')).strip()
            if not name:
                return False, f"Staff member {idx + 1} has empty name", []

            # Validate gender
            gender = str(staff.get('staff_gender', '')).strip().upper()
            if gender not in ['M', 'F', 'MALE', 'FEMALE']:
                return False, f"Staff member '{name}' has invalid gender: {gender}", []

            # Normalize gender
            normalized_gender = 'F' if gender in ['F', 'FEMALE'] else 'M'

            # Create validated entry
            validated_entry = {
                'staff_name': name,
                'staff_dept': str(staff.get('staff_dept', '')).strip(),
                'staff_gender': normalized_gender,
                'staff_role': str(staff.get('staff_role', '')).strip(),
            }

            # Add optional subject field if present
            if 'staff_subject' in staff:
                validated_entry['staff_subject'] = str(staff.get('staff_subject', '')).strip()

            validated_staff.append(validated_entry)

        return True, f"Successfully validated {len(validated_staff)} staff members", validated_staff

    except Exception as e:
        return False, f"Validation error: {str(e)}", []


def validate_excel_staff_sheet(df: pd.DataFrame, sheet_name: str) -> Tuple[bool, str, List[Dict]]:
    """
    Validate a single Excel sheet containing staff data.

    Args:
        df: Pandas DataFrame from Excel sheet
        sheet_name: Name of the sheet (used as department name)

    Returns:
        Tuple of (is_valid, message, staff_list)
        - is_valid: Boolean indicating if sheet is valid
        - message: Success message or error description
        - staff_list: List of validated staff dictionaries
    """
    try:
        if df.empty:
            return False, f"Sheet '{sheet_name}' is empty", []

        # Validate required columns
        required_columns = ['Name', 'Gender', 'Role', 'Subject']
        missing_columns = [col for col in required_columns if col not in df.columns]
        if missing_columns:
            return False, f"Sheet '{sheet_name}' missing columns: {', '.join(missing_columns)}", []

        staff_list = []

        # Process each row
        for index, row in df.iterrows():
            staff_member = {
                'staff_name': str(row['Name']).strip(),
                'staff_dept': sheet_name.strip(),
                'staff_gender': str(row['Gender']).strip().upper(),
                'staff_role': str(row.get('Role', '')).strip(),
                'staff_subject': str(row.get('Subject', '')).strip()
            }

            # Normalize gender values
            if staff_member['staff_gender'] in ['M', 'MALE', 'MR']:
                staff_member['staff_gender'] = 'M'
            elif staff_member['staff_gender'] in ['F', 'FEMALE', 'MS', 'MRS']:
                staff_member['staff_gender'] = 'F'

            # Only add if we have valid name and gender
            if staff_member['staff_name'] and staff_member['staff_gender'] in ['M', 'F']:
                staff_list.append(staff_member)

        if not staff_list:
            return False, f"No valid staff data found in sheet '{sheet_name}'", []

        return True, f"Successfully processed {len(staff_list)} staff from '{sheet_name}'", staff_list

    except Exception as e:
        return False, f"Error processing sheet '{sheet_name}': {str(e)}", []


def validate_room_configuration(room: Dict) -> Tuple[bool, str]:
    """
    Validate a single room configuration.

    Args:
        room: Dictionary containing room configuration

    Returns:
        Tuple of (is_valid, message)
        - is_valid: Boolean indicating if room config is valid
        - message: Success message or error description
    """
    try:
        # Check required fields
        required_fields = ['room_no', 'girls_only', 'single_staff']
        missing_fields = [field for field in required_fields if field not in room]
        if missing_fields:
            return False, f"Missing fields: {', '.join(missing_fields)}"

        # Validate room number
        room_no = str(room.get('room_no', '')).strip()
        if not room_no:
            return False, "Room number cannot be empty"

        # Validate boolean fields
        girls_only = room.get('girls_only')
        single_staff = room.get('single_staff')

        if not isinstance(girls_only, bool):
            return False, "girls_only must be a boolean value"

        if not isinstance(single_staff, bool):
            return False, "single_staff must be a boolean value"

        return True, f"Room '{room_no}' configuration is valid"

    except Exception as e:
        return False, f"Validation error: {str(e)}"


def validate_exam_settings(settings: Dict) -> Tuple[bool, str]:
    """
    Validate examination settings.

    Args:
        settings: Dictionary containing exam settings

    Returns:
        Tuple of (is_valid, message)
        - is_valid: Boolean indicating if settings are valid
        - message: Success message or error description
    """
    try:
        required_fields = ['reporting_time', 'assessment_name', 'exam_time', 'exam_details']
        missing_fields = [field for field in required_fields if field not in settings]

        if missing_fields:
            return False, f"Missing required settings: {', '.join(missing_fields)}"

        # Optional: Validate that critical fields are not empty
        critical_fields = ['reporting_time', 'assessment_name']
        empty_critical = [field for field in critical_fields if not str(settings.get(field, '')).strip()]

        if empty_critical:
            return False, f"Critical fields cannot be empty: {', '.join(empty_critical)}"

        return True, "Exam settings are valid"

    except Exception as e:
        return False, f"Validation error: {str(e)}"


def validate_date_format(date_str: str) -> Tuple[bool, str]:
    """
    Validate date string format (YYYY-MM-DD).

    Args:
        date_str: Date string to validate

    Returns:
        Tuple of (is_valid, message)
        - is_valid: Boolean indicating if date format is valid
        - message: Success message or error description
    """
    try:
        from datetime import datetime

        if not date_str or not isinstance(date_str, str):
            return False, "Date must be a non-empty string"

        # Try to parse the date
        datetime.strptime(date_str, '%Y-%m-%d')
        return True, f"Date format is valid: {date_str}"

    except ValueError:
        return False, f"Invalid date format: {date_str}. Expected format: YYYY-MM-DD"
    except Exception as e:
        return False, f"Date validation error: {str(e)}"


def validate_allotment_data(allotments: List[Dict]) -> Tuple[bool, str]:
    """
    Validate allotment data structure.

    Args:
        allotments: List of allotment dictionaries

    Returns:
        Tuple of (is_valid, message)
        - is_valid: Boolean indicating if allotments are valid
        - message: Success message or error description
    """
    try:
        if not isinstance(allotments, list):
            return False, "Allotments must be a list"

        for idx, allotment in enumerate(allotments):
            # Check required fields
            if 'room_no' not in allotment:
                return False, f"Allotment {idx + 1} missing room_no"

            if 'staff' not in allotment:
                return False, f"Allotment {idx + 1} for room '{allotment.get('room_no')}' missing staff"

            # Validate staff list
            staff_list = allotment.get('staff', [])
            if not isinstance(staff_list, list):
                return False, f"Staff for room '{allotment.get('room_no')}' must be a list"

            # Validate each staff member in the allotment
            for staff_idx, staff in enumerate(staff_list):
                if not isinstance(staff, dict):
                    return False, f"Staff {staff_idx + 1} in room '{allotment.get('room_no')}' must be a dictionary"

                required_staff_fields = ['staff_name', 'staff_dept', 'staff_gender']
                missing_staff_fields = [field for field in required_staff_fields if field not in staff]

                if missing_staff_fields:
                    return False, f"Staff in room '{allotment.get('room_no')}' missing fields: {', '.join(missing_staff_fields)}"

        return True, f"Successfully validated {len(allotments)} allotments"

    except Exception as e:
        return False, f"Allotment validation error: {str(e)}"
