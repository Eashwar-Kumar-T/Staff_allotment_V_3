"""
Core Business Logic Module
Contains allocation algorithms, calculations, and validation functions
"""

from .allocation import (
    allocate_staff,
    load_subject_handler_exclusions,
    _load_squad_exclusions
)

from .calculations import (
    get_staff_statistics,
    calculate_staff_requirements,
    calculate_allocation_feasibility,
    get_allocation_summary
)

from .validation import (
    validate_config,
    validate_staff_data,
    validate_excel_staff_sheet,
    validate_room_configuration,
    validate_exam_settings,
    validate_date_format,
    validate_allotment_data
)

__all__ = [
    # Allocation functions
    'allocate_staff',
    'load_subject_handler_exclusions',
    '_load_squad_exclusions',

    # Calculation functions
    'get_staff_statistics',
    'calculate_staff_requirements',
    'calculate_allocation_feasibility',
    'get_allocation_summary',

    # Validation functions
    'validate_config',
    'validate_staff_data',
    'validate_excel_staff_sheet',
    'validate_room_configuration',
    'validate_exam_settings',
    'validate_date_format',
    'validate_allotment_data',
]
