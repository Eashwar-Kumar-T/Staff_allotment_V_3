"""
Allotment generation page functions for Staff Allotment System

This module contains functions related to exam details entry, PDF generation,
and allotment configuration for the Staff Allotment application.
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
import json
import os
import re
from datetime import datetime
import traceback
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image, PageBreak
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

from config import DB_FILES, UI_THEME, ASSETS
from ui.components import DateSelectionDialog, create_header


def _natural_sort_key(s):
    """Sort key that orders strings with embedded numbers naturally (D1, D2, D10 not D1, D10, D2)."""
    return [int(c) if c.isdigit() else c.lower() for c in re.split(r'(\d+)', str(s))]


# Import design system and enhanced components
try:
    from ui.design_system import get_font, get_button_style, get_spacing, get_color, get_input_style
    from ui.components import Breadcrumb, ProgressIndicator, InlineMessage, LoadingOverlay, create_form_label
    DESIGN_SYSTEM_AVAILABLE = True
except ImportError:
    DESIGN_SYSTEM_AVAILABLE = False
    print("Warning: design_system.py or components_enhanced.py not available, using fallback styles")


def add_exam_details(app):
    """
    Display the examination details entry form.

    This function creates a UI form for entering exam details including:
    - Assessment name
    - Reporting time
    - Academic year
    - Additional details
    - Logo selection (CIT/CITAR)

    Args:
        app: ExamDutyApp instance containing app state and UI components
    """
    try:
        # Clear existing widgets
        for widget in app.app.winfo_children():
            widget.destroy()

        # Create main container
        main_container = ctk.CTkFrame(app.app, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=40, pady=30)

        # Add breadcrumb navigation
        if DESIGN_SYSTEM_AVAILABLE:
            from ui.home_page import create_home_page
            breadcrumb_items = [
                ("Home", lambda: create_home_page(app)),
                ("Generate Allotment", None),
                ("Configure Classes", None),
                ("Exam Details", None)
            ]
            Breadcrumb(main_container, breadcrumb_items).pack(anchor="w", pady=(0, get_spacing('md')))

        # Add header
        create_header(main_container, "EXAMINATION DETAILS")

        # Add progress indicator
        if DESIGN_SYSTEM_AVAILABLE:
            ProgressIndicator(
                main_container,
                steps=["Select Dates", "Configure Classes", "Exam Details"],
                current_step=2
            ).pack(fill="x", pady=(0, get_spacing('lg')))

        # Content frame with border
        if DESIGN_SYSTEM_AVAILABLE:
            content_frame = ctk.CTkFrame(
                main_container,
                fg_color=get_color('bg_card'),
                corner_radius=15,
                border_width=2,
                border_color=get_color('border_default')
            )
        else:
            content_frame = ctk.CTkFrame(
                main_container,
                fg_color=UI_THEME['content_bg'],
                corner_radius=15,
                border_width=2,
                border_color=UI_THEME['button_border']
            )
        content_frame.pack(fill="both", expand=True, padx=20)

        # Form container with padding
        form_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        form_frame.pack(fill="both", expand=True, padx=40, pady=30)

        # Common styles
        if DESIGN_SYSTEM_AVAILABLE:
            label_style = {
                "font": get_font('label'),
                "text_color": get_color('text_primary')
            }
            entry_style = get_input_style()
            entry_style.update({
                "font": get_font('body'),
                "placeholder_text_color": get_color('text_placeholder')
            })
        else:
            label_style = {
                "font": ctk.CTkFont(family="Arial", size=14, weight="bold"),
                "text_color": UI_THEME['button_fg']
            }
            entry_style = {
                "font": ctk.CTkFont(family="Arial", size=13),
                "height": 40,
                "corner_radius": 8,
                "border_width": 2,
                "border_color": UI_THEME['button_border'],
                "fg_color": "#ffffff",
                "text_color": "#000000",
                "placeholder_text_color": "#4D4D4D"
            }

        # Create input fields with consistent spacing
        input_fields = [
            {"label": "Assessment Name", "placeholder": "Enter assessment name...", "variable": "assessment_name_var"},
            {"label": "Reporting Time", "placeholder": "Enter reporting time...", "variable": "reporting_time_var"},
            {"label": "Exam Time", "placeholder": "e.g. FORENOON SESSION / 10:30 AM", "variable": "exam_time_var"}
        ]

        # Store entry widgets for validation highlighting
        app._exam_detail_entries = {}

        # Create input fields
        for field in input_fields:
            if DESIGN_SYSTEM_AVAILABLE:
                create_form_label(form_frame, field["label"]).pack(anchor="w", pady=(0, get_spacing('xs')))
            else:
                ctk.CTkLabel(form_frame, text=field["label"], **label_style).pack(anchor="w", pady=(0, 5))

            entry = ctk.CTkEntry(form_frame, placeholder_text=field["placeholder"], textvariable=getattr(app, field["variable"]), **entry_style)
            entry.pack(fill="x", pady=(0, 20))
            app._exam_detail_entries[field["variable"]] = entry

            # Add focus handlers for entry field
            def make_entry_handlers(e):
                def on_focus_in(event):
                    e.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")
                def on_focus_out(event):
                    e.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else UI_THEME['button_border'])
                return on_focus_in, on_focus_out

            focus_in, focus_out = make_entry_handlers(entry)
            entry.bind('<FocusIn>', focus_in)
            entry.bind('<FocusOut>', focus_out)

            # Set initial focus on first field
            if field["variable"] == "assessment_name_var":
                entry.focus_set()

        # Additional Details section
        if DESIGN_SYSTEM_AVAILABLE:
            create_form_label(form_frame, "Additional Details (Optional)").pack(anchor="w", pady=(0, get_spacing('xs')))
        else:
            ctk.CTkLabel(form_frame, text="Additional Details", **label_style).pack(anchor="w", pady=(0, 5))

        # Details textbox
        if DESIGN_SYSTEM_AVAILABLE:
            details_text = ctk.CTkTextbox(
                form_frame, height=120, font=get_font('body'),
                fg_color=get_color('bg_main'), text_color=get_color('text_primary'), corner_radius=8,
                border_width=2, border_color=get_color('border_default')
            )
        else:
            details_text = ctk.CTkTextbox(
                form_frame, height=120, font=ctk.CTkFont(family="Arial", size=13),
                fg_color="#ffffff", text_color="#000000", corner_radius=8,
                border_width=2, border_color=UI_THEME['button_border']
            )
        details_text.pack(fill="x", pady=(0, 30))
        app.details_text = details_text

        placeholder_color = get_color('text_placeholder') if DESIGN_SYSTEM_AVAILABLE else "#4D4D4D"
        details_text.insert("1.0", "Enter any additional examination details...")
        details_text.configure(text_color=placeholder_color)
        details_text.bind("<FocusIn>", lambda e: on_textbox_focus_in(app, details_text))
        details_text.bind("<FocusOut>", lambda e: on_textbox_focus_out(app, details_text))
        app._is_placeholder_visible = True

        # Add focus handlers for textbox border
        def on_details_text_focus_in(event):
            details_text.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")
            on_textbox_focus_in(app, details_text)

        def on_details_text_focus_out(event):
            details_text.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else UI_THEME['button_border'])
            on_textbox_focus_out(app, details_text)

        details_text.bind("<FocusIn>", on_details_text_focus_in)
        details_text.bind("<FocusOut>", on_details_text_focus_out)

        # Logo choice checkboxes
        checkbox_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        checkbox_frame.pack(pady=(10, 0), anchor='w', fill='x')

        if DESIGN_SYSTEM_AVAILABLE:
            logo_label = ctk.CTkLabel(checkbox_frame, text="Select Logo:", font=get_font('label'), text_color=get_color('text_primary'))
        else:
            logo_label = ctk.CTkLabel(checkbox_frame, text="Select Logo:", **label_style)
        logo_label.pack(side="left", padx=(0, 10))

        def handle_cit_check():
            if app.cit_logo_var.get():
                app.citar_logo_var.set(False)
            else:
                app.cit_logo_var.set(True)

        def handle_citar_check():
            if app.citar_logo_var.get():
                app.cit_logo_var.set(False)
            else:
                app.citar_logo_var.set(True)

        checkbox_font = get_font('body') if DESIGN_SYSTEM_AVAILABLE else ctk.CTkFont(family="Arial", size=14)
        checkbox_color = get_color('text_primary') if DESIGN_SYSTEM_AVAILABLE else UI_THEME['button_fg']

        cit_check = ctk.CTkCheckBox(checkbox_frame, text="CIT", variable=app.cit_logo_var, command=handle_cit_check, font=checkbox_font, text_color=checkbox_color)
        cit_check.pack(side="left", padx=10)

        # Add focus handlers for CIT checkbox
        def on_cit_focus_in(event):
            cit_check.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")

        def on_cit_focus_out(event):
            cit_check.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000")

        cit_check.bind('<FocusIn>', on_cit_focus_in)
        cit_check.bind('<FocusOut>', on_cit_focus_out)

        citar_check = ctk.CTkCheckBox(checkbox_frame, text="CITAR", variable=app.citar_logo_var, command=handle_citar_check, font=checkbox_font, text_color=checkbox_color)
        citar_check.pack(side="left", padx=10)

        # Add focus handlers for CITAR checkbox
        def on_citar_focus_in(event):
            citar_check.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")

        def on_citar_focus_out(event):
            citar_check.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000")

        citar_check.bind('<FocusIn>', on_citar_focus_in)
        citar_check.bind('<FocusOut>', on_citar_focus_out)

        # Button frame
        button_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        button_frame.pack(fill="x", pady=20)
        button_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        if DESIGN_SYSTEM_AVAILABLE:
            button_style = get_button_style('primary', 'medium')
            exit_style = get_button_style('secondary', 'medium')
        else:
            button_style = {"font": ctk.CTkFont(family="Arial", size=14, weight="bold"), "width": 180, "height": 40, "corner_radius": 8, "border_width": 2, "border_color": UI_THEME['button_border'], "fg_color": UI_THEME['button_bg'], "text_color": UI_THEME['button_fg'], "hover_color": UI_THEME['button_hover']}
            exit_style = {"font": ctk.CTkFont(family="Arial", size=14, weight="bold"), "width": 180, "height": 40, "corner_radius": 8, "border_width": 2, "border_color": UI_THEME['button_border'], "fg_color": "#ffffff", "text_color": "#000000", "hover_color": "#f0f0f0"}

        back_btn = ctk.CTkButton(button_frame, text="← Back", command=lambda: app.configure_selected_classes(), **button_style)
        back_btn.grid(row=0, column=0, padx=10, sticky="w")

        # Add keyboard navigation for back button
        def on_exam_back_focus_in(event):
            back_btn.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")

        def on_exam_back_focus_out(event):
            back_btn.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else UI_THEME['button_border'])

        def on_exam_back_activate(event):
            app.configure_selected_classes()

        back_btn.bind('<FocusIn>', on_exam_back_focus_in)
        back_btn.bind('<FocusOut>', on_exam_back_focus_out)
        back_btn.bind('<Return>', on_exam_back_activate)
        back_btn.bind('<space>', on_exam_back_activate)
        back_btn.bind('<Escape>', on_exam_back_activate)

        from ui.home_page import create_home_page as _create_home
        exit_btn = ctk.CTkButton(button_frame, text="Exit to Dashboard", command=lambda: _create_home(app), **exit_style)
        exit_btn.grid(row=0, column=1, padx=10)

        def on_exit_focus_in(event):
            exit_btn.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")

        def on_exit_focus_out(event):
            exit_btn.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else UI_THEME['button_border'])

        def on_exit_activate(event):
            _create_home(app)

        exit_btn.bind('<FocusIn>', on_exit_focus_in)
        exit_btn.bind('<FocusOut>', on_exit_focus_out)
        exit_btn.bind('<Return>', on_exit_activate)
        exit_btn.bind('<space>', on_exit_activate)

        generate_btn = ctk.CTkButton(button_frame, text="Generate PDFs →", command=lambda: generate_both(app), **button_style)
        generate_btn.grid(row=0, column=2, padx=10)

        # Add keyboard navigation for generate button
        def on_generate_pdf_focus_in(event):
            generate_btn.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")

        def on_generate_pdf_focus_out(event):
            generate_btn.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else UI_THEME['button_border'])

        def on_generate_pdf_activate(event):
            generate_both(app)

        generate_btn.bind('<FocusIn>', on_generate_pdf_focus_in)
        generate_btn.bind('<FocusOut>', on_generate_pdf_focus_out)
        generate_btn.bind('<Return>', on_generate_pdf_activate)
        generate_btn.bind('<space>', on_generate_pdf_activate)

        word_btn_style = {
            "font": ctk.CTkFont(family="Arial", size=14, weight="bold"),
            "width": 180, "height": 40, "corner_radius": 8, "border_width": 2,
            "fg_color": "#1D5CA6", "text_color": "#ffffff",
            "hover_color": "#174d8e", "border_color": "#1D5CA6",
        }
        word_btn = ctk.CTkButton(button_frame, text="Generate Word →",
                                 command=lambda: generate_word(app), **word_btn_style)
        word_btn.grid(row=0, column=3, padx=10, sticky="e")

        def on_word_focus_in(event):
            word_btn.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")
        def on_word_focus_out(event):
            word_btn.configure(border_color="#1D5CA6")
        def on_word_activate(event):
            generate_word(app)
        word_btn.bind('<FocusIn>', on_word_focus_in)
        word_btn.bind('<FocusOut>', on_word_focus_out)
        word_btn.bind('<Return>', on_word_activate)
        word_btn.bind('<space>', on_word_activate)

    except Exception as e:
        print(f"Error in add_exam_details: {str(e)}")
        print(f"Error details: {traceback.format_exc()}")
        messagebox.showerror("Error", f"Error adding exam details: {str(e)}")


def generate_both(app):
    """
    Save exam details and generate both allotment and staff report PDFs.

    This function:
    1. Validates that all required fields are filled
    2. Saves exam details to config for all selected dates
    3. Generates allotment PDFs
    4. Generates staff report PDFs

    Args:
        app: ExamDutyApp instance containing app state and UI components
    """
    try:
        # Save the current details from the UI to the config for all selected dates
        exam_month = app.exam_time_var.get()
        assessment_name = app.assessment_name_var.get()
        reporting_time = app.reporting_time_var.get()
        additional_details = ""
        if hasattr(app, 'details_text'):
            additional_details = app.details_text.get("1.0", "end-1c").strip()
            if additional_details == "Enter any additional examination details...":
                additional_details = ""

        # Validation with highlighting
        if not all([exam_month, assessment_name, reporting_time]):
            # Highlight empty required fields
            if hasattr(app, '_exam_detail_entries'):
                error_color = get_color('error') if DESIGN_SYSTEM_AVAILABLE else "#FF5555"
                if not exam_month:
                    app._exam_detail_entries['exam_time_var'].configure(border_color=error_color)
                if not assessment_name:
                    app._exam_detail_entries['assessment_name_var'].configure(border_color=error_color)
                if not reporting_time:
                    app._exam_detail_entries['reporting_time_var'].configure(border_color=error_color)

            messagebox.showerror("Error", "Please fill in all required fields.")
            return

        # Reset border colors if validation passes
        if hasattr(app, '_exam_detail_entries'):
            default_border = get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else UI_THEME['button_border']
            for entry in app._exam_detail_entries.values():
                entry.configure(border_color=default_border)

        # app.selected_dates is emptied during class configuration, so read the
        # actual configured dates from settings.json instead.
        try:
            with open(DB_FILES['settings'], 'r') as _sf:
                _settings_data = json.load(_sf)
            _dates_to_update = _settings_data.get('dates', [])
        except Exception:
            _dates_to_update = list(getattr(app, 'selected_dates', []))

        for date_str in _dates_to_update:
            config = app.config_manager.get_date_config(date_str)
            if 'settings' not in config:
                config['settings'] = {}
            config['settings']['exam_time'] = exam_month
            config['settings']['assessment_name'] = assessment_name
            config['settings']['reporting_time'] = reporting_time
            config['settings']['additional_details'] = additional_details
            app.config_manager.set_date_config(date_str, config)

        app.config_manager.save_configurations()

        # Show loading overlay
        if DESIGN_SYSTEM_AVAILABLE:
            loading = LoadingOverlay(app.app, "Generating PDFs...")
            loading.show()
            app.app.update()

        # Now generate the PDFs
        try:
            generate_allotment_pdf(app)
            generate_staff_report(app)

            # Hide loading overlay
            if DESIGN_SYSTEM_AVAILABLE:
                loading.hide()

            # Show success message
            messagebox.showinfo("Success", "PDFs generated successfully!")
        except Exception as pdf_error:
            if DESIGN_SYSTEM_AVAILABLE:
                loading.hide()
            raise pdf_error

    except Exception as e:
        print(f"Error in generate_both: {str(e)}")
        print(f"Error details: {traceback.format_exc()}")
        messagebox.showerror("Error", f"An error occurred while generating PDFs: {str(e)}")


def generate_word(app):
    """Generate Word duty list document for all configured dates."""
    try:
        # Read configured dates from settings.json (same source as generate_allotment_pdf)
        with open(DB_FILES['settings'], 'r') as _sf:
            _dates = json.load(_sf).get('dates', [])

        if not _dates:
            messagebox.showerror("Error", "No dates configured. Please generate PDFs first.")
            return

        # Load allotments saved by generate_allotment_pdf
        try:
            with open(DB_FILES['allotment'], 'r') as _af:
                all_allotments = json.load(_af)
        except Exception:
            messagebox.showerror("Error", "No allotment data found. Please generate PDFs first.")
            return

        if DESIGN_SYSTEM_AVAILABLE:
            loading = LoadingOverlay(app.app, "Generating Word document...")
            loading.show()
            app.app.update()

        from reports.word_generator import generate_duty_list_word

        generated = []
        for date_str in _dates:
            config = app.config_manager.get_date_config(date_str)
            settings = {
                'date': date_str,
                'exam_time': config.get('settings', {}).get('exam_time', ''),
                'assessment_name': config.get('settings', {}).get('assessment_name', ''),
                'reporting_time': config.get('settings', {}).get('reporting_time', ''),
            }
            allotments = all_allotments.get(date_str, [])
            use_citar = getattr(app, 'citar_logo_var', None) and app.citar_logo_var.get()
            path = generate_duty_list_word(settings, allotments, use_citar_logo=bool(use_citar))
            generated.append(path)

        if DESIGN_SYSTEM_AVAILABLE:
            loading.hide()

        messagebox.showinfo("Success", f"Word document(s) generated:\n" + "\n".join(generated))

    except Exception as e:
        try:
            loading.hide()
        except Exception:
            pass
        print(f"Error generating Word: {e}")
        print(traceback.format_exc())
        messagebox.showerror("Error", f"Failed to generate Word document: {e}")


def on_textbox_focus_in(app, textbox):
    """
    Handle textbox focus in event - clear placeholder text.

    Args:
        app: ExamDutyApp instance
        textbox: CTkTextbox widget that received focus
    """
    if app._is_placeholder_visible:
        textbox.delete("1.0", "end")
        textbox.configure(text_color="#000000")
        app._is_placeholder_visible = False


def on_textbox_focus_out(app, textbox):
    """
    Handle textbox focus out event - restore placeholder if empty.

    Args:
        app: ExamDutyApp instance
        textbox: CTkTextbox widget that lost focus
    """
    if not textbox.get("1.0", "end-1c"):
        placeholder_color = get_color('text_placeholder') if DESIGN_SYSTEM_AVAILABLE else "#4D4D4D"
        textbox.configure(text_color=placeholder_color)
        textbox.insert("1.0", "Enter any additional examination details...")
        app._is_placeholder_visible = True


def save_configuration_then_subject_classes(app):
    """
    Save current class configuration and proceed to Subject-Class selection.

    This function:
    1. Saves the current class configuration (rooms and their modifiers)
    2. Proceeds to the Subject-Class selection page

    Args:
        app: ExamDutyApp instance containing app state and UI components
    """
    try:
        # Prefer calling existing save_configuration if present
        if hasattr(app, 'save_configuration') and callable(app.save_configuration):
            save_configuration(app)
        else:
            # Fallback minimal save into classes.json for currently selected classes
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
            # If dates already chosen elsewhere, reuse; otherwise, store under today's date
            dates = app.selected_dates or [datetime.now().strftime('%Y-%m-%d')]
            for dt in dates:
                config = app.config_manager.get_date_config(dt)
                config['rooms'] = rooms
                app.config_manager.set_date_config(dt, config)
        # Proceed to Subject-Class selection
        from ui.special_roles_pages import show_subject_class_selection
        show_subject_class_selection(app)
    except Exception as e:
        print(f"Error saving configuration and proceeding: {str(e)}")
        print(traceback.format_exc())
        messagebox.showerror("Error", f"Could not proceed to Subject-Class selection: {str(e)}")


def _extract_unique_subject_codes():
    """
    Extract unique subject codes from staff.json.

    Handles delimited values like 'CS101/MA101/nan' by splitting and filtering.

    Returns:
        list: Sorted list of unique subject codes
    """
    try:
        with open(DB_FILES['staff'], 'r') as f:
            staff_list = json.load(f)
    except Exception:
        staff_list = []
    subjects = set()
    for s in staff_list:
        raw = str(s.get('staff_subject', '') or '').strip()
        if not raw:
            continue
        # Split by '/', ',', ';' and whitespace
        parts = []
        for token in raw.replace(',', '/').replace(';', '/').split('/'):
            token = token.strip().upper()
            if token and token not in ('NAN', 'NONE', 'NULL', '-'):
                parts.append(token)
        subjects.update(parts)
    return sorted(subjects)


def generate_allotment_pdf(app):
    """
    Generate allotment PDFs for all selected dates.

    This function:
    1. Loads staff data and excludes special role staff
    2. Allocates staff to rooms for each selected date
    3. Generates PDF with duty lists including:
       - Main invigilation duty list
       - Examination squad list
       - Subject expert list
       - Subject handlers list

    Args:
        app: ExamDutyApp instance containing app state and configuration
    """
    try:
        # Get settings for selected dates
        with open(DB_FILES['settings'], 'r') as f:
            settings = json.load(f)
            selected_dates = settings.get('dates', [])

        if not selected_dates:
            messagebox.showerror("Error", "No dates selected")
            return

        # Create output directory if it doesn't exist
        output_dir = os.path.join('data', 'allotments')
        os.makedirs(output_dir, exist_ok=True)

        # Load staff data
        with open(DB_FILES['staff'], 'r') as f:
            staff_list = json.load(f)

            # Exclude Examination Squad and Subject Expert staff from allotment
            try:
                with open(os.path.join('data', 'squad_members.json'), 'r') as sf:
                    squad_names_excl = set(json.load(sf))
            except Exception:
                squad_names_excl = set()
            try:
                with open(os.path.join('data', 'subject_experts.json'), 'r') as sef:
                    subexp_names_excl = set(json.load(sef))
            except Exception:
                subexp_names_excl = set()
            # Convert special-role entries to (name, dept) tuples for accurate matching
            def _pair(item):
                if isinstance(item, dict):
                    return (item.get('staff_name', '').strip().lower(), item.get('staff_dept', '').strip().lower())
                # If only name is stored, keep department empty string
                return (str(item).strip().lower(), '')

            excluded_pairs = {_pair(it) for it in squad_names_excl}.union({_pair(it) for it in subexp_names_excl})

            # Filter staff_list using both name and department
            staff_list = [s for s in staff_list if (s.get('staff_name', '').strip().lower(),
                                                   s.get('staff_dept', '').strip().lower()) not in excluded_pairs]

        # Generate allotments for each date
        app.allotments = {}
        for date_str in selected_dates:
            # Get configuration for this date
            config = app.config_manager.get_date_config(date_str)
            if not config or 'rooms' not in config:
                continue

            # Generate allotment for this date
            from core.allocation import allocate_staff_dept_wise
            app.allotments[date_str] = allocate_staff_dept_wise(staff_list.copy(), config['rooms'], date_str)

            # Generate PDF for this date
            pdf_settings = {
                'date': date_str,
                'assessment_name': config['settings'].get('assessment_name', ''),
                'exam_time': config['settings'].get('exam_time', ''),
                'reporting_time': config['settings'].get('reporting_time', '')
            }
            _generate_pdf_internal(app, app.allotments[date_str], pdf_settings)

        # Save all allotments
        with open(DB_FILES['allotment'], 'w') as f:
            json.dump(app.allotments, f, indent=4)

        messagebox.showinfo("Success", "Allotment PDFs generated successfully")
    except Exception as e:
        print(f"Error generating PDF: {str(e)}")
        print(f"Error details: {traceback.format_exc()}")
        messagebox.showerror("Error", f"Failed to generate PDF: {str(e)}")


def _generate_pdf_internal(app, allotments, settings):
    """
    Internal function to generate a single allotment PDF.

    Args:
        app: ExamDutyApp instance
        allotments: Dictionary of room allocations
        settings: Dictionary containing PDF settings (date, assessment_name, etc.)
    """
    try:
        # Create output directory if it doesn't exist
        output_dir = os.path.join('data', 'allotments')
        os.makedirs(output_dir, exist_ok=True)

        # Create PDF
        date_str = datetime.strptime(settings['date'], '%Y-%m-%d').strftime('%d-%m-%Y')
        pdf_path = os.path.join(output_dir, f'Duty_List_{date_str}.pdf')

        doc = SimpleDocTemplate(pdf_path, pagesize=letter)
        elements = []

        # Add logo
        if app.citar_logo_var.get():
            logo_path = r"assets\citar_logo.png"
        else:
            logo_path = r"assets\cit_logo.jpg"
        logo = Image(logo_path, width=400, height=55)
        logo.hAlign = 'CENTER'
        elements.append(logo)
        elements.append(Spacer(1, 20))

        # Title with complete details
        month = datetime.strptime(settings['date'], '%Y-%m-%d').strftime('%B')
        year = datetime.strptime(settings['date'], '%Y-%m-%d').strftime('%Y')
        title_text = f"""Office of the Controller of Examinations<br/>{settings['exam_time']} {settings['assessment_name']} <br/>Reporting Time-{settings['reporting_time']}<br/>Date of Examination-{date_str}<br/>Invigilation Duty List"""

        styles = getSampleStyleSheet()
        title_style = styles['Title']
        title_style.alignment = 1  # Center alignment
        title_style.spaceAfter = 30
        title_style.fontSize = 12
        title_style.leading = 16

        elements.append(Paragraph(title_text, title_style))

        # Load staff lookup for employee IDs
        try:
            with open(DB_FILES['staff'], 'r') as _stf:
                _staff_data = json.load(_stf)
            staff_emp_lookup = {s.get('staff_name', '').strip(): s.get('employee_id', '') for s in _staff_data}
        except Exception:
            staff_emp_lookup = {}

        # Build room→dept lookup so empty rooms can show their dept
        _room_to_dept = {}
        try:
            with open(DB_FILES['dept_hall_mapping'], 'r') as _dmf:
                _dept_map = json.load(_dmf)
            if isinstance(_dept_map, dict):
                for _dept, _rooms in _dept_map.items():
                    if isinstance(_rooms, list):
                        for _rm in _rooms:
                            _room_to_dept[str(_rm)] = _dept
        except Exception:
            pass

        # Create table data - grouped by class/room (no department sort)
        table_data = [['Emp ID', 'Staff Name', 'Dept', 'Hall', 'Reporting Time', 'Signature']]

        # Convert allotments list to room-based dictionary if needed
        room_allotments = {}
        if isinstance(allotments, list):
            for allot in allotments:
                room_no = allot['room_no']
                room_allotments[room_no] = allot['staff']
        else:
            room_allotments = allotments

        # Iterate room by room in natural order (D1, D2, D10 not D1, D10, D2)
        for room_no in sorted(room_allotments.keys(), key=_natural_sort_key):
            staff_list = room_allotments[room_no]
            if staff_list:
                # Normal: one row per assigned staff member
                for staff in staff_list:
                    sname = staff.get('staff_name', staff.get('name', '')).strip()
                    emp_id = staff.get('employee_id', staff_emp_lookup.get(sname, ''))
                    table_data.append([
                        emp_id,
                        sname,
                        staff.get('staff_dept', staff.get('department', '')).strip(),
                        room_no.strip(),
                        '',
                        ''
                    ])
            else:
                # Insufficient staff: show room + dept with blank staff fields
                dept = _room_to_dept.get(room_no.strip(), '')
                table_data.append([
                    '',          # Emp ID — blank
                    '',          # Staff Name — blank
                    dept,        # Dept from mapping
                    room_no.strip(),
                    '',
                    ''
                ])

        # Create table with specific column widths
        # [Emp ID, Staff Name, Dept, Hall, Reporting Time, Signature] = 520
        table = Table(table_data, colWidths=[65, 125, 90, 60, 80, 100])

        # Add style
        style = TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),

            # Content style
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
            ('ALIGN', (0, 1), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),

            # Alternate row colors - all rows now white for cleaner look
            *[('BACKGROUND', (0, i), (-1, i), colors.white) for i in range(2, len(table_data), 2)]
        ])

        table.setStyle(style)
        elements.append(table)

        # Add signature
        signature_path = r"assets\signature.jpg"
        if os.path.exists(signature_path):
            elements.append(Spacer(1, 50))
            signature = Image(signature_path, width=100, height=50)
            signature.hAlign = 'RIGHT'
            elements.append(signature)

        # --------------------------------------------------
        # Append Examination Squad & Subject Expert Lists
        # --------------------------------------------------
        try:
            with open(os.path.join('data', 'squad_members.json'), 'r') as sf:
                squad_names = json.load(sf)
        except Exception:
            squad_names = []
        try:
            with open(os.path.join('data', 'subject_experts.json'), 'r') as sef:
                subexp_names = json.load(sef)
        except Exception:
            subexp_names = []

        # Load full staff data for department lookup
        try:
            with open(DB_FILES['staff'], 'r') as stf:
                staff_lookup = {s.get('staff_name', '').strip(): s for s in json.load(stf)}
        except Exception:
            staff_lookup = {}

        # --------------------------------------------------
        # Normalise special-role lists so they are always list of dicts
        # --------------------------------------------------
        def _normalize(raw_list):
            """Return list of {'name': str, 'dept': str, 'employee_id': str}"""
            normalized = []
            for item in raw_list or []:
                if isinstance(item, dict):
                    name = item.get('staff_name', '').strip()
                    dept = item.get('staff_dept', '').strip()
                else:
                    name = str(item).strip()
                    dept = staff_lookup.get(name, {}).get('staff_dept', '')
                if name:
                    emp_id = staff_lookup.get(name, {}).get('employee_id', '')
                    normalized.append({'name': name, 'dept': dept, 'employee_id': emp_id})
            return normalized

        squad_prepared = _normalize(squad_names)
        subexp_prepared = _normalize(subexp_names)
        has_squad = len(squad_prepared) > 0
        has_subexp = len(subexp_prepared) > 0

        # --------------------------------------------------
        # Helper to add each extra page
        # --------------------------------------------------
        def _add_special_section(page_title: str, prepared_list, add_pagebreak: bool = False):
            """Add a titled table of staff to the PDF.

            If ``add_pagebreak`` is True a PageBreak is inserted first. By
            passing False we allow multiple special lists (e.g., squad and
            subject–expert) to share the same page when there is still
            space available; ReportLab will automatically flow the content
            onto the next page if it does not fit.
            """
            if not prepared_list:
                return
            if add_pagebreak:
                elements.append(PageBreak())
                # Insert logo at top of new page
                if os.path.exists(logo_path):
                    logo_sec = Image(logo_path, width=400, height=55)
                    logo_sec.hAlign = 'CENTER'
                    elements.append(logo_sec)
                elements.append(Spacer(1, 20))
                title_text_1 = f"""Office of the Controller of Examinations<br/>{settings['exam_time']} {settings['assessment_name']} <br/>Reporting Time-{settings['reporting_time']}<br/>Date of Examination-{date_str}"""

                styles_local = getSampleStyleSheet()
                title_style_local = styles_local['Title']
                title_style_local.alignment = 1  # Center alignment
                title_style_local.spaceAfter = 10
                title_style_local.fontSize = 12
                title_style_local.leading = 16

                elements.append(Paragraph(title_text_1, title_style_local))
            else:
                # Add some padding before continuing title on same page
                elements.append(Spacer(1, 20))
            # Title
            styles_local = getSampleStyleSheet()
            title_style_local = styles_local['Title']
            title_style_local.alignment = 1  # Center alignment
            title_style_local.spaceAfter = 30
            title_style_local.fontSize = 12
            title_style_local.leading = 16
            elements.append(Paragraph(page_title, title_style_local))

            # Table rows: header + data
            table_rows = [['Emp ID', 'Staff Name', 'Dept', 'Reporting Time', 'Signature']]
            for itm in sorted(prepared_list, key=lambda x: x['name']):
                table_rows.append([
                    itm.get('employee_id', ''),
                    itm['name'],
                    itm['dept'],
                    '',
                    ''
                ])
            # [Emp ID, Staff Name, Dept, Reporting Time, Signature] = 505
            tbl = Table(table_rows, colWidths=[55, 170, 95, 100, 85])
            tbl.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ]))
            elements.append(tbl)

        # Decide which special sections to include based on availability
        if has_squad and has_subexp:
            _add_special_section('Examination Squad List', squad_prepared, add_pagebreak=True)
            _add_special_section('Examination Subject Expert List', subexp_prepared)
        elif has_squad:
            _add_special_section('Examination Squad List', squad_prepared, add_pagebreak=True)
        elif has_subexp:
            _add_special_section('Examination Subject Expert List', subexp_prepared, add_pagebreak=True)

        # Add signature at the end of the special-section page (only if such a page exists)
        if has_squad or has_subexp:
            signature_path_final = r"assets\signature.jpg"
            if os.path.exists(signature_path_final):
                elements.append(Spacer(1, 50))
                signature_img = Image(signature_path_final, width=100, height=50)
                signature_img.hAlign = 'RIGHT'
                elements.append(signature_img)
        # --------------------------------------------------
        # Subject Handlers Section (from subject_handlers.json & subject_classes.json)
        # --------------------------------------------------
        try:
            with open(DB_FILES['subject_handlers'], 'r') as f:
                subj_handlers = json.load(f)
                if not isinstance(subj_handlers, dict):
                    subj_handlers = {}
        except Exception:
            subj_handlers = {}
        try:
            with open(DB_FILES['subject_classes'], 'r') as f:
                subj_classes = json.load(f)
                if not isinstance(subj_classes, dict):
                    subj_classes = {}
        except Exception:
            subj_classes = {}

        if subj_handlers:
            # Always start on a fresh page for readability
            elements.append(PageBreak())
            # Insert logo and header on new page
            if os.path.exists(logo_path):
                logo_sec = Image(logo_path, width=400, height=55)
                logo_sec.hAlign = 'CENTER'
                elements.append(logo_sec)
            elements.append(Spacer(1, 20))

            styles_local = getSampleStyleSheet()
            title_style_local = styles_local['Title']
            title_style_local.alignment = 1
            title_style_local.spaceAfter = 30
            title_style_local.fontSize = 12
            title_style_local.leading = 16
            elements.append(Paragraph("Subject Handlers", title_style_local))

            # Build table rows - individual row per staff member using Paragraph objects for text wrapping
            # Define paragraph styles for text wrapping
            normal_style = ParagraphStyle(
                'Normal',
                fontName='Helvetica',
                fontSize=10,
                leading=12,
                alignment=0,  # Left alignment
                wordWrap='LTR'
            )

            header_style = ParagraphStyle(
                'Header',
                fontName='Helvetica-Bold',
                fontSize=10,
                leading=12,
                alignment=0,  # Left alignment
                wordWrap='LTR'
            )

            # Create header row with Paragraph objects for consistent styling
            rows = [[
                Paragraph('Emp ID', header_style),
                Paragraph('Subject Code', header_style),
                Paragraph('Halls', header_style),
                Paragraph('Staff Name', header_style),
                Paragraph('Signature', header_style)
            ]]

            ordered_subjects = sorted(subj_handlers.keys())

            for sub in ordered_subjects:
                halls_list = subj_classes.get(sub, [])
                halls = ', '.join(halls_list)
                subject_data = subj_handlers.get(sub, []) or []

                # Handle both data structures for staff entries
                staff_entries = []
                if isinstance(subject_data, dict) and 'staff' in subject_data:
                    # New structure: {"halls": [...], "staff": ["Name1", "Name2"]}
                    staff_list_sh = subject_data.get('staff', [])
                    for staff_name in staff_list_sh:
                        if isinstance(staff_name, str) and staff_name.strip():
                            staff_entries.append({'name': staff_name.strip(), 'dept': ''})
                elif isinstance(subject_data, list):
                    # Old structure: [{"name": "Name1", "dept": "Dept1"}]
                    staff_entries = subject_data

                # Skip subjects with no halls assigned or no staff assigned
                if not halls_list or not staff_entries:
                    continue

                # Create individual row for each staff member using Paragraph objects
                for staff_item in staff_entries:
                    staff_name = staff_item.get('name', '')
                    staff_dept = staff_item.get('dept', '')
                    emp_id_sh = staff_lookup.get(staff_name, {}).get('employee_id', '')

                    # Format staff name with department if available
                    if staff_dept:
                        display_name = f"{staff_name} ({staff_dept})"
                    else:
                        display_name = staff_name

                    # Create row with Paragraph objects to enable text wrapping
                    rows.append([
                        Paragraph(emp_id_sh, normal_style),
                        Paragraph(str(sub), normal_style),
                        Paragraph(halls, normal_style),
                        Paragraph(display_name, normal_style),
                        Paragraph('', normal_style)  # Empty signature cell
                    ])

            # [Emp ID, Subject Code, Halls, Staff Name, Signature] = 525
            tbl = Table(rows, colWidths=[55, 80, 165, 150, 75])
            tbl.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),  # Align content to top of cells
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white]),  # White background for data rows
                ('LEFTPADDING', (0, 0), (-1, -1), 6),   # Add padding for better readability
                ('RIGHTPADDING', (0, 0), (-1, -1), 6),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ]))
            elements.append(tbl)

        # Build final PDF with all pages
        doc.build(elements)

    except Exception as e:
        print(f"Error generating PDF: {str(e)}")
        print(f"Error details: {traceback.format_exc()}")
        raise


def generate_staff_report(app):
    """
    Generate staff report PDFs organized by department.

    This function creates a separate PDF for each department showing:
    - Staff name and gender
    - Duty assignments for each selected date
    - Room allocations

    Args:
        app: ExamDutyApp instance containing app state and configuration
    """
    try:
        # Create output directory if it doesn't exist
        output_dir = os.path.join('data', 'staff_reports')
        os.makedirs(output_dir, exist_ok=True)

        # Load all staff data
        with open(DB_FILES['staff'], 'r') as f:
            staff_list = json.load(f)

        # Group staff by department
        dept_staff = {}
        for staff in staff_list:
            dept = staff.get('staff_dept', '').strip()
            if dept not in dept_staff:
                dept_staff[dept] = []
            dept_staff[dept].append(staff)

        # Load allotments
        with open(DB_FILES['allotment'], 'r') as f:
            all_allotments = json.load(f)

        # Generate report for each department
        for dept in sorted(dept_staff.keys()):
            # Create PDF
            pdf_path = os.path.join(output_dir, f'staff_report_{dept}.pdf')
            doc = SimpleDocTemplate(pdf_path, pagesize=letter)
            elements = []

            # Add logo
            if app.citar_logo_var.get():
                logo_path = r"assets\citar_logo.png"
            else:
                logo_path = r"assets\cit_logo.jpg"
            if os.path.exists(logo_path):
                logo = Image(logo_path, width=400, height=55)
                logo.hAlign = 'CENTER'
                elements.append(logo)
                elements.append(Spacer(1, 20))

            # Add title
            title_text = f"""Office of the Controller of Examinations<br/>
                           Staff Duty Report - {dept} Department<br/>
                           {app.exam_time_var.get()} {app.assessment_name_var.get()}<br/>"""
            styles = getSampleStyleSheet()
            title_style = styles['Title']
            title_style.alignment = 1  # Center alignment
            title = Paragraph(title_text, title_style)
            elements.append(title)
            elements.append(Spacer(1, 20))

            # Get all dates
            dates = sorted(all_allotments.keys())

            # Calculate dates per page (considering fixed column widths and minimum date column width)
            fixed_width = 230  # Width for Emp ID, Name, Gender columns
            available_width = 520  # Total available width for letter size
            min_date_width = 60  # Minimum width for each date column
            dates_per_page = (available_width - fixed_width) // min_date_width

            # Split dates into chunks
            date_chunks = [dates[i:i + dates_per_page] for i in range(0, len(dates), dates_per_page)]

            # Create tables for each chunk of dates
            for page_num, date_chunk in enumerate(date_chunks):
                if page_num > 0:
                    elements.append(PageBreak())
                    elements.append(Paragraph(title_text, title_style))
                    elements.append(Spacer(1, 20))

                # Create headers for this chunk
                headers = ['Emp ID', 'Staff Name', 'Gender'] + [
                    datetime.strptime(date, '%Y-%m-%d').strftime('%d-%m-%Y')
                    for date in date_chunk
                ]

                # Prepare table data
                data = [headers]

                # Add staff rows
                for staff in sorted(dept_staff[dept], key=lambda x: x['staff_name']):
                    staff_name = staff['staff_name'].strip()
                    staff_gender = staff['staff_gender'].strip()
                    emp_id = staff.get('employee_id', '').strip()

                    date_allocations = []
                    for date in date_chunk:
                        allocated = '-'
                        date_allotments = all_allotments.get(date, [])
                        if isinstance(date_allotments, dict):
                            for room_no, room_staff in date_allotments.items():
                                for s in room_staff:
                                    if s.get('staff_name', '').strip() == staff_name:
                                        allocated = f"{room_no}"
                                        break
                                if allocated != '-':
                                    break
                        else:
                            for allotment in date_allotments:
                                room_no = allotment.get('room_no', '')
                                for s in allotment.get('staff', []):
                                    if s.get('staff_name', '').strip() == staff_name:
                                        allocated = f"{room_no}"
                                        break
                                if allocated != '-':
                                    break
                        date_allocations.append(allocated)

                    row = [emp_id, staff_name, staff_gender] + date_allocations
                    data.append(row)

                # Calculate column widths for this chunk
                date_width = min(70, (available_width - fixed_width) / len(date_chunk))
                col_widths = [65, 115, 50] + [date_width] * len(date_chunk)

                # Create and style table
                table = Table(data, colWidths=col_widths)
                table.setStyle(TableStyle([
                    # Header style
                    ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),

                    # Content style
                    ('BACKGROUND', (0, 1), (-1, -1), colors.white),
                    ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
                    ('ALIGN', (0, 1), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                    ('FONTSIZE', (0, 1), (-1, -1), 8),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),

                    # Alternate row colors
                    *[('BACKGROUND', (0, i), (-1, i), colors.whitesmoke)
                      for i in range(2, len(data), 2)]
                ]))

                elements.append(table)

                # Add signature only on the last page
                if page_num == len(date_chunks) - 1:
                    signature_path = r"assets\signature.jpg"
                    if os.path.exists(signature_path):
                        elements.append(Spacer(1, 50))
                        signature = Image(signature_path, width=100, height=50)
                        signature.hAlign = 'RIGHT'
                        elements.append(signature)

            # Build PDF
            doc.build(elements)

        messagebox.showinfo("Success", f"Staff reports have been generated in {output_dir} folder!")
        os.startfile(output_dir)

    except Exception as e:
        print(f"Error generating staff report: {str(e)}")
        print(f"Error details: {traceback.format_exc()}")
        messagebox.showerror("Error", f"Error generating staff report: {str(e)}")


def update_requirements(app):
    """
    Update the required staff counts based on selected class configurations.

    Calculates:
    - Total required staff
    - Required female staff
    - Required male staff

    Updates UI labels with the calculated counts.

    Args:
        app: ExamDutyApp instance containing class configuration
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


def save_configuration(app):
    """
    Save the class configuration for selected dates.

    This function:
    1. Collects selected classes and their modifiers
    2. Shows date selection dialog
    3. Saves configuration for each selected date
    4. Either proceeds to exam details or refreshes the configuration page

    Args:
        app: ExamDutyApp instance containing class configuration
    """
    try:
        # Get selected classes with their modifiers
        config = {
            'rooms': []
        }

        for class_name, modifiers in app.class_modifiers.items():
            if modifiers['selected'].get():
                config['rooms'].append({
                    'room_no': class_name,
                    'girls_only': modifiers['girls_only'].get(),
                    'single_staff': modifiers['single_staff'].get()
                })

        if not config['rooms']:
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
                config['rooms'] = [
                    {
                        'room_no': class_name,
                        'girls_only': modifiers['girls_only'].get(),
                        'single_staff': modifiers['single_staff'].get()
                    } for class_name, modifiers in app.class_modifiers.items()
                    if modifiers['selected'].get()
                ]
                app.config_manager.set_date_config(date, config)

            # Remove configured dates from selected_dates
            for date in date_dialog.selected_dates:
                if date in app.selected_dates:
                    app.selected_dates.remove(date)

            if not app.selected_dates:
                # All dates configured, move to add details
                add_exam_details(app)
            else:
                # More dates to configure, refresh the page
                app.configure_selected_classes()

            messagebox.showinfo("Success", "Configuration saved successfully!")

    except Exception as e:
        print(f"Error in save_configuration: {str(e)}")
        print(f"Error details: {traceback.format_exc()}")
        messagebox.showerror("Error", f"Failed to save configuration: {str(e)}")
