"""
Configuration module for Staff Allotment System
Contains all constants, paths, and theme configurations
"""

import os
import sys

# ============================================================================
# BASE PATH — resolves correctly both when running as script and as frozen exe
# ============================================================================

def _get_base_path():
    """Return the root directory of the application.

    When frozen with PyInstaller (--onedir), sys._MEIPASS points to the
    temporary extraction folder that contains bundled assets. When running
    as a plain Python script, we use the directory of this config file.
    """
    if getattr(sys, 'frozen', False):
        return sys._MEIPASS
    return os.path.dirname(os.path.abspath(__file__))

BASE_PATH = _get_base_path()

# ============================================================================
# DATABASE FILE PATHS
# ============================================================================

# Ensure data directory exists (relative to CWD so it is writable at runtime)
if not os.path.exists('data'):
    os.makedirs('data')

DB_FILES = {
    'staff': 'data/staff.json',
    'classes': 'data/classes.json',
    'allotment': 'data/allotment.json',
    'settings': 'data/settings.json',
    'halls': 'data/halls.json',
    'subject_classes': 'data/subject_classes.json',
    'subject_handlers': 'data/subject_handlers.json',
    'excluded_staff': 'data/excluded_staff.json',
    'squad_members': 'data/squad_members.json',
    'subject_experts': 'data/subject_experts.json',
    'squad_allotment': 'data/squad_allotment.json',
    'dept_hall_mapping': 'data/dept_hall_mapping.json'
}

# Output directories
ALLOTMENTS_DIR = os.path.join('data', 'allotments')
STAFF_REPORTS_DIR = os.path.join('data', 'staff_reports')

# ============================================================================
# UI THEME CONFIGURATION
# ============================================================================

UI_THEME = {
    'header_bg': "#000000",
    'header_fg': "#ffffff",
    'content_bg': "#ffffff",
    'button_fg': "#000000",
    'button_bg': "#ffffff",
    'button_hover': "#f0f0f0",
    'button_border': "#000000",
    'error_red': "#FF5555",
    'success_green': "#00B056",
}

BUTTON_STYLE = {
    'width': 200,
    'height': 40,
    'corner_radius': 8,
    'fg_color': UI_THEME['button_bg'],
    'text_color': UI_THEME['button_fg'],
    'hover_color': UI_THEME['button_hover'],
    'border_color': UI_THEME['button_border'],
    'border_width': 2
}

# Font settings for buttons (to be used with CTkFont)
BUTTON_FONT = {
    'family': "Arial",
    'size': 14,
    'weight': "bold"
}

# ============================================================================
# BUILDING AND ROOM CONFIGURATION
# ============================================================================

BUILDINGS = {
    'Cit-first floor': ['F1', 'F3', 'F4', 'F7', 'F8', 'F9', 'F22', 'F23'],
    'Cit-second floor': ['S1', 'S2', 'S3', 'S4', 'S6', 'S7', 'S8', 'S9', 'S10', 'S11', 'S12', 'S15', 'S16', 'S17', 'S18', 'S20', 'S21', 'S22', 'S23', 'S24', 'S26', 'S27'],
    'Cit-third floor': ['T1', 'T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'T8', 'T9', 'T10', 'T12', 'T13', 'T14', 'T15', 'T16', 'T17', 'T18', 'T20', 'T21'],
    'Cit-MT': ['MT1', 'MT2', 'MT3', 'MT4', 'MT5', 'MT6', 'MT7', 'MT8'],
    'Cit-MS': ['MS1', 'MS2', 'MS3', 'MS4', 'MS5', 'MS6', 'MS7', 'MS8'],
    'Cit-DH': ['DH1', 'DH2', 'DH3', 'DH4', 'DH5', 'DH6', 'DH7', 'DH8', 'DH9', 'DH10'],
    'New Block B': ['101', '102', '202', '203', '204', '205'],
    'New Block C': ['301', '302', '303', '304', '305', '306', '307', '308', '402', 'A', 'B', 'C'],
    'New Block D': ['501', '502', '503', '504', '506', '507', '508', '509', '601', '602', '603', '604', '605', '606', '607', '608']
}

# ============================================================================
# ASSET PATHS
# ============================================================================

ASSETS_DIR = os.path.join(BASE_PATH, "assets")

ASSETS = {
    'left_logo': os.path.join(ASSETS_DIR, "leftlogo.png"),
    'right_logo': os.path.join(ASSETS_DIR, "rightlogo.png"),
    'upload_icon': os.path.join(ASSETS_DIR, "upload here.png"),
    'upload_staff': os.path.join(ASSETS_DIR, "upload staffs.png"),
    'staff_details': os.path.join(ASSETS_DIR, "staff details.png"),
    'configure_class': os.path.join(ASSETS_DIR, "configure class.png"),
    'allotment': os.path.join(ASSETS_DIR, "allotment.png"),
    'squad': os.path.join(ASSETS_DIR, "squad.jpg"),
    'subject_expert': os.path.join(ASSETS_DIR, "subexpert.jpg"),
    'cit_logo': os.path.join(ASSETS_DIR, "cit_logo.jpg"),
    'citar_logo': os.path.join(ASSETS_DIR, "citar_logo.png"),
    'signature': os.path.join(ASSETS_DIR, "signature.jpg")
}

# ============================================================================
# APPLICATION SETTINGS
# ============================================================================

APP_TITLE = "Staff Allotment"
APP_VERSION = "1.0.0"
FOOTER_TEXT = " 2024 Staff Allotment System"

# Window settings
WINDOW_STATE = 'zoomed'  # Start maximized on Windows

# ============================================================================
# GENDER IDENTIFIERS
# ============================================================================

MALE_IDENTIFIERS = ['M', 'MALE']
FEMALE_IDENTIFIERS = ['F', 'FEMALE']

# ============================================================================
# PDF SETTINGS
# ============================================================================

PDF_SETTINGS = {
    'page_size': 'letter',
    'title_font_size': 12,
    'title_leading': 16,
    'table_font_size': 10,
    'header_font': 'Helvetica-Bold',
    'content_font': 'Helvetica',
    'logo_width': 400,
    'logo_height': 55,
    'signature_width': 100,
    'signature_height': 50,
    'column_widths': [35, 140, 100, 60, 105, 85]  # S.No, Name, Dept, Hall, Reporting Time, Signature
}
