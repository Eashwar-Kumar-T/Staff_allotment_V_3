"""
Staff management pages for Staff Allotment System
Contains UI functions for uploading staff details and viewing staff statistics
"""
import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image as PILImage
import pandas as pd
import json
import os
import traceback

# Import design system
try:
    from ui.design_system import get_font, get_button_style, get_spacing, get_color
    DESIGN_SYSTEM_AVAILABLE = True
except ImportError:
    DESIGN_SYSTEM_AVAILABLE = False
    print("Warning: design_system.py not found, using fallback styles")

# Import enhanced components
try:
    from ui.components_enhanced import EmptyState, ConfirmationDialog, create_form_label
    COMPONENTS_AVAILABLE = True
except ImportError:
    COMPONENTS_AVAILABLE = False
    print("Warning: components_enhanced.py not found, using fallback components")


def show_upload_staff(app):
    """Display the upload staff details page."""
    # Clear existing widgets
    for widget in app.app.winfo_children():
        widget.destroy()

    # Create main container
    main_container = ctk.CTkFrame(app.app, fg_color="transparent")
    main_container.pack(fill="both", expand=True, padx=40, pady=30)

    # Add header
    from ui.components import create_header
    create_header(main_container, "UPLOAD STAFF DETAILS", app.UI_THEME)

    # Content Frame with border
    content_frame = ctk.CTkFrame(
        main_container,
        fg_color=app.UI_THEME['content_bg'],
        corner_radius=15,
        border_width=2,
        border_color=app.UI_THEME['button_border']
    )
    content_frame.pack(fill="both", expand=True, padx=20)

    # Create a center frame for content
    center_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
    center_frame.pack(expand=True, fill="both", padx=40, pady=40)

    # Upload icon - make it responsive
    try:
        upload_icon = PILImage.open(r"assets\upload here.png")
        icon_size = min(100, int(app.app.winfo_height() * 0.15))
        upload_icon = upload_icon.resize((icon_size, icon_size))
        upload_icon_ctk = ctk.CTkImage(light_image=upload_icon, size=(icon_size, icon_size))
        upload_icon_label = ctk.CTkLabel(center_frame, image=upload_icon_ctk, text="")
        upload_icon_label.pack(pady=(0, 20))
    except Exception as e:
        print(f"Error loading upload icon: {e}")

    # Instructions
    font_size = min(14, int(app.app.winfo_height() * 0.02))
    instructions = ctk.CTkLabel(
        center_frame,
        text="Upload Excel file with staff details\nEach department should be in a separate sheet\nRequired columns: Employee ID, Name, Gender, Role, Subject",
        font=ctk.CTkFont(family="Arial", size=font_size),
        text_color=app.UI_THEME['button_fg']
    )
    instructions.pack(pady=(0, 40))

    # Buttons frame
    button_frame = ctk.CTkFrame(center_frame, fg_color="transparent")
    button_frame.pack(pady=20)

    button_width = min(200, int(app.app.winfo_width() * 0.2))

    # Use design system button style if available
    if DESIGN_SYSTEM_AVAILABLE:
        button_config = get_button_style('secondary', 'medium')
        button_config['width'] = button_width
    else:
        button_config = {
            **app.BUTTON_STYLE,
            'width': button_width,
            'height': 40,
            'font': ctk.CTkFont(family="Arial", size=font_size, weight="bold")
        }

    # Upload button
    upload_btn = ctk.CTkButton(
        button_frame,
        text="CHOOSE EXCEL FILE",
        command=lambda: upload_staff_file(app),
        **button_config
    )
    upload_btn.pack(side="left", padx=10)

    def on_upload_focus_in(event):
        upload_btn.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")

    def on_upload_focus_out(event):
        upload_btn.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000")

    def on_upload_activate(event):
        upload_staff_file(app)

    upload_btn.bind('<FocusIn>', on_upload_focus_in)
    upload_btn.bind('<FocusOut>', on_upload_focus_out)
    upload_btn.bind('<Return>', on_upload_activate)
    upload_btn.bind('<space>', on_upload_activate)

    # Set initial focus
    upload_btn.focus_set()

    # Download template button
    template_btn = ctk.CTkButton(
        button_frame,
        text="DOWNLOAD TEMPLATE",
        command=lambda: download_template(app),
        **button_config
    )
    template_btn.pack(side="left", padx=10)

    def on_template_focus_in(event):
        template_btn.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")

    def on_template_focus_out(event):
        template_btn.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000")

    def on_template_activate(event):
        download_template(app)

    template_btn.bind('<FocusIn>', on_template_focus_in)
    template_btn.bind('<FocusOut>', on_template_focus_out)
    template_btn.bind('<Return>', on_template_activate)
    template_btn.bind('<space>', on_template_activate)

    # Back button
    from ui.home_page import create_home_page
    back_btn = ctk.CTkButton(
        button_frame,
        text="BACK TO HOME",
        command=lambda: create_home_page(app),
        **button_config
    )
    back_btn.pack(side="left", padx=10)

    def on_back_focus_in(event):
        back_btn.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")

    def on_back_focus_out(event):
        back_btn.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000")

    def on_back_activate(event):
        create_home_page(app)

    back_btn.bind('<FocusIn>', on_back_focus_in)
    back_btn.bind('<FocusOut>', on_back_focus_out)
    back_btn.bind('<Return>', on_back_activate)
    back_btn.bind('<space>', on_back_activate)
    back_btn.bind('<Escape>', on_back_activate)

    center_frame.pack_configure(expand=True)


def show_staff_details(app):
    """Display staff details and statistics page."""
    try:
        # Clear existing widgets
        for widget in app.app.winfo_children():
            widget.destroy()

        app.app.configure(fg_color="#ffffff")
        main_container = ctk.CTkFrame(app.app, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=40, pady=30)

        # Header Frame
        header_frame = ctk.CTkFrame(main_container, fg_color="#000000", corner_radius=15)
        header_frame.pack(fill="x", padx=20, pady=(0, 40))

        header_content = ctk.CTkFrame(header_frame, fg_color="transparent")
        header_content.pack(fill="x", pady=15, padx=20)
        header_content.grid_columnconfigure(1, weight=1)

        # Load logos
        try:
            left_logo = PILImage.open(r"assets\leftlogo.png")
            left_logo = left_logo.resize((60, 60))
            left_logo_ctk = ctk.CTkImage(light_image=left_logo, size=(60, 60))
            left_logo_label = ctk.CTkLabel(header_content, image=left_logo_ctk, text="")
            left_logo_label.grid(row=0, column=0, padx=(0, 20))
        except Exception as e:
            print(f"Error loading left logo: {e}")

        title = ctk.CTkLabel(
            header_content,
            text="STAFF DETAILS AND STATISTICS",
            font=ctk.CTkFont(family="Arial", size=28, weight="bold"),
            text_color="#ffffff"
        )
        title.grid(row=0, column=1)

        try:
            right_logo = PILImage.open(r"assets\rightlogo.png")
            right_logo = right_logo.resize((60, 60))
            right_logo_ctk = ctk.CTkImage(light_image=right_logo, size=(60, 60))
            right_logo_label = ctk.CTkLabel(header_content, image=right_logo_ctk, text="")
            right_logo_label.grid(row=0, column=2, padx=(20, 0))
        except Exception as e:
            print(f"Error loading right logo: {e}")

        # Content container with two panels
        content_container = ctk.CTkFrame(main_container, fg_color="transparent")
        content_container.pack(fill="both", expand=True)
        content_container.grid_columnconfigure(0, minsize=260, weight=1)
        content_container.grid_columnconfigure(1, minsize=300, weight=3)
        content_container.grid_rowconfigure(0, weight=1)

        # Left Panel - Staff List
        left_border_color = get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000"
        left_panel = ctk.CTkFrame(content_container, fg_color="#ffffff", corner_radius=15, border_width=2, border_color=left_border_color)
        left_panel.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        # Right Panel - Details and Statistics
        right_border_color = get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000"
        right_panel = ctk.CTkFrame(content_container, fg_color="#ffffff", corner_radius=15, border_width=2, border_color=right_border_color)
        right_panel.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)

        # Check if staff data exists
        if not os.path.exists("data/staff.json") or os.path.getsize("data/staff.json") == 0:
            message_label = ctk.CTkLabel(
                main_container,
                text="No staff details available.\nPlease upload staff details first.",
                font=ctk.CTkFont(size=16)
            )
            message_label.pack(pady=20)

            upload_btn = ctk.CTkButton(
                main_container,
                text="Upload Staff Details",
                command=lambda: show_upload_staff(app),
                width=200,
                height=40,
                font=ctk.CTkFont(size=14)
            )
            upload_btn.pack(pady=10)

            from ui.home_page import create_home_page
            back_btn = ctk.CTkButton(
                main_container,
                text="Back to Home",
                command=lambda: create_home_page(app),
                width=200,
                height=40,
                font=ctk.CTkFont(size=14)
            )
            back_btn.pack(pady=10)
            return

        # Load staff data
        with open("data/staff.json", 'r') as f:
            staff_list = json.load(f)

        # Group staff by department
        dept_staff = {}
        for staff in staff_list:
            dept = staff.get('staff_dept', '').strip()
            if dept not in dept_staff:
                dept_staff[dept] = []
            dept_staff[dept].append(staff)

        # Left Panel - Department-wise Staff List
        left_title = ctk.CTkLabel(
            left_panel,
            text="STAFF LIST BY DEPARTMENT",
            font=get_font('section_title') if DESIGN_SYSTEM_AVAILABLE else ctk.CTkFont(family="Arial", size=16, weight="bold"),
            text_color=get_color('text_primary') if DESIGN_SYSTEM_AVAILABLE else "#000000"
        )
        left_title.pack(pady=get_spacing('md') if DESIGN_SYSTEM_AVAILABLE else 15)

        # Search field
        search_frame = ctk.CTkFrame(left_panel, fg_color="transparent")
        search_frame.pack(fill="x", padx=10, pady=(0, 10))

        search_var = tk.StringVar()
        search_entry = ctk.CTkEntry(
            search_frame,
            textvariable=search_var,
            placeholder_text="Search by name, ID or department...",
            width=250,
            height=35,
            border_width=2,
            border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000"
        )
        search_entry.pack(fill="x", padx=5)

        def on_search_focus_in(event):
            search_entry.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")

        def on_search_focus_out(event):
            search_entry.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000")

        search_entry.bind('<FocusIn>', on_search_focus_in)
        search_entry.bind('<FocusOut>', on_search_focus_out)
        search_entry.focus_set()

        staff_frame = ctk.CTkScrollableFrame(left_panel, fg_color="transparent")
        staff_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        staff_button_config = {
            "height": 35,
            "corner_radius": 8,
            "font": get_font('body') if DESIGN_SYSTEM_AVAILABLE else ctk.CTkFont(family="Arial", size=13)
        }

        # Load excluded staff once
        excluded_staff_file = os.path.join('data', 'excluded_staff.json')
        excluded_staff = set()
        if os.path.exists(excluded_staff_file):
            try:
                with open(excluded_staff_file, 'r') as f:
                    excluded_staff = set(json.load(f))
            except Exception:
                excluded_staff = set()

        def render_staff_list(query=""):
            """Rebuild the staff list filtered by query (name, employee ID, or department)."""
            # Clear existing widgets
            for w in staff_frame.winfo_children():
                w.destroy()

            q = query.strip().lower()
            found_any = False

            for dept in sorted(dept_staff.keys()):
                # Filter staff in this dept
                filtered = [
                    s for s in sorted(dept_staff[dept], key=lambda x: x['staff_name'])
                    if not q
                    or q in s.get('staff_name', '').lower()
                    or q in s.get('employee_id', '').lower()
                    or q in dept.lower()
                ]
                if not filtered:
                    continue

                found_any = True

                dept_label_frame = ctk.CTkFrame(staff_frame, fg_color="#000000", corner_radius=8)
                dept_label_frame.pack(fill="x", pady=(10, 5), padx=5)
                ctk.CTkLabel(
                    dept_label_frame,
                    text=f"{dept} Department",
                    font=ctk.CTkFont(family="Arial", size=14, weight="bold"),
                    text_color="#ffffff"
                ).pack(pady=8)

                for staff in filtered:
                    is_excluded = staff['staff_name'].strip() in excluded_staff

                    button_config = staff_button_config.copy()
                    if DESIGN_SYSTEM_AVAILABLE:
                        button_config.update({
                            'fg_color': get_color('bg_main') if is_excluded else get_color('primary_black'),
                            'text_color': get_color('text_primary') if is_excluded else get_color('text_inverse'),
                            'hover_color': get_color('hover_bg') if is_excluded else '#333333',
                            'border_color': get_color('border_default'),
                            'border_width': 2
                        })
                    else:
                        button_config.update({
                            'fg_color': "#ffffff" if is_excluded else "#000000",
                            'text_color': "#000000" if is_excluded else "#ffffff",
                            'hover_color': "#f0f0f0" if is_excluded else "#333333",
                            'border_color': "#000000",
                            'border_width': 2
                        })

                    role = staff.get('staff_role', '')
                    emp_id = staff.get('employee_id', '')
                    display_text = f"{staff['staff_name']} ({staff['staff_gender']})"
                    if emp_id:
                        display_text += f"  [{emp_id}]"
                    if role:
                        display_text += f"  {role}"

                    staff_btn = ctk.CTkButton(
                        staff_frame,
                        text=display_text,
                        command=lambda s=staff: show_staff_details_right(app, s, right_panel),
                        **button_config
                    )
                    staff_btn.pack(pady=3, fill="x", padx=5)

                    def make_staff_handlers(btn, staff_data):
                        def on_focus_in(event):
                            btn.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")
                        def on_focus_out(event):
                            btn.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000")
                        def on_activate(event):
                            show_staff_details_right(app, staff_data, right_panel)
                        return on_focus_in, on_focus_out, on_activate

                    fi, fo, act = make_staff_handlers(staff_btn, staff)
                    staff_btn.bind('<FocusIn>', fi)
                    staff_btn.bind('<FocusOut>', fo)
                    staff_btn.bind('<Return>', act)
                    staff_btn.bind('<space>', act)

            if not found_any and q:
                ctk.CTkLabel(
                    staff_frame,
                    text=f"No results for \"{query}\"",
                    font=get_font('body') if DESIGN_SYSTEM_AVAILABLE else ctk.CTkFont(family="Arial", size=13),
                    text_color=get_color('text_secondary') if DESIGN_SYSTEM_AVAILABLE else "#666666"
                ).pack(pady=40)

        # Initial render and live-filter on every keystroke
        render_staff_list()
        search_var.trace_add("write", lambda *_: render_staff_list(search_var.get()))

        from ui.home_page import create_home_page
        if DESIGN_SYSTEM_AVAILABLE:
            back_btn_config = get_button_style('primary', 'medium')
            back_btn_config['width'] = 200
        else:
            back_btn_config = {
                'width': 200,
                'height': 40,
                'font': ctk.CTkFont(family="Arial", size=14, weight="bold"),
                'fg_color': "#000000",
                'hover_color': "#333333",
                'corner_radius': 8
            }

        back_btn = ctk.CTkButton(
            left_panel,
            text="BACK TO HOME",
            command=lambda: create_home_page(app),
            **back_btn_config
        )
        back_btn.pack(pady=get_spacing('md') if DESIGN_SYSTEM_AVAILABLE else 15)

        # Add keyboard navigation for back button
        def on_details_back_focus_in(event):
            back_btn.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")

        def on_details_back_focus_out(event):
            back_btn.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000")

        def on_details_back_activate(event):
            create_home_page(app)

        back_btn.bind('<FocusIn>', on_details_back_focus_in)
        back_btn.bind('<FocusOut>', on_details_back_focus_out)
        back_btn.bind('<Return>', on_details_back_activate)
        back_btn.bind('<space>', on_details_back_activate)
        back_btn.bind('<Escape>', on_details_back_activate)

        show_staff_details_right(app, None, right_panel)

    except Exception as e:
        messagebox.showerror("Error", f"Error loading staff details: {str(e)}")
        from ui.home_page import create_home_page
        create_home_page(app)


def show_staff_details_right(app, staff, right_panel):
    """Display staff details or statistics in the right panel."""
    # Clear previous details
    for widget in right_panel.winfo_children():
        widget.destroy()

    excluded_staff = set()
    excluded_staff_file = os.path.join('data', 'excluded_staff.json')
    if os.path.exists(excluded_staff_file):
        try:
            with open(excluded_staff_file, 'r') as f:
                excluded_staff = set(json.load(f))
        except:
            excluded_staff = set()

    if staff is None:
        # Show empty state when no staff selected
        if COMPONENTS_AVAILABLE:
            empty_state = EmptyState(
                right_panel,
                title="No Staff Selected",
                message="Select a staff member from the list to view their details and manage allotment status."
            )
            empty_state.pack(expand=True, fill="both", padx=get_spacing('xl') if DESIGN_SYSTEM_AVAILABLE else 20, pady=get_spacing('xl') if DESIGN_SYSTEM_AVAILABLE else 20)
        else:
            # Fallback empty state
            stats_title = ctk.CTkLabel(
                right_panel,
                text="No Staff Selected",
                font=get_font('section_title') if DESIGN_SYSTEM_AVAILABLE else ctk.CTkFont(family="Arial", size=20, weight="bold"),
                text_color=get_color('text_primary') if DESIGN_SYSTEM_AVAILABLE else "#000000"
            )
            stats_title.pack(pady=get_spacing('xl') if DESIGN_SYSTEM_AVAILABLE else 20)

            message_label = ctk.CTkLabel(
                right_panel,
                text="Select a staff member to view details",
                font=get_font('body') if DESIGN_SYSTEM_AVAILABLE else ctk.CTkFont(family="Arial", size=14),
                text_color=get_color('text_secondary') if DESIGN_SYSTEM_AVAILABLE else "#666666"
            )
            message_label.pack(pady=get_spacing('sm') if DESIGN_SYSTEM_AVAILABLE else 10)
    else:
        # Individual staff details view
        details_title = ctk.CTkLabel(
            right_panel,
            text="STAFF DETAILS",
            font=get_font('section_title') if DESIGN_SYSTEM_AVAILABLE else ctk.CTkFont(family="Arial", size=20, weight="bold"),
            text_color=get_color('text_primary') if DESIGN_SYSTEM_AVAILABLE else "#000000"
        )
        details_title.pack(pady=get_spacing('lg') if DESIGN_SYSTEM_AVAILABLE else 20)

        details_frame = ctk.CTkFrame(
            right_panel,
            fg_color="#f8f8f8",
            corner_radius=10
        )
        details_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        details = [
            ("Employee ID", staff.get('employee_id', 'N/A')),
            ("Name", staff.get('staff_name', 'N/A')),
            ("Department", staff.get('staff_dept', 'N/A')),
            ("Gender", staff.get('staff_gender', 'N/A')),
            ("Role", staff.get('staff_role', 'N/A'))
        ]

        for label, value in details:
            detail_box = ctk.CTkFrame(
                details_frame,
                fg_color=get_color('primary_black') if DESIGN_SYSTEM_AVAILABLE else "#000000",
                corner_radius=8
            )
            detail_box.pack(fill="x", padx=get_spacing('md') if DESIGN_SYSTEM_AVAILABLE else 15, pady=get_spacing('sm') if DESIGN_SYSTEM_AVAILABLE else 10)

            if COMPONENTS_AVAILABLE:
                label_widget = create_form_label(
                    detail_box,
                    text=label.upper(),
                    required=False
                )
                label_widget.configure(text_color=get_color('text_inverse'))
                label_widget.pack(pady=(get_spacing('sm'), 0))
            else:
                ctk.CTkLabel(
                    detail_box,
                    text=label.upper(),
                    font=get_font('label') if DESIGN_SYSTEM_AVAILABLE else ctk.CTkFont(family="Arial", size=14, weight="bold"),
                    text_color=get_color('text_inverse') if DESIGN_SYSTEM_AVAILABLE else "#ffffff"
                ).pack(pady=(get_spacing('sm') if DESIGN_SYSTEM_AVAILABLE else 10, 0))

            ctk.CTkLabel(
                detail_box,
                text=str(value),
                font=get_font('body') if DESIGN_SYSTEM_AVAILABLE else ctk.CTkFont(family="Arial", size=16),
                text_color=get_color('text_inverse') if DESIGN_SYSTEM_AVAILABLE else "#ffffff"
            ).pack(pady=(0, get_spacing('sm') if DESIGN_SYSTEM_AVAILABLE else 10))

        staff_name = staff.get('staff_name', '').strip()
        is_excluded = staff_name in excluded_staff

        button_text = "Restore for Allotment" if is_excluded else "Remove from Allotment"

        if DESIGN_SYSTEM_AVAILABLE:
            button_colors = {
                'fg_color': get_color('bg_main') if is_excluded else get_color('primary_black'),
                'text_color': get_color('text_primary') if is_excluded else get_color('text_inverse'),
                'hover_color': get_color('hover_bg') if is_excluded else '#333333',
                'border_color': get_color('border_default')
            }
        else:
            button_colors = {
                'fg_color': "#ffffff" if is_excluded else "#000000",
                'text_color': "#000000" if is_excluded else "#ffffff",
                'hover_color': "#f0f0f0" if is_excluded else "#333333",
                'border_color': "#000000"
            }

        allotment_btn = ctk.CTkButton(
            details_frame,
            text=button_text,
            command=lambda: toggle_staff_allotment_with_confirmation(app, staff_name, staff, is_excluded, right_panel),
            font=get_font('button') if DESIGN_SYSTEM_AVAILABLE else ctk.CTkFont(family="Arial", size=14, weight="bold"),
            width=200,
            height=40,
            corner_radius=8,
            border_width=2,
            **button_colors
        )
        allotment_btn.pack(pady=get_spacing('lg') if DESIGN_SYSTEM_AVAILABLE else 20)

        # Add keyboard navigation for allotment button
        def on_allotment_focus_in(event):
            allotment_btn.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")

        def on_allotment_focus_out(event):
            allotment_btn.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000")

        def on_allotment_activate(event):
            toggle_staff_allotment_with_confirmation(app, staff_name, staff, is_excluded, right_panel)

        allotment_btn.bind('<FocusIn>', on_allotment_focus_in)
        allotment_btn.bind('<FocusOut>', on_allotment_focus_out)
        allotment_btn.bind('<Return>', on_allotment_activate)
        allotment_btn.bind('<space>', on_allotment_activate)


def toggle_staff_allotment_with_confirmation(app, staff_name, staff, is_excluded, right_panel):
    """Toggle staff inclusion/exclusion from allotment with confirmation dialog."""
    if COMPONENTS_AVAILABLE:
        # Use ConfirmationDialog
        action = "restore" if is_excluded else "remove"
        title = f"{action.capitalize()} Staff from Allotment"
        message = f"Are you sure you want to {action} {staff_name} {'for' if is_excluded else 'from'} allotment?"

        dialog = ConfirmationDialog(
            app.app,
            title=title,
            message=message,
            confirm_text=action.capitalize(),
            cancel_text="Cancel",
            danger=(not is_excluded)
        )
        app.app.wait_window(dialog)

        if dialog.result:
            toggle_staff_allotment(app, staff_name, right_panel)
    else:
        # Fallback to direct toggle
        toggle_staff_allotment(app, staff_name, right_panel)


def toggle_staff_allotment(app, staff_name, right_panel):
    """Toggle staff inclusion/exclusion from allotment."""
    excluded_staff_file = os.path.join('data', 'excluded_staff.json')

    excluded_staff = []
    if os.path.exists(excluded_staff_file):
        try:
            with open(excluded_staff_file, 'r') as f:
                excluded_staff = json.load(f)
        except:
            excluded_staff = []

    if staff_name in excluded_staff:
        excluded_staff.remove(staff_name)
        message = f"{staff_name} has been restored for allotment"
    else:
        excluded_staff.append(staff_name)
        message = f"{staff_name} has been removed from allotment"

    with open(excluded_staff_file, 'w') as f:
        json.dump(excluded_staff, f)

    show_staff_details(app)
    messagebox.showinfo("Success", message)


def upload_staff_file(app):
    """Upload and process staff details from Excel file."""
    try:
        file_path = filedialog.askopenfilename(
            filetypes=[("Excel files", "*.xlsx *.xls")],
            title="Select Staff Details File"
        )

        if not file_path:
            return

        xl = pd.ExcelFile(file_path)
        departments = xl.sheet_names
        staff_data = []
        os.makedirs("data", exist_ok=True)

        for dept in departments:
            try:
                df = pd.read_excel(file_path, sheet_name=dept, dtype={'Employee ID': str})
                if df.empty:
                    continue

                required_cols = ['Employee ID', 'Name', 'Gender', 'Role', 'Subject']
                if not all(col in df.columns for col in required_cols):
                    missing = [c for c in required_cols if c not in df.columns]
                    messagebox.showerror(
                        "Error",
                        f"Invalid format in '{dept}' sheet.\nMissing columns: {', '.join(missing)}\nRequired: {', '.join(required_cols)}"
                    )
                    return

                for index, row in df.iterrows():
                    staff_member = {
                        'employee_id': str(row.get('Employee ID', '')).strip(),
                        'staff_name': str(row['Name']).strip(),
                        'staff_dept': dept.strip(),
                        'staff_gender': str(row['Gender']).strip().upper(),
                        'staff_role': str(row.get('Role', '')).strip(),
                        'staff_subject': str(row.get('Subject', '')).strip()
                    }

                    if staff_member['staff_gender'] in ['M', 'MALE', 'MR']:
                        staff_member['staff_gender'] = 'M'
                    elif staff_member['staff_gender'] in ['F', 'FEMALE', 'MS', 'MRS']:
                        staff_member['staff_gender'] = 'F'

                    if staff_member['staff_name'] and staff_member['staff_gender'] in ['M', 'F']:
                        staff_data.append(staff_member)

            except ValueError:
                continue
            except Exception as e:
                print(f"Error processing {dept} sheet: {str(e)}")
                continue

        if not staff_data:
            messagebox.showerror(
                "Error",
                "No valid staff data found in the Excel file. Please check the file format."
            )
            return

        with open('data/staff.json', 'w') as f:
            json.dump(staff_data, f, indent=4)

        messagebox.showinfo(
            "Success",
            f"Staff details uploaded successfully! {len(staff_data)} staff members imported."
        )

        from ui.home_page import create_home_page
        create_home_page(app)

    except pd.errors.EmptyDataError:
        messagebox.showerror("Error", "The selected file is empty")
    except Exception as e:
        print(f"Error uploading staff details: {str(e)}")
        print(f"Error details: {traceback.format_exc()}")
        messagebox.showerror("Error", f"Failed to upload staff details: {str(e)}")


def _load_json(path, default):
    """Safely load a JSON file, returning default on any error."""
    try:
        if os.path.exists(path) and os.path.getsize(path) > 0:
            with open(path, 'r') as f:
                return json.load(f)
    except Exception:
        pass
    return default


def _normalize_role(role):
    """Normalize a role value: keep 'Squad' or 'SubExp', replace everything else with 'nan'."""
    r = str(role).strip().lower()
    if r == 'squad':
        return 'Squad'
    if r in ('subexp', 'subexpert', 'subject expert', 'sub expert'):
        return 'SubExp'
    return 'nan'


def download_template(app):
    """Export all app data to a multi-sheet Excel file matching the structure of staff.xlsx.

    Sheet order mirrors the original file:
      S&H(Phy), S&H(Chem), S&H(Maths), S&H(Eng), S&H(Apt),
      S&H(CSE), S&H(EEE), S&H(ECE), S&H(MECH), S&H(BME), S&H(CIVIL),
      CSE, AIML, AIDS, IT, CSBS, CS, MECH, MCT, BME, ECE, EEE, VLSI, ACT, CIVIL

    Each sheet is populated from the corresponding stored data if it exists.
    """
    # ── Fixed sheet definitions (same order as original staff.xlsx) ──────────
    # S&H sheets: (sheet_name, subject_key_to_look_up_in_subject_handlers)
    SH_SHEETS = [
        ('S&H(Phy)',   'Phy'),
        ('S&H(Chem)',  'Chem'),
        ('S&H(Maths)', 'Maths'),
        ('S&H(Eng)',   'Eng'),
        ('S&H(Apt)',   'Apt'),
        ('S&H(CSE)',   'CSE'),
        ('S&H(EEE)',   'EEE'),
        ('S&H(ECE)',   'ECE'),
        ('S&H(MECH)',  'MECH'),
        ('S&H(BME)',   'BME'),
        ('S&H(CIVIL)', 'CIVIL'),
    ]
    # Department sheets (same order as original file)
    DEPT_SHEETS = [
        'CSE', 'AIML', 'AIDS', 'IT', 'CSBS', 'CS',
        'MECH', 'MCT', 'BME', 'ECE', 'EEE', 'VLSI', 'ACT', 'CIVIL'
    ]

    try:
        # ── Load all stored data ─────────────────────────────────────────────
        staff_data     = _load_json('data/staff.json',            [])
        subj_handlers  = _load_json('data/subject_handlers.json', {})

        # Build a lookup: staff_name → full record (for Employee ID resolution)
        staff_lookup = {
            s.get('staff_name', '').strip(): s
            for s in staff_data
        }

        # Build subject_handlers lookup with case-insensitive keys
        sh_lookup = {k.lower(): v for k, v in subj_handlers.items()}

        # Group staff by department
        dept_groups = {}
        for m in staff_data:
            dept = m.get('staff_dept', '').strip()
            dept_groups.setdefault(dept, []).append(m)

        has_staff = bool(staff_data)

        # ── Choose save path ─────────────────────────────────────────────────
        default_name = "staff_data_export.xlsx" if has_staff else "staff_template.xlsx"
        file_path = filedialog.asksaveasfilename(
            defaultextension='.xlsx',
            filetypes=[("Excel files", "*.xlsx")],
            title="Export Application Data",
            initialfile=default_name
        )
        if not file_path:
            return

        dept_cols = ['Employee ID', 'Name', 'Gender', 'Role', 'Subject']
        sh_cols   = ['Employee ID', 'Name', 'Gender', 'Role']

        with pd.ExcelWriter(file_path, engine='openpyxl') as writer:

            # ── S&H sheets ───────────────────────────────────────────────────
            for sheet_name, subj_key in SH_SHEETS:
                rows = []
                # Look up case-insensitively
                handlers = sh_lookup.get(subj_key.lower(), [])
                for entry in handlers:
                    if isinstance(entry, dict):
                        name = entry.get('name', entry.get('staff_name', '')).strip()
                    else:
                        name = str(entry).strip()
                    # Resolve from staff lookup for Employee ID and Gender
                    staff_rec = staff_lookup.get(name, {})
                    rows.append({
                        'Employee ID': staff_rec.get('employee_id', ''),
                        'Name':        name,
                        'Gender':      staff_rec.get('staff_gender', ''),
                        'Role':        _normalize_role(staff_rec.get('staff_role', '')),
                    })
                pd.DataFrame(rows, columns=sh_cols).to_excel(
                    writer, sheet_name=sheet_name, index=False
                )

            # ── Department sheets ────────────────────────────────────────────
            for dept in DEPT_SHEETS:
                members = dept_groups.get(dept, [])
                rows = []
                for m in members:
                    rows.append({
                        'Employee ID': m.get('employee_id', ''),
                        'Name':        m.get('staff_name', ''),
                        'Gender':      m.get('staff_gender', ''),
                        'Role':        _normalize_role(m.get('staff_role', '')),
                        'Subject':     m.get('staff_subject', ''),
                    })
                if not rows and not has_staff and dept == 'CSE':
                    # Sample rows only for the first dept when no data at all
                    rows = [
                        {'Employee ID': 'EMP001', 'Name': 'John Doe',   'Gender': 'M', 'Role': 'Squad',  'Subject': 'CS101'},
                        {'Employee ID': 'EMP002', 'Name': 'Jane Smith', 'Gender': 'F', 'Role': 'SubExp', 'Subject': 'MA101'},
                    ]
                pd.DataFrame(rows, columns=dept_cols).to_excel(
                    writer, sheet_name=dept, index=False
                )

        # ── Summary ──────────────────────────────────────────────────────────
        if has_staff:
            populated_depts = [d for d in DEPT_SHEETS if dept_groups.get(d)]
            sh_populated = [
                sn for sn, sk in SH_SHEETS
                if sh_lookup.get(sk.lower())
            ]
            messagebox.showinfo(
                "Export Successful",
                f"Saved to: {os.path.basename(file_path)}\n\n"
                f"Department sheets with data: {len(populated_depts)} / {len(DEPT_SHEETS)}\n"
                f"  ({', '.join(populated_depts) or 'none'})\n\n"
                f"S&H sheets with data: {len(sh_populated)} / {len(SH_SHEETS)}\n"
                f"  ({', '.join(sh_populated) or 'none'})\n\n"
                f"Total staff: {len(staff_data)}"
            )
        else:
            messagebox.showinfo(
                "Template Saved",
                f"Blank template saved to: {os.path.basename(file_path)}\n\n"
                "All 25 sheets are included (11 S&H + 14 department).\n"
                "Fill in the department sheets and upload using 'Choose Excel File'."
            )

    except Exception as e:
        print(f"Error in download_template: {str(e)}")
        messagebox.showerror("Error", f"Failed to export data: {str(e)}")
