"""
Main application class for Staff Allotment System
Orchestrates all UI pages and manages application state
"""

import customtkinter as ctk
import tkinter as tk
from database.config_manager import ConfigurationManager
from config import UI_THEME, BUTTON_STYLE, BUTTON_FONT, BUILDINGS, WINDOW_STATE, APP_TITLE

# Page imports
from ui.home_page import create_home_page as create_home_page_impl
from ui.staff_pages import (
    show_upload_staff as show_upload_staff_impl,
    show_staff_details as show_staff_details_impl,
    show_staff_details_right as show_staff_details_right_impl,
    toggle_staff_allotment as toggle_staff_allotment_impl,
    upload_staff_file as upload_staff_file_impl
)
from ui.date_pages import (
    select_dates as select_dates_impl,
    save_selected_dates as save_selected_dates_impl
)
from ui.room_pages import (
    show_room_configuration as show_room_configuration_impl,
    configure_selected_classes as configure_selected_classes_impl
)
from ui.allotment_pages import (
    add_exam_details as add_exam_details_impl,
    generate_both as generate_both_impl,
    generate_allotment_pdf as generate_allotment_pdf_impl,
    update_requirements as update_requirements_impl,
    save_configuration as save_configuration_impl
)
from ui.special_roles_pages import (
    show_squad_allotment as show_squad_allotment_impl,
    show_subject_experts as show_subject_experts_impl
)
from ui.components import create_header as create_header_impl


class ExamDutyApp:
    """Main application class managing the Staff Allotment System"""

    def __init__(self):
        """Initialize the application"""
        # Create main window
        self.app = ctk.CTk()
        self.app.title(APP_TITLE)

        # Get screen dimensions and maximize window
        screen_width = self.app.winfo_screenwidth()
        screen_height = self.app.winfo_screenheight()
        self.app.geometry(f"{screen_width}x{screen_height}+0+0")
        self.app.state(WINDOW_STATE)

        # UI theme (stored for reference, actual theme in config.py)
        self.UI_THEME = UI_THEME.copy()
        self.BUTTON_STYLE = BUTTON_STYLE.copy()
        self.BUTTON_FONT = BUTTON_FONT.copy()

        # Initialize application state variables
        self.selected_dates = []
        self.current_date = None
        self.room_frames = {}
        self.allotments = {}
        self.class_modifiers = {}
        self.available_classes = []

        # Tkinter variables for form inputs
        self.reporting_time_var = tk.StringVar()
        self.assessment_name_var = tk.StringVar()
        self.exam_time_var = tk.StringVar()
        self.exam_details_var = tk.StringVar()

        # Logo selection variables
        self.cit_logo_var = tk.BooleanVar(value=True)
        self.citar_logo_var = tk.BooleanVar(value=False)

        # Configuration manager
        self.config_manager = ConfigurationManager()
        self.config_manager.load_configurations()

        # Building and room configuration
        self.buildings = BUILDINGS.copy()

        # Set minimum window size for usability
        self.app.minsize(1024, 768)

        # Bind global keyboard shortcuts
        self.app.bind('<Control-h>', lambda e: self.create_home_page())
        self.app.bind('<Control-H>', lambda e: self.create_home_page())

        # Start with home page
        self.create_home_page()

    # =========================================================================
    # PAGE NAVIGATION METHODS
    # =========================================================================
    # These will call functions from the extracted page modules

    def create_home_page(self):
        """Show the home page"""
        create_home_page_impl(self)

    def show_upload_staff(self):
        """Show staff upload page"""
        show_upload_staff_impl(self)

    def show_staff_details(self):
        """Show staff details page"""
        show_staff_details_impl(self)

    def show_staff_details_right(self, staff, right_panel):
        """Show staff details in right panel"""
        show_staff_details_right_impl(self, staff, right_panel)

    def toggle_staff_allotment(self, staff_name, right_panel):
        """Toggle staff inclusion/exclusion from allotment"""
        toggle_staff_allotment_impl(self, staff_name, right_panel)

    def select_dates(self):
        """Show date selection page"""
        select_dates_impl(self)

    def save_selected_dates(self):
        """Save selected dates and proceed"""
        save_selected_dates_impl(self)

    def show_room_configuration(self):
        """Show room configuration page"""
        show_room_configuration_impl(self)

    def configure_selected_classes(self):
        """Configure selected classes"""
        configure_selected_classes_impl(self)

    def add_exam_details(self):
        """Show exam details page"""
        add_exam_details_impl(self)

    def generate_both(self):
        """Generate allotment"""
        generate_both_impl(self)

    def generate_allotment_pdf(self):
        """Generate allotment PDF"""
        generate_allotment_pdf_impl(self)

    def show_squad_allotment(self):
        """Show squad allotment page"""
        show_squad_allotment_impl(self)

    def show_subject_experts(self):
        """Show subject experts page"""
        show_subject_experts_impl(self)

    def upload_staff_file(self):
        """Handle staff file upload"""
        upload_staff_file_impl(self)

    # =========================================================================
    # HELPER METHODS
    # =========================================================================

    def create_header(self, container, title_text):
        """
        Create header with logos and title

        Args:
            container: Parent container widget
            title_text: Text to display in header

        Returns:
            Header frame
        """
        return create_header_impl(container, title_text, self.UI_THEME)

    def update_requirements(self):
        """Update staff requirement calculations"""
        update_requirements_impl(self)

    def save_configuration(self):
        """Save room configuration"""
        save_configuration_impl(self)

    # =========================================================================
    # APPLICATION LIFECYCLE
    # =========================================================================

    def run(self):
        """Start the application main loop"""
        self.app.mainloop()


def main():
    """Main entry point for the application"""
    app = ExamDutyApp()
    app.run()


if __name__ == "__main__":
    main()
