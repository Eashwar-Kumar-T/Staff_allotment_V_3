"""
Calculations Module
Contains statistics and requirement calculation functions for the Staff Allotment System
"""

import json
from typing import Tuple, List, Dict

from config import DB_FILES


def get_staff_statistics() -> Tuple[int, int, int]:
    """
    Get statistics about uploaded staff data.

    Returns:
        Tuple of (total_staff, female_staff, male_staff)
        - total_staff: Total number of staff members
        - female_staff: Number of female staff members
        - male_staff: Number of male staff members

    Note:
        Returns (0, 0, 0) if there's an error reading the staff file
    """
    try:
        with open(DB_FILES['staff'], 'r') as f:
            staff_data = json.load(f)

        total_staff = len(staff_data)
        female_staff = len([s for s in staff_data if s.get('staff_gender', '').upper() in ['F', 'FEMALE']])
        male_staff = len([s for s in staff_data if s.get('staff_gender', '').upper() in ['M', 'MALE']])

        print(f"Staff statistics - Total: {total_staff}, Female: {female_staff}, Male: {male_staff}")
        return total_staff, female_staff, male_staff
    except Exception as e:
        print(f"Error getting staff statistics: {str(e)}")
        return 0, 0, 0


def calculate_staff_requirements(classes_list: List[Dict]) -> Tuple[int, int, int]:
    """
    Calculate the required number of staff based on room configurations.

    Args:
        classes_list: List of class/room dictionaries with keys: room_no, girls_only, single_staff

    Returns:
        Tuple of (total_required, female_required, male_possible)
        - total_required: Total number of staff positions needed
        - female_required: Number of female staff required (for girls-only rooms)
        - male_possible: Number of positions that can be filled by male staff

    Note:
        Returns (0, 0, 0) if there's an error during calculation
    """
    try:
        total_required = 0
        female_required = 0

        for class_info in classes_list:
            girls_only = class_info.get('girls_only', False)
            single_staff = class_info.get('single_staff', False)

            if single_staff:
                # Single staff required
                total_required += 1
                if girls_only:
                    female_required += 1
            else:
                # Two staff required
                total_required += 2
                if girls_only:
                    female_required += 2

        # Male staff can fill any non-female-required positions
        male_possible = total_required - female_required

        return total_required, female_required, male_possible
    except Exception as e:
        print(f"Error calculating requirements: {str(e)}")
        return 0, 0, 0


def calculate_allocation_feasibility(
    total_staff: int,
    female_staff: int,
    male_staff: int,
    total_required: int,
    female_required: int
) -> Dict[str, any]:
    """
    Check if staff allocation is feasible given the requirements.

    Args:
        total_staff: Total available staff
        female_staff: Available female staff
        male_staff: Available male staff
        total_required: Total staff positions required
        female_required: Female staff positions required

    Returns:
        Dictionary with keys:
        - is_feasible: bool - Whether allocation is possible
        - has_enough_total: bool - Whether total staff count is sufficient
        - has_enough_female: bool - Whether female staff count is sufficient
        - staff_surplus: int - Extra staff available (can be negative)
        - female_surplus: int - Extra female staff available (can be negative)
    """
    has_enough_total = total_staff >= total_required
    has_enough_female = female_staff >= female_required
    is_feasible = has_enough_total and has_enough_female

    staff_surplus = total_staff - total_required
    female_surplus = female_staff - female_required

    return {
        'is_feasible': is_feasible,
        'has_enough_total': has_enough_total,
        'has_enough_female': has_enough_female,
        'staff_surplus': staff_surplus,
        'female_surplus': female_surplus
    }


def get_allocation_summary(allotments: List[Dict]) -> Dict[str, any]:
    """
    Generate summary statistics for completed staff allocation.

    Args:
        allotments: List of allotment dictionaries with keys: room_no, staff

    Returns:
        Dictionary with allocation summary:
        - total_rooms: Number of rooms allocated
        - total_staff_assigned: Total staff members assigned
        - rooms_with_single_staff: Number of rooms with 1 staff
        - rooms_with_double_staff: Number of rooms with 2 staff
        - female_staff_assigned: Number of female staff assigned
        - male_staff_assigned: Number of male staff assigned
    """
    total_rooms = len(allotments)
    total_staff_assigned = 0
    rooms_with_single_staff = 0
    rooms_with_double_staff = 0
    female_staff_assigned = 0
    male_staff_assigned = 0

    for allotment in allotments:
        staff_list = allotment.get('staff', [])
        staff_count = len(staff_list)
        total_staff_assigned += staff_count

        if staff_count == 1:
            rooms_with_single_staff += 1
        elif staff_count == 2:
            rooms_with_double_staff += 1

        for staff in staff_list:
            gender = staff.get('staff_gender', '').upper()
            if gender in ['F', 'FEMALE']:
                female_staff_assigned += 1
            elif gender in ['M', 'MALE']:
                male_staff_assigned += 1

    return {
        'total_rooms': total_rooms,
        'total_staff_assigned': total_staff_assigned,
        'rooms_with_single_staff': rooms_with_single_staff,
        'rooms_with_double_staff': rooms_with_double_staff,
        'female_staff_assigned': female_staff_assigned,
        'male_staff_assigned': male_staff_assigned
    }
