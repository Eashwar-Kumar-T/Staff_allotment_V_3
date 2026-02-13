"""
Date selection pages for Staff Allotment System

This module contains functions for date selection and management,
allowing users to select exam date ranges and generate a list of dates
(excluding Sundays) for the allotment process.
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
from tkcalendar import DateEntry
from datetime import datetime, timedelta
import json
import traceback

from config import DB_FILES, UI_THEME

# Import design system
try:
    from ui.design_system import get_font, get_button_style, get_spacing, get_color
    DESIGN_SYSTEM_AVAILABLE = True
except ImportError:
    DESIGN_SYSTEM_AVAILABLE = False
    print("Warning: design_system.py not found, using fallback styles")

# Import enhanced components
try:
    from ui.components_enhanced import Breadcrumb, create_section_card
    COMPONENTS_AVAILABLE = True
except ImportError:
    COMPONENTS_AVAILABLE = False
    print("Warning: components_enhanced.py not found, using fallback components")


def select_dates(app):
    """
    Display date selection page with calendar widgets.

    This function creates a page with start and end date pickers,
    allowing users to generate a range of dates (excluding Sundays)
    for exam scheduling. Users can add or remove individual dates
    from the selection.

    Args:
        app: ExamDutyApp instance containing application state and UI theme
    """
    try:
        # Clear existing widgets
        for widget in app.app.winfo_children():
            widget.destroy()

        # Create main container with responsive padding
        main_container = ctk.CTkFrame(app.app, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=40, pady=30)

        # Add header with consistent styling
        from ui.components import create_header
        create_header(main_container, "SELECT EXAM DATES", app.UI_THEME)

        # Add Breadcrumb navigation
        if COMPONENTS_AVAILABLE:
            from ui.home_page import create_home_page
            breadcrumb = Breadcrumb(
                main_container,
                items=[
                    ("Home", lambda: create_home_page(app)),
                    ("Generate Allotment", None),
                    ("Select Dates", None)
                ]
            )
            breadcrumb.pack(padx=20, pady=(0, 10), anchor="w")

        # Calculate responsive dimensions
        window_width = app.app.winfo_width()
        window_height = app.app.winfo_height()

        # Content frame with border and responsive padding
        border_color = get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else app.UI_THEME['button_border']
        content_frame = ctk.CTkFrame(
            main_container,
            fg_color=app.UI_THEME['content_bg'],
            corner_radius=15,
            border_width=2,
            border_color=border_color
        )
        content_frame.pack(fill="both", expand=True, padx=20)

        # Add instruction card
        if COMPONENTS_AVAILABLE:
            instruction_card = create_section_card(
                content_frame,
                title=None,
                style='elevated'
            )
            instruction_card.pack(fill="x", padx=get_spacing('lg'), pady=(get_spacing('lg'), get_spacing('sm')))

            instruction_text = ctk.CTkLabel(
                instruction_card,
                text="Select start and end dates for your exam schedule. Sundays will be automatically excluded.",
                font=get_font('body') if DESIGN_SYSTEM_AVAILABLE else ctk.CTkFont(family="Arial", size=14),
                text_color=get_color('text_secondary') if DESIGN_SYSTEM_AVAILABLE else "#666666",
                wraplength=600
            )
            instruction_text.pack(padx=get_spacing('md'), pady=get_spacing('md'))

        # Calendar section with responsive title
        title_size = max(18, min(24, int(window_height * 0.03)))
        calendar_title = ctk.CTkLabel(
            content_frame,
            text="SELECT DATE RANGE",
            font=get_font('section_title') if DESIGN_SYSTEM_AVAILABLE else ctk.CTkFont(family="Arial", size=title_size, weight="bold"),
            text_color=get_color('text_primary') if DESIGN_SYSTEM_AVAILABLE else app.UI_THEME['button_fg']
        )
        calendar_title.pack(pady=(get_spacing('lg') if DESIGN_SYSTEM_AVAILABLE else 20, get_spacing('sm') if DESIGN_SYSTEM_AVAILABLE else 10))

        # Date Selection Frame with responsive spacing
        date_selection_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        date_selection_frame.pack(pady=(0, 20), padx=int(window_width * 0.04), fill="x")
        date_selection_frame.grid_columnconfigure((0, 1, 2), weight=1)

        # Calculate responsive dimensions for date frames
        date_frame_width = max(150, min(200, int(window_width * 0.15)))
        date_frame_height = max(100, min(120, int(window_height * 0.15)))

        # Start Date Frame with enhanced styling
        frame_border_color = get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else app.UI_THEME['button_border']
        start_date_frame = ctk.CTkFrame(
            date_selection_frame,
            fg_color=app.UI_THEME['content_bg'],
            corner_radius=10,
            border_width=1,
            border_color=frame_border_color,
            width=date_frame_width,
            height=date_frame_height
        )
        start_date_frame.grid(row=0, column=0, padx=10, sticky="ew")

        start_date_label = ctk.CTkLabel(
            start_date_frame,
            text="Start Date",
            font=get_font('label') if DESIGN_SYSTEM_AVAILABLE else ctk.CTkFont(family="Arial", size=14, weight="bold"),
            text_color=get_color('text_primary') if DESIGN_SYSTEM_AVAILABLE else app.UI_THEME['button_fg']
        )
        start_date_label.pack(pady=(get_spacing('sm') if DESIGN_SYSTEM_AVAILABLE else 10, get_spacing('xs') if DESIGN_SYSTEM_AVAILABLE else 5))

        start_cal = DateEntry(
            start_date_frame,
            width=12,
            background=app.UI_THEME['header_bg'],
            foreground=app.UI_THEME['header_fg'],
            borderwidth=2
        )
        start_cal.pack(pady=(0, 10))

        # End Date Frame with matching style
        end_date_frame = ctk.CTkFrame(
            date_selection_frame,
            fg_color=app.UI_THEME['content_bg'],
            corner_radius=10,
            border_width=1,
            border_color=frame_border_color,
            width=date_frame_width,
            height=date_frame_height
        )
        end_date_frame.grid(row=0, column=2, padx=10, sticky="ew")

        end_date_label = ctk.CTkLabel(
            end_date_frame,
            text="End Date",
            font=get_font('label') if DESIGN_SYSTEM_AVAILABLE else ctk.CTkFont(family="Arial", size=14, weight="bold"),
            text_color=get_color('text_primary') if DESIGN_SYSTEM_AVAILABLE else app.UI_THEME['button_fg']
        )
        end_date_label.pack(pady=(get_spacing('sm') if DESIGN_SYSTEM_AVAILABLE else 10, get_spacing('xs') if DESIGN_SYSTEM_AVAILABLE else 5))

        end_cal = DateEntry(
            end_date_frame,
            width=12,
            background=app.UI_THEME['header_bg'],
            foreground=app.UI_THEME['header_fg'],
            borderwidth=2
        )
        end_cal.pack(pady=(0, 10))

        # Generate button with responsive sizing
        button_width = max(150, min(180, int(window_width * 0.12)))
        button_height = max(35, min(45, int(window_height * 0.06)))

        if DESIGN_SYSTEM_AVAILABLE:
            gen_btn_config = get_button_style('primary', 'medium')
            gen_btn_config['width'] = button_width
        else:
            gen_btn_config = {
                'width': button_width,
                'height': button_height,
                'font': ctk.CTkFont(family="Arial", size=14, weight="bold"),
                'fg_color': app.UI_THEME['button_bg'],
                'text_color': app.UI_THEME['button_fg'],
                'hover_color': app.UI_THEME['button_hover'],
                'border_color': app.UI_THEME['button_border'],
                'border_width': 2,
                'corner_radius': 8
            }

        generate_btn = ctk.CTkButton(
            date_selection_frame,
            text="Generate Dates",
            command=lambda: generate_dates(),
            **gen_btn_config
        )
        generate_btn.grid(row=0, column=1, padx=20)

        # Add keyboard navigation for generate button
        def on_generate_focus_in(event):
            generate_btn.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")

        def on_generate_focus_out(event):
            generate_btn.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000")

        def on_generate_activate(event):
            generate_dates()

        generate_btn.bind('<FocusIn>', on_generate_focus_in)
        generate_btn.bind('<FocusOut>', on_generate_focus_out)
        generate_btn.bind('<Return>', on_generate_activate)
        generate_btn.bind('<space>', on_generate_activate)

        # Set initial focus
        generate_btn.focus_set()

        # Selected dates section with header and count
        dates_header_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        dates_header_frame.pack(fill="x", padx=int(window_width * 0.04), pady=(get_spacing('lg') if DESIGN_SYSTEM_AVAILABLE else 20, get_spacing('sm') if DESIGN_SYSTEM_AVAILABLE else 10))

        dates_title = ctk.CTkLabel(
            dates_header_frame,
            text="SELECTED DATES",
            font=get_font('section_title') if DESIGN_SYSTEM_AVAILABLE else ctk.CTkFont(family="Arial", size=title_size, weight="bold"),
            text_color=get_color('text_primary') if DESIGN_SYSTEM_AVAILABLE else app.UI_THEME['button_fg']
        )
        dates_title.pack(side="left")

        # Date count label
        app.date_count_label = ctk.CTkLabel(
            dates_header_frame,
            text="(0 dates)",
            font=get_font('body') if DESIGN_SYSTEM_AVAILABLE else ctk.CTkFont(family="Arial", size=14),
            text_color=get_color('text_secondary') if DESIGN_SYSTEM_AVAILABLE else "#666666"
        )
        app.date_count_label.pack(side="left", padx=get_spacing('sm') if DESIGN_SYSTEM_AVAILABLE else 10)

        # Dates display frame with enhanced styling
        display_border_color = get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else app.UI_THEME['button_border']
        dates_display_frame = ctk.CTkFrame(
            content_frame,
            fg_color=app.UI_THEME['content_bg'],
            border_width=1,
            border_color=display_border_color,
            corner_radius=10
        )
        dates_display_frame.pack(pady=(0, get_spacing('lg') if DESIGN_SYSTEM_AVAILABLE else 20), padx=int(window_width * 0.04), fill="both", expand=True)

        # Scrollable frame with transparent background
        dates_scroll_frame = ctk.CTkScrollableFrame(
            dates_display_frame,
            fg_color="transparent",
            corner_radius=0
        )
        dates_scroll_frame.pack(fill="both", expand=True, padx=5, pady=5)

        def generate_dates():
            """
            Generate dates between start and end date, excluding Sundays.

            Creates date widgets in the scrollable frame, each with a remove button.
            Updates the app.selected_dates list with all generated dates.
            """
            try:
                start_date = datetime.strptime(start_cal.get_date().strftime("%Y-%m-%d"), "%Y-%m-%d")
                end_date = datetime.strptime(end_cal.get_date().strftime("%Y-%m-%d"), "%Y-%m-%d")

                if start_date > end_date:
                    messagebox.showerror("Error", "Start date cannot be after end date")
                    return

                # Clear existing dates
                app.selected_dates = []
                for widget in dates_scroll_frame.winfo_children():
                    widget.destroy()

                # Update count
                update_date_count()

                # Generate dates excluding Sundays
                current_date = start_date
                while current_date <= end_date:
                    if current_date.weekday() != 6:  # 6 represents Sunday
                        date_str = current_date.strftime("%Y-%m-%d")
                        app.selected_dates.append(date_str)

                        # Create frame for date with enhanced styling
                        date_border_color = get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else app.UI_THEME['button_border']
                        date_frame = ctk.CTkFrame(
                            dates_scroll_frame,
                            fg_color=app.UI_THEME['content_bg'],
                            corner_radius=8,
                            border_width=1,
                            border_color=date_border_color
                        )
                        date_frame.pack(fill="x", padx=10, pady=5)
                        date_frame.grid_columnconfigure(0, weight=1)

                        # Format date for display
                        formatted_date = current_date.strftime("%d %B %Y (%A)")

                        # Date container frame for better alignment
                        date_container = ctk.CTkFrame(date_frame, fg_color="transparent")
                        date_container.pack(fill="x", padx=10, pady=8)
                        date_container.grid_columnconfigure(0, weight=1)

                        # Date label with enhanced styling
                        date_label = ctk.CTkLabel(
                            date_container,
                            text=formatted_date,
                            font=get_font('body') if DESIGN_SYSTEM_AVAILABLE else ctk.CTkFont(family="Arial", size=14),
                            text_color=get_color('text_primary') if DESIGN_SYSTEM_AVAILABLE else app.UI_THEME['button_fg']
                        )
                        date_label.pack(side="left")

                        # Remove button with theme-consistent styling
                        if DESIGN_SYSTEM_AVAILABLE:
                            remove_btn_config = {
                                'width': 30,
                                'height': 30,
                                'font': get_font('body'),
                                'fg_color': get_color('primary_black'),
                                'text_color': get_color('text_inverse'),
                                'hover_color': '#333333',
                                'border_color': get_color('border_default'),
                                'border_width': 1,
                                'corner_radius': 8
                            }
                        else:
                            remove_btn_config = {
                                'width': 30,
                                'height': 30,
                                'font': ctk.CTkFont(family="Arial", size=14, weight="bold"),
                                'fg_color': app.UI_THEME['button_bg'],
                                'text_color': app.UI_THEME['button_fg'],
                                'hover_color': app.UI_THEME['button_hover'],
                                'border_color': app.UI_THEME['button_border'],
                                'border_width': 1,
                                'corner_radius': 8
                            }

                        remove_btn = ctk.CTkButton(
                            date_container,
                            text="✕",  # Using × symbol instead of text
                            command=lambda d=date_str, f=date_frame: remove_date(d, f),
                            **remove_btn_config
                        )
                        remove_btn.pack(side="right")

                        # Add keyboard navigation for remove button
                        def make_remove_handlers(btn, date, frame):
                            def on_focus_in(event):
                                btn.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")
                            def on_focus_out(event):
                                btn.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000")
                            def on_activate(event):
                                remove_date(date, frame)
                            return on_focus_in, on_focus_out, on_activate

                        focus_in, focus_out, activate = make_remove_handlers(remove_btn, date_str, date_frame)
                        remove_btn.bind('<FocusIn>', focus_in)
                        remove_btn.bind('<FocusOut>', focus_out)
                        remove_btn.bind('<Return>', activate)
                        remove_btn.bind('<space>', activate)

                    current_date += timedelta(days=1)

                # Update the dates display frame appearance and count
                if app.selected_dates:
                    dates_display_frame.configure(
                        border_width=1,
                        border_color=display_border_color
                    )
                else:
                    dates_display_frame.configure(
                        border_width=0
                    )

                update_date_count()

            except Exception as e:
                messagebox.showerror("Error", f"Error generating dates: {str(e)}")

        def update_date_count():
            """Update the date count label."""
            count = len(app.selected_dates)
            if hasattr(app, 'date_count_label'):
                app.date_count_label.configure(text=f"({count} date{'s' if count != 1 else ''})")

        def clear_all_dates():
            """Clear all selected dates."""
            if not app.selected_dates:
                messagebox.showinfo("Info", "No dates to clear")
                return

            # Confirm before clearing
            if messagebox.askyesno("Confirm", f"Are you sure you want to clear all {len(app.selected_dates)} selected dates?"):
                app.selected_dates = []
                for widget in dates_scroll_frame.winfo_children():
                    widget.destroy()
                update_date_count()
                messagebox.showinfo("Success", "All dates have been cleared")

        def remove_date(date_str, date_frame):
            """
            Remove a specific date from the selection.

            Args:
                date_str: Date string in YYYY-MM-DD format to remove
                date_frame: The frame widget containing the date to destroy
            """
            if date_str in app.selected_dates:
                app.selected_dates.remove(date_str)
                date_frame.destroy()
                update_date_count()

        def proceed_to_configure():
            """
            Validate selection and proceed to class configuration.

            Checks if at least one date is selected before proceeding.
            """
            if not app.selected_dates or len(app.selected_dates) == 0:
                messagebox.showerror("Validation Error", "Please select at least one date before proceeding")
                return
            save_selected_dates(app)

        # Navigation buttons frame with responsive sizing
        nav_buttons_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        nav_buttons_frame.pack(pady=get_spacing('lg') if DESIGN_SYSTEM_AVAILABLE else 20, padx=int(window_width * 0.04), fill="x")
        nav_buttons_frame.grid_columnconfigure((0, 1, 2), weight=1)

        # Button configurations
        if DESIGN_SYSTEM_AVAILABLE:
            back_btn_config = get_button_style('secondary', 'medium')
            back_btn_config['width'] = button_width
            clear_btn_config = get_button_style('danger', 'medium')
            clear_btn_config['width'] = button_width
            next_btn_config = get_button_style('primary', 'medium')
            next_btn_config['width'] = button_width
        else:
            btn_base_config = {
                'width': button_width,
                'height': button_height,
                'font': ctk.CTkFont(family="Arial", size=14, weight="bold"),
                'border_width': 2,
                'corner_radius': 8
            }
            back_btn_config = {
                **btn_base_config,
                'fg_color': app.UI_THEME['button_bg'],
                'text_color': app.UI_THEME['button_fg'],
                'hover_color': app.UI_THEME['button_hover'],
                'border_color': app.UI_THEME['button_border']
            }
            clear_btn_config = {
                **btn_base_config,
                'fg_color': "#FF5555",
                'text_color': "#FFFFFF",
                'hover_color': "#FF3333",
                'border_color': "#FF5555"
            }
            next_btn_config = back_btn_config.copy()

        # Back button
        back_btn = ctk.CTkButton(
            nav_buttons_frame,
            text="← Back",
            command=lambda: _navigate_to_home(app),
            **back_btn_config
        )
        back_btn.grid(row=0, column=0, padx=10)

        # Add keyboard navigation for back button
        def on_back_focus_in(event):
            back_btn.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")

        def on_back_focus_out(event):
            back_btn.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000")

        def on_back_activate(event):
            _navigate_to_home(app)

        back_btn.bind('<FocusIn>', on_back_focus_in)
        back_btn.bind('<FocusOut>', on_back_focus_out)
        back_btn.bind('<Return>', on_back_activate)
        back_btn.bind('<space>', on_back_activate)
        back_btn.bind('<Escape>', on_back_activate)

        # Clear All button
        clear_btn = ctk.CTkButton(
            nav_buttons_frame,
            text="Clear All Dates",
            command=lambda: clear_all_dates(),
            **clear_btn_config
        )
        clear_btn.grid(row=0, column=1, padx=10)

        # Add keyboard navigation for clear button
        def on_clear_focus_in(event):
            clear_btn.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")

        def on_clear_focus_out(event):
            clear_btn.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000")

        def on_clear_activate(event):
            clear_all_dates()

        clear_btn.bind('<FocusIn>', on_clear_focus_in)
        clear_btn.bind('<FocusOut>', on_clear_focus_out)
        clear_btn.bind('<Return>', on_clear_activate)
        clear_btn.bind('<space>', on_clear_activate)

        # Next button
        next_btn = ctk.CTkButton(
            nav_buttons_frame,
            text="Next →",
            command=lambda: proceed_to_configure(),
            **next_btn_config
        )
        next_btn.grid(row=0, column=2, padx=10)

        # Add keyboard navigation for next button
        def on_next_focus_in(event):
            next_btn.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")

        def on_next_focus_out(event):
            next_btn.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000")

        def on_next_activate(event):
            proceed_to_configure()

        next_btn.bind('<FocusIn>', on_next_focus_in)
        next_btn.bind('<FocusOut>', on_next_focus_out)
        next_btn.bind('<Return>', on_next_activate)
        next_btn.bind('<space>', on_next_activate)

    except Exception as e:
        print(f"Error in select_dates: {str(e)}")
        print(f"Error details: {traceback.format_exc()}")
        messagebox.showerror("Error", f"Error in date selection: {str(e)}")


def save_selected_dates(app):
    """
    Save selected dates and proceed to class configuration.

    This function saves the selected dates to the settings file and initializes
    the configuration manager with empty configurations for each selected date.
    After saving, it navigates to the class configuration page.

    Args:
        app: ExamDutyApp instance containing selected_dates and config_manager
    """
    try:
        if not app.selected_dates:
            messagebox.showerror("Error", "Please select at least one date")
            return

        # Save selected dates to settings
        with open(DB_FILES['settings'], 'w') as f:
            json.dump({
                'dates': app.selected_dates,
                'reporting_time': '',
                'assessment_name': '',
                'exam_time': '',
                'exam_details': ''
            }, f)

        # Load configurations only for selected dates
        app.config_manager.clear_configurations()
        for date in app.selected_dates:
            app.config_manager.set_date_config(date, {
                'rooms': [],
                'settings': {
                    'reporting_time': '',
                    'assessment_name': '',
                    'exam_time': '',
                    'exam_details': ''
                }
            })

        # Navigate to class configuration
        _navigate_to_room_config(app)

    except Exception as e:
        print(f"Error saving dates: {str(e)}")
        messagebox.showerror("Error", f"Failed to save dates: {str(e)}")


def _navigate_to_home(app):
    """
    Navigate back to the home page.

    Args:
        app: ExamDutyApp instance
    """
    from ui.home_page import create_home_page
    create_home_page(app)


def _navigate_to_room_config(app):
    """
    Navigate to the room configuration page.

    Args:
        app: ExamDutyApp instance
    """
    # Try to import from room_pages, fall back to app method if not available
    try:
        from ui.room_pages import configure_selected_classes
        configure_selected_classes(app)
    except (ImportError, AttributeError):
        # Fall back to calling the app method directly if not yet extracted
        if hasattr(app, 'configure_selected_classes'):
            app.configure_selected_classes()
        else:
            messagebox.showwarning(
                "Not Implemented",
                "Room configuration page is not yet implemented. "
                "Please implement configure_selected_classes in ui/room_pages.py"
            )
