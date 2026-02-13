"""
Room/Hall configuration pages for Staff Allotment System
Contains UI functions for configuring classes, halls, and rooms
"""
import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
from PIL import Image as PILImage
import json
import os
import re
import traceback

from config import DB_FILES, UI_THEME
from ui.components import DateSelectionDialog


def _natural_sort_key(s):
    """Sort key that orders strings with embedded numbers naturally (D1, D2, D10 not D1, D10, D2)."""
    return [int(c) if c.isdigit() else c.lower() for c in re.split(r'(\d+)', str(s))]


# Import design system
try:
    from ui.design_system import get_font, get_button_style, get_spacing, get_color
    DESIGN_SYSTEM_AVAILABLE = True
except ImportError:
    DESIGN_SYSTEM_AVAILABLE = False
    print("Warning: design_system.py not found, using fallback styles")

# Import enhanced components
try:
    from ui.components_enhanced import Breadcrumb, EmptyState, ConfirmationDialog
    COMPONENTS_AVAILABLE = True
except ImportError:
    COMPONENTS_AVAILABLE = False
    print("Warning: components_enhanced.py not found, using fallback components")


def configure_selected_classes(app):
    """
    Display the class configuration page with available staff statistics and class selection.

    This page shows:
    - Available staff statistics (total, female, male)
    - Required staff statistics based on selections
    - Building and class checkboxes for selection

    Args:
        app: ExamDutyApp instance
    """
    try:
        # Clear existing widgets
        for widget in app.app.winfo_children():
            widget.destroy()

        # Restore dates consumed in the last "Save Config" run so they reappear
        # in the DateSelectionDialog when the user comes back via Back button.
        if hasattr(app, '_last_consumed_dates') and app._last_consumed_dates:
            for d in app._last_consumed_dates:
                if d not in app.selected_dates:
                    app.selected_dates.append(d)
            app.selected_dates.sort()
            app._last_consumed_dates = []

        # Initialize class variables
        app.building_vars = {}
        app.class_vars = {}
        app.class_modifiers = {}

        # Load halls data from halls.json instead of using app.buildings
        try:
            with open(DB_FILES['halls'], 'r') as f:
                app.buildings = json.load(f)
        except Exception as e:
            print(f"Error loading halls data: {str(e)}")
            app.buildings = {}

        # Filter to only show rooms that are mapped to a department.
        # Rooms with no dept mapping are excluded from allotment, so hide them here.
        try:
            with open(DB_FILES['dept_hall_mapping'], 'r') as _dmf:
                _dept_map = json.load(_dmf)
            if isinstance(_dept_map, dict) and _dept_map:
                _mapped_rooms: set = set()
                for _rlist in _dept_map.values():
                    if isinstance(_rlist, list):
                        _mapped_rooms.update(_rlist)
                _filtered: dict = {}
                for _bldg, _rooms in app.buildings.items():
                    _visible = [r for r in _rooms if r in _mapped_rooms]
                    if _visible:
                        _filtered[_bldg] = _visible
                app.buildings = _filtered
                print(f"Configure Classes: showing {sum(len(v) for v in _filtered.values())} "
                      f"mapped rooms across {len(_filtered)} buildings")
        except Exception:
            pass  # No mapping yet — show all rooms unchanged

        # Calculate staff statistics
        total_staff = 0
        available_staff = 0
        female_staff = 0
        male_staff = 0

        # Load staff data and excluded staff
        try:
            with open("data/staff.json", 'r') as f:
                staff_list = json.load(f)

            excluded_staff_file = os.path.join('data', 'excluded_staff.json')
            excluded_staff = set()
            if os.path.exists(excluded_staff_file):
                with open(excluded_staff_file, 'r') as f:
                    excluded_staff = set(json.load(f))

            # Calculate statistics
            total_staff = len(staff_list)

            # Build a set of staff allocated as Subject Experts or Squad Members (identified by name, department, and gender)
            allocated_staff = set()
            for role_file in [os.path.join('data', 'subject_experts.json'), os.path.join('data', 'squad_members.json')]:
                if os.path.exists(role_file):
                    try:
                        with open(role_file, 'r') as f_alloc:
                            raw_alloc = json.load(f_alloc)
                            for entry in raw_alloc:
                                # Handle both legacy (string) and dict formats
                                if isinstance(entry, dict):
                                    name = str(entry.get('staff_name', '')).strip()
                                    dept = str(entry.get('staff_dept', '')).strip()
                                    gender = str(entry.get('staff_gender', '')).strip()
                                else:
                                    name = str(entry).strip()
                                    dept = ''
                                    gender = ''
                                if name:
                                    allocated_staff.add((name, dept, gender))
                    except Exception:
                        pass  # Ignore malformed files gracefully

            def _is_available(staff_rec):
                name = str(staff_rec.get('staff_name', '')).strip()
                dept = str(staff_rec.get('staff_dept', '')).strip()
                gender = str(staff_rec.get('staff_gender', '')).strip()
                if not name:
                    return False
                return name not in excluded_staff and (name, dept, gender) not in allocated_staff

            available_staff = len([s for s in staff_list if _is_available(s)])
            female_staff = len([s for s in staff_list if _is_available(s) and str(s.get('staff_gender', '')).upper() in ['F', 'FEMALE']])
            male_staff = len([s for s in staff_list if _is_available(s) and str(s.get('staff_gender', '')).upper() in ['M', 'MALE']])
        except Exception as e:
            print(f"Error loading staff data: {str(e)}")

        # Create main container
        main_container = ctk.CTkFrame(app.app, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=40, pady=30)

        # Add header
        from ui.components import create_header
        create_header(main_container, "CONFIGURE CLASSES", app.UI_THEME)

        # Content frame with border
        content_frame = ctk.CTkFrame(
            main_container,
            fg_color=app.UI_THEME['content_bg'],
            corner_radius=15,
            border_width=2,
            border_color=app.UI_THEME['button_border']
        )
        content_frame.pack(fill="both", expand=True, padx=20)

        # Create split container
        split_container = ctk.CTkFrame(content_frame, fg_color="transparent")
        split_container.pack(fill="both", expand=True, padx=20, pady=20)
        split_container.grid_columnconfigure(0, minsize=220, weight=1)  # Left stats
        split_container.grid_columnconfigure(1, minsize=300, weight=3)  # Right classes panel
        split_container.grid_rowconfigure(0, weight=1)

        # Helper functions for updating UI
        def update_classes(building_name):
            # When building checkbox is clicked, update all its classes
            building_state = app.building_vars[building_name].get()
            for class_name in app.buildings[building_name]:
                app.class_vars[class_name].set(building_state)

        def update_building(building_name):
            # When class checkbox is clicked, check if all classes are checked
            all_checked = all(app.class_vars[c].get()
                            for c in app.buildings[building_name])
            app.building_vars[building_name].set(all_checked)

        # Left panel for statistics
        left_panel = ctk.CTkFrame(
            split_container,
            fg_color=app.UI_THEME['content_bg'],
            corner_radius=10,
            border_width=1,
            border_color=app.UI_THEME['button_border']
        )
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10), pady=10)

        # Available Staff Section
        staff_title = ctk.CTkLabel(
            left_panel,
            text="AVAILABLE STAFF",
            font=ctk.CTkFont(family="Arial", size=16, weight="bold"),
            text_color=app.UI_THEME['button_fg']
        )
        staff_title.pack(pady=(15, 10))

        # Create grid frame for available staff stats
        avail_stats_frame = ctk.CTkFrame(left_panel, fg_color="transparent")
        avail_stats_frame.pack(fill="x", padx=10, pady=5)
        avail_stats_frame.grid_columnconfigure((0, 1), weight=1)

        # Stats style
        stats_style = {
            "fg_color": app.UI_THEME['header_bg'],
            "corner_radius": 8,
            "border_width": 1,
            "border_color": app.UI_THEME['button_border'],
            "width": 120,
            "height": 80
        }

        # Available Staff Box
        available_box = ctk.CTkFrame(avail_stats_frame, **stats_style)
        available_box.grid(row=0, column=0, padx=5, pady=5, sticky="ew")

        ctk.CTkLabel(
            available_box,
            text="Total",
            font=ctk.CTkFont(family="Arial", size=12, weight="bold"),
            text_color=app.UI_THEME['header_fg']
        ).pack(pady=(5, 0))

        ctk.CTkLabel(
            available_box,
            text=str(available_staff),
            font=ctk.CTkFont(family="Arial", size=20, weight="bold"),
            text_color=app.UI_THEME['header_fg']
        ).pack(pady=(0, 5))

        # Female Staff Box
        female_box = ctk.CTkFrame(avail_stats_frame, **stats_style)
        female_box.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

        ctk.CTkLabel(
            female_box,
            text="Female",
            font=ctk.CTkFont(family="Arial", size=12, weight="bold"),
            text_color=app.UI_THEME['header_fg']
        ).pack(pady=(5, 0))

        ctk.CTkLabel(
            female_box,
            text=str(female_staff),
            font=ctk.CTkFont(family="Arial", size=20, weight="bold"),
            text_color=app.UI_THEME['header_fg']
        ).pack(pady=(0, 5))

        # Male Staff Box
        male_box = ctk.CTkFrame(avail_stats_frame, **stats_style)
        male_box.grid(row=1, column=0, padx=5, pady=5, sticky="ew")

        ctk.CTkLabel(
            male_box,
            text="Male",
            font=ctk.CTkFont(family="Arial", size=12, weight="bold"),
            text_color=app.UI_THEME['header_fg']
        ).pack(pady=(5, 0))

        ctk.CTkLabel(
            male_box,
            text=str(male_staff),
            font=ctk.CTkFont(family="Arial", size=20, weight="bold"),
            text_color=app.UI_THEME['header_fg']
        ).pack(pady=(0, 5))

        # Required Staff Section with separator
        separator = ctk.CTkFrame(
            left_panel,
            height=2,
            fg_color=app.UI_THEME['button_border']
        )
        separator.pack(fill="x", padx=20, pady=15)

        required_title = ctk.CTkLabel(
            left_panel,
            text="REQUIRED STAFF",
            font=ctk.CTkFont(family="Arial", size=16, weight="bold"),
            text_color=app.UI_THEME['button_fg']
        )
        required_title.pack(pady=(10, 10))

        # Create grid frame for required staff stats
        req_stats_frame = ctk.CTkFrame(left_panel, fg_color="transparent")
        req_stats_frame.pack(fill="x", padx=10, pady=5)
        req_stats_frame.grid_columnconfigure((0, 1), weight=1)

        # Required Total Box
        required_box = ctk.CTkFrame(req_stats_frame, **stats_style)
        required_box.grid(row=0, column=0, padx=5, pady=5, sticky="ew")

        ctk.CTkLabel(
            required_box,
            text="Total",
            font=ctk.CTkFont(family="Arial", size=12, weight="bold"),
            text_color=app.UI_THEME['header_fg']
        ).pack(pady=(5, 0))

        app.required_total_label = ctk.CTkLabel(
            required_box,
            text="0",
            font=ctk.CTkFont(family="Arial", size=20, weight="bold"),
            text_color=app.UI_THEME['header_fg']
        )
        app.required_total_label.pack(pady=(0, 5))

        # Female Required Box
        female_req_box = ctk.CTkFrame(req_stats_frame, **stats_style)
        female_req_box.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

        ctk.CTkLabel(
            female_req_box,
            text="Female",
            font=ctk.CTkFont(family="Arial", size=12, weight="bold"),
            text_color=app.UI_THEME['header_fg']
        ).pack(pady=(5, 0))

        app.required_female_label = ctk.CTkLabel(
            female_req_box,
            text="0",
            font=ctk.CTkFont(family="Arial", size=20, weight="bold"),
            text_color=app.UI_THEME['header_fg']
        )
        app.required_female_label.pack(pady=(0, 5))

        # Male Possible Box
        male_req_box = ctk.CTkFrame(req_stats_frame, **stats_style)
        male_req_box.grid(row=1, column=0, padx=5, pady=5, sticky="ew")

        ctk.CTkLabel(
            male_req_box,
            text="Male",
            font=ctk.CTkFont(family="Arial", size=12, weight="bold"),
            text_color=app.UI_THEME['header_fg']
        ).pack(pady=(5, 0))

        app.required_male_label = ctk.CTkLabel(
            male_req_box,
            text="0",
            font=ctk.CTkFont(family="Arial", size=20, weight="bold"),
            text_color=app.UI_THEME['header_fg']
        )
        app.required_male_label.pack(pady=(0, 5))

        # Right panel for class selection and configuration
        app.right_panel = ctk.CTkFrame(  # Store as app attribute
            split_container,
            fg_color=app.UI_THEME['content_bg'],
            corner_radius=10,
            border_width=1,
            border_color=app.UI_THEME['button_border']
        )
        app.right_panel.grid(row=0, column=1, sticky="nsew", padx=(10, 0), pady=10)

        # Title for class selection
        class_title = ctk.CTkLabel(
            app.right_panel,  # Use app.right_panel
            text="SELECT CLASSES",
            font=ctk.CTkFont(family="Arial", size=16, weight="bold"),
            text_color=app.UI_THEME['button_fg']
        )
        class_title.pack(pady=(15, 10))

        # Create scrollable frame for buildings and classes
        scroll_frame = ctk.CTkScrollableFrame(
            app.right_panel,  # Use app.right_panel
            fg_color="transparent"
        )
        scroll_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # Style for building frames
        building_style = {
            "fg_color": app.UI_THEME['header_bg'],
            "corner_radius": 8,
            "border_width": 1,
            "border_color": app.UI_THEME['button_border']
        }

        # Add buildings and their classes
        for building_name in sorted(app.buildings.keys(), key=_natural_sort_key):
            # Building frame
            building_frame = ctk.CTkFrame(scroll_frame, **building_style)
            building_frame.pack(fill="x", pady=5)

            # Building header frame
            header_frame = ctk.CTkFrame(
                building_frame,
                fg_color="#000000",  # Black background for the header
                corner_radius=8
            )
            header_frame.pack(fill="x", padx=10, pady=5)

            # Building checkbox
            building_var = tk.BooleanVar()
            app.building_vars[building_name] = building_var

            # Building checkbox style
            building_checkbox_style = {
                "font": ctk.CTkFont(family="Arial", size=14, weight="bold"),
                "text_color": "#ffffff",  # White text for building name
                "fg_color": "#ffffff",    # White when checked
                "hover_color": "#cccccc", # Light gray on hover
                "border_color": "#ffffff", # White border
                "border_width": 2,
                "checkmark_color": "#000000"  # Black checkmark for contrast
            }

            building_cb = ctk.CTkCheckBox(
                header_frame,
                text=building_name,
                variable=building_var,
                command=lambda b=building_name: update_classes(b),
                **building_checkbox_style
            )
            building_cb.pack(side="left", padx=10, pady=8)

            # Add keyboard navigation for building checkbox
            def make_building_cb_handlers(cb):
                def on_focus_in(event):
                    cb.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")
                def on_focus_out(event):
                    cb.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#ffffff")
                return on_focus_in, on_focus_out

            focus_in, focus_out = make_building_cb_handlers(building_cb)
            building_cb.bind('<FocusIn>', focus_in)
            building_cb.bind('<FocusOut>', focus_out)

            # Classes container
            classes_frame = ctk.CTkFrame(building_frame, fg_color="transparent")
            classes_frame.pack(fill="x", padx=20, pady=(0, 10))

            # Create grid for classes (3 columns)
            classes_frame.grid_columnconfigure((0, 1, 2), weight=1)

            # Add classes in a grid
            for i, class_name in enumerate(sorted(app.buildings[building_name], key=_natural_sort_key)):
                row = i // 3
                col = i % 3

                # Class frame with white background and black border
                class_frame = ctk.CTkFrame(
                    classes_frame,
                    fg_color=app.UI_THEME['content_bg'],
                    corner_radius=6,
                    border_width=1,
                    border_color=app.UI_THEME['button_border']
                )
                class_frame.grid(row=row, column=col, padx=5, pady=3, sticky="ew")

                # Class checkbox — restore previous selection if coming back from subject-class page
                _prev_sel = getattr(app, '_last_selected_classes', set())
                class_var = tk.BooleanVar(value=(class_name in _prev_sel))
                app.class_vars[class_name] = class_var

                # Class checkbox style
                class_checkbox_style = {
                    "font": ctk.CTkFont(family="Arial", size=12),
                    "text_color": app.UI_THEME['button_fg'],
                    "fg_color": "#000000",  # Color when checked
                    "hover_color": "#333333",  # Slightly lighter black on hover
                    "border_color": app.UI_THEME['button_border'],
                    "border_width": 2,
                    "checkmark_color": "#ffffff"  # White checkmark
                }

                class_cb = ctk.CTkCheckBox(
                    class_frame,
                    text=class_name,
                    variable=class_var,
                    command=lambda b=building_name: update_building(b),
                    **class_checkbox_style
                )
                class_cb.pack(padx=8, pady=5)

                # Add keyboard navigation for class checkbox
                def make_class_cb_handlers(cb):
                    def on_focus_in(event):
                        cb.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")
                    def on_focus_out(event):
                        cb.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else app.UI_THEME['button_border'])
                    return on_focus_in, on_focus_out

                focus_in, focus_out = make_class_cb_handlers(class_cb)
                class_cb.bind('<FocusIn>', focus_in)
                class_cb.bind('<FocusOut>', focus_out)

            # Sync building checkbox state to restored class selections
            update_building(building_name)

        # Button frame at bottom
        button_frame = ctk.CTkFrame(app.right_panel, fg_color="transparent")
        button_frame.pack(fill="x", padx=10, pady=10)
        button_frame.grid_columnconfigure((0, 1), weight=1)

        # Back button
        from ui.home_page import create_home_page
        back_btn = ctk.CTkButton(
            button_frame,
            text="← Back",
            command=lambda: create_home_page(app),
            font=ctk.CTkFont(family="Arial", size=14, weight="bold"),
            width=120,
            height=35,
            fg_color=app.UI_THEME['button_bg'],
            text_color=app.UI_THEME['button_fg'],
            hover_color=app.UI_THEME['button_hover'],
            border_color=app.UI_THEME['button_border'],
            border_width=2,
            corner_radius=8
        )
        back_btn.grid(row=0, column=0, padx=5)

        # Add keyboard navigation for back button
        def on_config_back_focus_in(event):
            back_btn.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")

        def on_config_back_focus_out(event):
            back_btn.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else app.UI_THEME['button_border'])

        def on_config_back_activate(event):
            create_home_page(app)

        back_btn.bind('<FocusIn>', on_config_back_focus_in)
        back_btn.bind('<FocusOut>', on_config_back_focus_out)
        back_btn.bind('<Return>', on_config_back_activate)
        back_btn.bind('<space>', on_config_back_activate)
        back_btn.bind('<Escape>', on_config_back_activate)

        # Next button
        next_btn = ctk.CTkButton(
            button_frame,
            text="Next →",
            command=lambda: show_class_configuration(app),  # Changed from configure_selected_rooms
            font=ctk.CTkFont(family="Arial", size=14, weight="bold"),
            width=120,
            height=35,
            fg_color=app.UI_THEME['button_bg'],
            text_color=app.UI_THEME['button_fg'],
            hover_color=app.UI_THEME['button_hover'],
            border_color=app.UI_THEME['button_border'],
            border_width=2,
            corner_radius=8
        )
        next_btn.grid(row=0, column=1, padx=5)

        # Add keyboard navigation for next button
        def on_config_next_focus_in(event):
            next_btn.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")

        def on_config_next_focus_out(event):
            next_btn.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else app.UI_THEME['button_border'])

        def on_config_next_activate(event):
            show_class_configuration(app)

        next_btn.bind('<FocusIn>', on_config_next_focus_in)
        next_btn.bind('<FocusOut>', on_config_next_focus_out)
        next_btn.bind('<Return>', on_config_next_activate)
        next_btn.bind('<space>', on_config_next_activate)

    except Exception as e:
        print(f"Error in configure_selected_classes: {str(e)}")
        print(f"Error details: {traceback.format_exc()}")
        messagebox.showerror("Error", f"Error in class configuration: {str(e)}")


def show_class_configuration(app):
    """
    Display configuration settings for selected classes.

    Shows checkboxes for each selected class to configure:
    - Girls Only: Requires female staff only
    - Single Staff: Assigns only one staff member instead of two

    Args:
        app: ExamDutyApp instance
    """
    try:
        # Get selected classes
        selected_classes = [class_name for class_name, var in app.class_vars.items()
                          if var.get()]

        if not selected_classes:
            messagebox.showerror("Error", "Please select at least one class")
            return

        # Clear right panel
        for widget in app.right_panel.winfo_children():
            widget.destroy()

        # Title for configuration
        class_title = ctk.CTkLabel(
            app.right_panel,
            text="CONFIGURE CLASS SETTINGS",
            font=ctk.CTkFont(family="Arial", size=16, weight="bold"),
            text_color=app.UI_THEME['button_fg']
        )
        class_title.pack(pady=(15, 10))

        # Create scrollable frame for class configurations
        scroll_frame = ctk.CTkScrollableFrame(
            app.right_panel,
            fg_color="transparent"
        )
        scroll_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # Create configuration frames for each selected class
        for class_name in selected_classes:
            # Initialize modifiers if not exists — restore saved values if coming back
            if class_name not in app.class_modifiers:
                _prev_mods = getattr(app, '_last_class_modifiers_values', {}).get(class_name, {})
                app.class_modifiers[class_name] = {
                    'selected': app.class_vars[class_name],
                    'girls_only': tk.BooleanVar(value=_prev_mods.get('girls_only', False)),
                    'single_staff': tk.BooleanVar(value=_prev_mods.get('single_staff', False))
                }

            # Create frame for this class
            class_frame = ctk.CTkFrame(
                scroll_frame,
                fg_color=app.UI_THEME['content_bg'],
                corner_radius=8,
                border_width=1,
                border_color=app.UI_THEME['button_border']
            )
            class_frame.pack(fill="x", padx=5, pady=5)

            # Class name label
            class_label = ctk.CTkLabel(
                class_frame,
                text=class_name,
                font=ctk.CTkFont(family="Arial", size=14, weight="bold"),
                text_color=app.UI_THEME['button_fg']
            )
            class_label.pack(side="left", padx=15, pady=10)

            # Checkboxes container
            checkbox_frame = ctk.CTkFrame(class_frame, fg_color="transparent")
            checkbox_frame.pack(side="right", padx=10)

            # Single Staff checkbox
            single_staff_cb = ctk.CTkCheckBox(
                checkbox_frame,
                text="Single Staff",
                variable=app.class_modifiers[class_name]['single_staff'],
                command=lambda: update_requirements(app),
                font=ctk.CTkFont(family="Arial", size=12),
                text_color=app.UI_THEME['button_fg'],
                fg_color=app.UI_THEME['button_bg'],
                hover_color=app.UI_THEME['button_hover'],
                border_color=app.UI_THEME['button_border']
            )
            single_staff_cb.pack(side="right", padx=10)

            # Add keyboard navigation for single staff checkbox
            def make_single_staff_handlers(cb):
                def on_focus_in(event):
                    cb.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")
                def on_focus_out(event):
                    cb.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else app.UI_THEME['button_border'])
                return on_focus_in, on_focus_out

            focus_in, focus_out = make_single_staff_handlers(single_staff_cb)
            single_staff_cb.bind('<FocusIn>', focus_in)
            single_staff_cb.bind('<FocusOut>', focus_out)

            # Girls Only checkbox
            girls_only_cb = ctk.CTkCheckBox(
                checkbox_frame,
                text="Girls Only",
                variable=app.class_modifiers[class_name]['girls_only'],
                command=lambda: update_requirements(app),
                font=ctk.CTkFont(family="Arial", size=12),
                text_color=app.UI_THEME['button_fg'],
                fg_color=app.UI_THEME['button_bg'],
                hover_color=app.UI_THEME['button_hover'],
                border_color=app.UI_THEME['button_border']
            )
            girls_only_cb.pack(side="right", padx=10)

            # Add keyboard navigation for girls only checkbox
            def make_girls_only_handlers(cb):
                def on_focus_in(event):
                    cb.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")
                def on_focus_out(event):
                    cb.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else app.UI_THEME['button_border'])
                return on_focus_in, on_focus_out

            focus_in, focus_out = make_girls_only_handlers(girls_only_cb)
            girls_only_cb.bind('<FocusIn>', focus_in)
            girls_only_cb.bind('<FocusOut>', focus_out)

        # Button frame
        button_frame = ctk.CTkFrame(app.right_panel, fg_color="transparent")
        button_frame.pack(fill="x", padx=10, pady=10)
        button_frame.grid_columnconfigure((0, 1), weight=1)

        # Back button
        from ui.home_page import create_home_page
        back_btn = ctk.CTkButton(
            button_frame,
            text="← Back",
            command=lambda: create_home_page(app),
            font=ctk.CTkFont(family="Arial", size=14, weight="bold"),
            width=150,
            height=35,
            fg_color=app.UI_THEME['button_bg'],
            text_color=app.UI_THEME['button_fg'],
            hover_color=app.UI_THEME['button_hover'],
            border_color=app.UI_THEME['button_border'],
            border_width=2,
            corner_radius=8
        )
        back_btn.pack(side="left", padx=5)

        # Add keyboard navigation for back button
        def on_class_config_back_focus_in(event):
            back_btn.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")

        def on_class_config_back_focus_out(event):
            back_btn.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else app.UI_THEME['button_border'])

        def on_class_config_back_activate(event):
            create_home_page(app)

        back_btn.bind('<FocusIn>', on_class_config_back_focus_in)
        back_btn.bind('<FocusOut>', on_class_config_back_focus_out)
        back_btn.bind('<Return>', on_class_config_back_activate)
        back_btn.bind('<space>', on_class_config_back_activate)
        back_btn.bind('<Escape>', on_class_config_back_activate)

        # Save Configuration button
        save_btn = ctk.CTkButton(
            button_frame,
            text="Save Configuration →",
            command=lambda: save_configuration_then_subject_classes(app),
            font=ctk.CTkFont(family="Arial", size=14, weight="bold"),
            width=150,
            height=35,
            fg_color=app.UI_THEME['button_bg'],
            text_color=app.UI_THEME['button_fg'],
            hover_color=app.UI_THEME['button_hover'],
            border_color=app.UI_THEME['button_border'],
            border_width=2,
            corner_radius=8
        )
        save_btn.pack(side="right", padx=5)

        # Add keyboard navigation for save button
        def on_save_config_focus_in(event):
            save_btn.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")

        def on_save_config_focus_out(event):
            save_btn.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else app.UI_THEME['button_border'])

        def on_save_config_activate(event):
            save_configuration_then_subject_classes(app)

        save_btn.bind('<FocusIn>', on_save_config_focus_in)
        save_btn.bind('<FocusOut>', on_save_config_focus_out)
        save_btn.bind('<Return>', on_save_config_activate)
        save_btn.bind('<space>', on_save_config_activate)

        # Update requirements based on current configuration
        update_requirements(app)

    except Exception as e:
        print(f"Error in show_class_configuration: {str(e)}")
        print(f"Error details: {traceback.format_exc()}")
        messagebox.showerror("Error", f"Error configuring classes: {str(e)}")


def update_requirements(app):
    """
    Update the required staff counts based on selected class configurations.

    Calculates requirements based on:
    - Number of selected classes
    - Single staff modifier (1 staff instead of 2)
    - Girls only modifier (requires female staff)

    Args:
        app: ExamDutyApp instance
    """
    try:
        total_req = 0
        female_req = 0

        # Count requirements based on selected classes and modifiers
        for class_name, modifiers in app.class_modifiers.items():
            if modifiers['selected'].get():
                if modifiers['single_staff'].get():
                    total_req += 1
                    if modifiers['girls_only'].get():
                        female_req += 1
                else:
                    total_req += 2
                    if modifiers['girls_only'].get():
                        female_req += 2

        male_pos = total_req - female_req

        # Update labels with new counts
        if hasattr(app, 'required_total_label'):
            app.required_total_label.configure(text=str(total_req))

        if hasattr(app, 'required_female_label'):
            app.required_female_label.configure(text=f"{female_req}")

        if hasattr(app, 'required_male_label'):
            app.required_male_label.configure(text=f"{male_pos}")

    except Exception as e:
        print(f"Error updating requirements: {str(e)}")
        print(f"Error details: {traceback.format_exc()}")


def save_configuration_then_subject_classes(app):
    """
    Save current class configuration and proceed to Subject-Class selection.

    This function:
    1. Saves the selected classes with their modifiers
    2. Prompts for date selection
    3. Saves configuration for selected dates
    4. Proceeds to subject-class selection page

    Args:
        app: ExamDutyApp instance
    """
    try:
        # Compose rooms from current selections
        rooms = []
        for class_name, var in getattr(app, 'class_vars', {}).items():
            if var.get():
                mods = app.class_modifiers.get(class_name, {
                    'girls_only': tk.BooleanVar(value=False),
                    'single_staff': tk.BooleanVar(value=False)
                })
                rooms.append({
                    'room_no': class_name,
                    'girls_only': bool(mods['girls_only'].get()) if hasattr(mods['girls_only'], 'get') else bool(mods['girls_only']),
                    'single_staff': bool(mods['single_staff'].get()) if hasattr(mods['single_staff'], 'get') else bool(mods['single_staff'])
                })

        if not rooms:
            messagebox.showerror("Error", "No classes configured")
            return

        # Show date selection dialog
        date_dialog = DateSelectionDialog(app.app, app.selected_dates)
        app.app.wait_window(date_dialog)

        if date_dialog.selected_dates:
            # Save configuration for selected dates
            for date in date_dialog.selected_dates:
                config = app.config_manager.get_date_config(date)
                if config:
                    config['settings'] = {
                        'reporting_time': '',
                        'assessment_name': '',
                        'exam_time': '',
                        'exam_details': ''
                    }
                else:
                    config = {
                        'rooms': [],
                        'settings': {
                            'reporting_time': '',
                            'assessment_name': '',
                            'exam_time': '',
                            'exam_details': ''
                        }
                    }
                config['rooms'] = rooms
                app.config_manager.set_date_config(date, config)

            # Save consumed dates so "Back" from Exam Details can restore them
            app._last_consumed_dates = list(date_dialog.selected_dates)

            # Remove configured dates from selected_dates
            for date in date_dialog.selected_dates:
                if date in app.selected_dates:
                    app.selected_dates.remove(date)

            # Save configurations
            app.config_manager.save_configurations()

            # Save current selections so "Back" from subject-class page can restore them
            app._last_selected_classes = {nm for nm, v in getattr(app, 'class_vars', {}).items() if v.get()}
            app._last_class_modifiers_values = {
                nm: {
                    'girls_only': bool(mods['girls_only'].get()) if hasattr(mods['girls_only'], 'get') else bool(mods['girls_only']),
                    'single_staff': bool(mods['single_staff'].get()) if hasattr(mods['single_staff'], 'get') else bool(mods['single_staff'])
                }
                for nm, mods in getattr(app, 'class_modifiers', {}).items()
            }

            # Proceed to Subject-Class selection if available
            # Import here to avoid circular dependency
            try:
                from ui.special_roles_pages import show_subject_class_selection
                show_subject_class_selection(app)
            except ImportError:
                # Fallback to home page if subject pages not yet implemented
                messagebox.showinfo("Success", "Configuration saved successfully!")
                from ui.home_page import create_home_page
                create_home_page(app)

    except Exception as e:
        print(f"Error saving configuration and proceeding: {str(e)}")
        print(traceback.format_exc())
        messagebox.showerror("Error", f"Could not proceed to Subject-Class selection: {str(e)}")


def show_room_configuration(app, active_hall=None):
    """
    Display the room configuration page — sidebar hall list + room grid layout.

    Args:
        app: ExamDutyApp instance
        active_hall: Hall name to open by default (None = first hall)
    """
    from ui.components import create_header
    from ui.home_page import create_home_page

    for widget in app.app.winfo_children():
        widget.destroy()

    # ── Load halls ───────────────────────────────────────────────────────
    try:
        with open(DB_FILES['halls'], 'r') as f:
            halls = json.load(f)
        if not isinstance(halls, dict):
            halls = {}
    except Exception:
        halls = {}

    # ── Outer container ──────────────────────────────────────────────────
    main_container = ctk.CTkFrame(app.app, fg_color="transparent")
    main_container.pack(fill="both", expand=True, padx=40, pady=30)

    if COMPONENTS_AVAILABLE:
        Breadcrumb(main_container, [
            ("Home", lambda: create_home_page(app)),
            ("Configure Rooms", None)
        ]).pack(anchor="w", pady=(0, 6))

    # ── Page header row ──────────────────────────────────────────────────
    hdr_row = ctk.CTkFrame(main_container, fg_color="transparent")
    hdr_row.pack(fill="x", pady=(0, 10))

    ctk.CTkLabel(
        hdr_row, text="CONFIGURE ROOMS",
        font=ctk.CTkFont(family="Arial", size=26, weight="bold"),
        text_color="#000000"
    ).pack(side="left")

    ctk.CTkButton(
        hdr_row, text="← Return Home",
        command=lambda: create_home_page(app),
        fg_color="#ffffff", text_color="#000000",
        hover_color="#f0f0f0", border_color="#000000",
        border_width=2, corner_radius=8, height=36, width=140,
        font=ctk.CTkFont(family="Arial", size=13, weight="bold")
    ).pack(side="right")

    # ── Main panel: sidebar (left) + content (right) ─────────────────────
    main_panel = ctk.CTkFrame(
        main_container, fg_color="#ffffff",
        corner_radius=12, border_width=2, border_color="#000000"
    )
    main_panel.pack(fill="both", expand=True)
    main_panel.grid_columnconfigure(0, minsize=240)  # sidebar
    main_panel.grid_columnconfigure(1, minsize=1, weight=0)   # divider
    main_panel.grid_columnconfigure(2, weight=1)      # content
    main_panel.grid_rowconfigure(0, weight=1)

    # ── Sidebar ──────────────────────────────────────────────────────────
    sidebar = ctk.CTkFrame(
        main_panel, fg_color="#f7f7f7",
        corner_radius=0, width=240
    )
    sidebar.grid(row=0, column=0, sticky="nsew")
    sidebar.grid_propagate(False)
    sidebar.grid_rowconfigure(1, weight=1)
    sidebar.grid_columnconfigure(0, weight=1)

    # Sidebar header
    sb_header = ctk.CTkFrame(sidebar, fg_color="#000000", corner_radius=0, height=48)
    sb_header.grid(row=0, column=0, sticky="ew")
    sb_header.grid_propagate(False)
    ctk.CTkLabel(
        sb_header, text="HALLS",
        font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
        text_color="#ffffff"
    ).place(x=16, rely=0.5, anchor="w")

    # Sidebar scrollable hall list
    sb_scroll = ctk.CTkScrollableFrame(sidebar, fg_color="transparent")
    sb_scroll.grid(row=1, column=0, sticky="nsew", padx=0, pady=0)

    # Sidebar footer — Add Hall button
    sb_footer = ctk.CTkFrame(sidebar, fg_color="#eeeeee", corner_radius=0, height=52)
    sb_footer.grid(row=2, column=0, sticky="ew")
    sb_footer.grid_propagate(False)

    # ── Vertical divider ─────────────────────────────────────────────────
    ctk.CTkFrame(
        main_panel, fg_color="#000000", width=2, corner_radius=0
    ).grid(row=0, column=1, sticky="ns")

    # ── Content area ─────────────────────────────────────────────────────
    content_area = ctk.CTkFrame(main_panel, fg_color="#ffffff", corner_radius=0)
    content_area.grid(row=0, column=2, sticky="nsew")

    # ── State ─────────────────────────────────────────────────────────────
    active_hall_ref = [active_hall]
    sidebar_items = {}  # hall_name -> {'frame', 'name_lbl', 'badge_lbl'}

    # ── Helpers ──────────────────────────────────────────────────────────

    def _update_sidebar_highlight(selected):
        for hname, widgets in sidebar_items.items():
            f = widgets['frame']
            nl = widgets['name_lbl']
            bl = widgets['badge_frame']
            bll = widgets['badge_lbl']
            if hname == selected:
                f.configure(fg_color="#000000")
                nl.configure(text_color="#ffffff")
                bl.configure(fg_color="#ffffff")
                bll.configure(text_color="#000000")
            else:
                f.configure(fg_color="#ffffff")
                nl.configure(text_color="#000000")
                bl.configure(fg_color="#333333")
                bll.configure(text_color="#ffffff")

    def _show_hall_content(hall_name):
        active_hall_ref[0] = hall_name
        _update_sidebar_highlight(hall_name)

        for w in content_area.winfo_children():
            w.destroy()

        # Fresh hall data
        try:
            with open(DB_FILES['halls'], 'r') as fh:
                cur_halls = json.load(fh)
        except Exception:
            cur_halls = {}
        rooms = sorted(cur_halls.get(hall_name, []), key=_natural_sort_key)

        # ── Content header ────────────────────────────────────────────
        ch = ctk.CTkFrame(content_area, fg_color="transparent")
        ch.pack(fill="x", padx=20, pady=(16, 8))

        ctk.CTkLabel(
            ch, text=hall_name,
            font=ctk.CTkFont(family="Arial", size=20, weight="bold"),
            text_color="#000000"
        ).pack(side="left")
        ctk.CTkLabel(
            ch, text=f"  —  {len(rooms)} room{'s' if len(rooms) != 1 else ''}",
            font=ctk.CTkFont(family="Arial", size=13),
            text_color="#777777"
        ).pack(side="left", pady=(3, 0))

        ctk.CTkButton(
            ch, text="Delete Hall",
            command=lambda: delete_hall_with_confirmation(app, hall_name, content_area),
            fg_color="#ffffff", text_color="#CC0000",
            hover_color="#fff0f0", border_color="#CC0000",
            border_width=1, corner_radius=6,
            height=30, width=100,
            font=ctk.CTkFont(family="Arial", size=12)
        ).pack(side="right")

        # Thin separator
        ctk.CTkFrame(content_area, fg_color="#000000", height=1).pack(fill="x", padx=0)

        # ── Room grid ─────────────────────────────────────────────────
        grid_scroll = ctk.CTkScrollableFrame(content_area, fg_color="transparent")
        grid_scroll.pack(fill="both", expand=True, padx=18, pady=10)

        COLS = 6
        if rooms:
            for idx, room in enumerate(rooms):
                ri, ci = idx // COLS, idx % COLS
                grid_scroll.grid_columnconfigure(ci, weight=1)

                card = ctk.CTkFrame(
                    grid_scroll, fg_color="#ffffff",
                    corner_radius=8, border_width=1, border_color="#000000",
                    width=88, height=60
                )
                card.grid(row=ri, column=ci, padx=4, pady=4, sticky="nsew")
                card.grid_propagate(False)

                ctk.CTkLabel(
                    card, text=room,
                    font=ctk.CTkFont(family="Arial", size=12, weight="bold"),
                    text_color="#000000"
                ).place(relx=0.5, rely=0.34, anchor="center")

                ctk.CTkButton(
                    card, text="✕",
                    fg_color="transparent", text_color="#CC0000",
                    hover_color="#fff0f0", border_width=0,
                    corner_radius=4, width=18, height=16,
                    font=ctk.CTkFont(family="Arial", size=10),
                    command=lambda r=room: delete_room_with_confirmation(
                        app, hall_name, r, content_area,
                        lambda: _show_hall_content(hall_name)
                    )
                ).place(relx=0.5, rely=0.78, anchor="center")
        else:
            empty_frame = ctk.CTkFrame(grid_scroll, fg_color="transparent")
            empty_frame.pack(fill="both", expand=True, pady=40)
            ctk.CTkLabel(
                empty_frame,
                text="No rooms yet",
                font=ctk.CTkFont(family="Arial", size=15, weight="bold"),
                text_color="#cccccc"
            ).pack()
            ctk.CTkLabel(
                empty_frame,
                text="Add the first room using the field below",
                font=ctk.CTkFont(family="Arial", size=12),
                text_color="#cccccc"
            ).pack(pady=(4, 0))

        # ── Add-room bar ──────────────────────────────────────────────
        ctk.CTkFrame(content_area, fg_color="#000000", height=1).pack(fill="x", side="bottom")
        add_bar = ctk.CTkFrame(
            content_area, fg_color="#f7f7f7",
            corner_radius=0, height=56
        )
        add_bar.pack(fill="x", side="bottom")
        add_bar.pack_propagate(False)

        room_var = tk.StringVar()
        room_entry = ctk.CTkEntry(
            add_bar, textvariable=room_var,
            placeholder_text="Room number...",
            width=210, height=34, border_width=2,
            border_color="#000000", corner_radius=8,
            font=ctk.CTkFont(family="Arial", size=13)
        )
        room_entry.pack(side="left", padx=(16, 8), pady=11)

        def _do_add():
            add_room(app, hall_name, room_var, content_area,
                     lambda: _show_hall_content(hall_name))

        room_entry.bind('<Return>', lambda e: _do_add())

        ctk.CTkButton(
            add_bar, text="+ Add Room", command=_do_add,
            fg_color="#000000", text_color="#ffffff",
            hover_color="#333333", border_color="#000000",
            border_width=0, corner_radius=8,
            height=34, width=120,
            font=ctk.CTkFont(family="Arial", size=12, weight="bold")
        ).pack(side="left")

    def _show_add_hall_form():
        _update_sidebar_highlight(None)
        for w in content_area.winfo_children():
            w.destroy()

        form = ctk.CTkFrame(content_area, fg_color="transparent")
        form.place(relx=0.5, rely=0.42, anchor="center")

        ctk.CTkLabel(
            form, text="Create New Hall",
            font=ctk.CTkFont(family="Arial", size=22, weight="bold"),
            text_color="#000000"
        ).pack(pady=(0, 4))
        ctk.CTkLabel(
            form, text="Enter a name for the new hall",
            font=ctk.CTkFont(family="Arial", size=13),
            text_color="#888888"
        ).pack(pady=(0, 20))

        name_var = tk.StringVar()
        name_entry = ctk.CTkEntry(
            form, textvariable=name_var,
            placeholder_text="e.g. DH Block, Block A",
            width=320, height=42, border_width=2,
            border_color="#000000", corner_radius=8,
            font=ctk.CTkFont(family="Arial", size=14)
        )
        name_entry.pack(pady=(0, 18))
        name_entry.focus_set()

        def _do_create():
            nm = name_var.get().strip()
            if not nm:
                messagebox.showerror("Error", "Please enter a hall name")
                return
            try:
                with open(DB_FILES['halls'], 'r') as fh:
                    h_data = json.load(fh)
                if nm in h_data:
                    messagebox.showerror("Error", f"Hall '{nm}' already exists")
                    return
                h_data[nm] = []
                with open(DB_FILES['halls'], 'w') as fh:
                    json.dump(h_data, fh, indent=4)
                messagebox.showinfo("Success", f"Hall '{nm}' created.")
                show_room_configuration(app, active_hall=nm)
            except Exception as e:
                messagebox.showerror("Error", f"Failed to create hall: {str(e)}")

        name_entry.bind('<Return>', lambda e: _do_create())

        btns = ctk.CTkFrame(form, fg_color="transparent")
        btns.pack()

        ctk.CTkButton(
            btns, text="Create Hall", command=_do_create,
            fg_color="#000000", text_color="#ffffff",
            hover_color="#333333", border_width=0,
            corner_radius=8, height=40, width=150,
            font=ctk.CTkFont(family="Arial", size=13, weight="bold")
        ).pack(side="left", padx=(0, 10))

        def _cancel():
            hl = sorted(halls.keys(), key=_natural_sort_key)
            if hl:
                _show_hall_content(hl[0])
            else:
                _update_sidebar_highlight(None)
                for w in content_area.winfo_children():
                    w.destroy()

        ctk.CTkButton(
            btns, text="Cancel", command=_cancel,
            fg_color="#ffffff", text_color="#000000",
            hover_color="#f0f0f0", border_color="#000000",
            border_width=2, corner_radius=8,
            height=40, width=110,
            font=ctk.CTkFont(family="Arial", size=13)
        ).pack(side="left")

    # ── Populate sidebar ─────────────────────────────────────────────────
    hall_list = sorted(halls.keys(), key=_natural_sort_key)

    for hname in hall_list:
        rcount = len(halls.get(hname, []))

        item = ctk.CTkFrame(
            sb_scroll, fg_color="#ffffff",
            corner_radius=0, height=48
        )
        item.pack(fill="x", padx=0, pady=0)
        item.pack_propagate(False)

        # Bottom separator line
        sep = ctk.CTkFrame(item, fg_color="#dddddd", height=1)
        sep.pack(side="bottom", fill="x")

        name_lbl = ctk.CTkLabel(
            item, text=hname,
            font=ctk.CTkFont(family="Arial", size=13, weight="bold"),
            text_color="#000000", anchor="w"
        )
        name_lbl.pack(side="left", padx=14)

        badge_frame = ctk.CTkFrame(
            item, fg_color="#333333",
            corner_radius=10, width=30, height=20
        )
        badge_frame.pack(side="right", padx=12)
        badge_frame.pack_propagate(False)

        badge_lbl = ctk.CTkLabel(
            badge_frame, text=str(rcount),
            font=ctk.CTkFont(family="Arial", size=10, weight="bold"),
            text_color="#ffffff"
        )
        badge_lbl.place(relx=0.5, rely=0.5, anchor="center")

        sidebar_items[hname] = {
            'frame': item, 'name_lbl': name_lbl,
            'badge_frame': badge_frame, 'badge_lbl': badge_lbl
        }

        # Click handlers (bind to frame + children)
        for widget in (item, name_lbl, badge_frame, badge_lbl, sep):
            widget.bind("<Button-1>", lambda e, h=hname: _show_hall_content(h))
        # Hover effect
        def _make_hover(f, nl):
            def _enter(e):
                if f.cget("fg_color") != "#000000":
                    f.configure(fg_color="#f0f0f0")
            def _leave(e):
                if f.cget("fg_color") != "#000000":
                    f.configure(fg_color="#ffffff")
            return _enter, _leave
        _e, _l = _make_hover(item, name_lbl)
        for widget in (item, name_lbl, badge_frame, badge_lbl):
            widget.bind("<Enter>", _e)
            widget.bind("<Leave>", _l)

    # ── Add Hall button in sidebar footer ────────────────────────────────
    ctk.CTkButton(
        sb_footer, text="＋  Add New Hall",
        command=_show_add_hall_form,
        fg_color="#000000", text_color="#ffffff",
        hover_color="#333333", border_width=0,
        corner_radius=6, height=36, width=200,
        font=ctk.CTkFont(family="Arial", size=12, weight="bold")
    ).place(relx=0.5, rely=0.5, anchor="center")

    # ── Initial state ────────────────────────────────────────────────────
    if hall_list:
        start = active_hall if active_hall in hall_list else hall_list[0]
        _show_hall_content(start)
    else:
        _show_add_hall_form()


def refresh_hall_details(app, hall_name, right_panel):
    """
    Display the details and rooms of a selected hall.

    Args:
        app: ExamDutyApp instance
        hall_name: Name of the hall to display
        right_panel: CTkFrame to display the details in
    """
    # Clear right panel
    for widget in right_panel.winfo_children():
        widget.destroy()

    try:
        # Load halls data
        with open(DB_FILES['halls'], 'r') as f:
            app.buildings = json.load(f)  # Load into app.buildings to maintain compatibility

        # Create title frame at the top
        title_frame = ctk.CTkFrame(right_panel, fg_color="transparent")
        title_frame.pack(fill="x", padx=20, pady=(20,10), anchor="n")

        # Add hall name title
        title = ctk.CTkLabel(
            title_frame,
            text=f"{hall_name} Configuration",
            font=get_font('section_title') if DESIGN_SYSTEM_AVAILABLE else ctk.CTkFont(family="Arial", size=20, weight="bold"),
            text_color=get_color('text_primary') if DESIGN_SYSTEM_AVAILABLE else "#000000"
        )
        title.pack(side="left")

        # Add delete hall button with confirmation
        if DESIGN_SYSTEM_AVAILABLE:
            delete_hall_config = get_button_style('danger', 'medium')
            delete_hall_config['width'] = 120
        else:
            delete_hall_config = {
                'fg_color': "#ffffff",
                'text_color': "#000000",
                'hover_color': "#f0f0f0",
                'border_color': get_color('error') if DESIGN_SYSTEM_AVAILABLE else "#FF0000",
                'border_width': 2,
                'corner_radius': 8,
                'width': 120,
                'height': 35,
                'font': ctk.CTkFont(family="Arial", size=14)
            }

        delete_hall_btn = ctk.CTkButton(
            title_frame,
            text="Delete Hall",
            command=lambda: delete_hall_with_confirmation(app, hall_name, right_panel),
            **delete_hall_config
        )
        delete_hall_btn.pack(side="right")

        # Add keyboard navigation for delete hall button
        def on_del_hall_focus_in(event):
            delete_hall_btn.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")

        def on_del_hall_focus_out(event):
            del_border = get_color('error') if DESIGN_SYSTEM_AVAILABLE else "#FF0000"
            delete_hall_btn.configure(border_color=del_border)

        def on_del_hall_activate(event):
            delete_hall_with_confirmation(app, hall_name, right_panel)

        delete_hall_btn.bind('<FocusIn>', on_del_hall_focus_in)
        delete_hall_btn.bind('<FocusOut>', on_del_hall_focus_out)
        delete_hall_btn.bind('<Return>', on_del_hall_activate)
        delete_hall_btn.bind('<space>', on_del_hall_activate)

        # Create content frame
        content_frame = ctk.CTkFrame(right_panel, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, padx=20, pady=(0,20))

        # Create scrollable frame for rooms
        rooms_frame = ctk.CTkScrollableFrame(content_frame, fg_color="transparent")
        rooms_frame.pack(fill="both", expand=True)

        # Add rooms list - sorted alphabetically
        if hall_name in app.buildings:  # Using app.buildings which now has data from halls.json
            rooms = app.buildings[hall_name]

            room_border = get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000"
            room_bg = get_color('bg_main') if DESIGN_SYSTEM_AVAILABLE else "#ffffff"

            for room in sorted(rooms, key=_natural_sort_key):
                room_frame = ctk.CTkFrame(rooms_frame, fg_color=room_bg, border_color=room_border, border_width=1, corner_radius=8)
                room_frame.pack(fill="x", padx=5, pady=5)

                room_label = ctk.CTkLabel(
                    room_frame,
                    text=room,
                    font=get_font('body') if DESIGN_SYSTEM_AVAILABLE else ctk.CTkFont(family="Arial", size=14),
                    text_color=get_color('text_primary') if DESIGN_SYSTEM_AVAILABLE else "#000000"
                )
                room_label.pack(side="left", padx=get_spacing('sm') if DESIGN_SYSTEM_AVAILABLE else 10, pady=get_spacing('sm') if DESIGN_SYSTEM_AVAILABLE else 10)

                if DESIGN_SYSTEM_AVAILABLE:
                    del_btn_config = get_button_style('danger', 'small')
                    del_btn_config['width'] = 80
                else:
                    del_btn_config = {
                        'fg_color': "#ffffff",
                        'text_color': "#000000",
                        'hover_color': "#f0f0f0",
                        'border_color': get_color('error') if DESIGN_SYSTEM_AVAILABLE else "#FF0000",
                        'border_width': 2,
                        'corner_radius': 8,
                        'width': 80,
                        'height': 30,
                        'font': ctk.CTkFont(family="Arial", size=12)
                    }

                delete_btn = ctk.CTkButton(
                    room_frame,
                    text="Delete",
                    command=lambda r=room: delete_room_with_confirmation(app, hall_name, r, right_panel),
                    **del_btn_config
                )
                delete_btn.pack(side="right", padx=get_spacing('sm') if DESIGN_SYSTEM_AVAILABLE else 10, pady=get_spacing('sm') if DESIGN_SYSTEM_AVAILABLE else 10)

                # Add keyboard navigation for each room delete button
                def make_del_room_handlers(btn, room_name):
                    def on_focus_in(event):
                        btn.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")
                    def on_focus_out(event):
                        err_color = get_color('error') if DESIGN_SYSTEM_AVAILABLE else "#FF0000"
                        btn.configure(border_color=err_color)
                    def on_activate(event):
                        delete_room_with_confirmation(app, hall_name, room_name, right_panel)
                    return on_focus_in, on_focus_out, on_activate

                dfi, dfo, dact = make_del_room_handlers(delete_btn, room)
                delete_btn.bind('<FocusIn>', dfi)
                delete_btn.bind('<FocusOut>', dfo)
                delete_btn.bind('<Return>', dact)
                delete_btn.bind('<space>', dact)

        # Add new room section at the bottom
        add_room_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        add_room_frame.pack(fill="x", pady=(20,0))

        room_var = tk.StringVar()

        entry_border = get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000"
        entry_placeholder = get_color('text_placeholder') if DESIGN_SYSTEM_AVAILABLE else "#4D4D4D"

        room_entry = ctk.CTkEntry(
            add_room_frame,
            textvariable=room_var,
            placeholder_text="Enter room number",
            placeholder_text_color=entry_placeholder,
            width=200,
            height=35,
            font=get_font('body') if DESIGN_SYSTEM_AVAILABLE else ctk.CTkFont(family="Arial", size=14),
            border_color=entry_border,
            border_width=2
        )
        room_entry.pack(side="left", padx=(0, get_spacing('sm') if DESIGN_SYSTEM_AVAILABLE else 10))

        # Add focus handlers for room entry
        def on_room_entry_focus_in(event):
            room_entry.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")

        def on_room_entry_focus_out(event):
            room_entry.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000")

        def on_room_entry_return(event):
            add_room(app, hall_name, room_var, right_panel)

        room_entry.bind('<FocusIn>', on_room_entry_focus_in)
        room_entry.bind('<FocusOut>', on_room_entry_focus_out)
        room_entry.bind('<Return>', on_room_entry_return)

        if DESIGN_SYSTEM_AVAILABLE:
            add_btn_config = get_button_style('secondary', 'medium')
            add_btn_config['width'] = 120
        else:
            add_btn_config = {
                'width': 120,
                'height': 35,
                'font': ctk.CTkFont(family="Arial", size=14, weight="bold"),
                'fg_color': "#ffffff",
                'text_color': "#000000",
                'hover_color': "#f0f0f0",
                'border_color': "#000000",
                'border_width': 2,
                'corner_radius': 8
            }

        add_btn = ctk.CTkButton(
            add_room_frame,
            text="+ Add Room",
            command=lambda: add_room(app, hall_name, room_var, right_panel),
            **add_btn_config
        )
        add_btn.pack(side="left")

        # Add keyboard navigation for add room button
        def on_add_room_focus_in(event):
            add_btn.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")

        def on_add_room_focus_out(event):
            add_btn.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000")

        def on_add_room_activate(event):
            add_room(app, hall_name, room_var, right_panel)

        add_btn.bind('<FocusIn>', on_add_room_focus_in)
        add_btn.bind('<FocusOut>', on_add_room_focus_out)
        add_btn.bind('<Return>', on_add_room_activate)
        add_btn.bind('<space>', on_add_room_activate)

    except Exception as e:
        print(f"Error refreshing hall details: {str(e)}")
        messagebox.showerror("Error", f"Failed to refresh hall details: {str(e)}")


def delete_room_with_confirmation(app, hall_name, room, right_panel=None, refresh_cb=None):
    """Delete a room from a hall with confirmation dialog."""
    def _do_delete():
        delete_room(app, hall_name, room, right_panel, refresh_cb)

    if COMPONENTS_AVAILABLE:
        dialog = ConfirmationDialog(
            app.app,
            title="Delete Room",
            message=f"Are you sure you want to delete room '{room}' from {hall_name}?",
            confirm_text="Delete",
            cancel_text="Cancel",
            danger=True
        )
        app.app.wait_window(dialog)
        if dialog.result:
            _do_delete()
    else:
        if messagebox.askyesno("Confirm Delete", f"Delete room '{room}' from {hall_name}?"):
            _do_delete()


def delete_room(app, hall_name, room, right_panel=None, refresh_cb=None):
    """Delete a room from a hall."""
    try:
        with open(DB_FILES['halls'], 'r') as f:
            halls = json.load(f)

        if hall_name in halls and room in halls[hall_name]:
            halls[hall_name].remove(room)
            with open(DB_FILES['halls'], 'w') as f:
                json.dump(halls, f, indent=4)

            if refresh_cb:
                refresh_cb()
            elif right_panel is not None:
                refresh_hall_details(app, hall_name, right_panel)
            messagebox.showinfo("Success", f"Room {room} deleted from {hall_name}")
        else:
            messagebox.showerror("Error", "Room not found")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to delete room: {str(e)}")


def add_room(app, hall_name, room_var, right_panel=None, refresh_cb=None):
    """Add a new room to a hall."""
    room = room_var.get().strip()

    if not room:
        messagebox.showerror("Error", "Please enter a room number")
        return

    try:
        with open(DB_FILES['halls'], 'r') as f:
            halls = json.load(f)

        if hall_name not in halls:
            halls[hall_name] = []

        if room in halls[hall_name]:
            messagebox.showerror("Error", f"Room {room} already exists in {hall_name}")
            return

        halls[hall_name].append(room)
        with open(DB_FILES['halls'], 'w') as f:
            json.dump(halls, f, indent=4)

        room_var.set("")
        if refresh_cb:
            refresh_cb()
        elif right_panel is not None:
            refresh_hall_details(app, hall_name, right_panel)
        messagebox.showinfo("Success", f"Room {room} added to {hall_name}")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to add room: {str(e)}")


def show_add_hall_form(app, halls_scroll, right_panel):
    """
    Display form to add a new hall.

    Args:
        app: ExamDutyApp instance
        halls_scroll: Scrollable frame containing the halls list
        right_panel: CTkFrame to display the form in
    """
    # Clear right panel
    for widget in right_panel.winfo_children():
        widget.destroy()

    # Configure grid for right panel
    right_panel.grid_columnconfigure(0, weight=1)
    right_panel.grid_rowconfigure(1, weight=1)

    # Create form container with white background
    form_frame = ctk.CTkFrame(right_panel, fg_color="#ffffff")
    form_frame.grid(row=1, column=0, sticky="nsew", padx=30, pady=30)
    form_frame.grid_columnconfigure(0, weight=1)

    # Title
    title = ctk.CTkLabel(
        form_frame,
        text="Add New Hall",
        font=ctk.CTkFont(family="Arial", size=24, weight="bold"),
        text_color="#000000"
    )
    title.grid(row=0, column=0, columnspan=2, pady=(20, 20))

    # Input frame
    input_frame = ctk.CTkFrame(form_frame, fg_color="#ffffff")
    input_frame.grid(row=1, column=0, sticky="ew", pady=10)
    input_frame.grid_columnconfigure(1, weight=1)  # Make text box column expandable

    # Hall name input with label next to text box
    name_label = ctk.CTkLabel(input_frame,
                          text="Hall Name",
                          font=get_font('label') if DESIGN_SYSTEM_AVAILABLE else ctk.CTkFont(family="Arial", size=14),
                          text_color=get_color('text_primary') if DESIGN_SYSTEM_AVAILABLE else "#000000")
    name_label.grid(row=0, column=0, padx=(0, get_spacing('sm') if DESIGN_SYSTEM_AVAILABLE else 10), pady=get_spacing('sm') if DESIGN_SYSTEM_AVAILABLE else 10)

    name_var = tk.StringVar()

    entry_border = get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000"
    entry_placeholder = get_color('text_placeholder') if DESIGN_SYSTEM_AVAILABLE else "#4D4D4D"

    name_entry = ctk.CTkEntry(input_frame,
                          textvariable=name_var,
                          placeholder_text="Enter hall name",
                          placeholder_text_color=entry_placeholder,
                          width=300,
                          height=40,
                          font=get_font('body') if DESIGN_SYSTEM_AVAILABLE else ctk.CTkFont(family="Arial", size=14),
                          border_color=entry_border,
                          border_width=2)
    name_entry.grid(row=0, column=1, sticky="w", pady=get_spacing('sm') if DESIGN_SYSTEM_AVAILABLE else 10)

    # Add focus handlers for hall name entry
    def on_hall_name_focus_in(event):
        name_entry.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")

    def on_hall_name_focus_out(event):
        name_entry.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000")

    def on_hall_name_return(event):
        add_hall(app, name_var, halls_scroll, right_panel)

    name_entry.bind('<FocusIn>', on_hall_name_focus_in)
    name_entry.bind('<FocusOut>', on_hall_name_focus_out)
    name_entry.bind('<Return>', on_hall_name_return)

    # Set initial focus
    name_entry.focus_set()

    # Add buttons frame
    button_frame = ctk.CTkFrame(input_frame, fg_color="#ffffff")
    button_frame.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(20, 0))
    button_frame.grid_columnconfigure(0, weight=1)
    button_frame.grid_columnconfigure(1, weight=1)

    # Create Hall button
    if DESIGN_SYSTEM_AVAILABLE:
        create_btn_config = get_button_style('primary', 'medium')
        create_btn_config['width'] = 140
        cancel_btn_config = get_button_style('secondary', 'medium')
        cancel_btn_config['width'] = 140
    else:
        create_btn_config = {
            'font': ctk.CTkFont(family="Arial", size=14, weight="bold"),
            'width': 140,
            'height': 40,
            'fg_color': "#ffffff",
            'text_color': "#000000",
            'hover_color': "#f0f0f0",
            'border_color': "#000000",
            'border_width': 2,
            'corner_radius': 8
        }
        cancel_btn_config = {
            'font': ctk.CTkFont(family="Arial", size=14),
            'width': 140,
            'height': 40,
            'fg_color': "#ffffff",
            'text_color': "#000000",
            'hover_color': "#f0f0f0",
            'border_color': "#666666",
            'border_width': 2,
            'corner_radius': 8
        }

    add_btn = ctk.CTkButton(button_frame,
                        text="Create Hall",
                        command=lambda: add_hall(app, name_var, halls_scroll, right_panel),
                        **create_btn_config)
    add_btn.grid(row=0, column=0, padx=5)

    # Add keyboard navigation for create hall button
    def on_create_hall_focus_in(event):
        add_btn.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")

    def on_create_hall_focus_out(event):
        add_btn.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000")

    def on_create_hall_activate(event):
        add_hall(app, name_var, halls_scroll, right_panel)

    add_btn.bind('<FocusIn>', on_create_hall_focus_in)
    add_btn.bind('<FocusOut>', on_create_hall_focus_out)
    add_btn.bind('<Return>', on_create_hall_activate)
    add_btn.bind('<space>', on_create_hall_activate)

    # Cancel button
    cancel_btn = ctk.CTkButton(button_frame,
                           text="Cancel",
                           command=lambda: refresh_hall_details(app, None, right_panel) if hasattr(app, 'buildings') and app.buildings else clear_right_panel(right_panel),
                           **cancel_btn_config)
    cancel_btn.grid(row=0, column=1, padx=5)

    # Add keyboard navigation for cancel button
    def on_cancel_hall_focus_in(event):
        cancel_btn.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")

    def on_cancel_hall_focus_out(event):
        cancel_btn.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#666666")

    def on_cancel_hall_activate(event):
        if hasattr(app, 'buildings') and app.buildings:
            refresh_hall_details(app, None, right_panel)
        else:
            clear_right_panel(right_panel)

    cancel_btn.bind('<FocusIn>', on_cancel_hall_focus_in)
    cancel_btn.bind('<FocusOut>', on_cancel_hall_focus_out)
    cancel_btn.bind('<Return>', on_cancel_hall_activate)
    cancel_btn.bind('<space>', on_cancel_hall_activate)
    cancel_btn.bind('<Escape>', on_cancel_hall_activate)


def add_hall(app, hall_name_var, halls_scroll, right_panel):
    """
    Add a new hall to the system.

    Args:
        app: ExamDutyApp instance
        hall_name_var: StringVar containing the hall name
        halls_scroll: Scrollable frame to add the hall button to
        right_panel: CTkFrame to refresh after addition
    """
    hall_name = hall_name_var.get().strip()

    if not hall_name:
        messagebox.showerror("Error", "Please enter a hall name")
        return

    try:
        with open(DB_FILES['halls'], 'r') as f:
            halls = json.load(f)

        if hall_name in halls:
            messagebox.showerror("Error", f"Hall '{hall_name}' already exists")
            return

        halls[hall_name] = []

        with open(DB_FILES['halls'], 'w') as f:
            json.dump(halls, f, indent=4)

        # Add new hall button to the list with white background and black border
        hall_btn = ctk.CTkButton(halls_scroll,
                             text=hall_name,
                             command=lambda h=hall_name: refresh_hall_details(app, h, right_panel),
                             font=ctk.CTkFont(family="Arial", size=14),
                             height=40,
                             fg_color="#ffffff",
                             text_color="#000000",
                             hover_color="#f0f0f0",
                             border_color="#000000",
                             border_width=2,
                             corner_radius=8)
        hall_btn.pack(fill="x", pady=5, padx=10)

        # Show the new hall's details
        refresh_hall_details(app, hall_name, right_panel)

        messagebox.showinfo("Success", f"Hall '{hall_name}' has been created")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to create hall: {str(e)}")


def delete_hall_with_confirmation(app, hall_name, right_panel):
    """
    Delete a hall from the system with confirmation dialog.

    Args:
        app: ExamDutyApp instance
        hall_name: Name of the hall to delete
        right_panel: CTkFrame to refresh after deletion
    """
    if COMPONENTS_AVAILABLE:
        dialog = ConfirmationDialog(
            app.app,
            title="Delete Hall",
            message=f"Are you sure you want to delete hall '{hall_name}' and all its rooms? This action cannot be undone.",
            confirm_text="Delete Hall",
            cancel_text="Cancel",
            danger=True
        )
        app.app.wait_window(dialog)

        if dialog.result:
            delete_hall(app, hall_name, right_panel)
    else:
        # Fallback to messagebox
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete hall '{hall_name}' and all its rooms?"):
            delete_hall(app, hall_name, right_panel)


def delete_hall(app, hall_name, right_panel):
    """
    Delete a hall from the system.

    Checks if the hall has any classes assigned before deletion.
    If classes are assigned, prevents deletion.

    Args:
        app: ExamDutyApp instance
        hall_name: Name of the hall to delete
        right_panel: CTkFrame to refresh after deletion
    """
    try:
        # Check if hall has any classes assigned
        with open(DB_FILES['allotment'], 'r') as f:
            allotment = json.load(f)

        hall_has_classes = False
        if isinstance(allotment, dict):  # Make sure allotment is a dictionary
            for class_name, data in allotment.items():
                if isinstance(data, dict) and data.get('hall') == hall_name:  # Check if data is a dictionary and has 'hall'
                    hall_has_classes = True
                    break

        if hall_has_classes:
            messagebox.showerror("Error", f"Cannot delete hall '{hall_name}' as it has classes assigned to it")
            return

        # Delete hall from halls.json
        with open(DB_FILES['halls'], 'r') as f:
            halls = json.load(f)

        if hall_name in halls:
            del halls[hall_name]

            with open(DB_FILES['halls'], 'w') as f:
                json.dump(halls, f, indent=4)

            # Refresh the halls list
            show_room_configuration(app)

            messagebox.showinfo("Success", f"Hall '{hall_name}' has been deleted")
        else:
            messagebox.showerror("Error", f"Hall '{hall_name}' not found")

    except Exception as e:
        messagebox.showerror("Error", f"Failed to delete hall: {str(e)}")
