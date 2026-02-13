"""
Home page for Staff Allotment System
Contains the main menu UI with navigation to all major features

Updated with design system, accessibility features, and consistent styling
"""
import customtkinter as ctk
from PIL import Image as PILImage
from typing import Optional

# Import design system and components
try:
    from ui.design_system import (
        COLORS, get_font, get_button_style, get_spacing, get_color, LAYOUT
    )
    DESIGN_SYSTEM_AVAILABLE = True
except ImportError:
    DESIGN_SYSTEM_AVAILABLE = False
    print("Warning: design_system not available, using fallback styles")


def create_home_page(app):
    """
    Create and display the home page with main menu buttons.

    This is the primary navigation hub for the application.
    Features:
    - Consistent button sizing using design system
    - Keyboard navigation support (Tab to navigate, Enter to activate)
    - Clear visual hierarchy
    - Accessible color contrast
    - Descriptive button labels

    Args:
        app: ExamDutyApp instance
    """
    # Clear existing widgets
    for widget in app.app.winfo_children():
        widget.destroy()

    # Configure the main window
    app.app.configure(fg_color=get_color('bg_main') if DESIGN_SYSTEM_AVAILABLE else "#ffffff")

    # Create main container
    main_container = ctk.CTkFrame(app.app, fg_color="transparent")
    main_container.pack(
        fill="both",
        expand=True,
        padx=get_spacing('xxl') if DESIGN_SYSTEM_AVAILABLE else 40,
        pady=get_spacing('xl') if DESIGN_SYSTEM_AVAILABLE else 30
    )

    # =========================================================================
    # HEADER
    # =========================================================================

    header_frame = create_header_section(app, main_container)

    # =========================================================================
    # CONTENT - NAVIGATION BUTTONS
    # =========================================================================

    content_frame = create_navigation_buttons(app, main_container)

    # =========================================================================
    # FOOTER
    # =========================================================================

    create_footer_section(main_container)

    # Set initial focus to first button for keyboard navigation
    # This helps keyboard users start navigating immediately
    try:
        # Find first button and focus it
        for widget in content_frame.winfo_children():
            if isinstance(widget, ctk.CTkButton):
                widget.focus_set()
                break
    except Exception:
        pass


def create_header_section(app, parent):
    """
    Create header with logos and title.

    Args:
        app: ExamDutyApp instance
        parent: Parent container

    Returns:
        Header frame
    """
    # Calculate responsive dimensions
    window_height = app.app.winfo_height()
    header_height = min(120, max(80, int(window_height * 0.15)))
    logo_size = min(80, max(60, int(header_height * 0.7)))

    # Header Frame
    header_frame = ctk.CTkFrame(
        parent,
        fg_color=get_color('bg_header') if DESIGN_SYSTEM_AVAILABLE else "#000000",
        corner_radius=12,
        height=header_height
    )
    header_frame.pack(
        fill="x",
        padx=get_spacing('lg') if DESIGN_SYSTEM_AVAILABLE else 20,
        pady=(0, get_spacing('xl') if DESIGN_SYSTEM_AVAILABLE else 40)
    )

    # Header content with grid layout
    header_content = ctk.CTkFrame(header_frame, fg_color="transparent")
    header_content.pack(fill="x", pady=get_spacing('md') if DESIGN_SYSTEM_AVAILABLE else 15, padx=get_spacing('lg') if DESIGN_SYSTEM_AVAILABLE else 20)
    header_content.grid_columnconfigure(1, weight=1)

    # Left logo
    try:
        left_logo = PILImage.open(r"assets\leftlogo.png")
        left_logo = left_logo.resize((logo_size, logo_size))
        left_logo_ctk = ctk.CTkImage(light_image=left_logo, size=(logo_size, logo_size))
        left_logo_label = ctk.CTkLabel(
            header_content,
            image=left_logo_ctk,
            text=""
        )
        left_logo_label.grid(row=0, column=0, padx=(0, get_spacing('lg') if DESIGN_SYSTEM_AVAILABLE else 20))
    except Exception as e:
        print(f"Error loading left logo: {e}")

    # Title
    title_font = get_font('page_title') if DESIGN_SYSTEM_AVAILABLE else ctk.CTkFont(family="Arial", size=28, weight="bold")
    title = ctk.CTkLabel(
        header_content,
        text="STAFF ALLOTMENT SYSTEM",
        font=title_font,
        text_color=get_color('text_inverse') if DESIGN_SYSTEM_AVAILABLE else "#ffffff"
    )
    title.grid(row=0, column=1)

    # Right logo
    try:
        right_logo = PILImage.open(r"assets\rightlogo.png")
        right_logo = right_logo.resize((logo_size, logo_size))
        right_logo_ctk = ctk.CTkImage(light_image=right_logo, size=(logo_size, logo_size))
        right_logo_label = ctk.CTkLabel(
            header_content,
            image=right_logo_ctk,
            text=""
        )
        right_logo_label.grid(row=0, column=2, padx=(get_spacing('lg') if DESIGN_SYSTEM_AVAILABLE else 20, 0))
    except Exception as e:
        print(f"Error loading right logo: {e}")

    return header_frame


def create_navigation_buttons(app, parent):
    """
    Create navigation button grid.

    Args:
        app: ExamDutyApp instance
        parent: Parent container

    Returns:
        Content frame with buttons
    """
    # Content Frame
    content_frame = ctk.CTkFrame(parent, fg_color="transparent")
    content_frame.pack(
        fill="both",
        expand=True,
        padx=get_spacing('xxl') if DESIGN_SYSTEM_AVAILABLE else 40,
        pady=get_spacing('lg') if DESIGN_SYSTEM_AVAILABLE else 20
    )

    # Configure grid - 2 columns, 4 rows
    content_frame.grid_columnconfigure(0, weight=1)
    content_frame.grid_columnconfigure(1, weight=1)
    content_frame.grid_rowconfigure(0, weight=1)
    content_frame.grid_rowconfigure(1, weight=1)
    content_frame.grid_rowconfigure(2, weight=1)
    content_frame.grid_rowconfigure(3, weight=1)

    # Button configuration - using design system
    if DESIGN_SYSTEM_AVAILABLE:
        button_config = get_button_style('secondary', 'xlarge')
        icon_size = 56
    else:
        button_config = {
            "width": 250,
            "height": 120,
            "corner_radius": 12,
            "font": ctk.CTkFont(family="Arial", size=14, weight="bold"),
            "fg_color": "#ffffff",
            "hover_color": "#f0f0f0",
            "text_color": "#000000",
            "border_color": "#000000",
            "border_width": 2
        }
        icon_size = 48

    # Load button icons
    icons = load_button_icons(icon_size)

    # Import page functions
    from ui.staff_pages import show_upload_staff, show_staff_details
    from ui.room_pages import show_room_configuration
    from ui.date_pages import select_dates
    from ui.special_roles_pages import show_squad_allotment, show_subject_experts
    from ui.dept_pages import show_dept_configuration

    # Button definitions with descriptions
    buttons = [
        {
            'text': 'UPLOAD STAFF DETAILS',
            'description': 'Upload staff data from Excel',
            'icon': icons.get('upload'),
            'command': lambda: show_upload_staff(app),
            'row': 0,
            'column': 0
        },
        {
            'text': 'STAFF DETAILS',
            'description': 'View and manage staff information',
            'icon': icons.get('staff'),
            'command': lambda: show_staff_details(app),
            'row': 0,
            'column': 1
        },
        {
            'text': 'SQUAD ALLOTMENT',
            'description': 'Assign squad members for duties',
            'icon': icons.get('squad'),
            'command': lambda: show_squad_allotment(app),
            'row': 1,
            'column': 0
        },
        {
            'text': 'SUBJECT EXPERTS',
            'description': 'Assign subject expert roles',
            'icon': icons.get('subexp'),
            'command': lambda: show_subject_experts(app),
            'row': 1,
            'column': 1
        },
        {
            'text': 'CONFIGURE ROOMS',
            'description': 'Manage halls and examination rooms',
            'icon': icons.get('configure'),
            'command': lambda: show_room_configuration(app),
            'row': 2,
            'column': 0
        },
        {
            'text': 'GENERATE ALLOTMENT',
            'description': 'Create staff duty allotments',
            'icon': icons.get('allotment'),
            'command': lambda: select_dates(app),
            'row': 2,
            'column': 1
        },
        {
            'text': 'CONFIGURE DEPARTMENTS',
            'description': 'Map departments to examination halls',
            'icon': icons.get('configure'),
            'command': lambda: show_dept_configuration(app),
            'row': 3,
            'column': 0
        },
    ]

    # Create buttons with consistent styling
    for btn_def in buttons:
        create_nav_button(content_frame, btn_def, button_config)

    return content_frame


def create_nav_button(parent, btn_def: dict, config: dict):
    """
    Create a single navigation button with icon and description.

    Args:
        parent: Parent container
        btn_def: Button definition dictionary
        config: Button configuration
    """
    # Container for button and description
    button_container = ctk.CTkFrame(parent, fg_color="transparent")
    button_container.grid(
        row=btn_def['row'],
        column=btn_def['column'],
        padx=get_spacing('lg') if DESIGN_SYSTEM_AVAILABLE else 20,
        pady=get_spacing('lg') if DESIGN_SYSTEM_AVAILABLE else 20,
        sticky="nsew"
    )

    # Button
    btn = ctk.CTkButton(
        button_container,
        text=btn_def['text'],
        image=btn_def.get('icon'),
        command=btn_def['command'],
        compound="top",
        **config
    )
    btn.pack(fill="both", expand=True)

    # Add keyboard event handlers for accessibility
    def on_enter_key(event):
        """Handle Enter key press."""
        btn_def['command']()

    def on_focus_in(event):
        """Add visual focus indicator."""
        btn.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")

    def on_focus_out(event):
        """Remove focus indicator."""
        btn.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000")

    btn.bind('<Return>', on_enter_key)
    btn.bind('<space>', on_enter_key)
    btn.bind('<FocusIn>', on_focus_in)
    btn.bind('<FocusOut>', on_focus_out)

    # Description label (subtle text under button)
    if btn_def.get('description'):
        desc_label = ctk.CTkLabel(
            button_container,
            text=btn_def['description'],
            font=get_font('small') if DESIGN_SYSTEM_AVAILABLE else ctk.CTkFont(family="Arial", size=11),
            text_color=get_color('text_secondary') if DESIGN_SYSTEM_AVAILABLE else "#666666"
        )
        desc_label.pack(pady=(get_spacing('xs') if DESIGN_SYSTEM_AVAILABLE else 4, 0))


def load_button_icons(icon_size: int) -> dict:
    """
    Load and resize button icons.

    Args:
        icon_size: Size for icons in pixels

    Returns:
        Dictionary of icon names to CTkImage objects
    """
    icons = {}
    icon_files = {
        'upload': r"assets\upload staffs.png",
        'staff': r"assets\staff details.png",
        'configure': r"assets\configure class.png",
        'allotment': r"assets\allotment.png",
        'squad': r"assets\squad.jpg",
        'subexp': r"assets\subexpert.jpg"
    }

    for name, path in icon_files.items():
        try:
            img = PILImage.open(path)
            img = img.resize((icon_size, icon_size))
            icons[name] = ctk.CTkImage(light_image=img, size=(icon_size, icon_size))
        except Exception as e:
            print(f"Error loading {name} icon: {e}")
            icons[name] = None

    return icons


def create_footer_section(parent):
    """
    Create footer with copyright and version info.

    Args:
        parent: Parent container
    """
    # Footer Frame
    footer_frame = ctk.CTkFrame(
        parent,
        fg_color=get_color('bg_secondary') if DESIGN_SYSTEM_AVAILABLE else "#f5f5f5",
        corner_radius=10
    )
    footer_frame.pack(
        fill="x",
        padx=get_spacing('lg') if DESIGN_SYSTEM_AVAILABLE else 20,
        pady=(get_spacing('xl') if DESIGN_SYSTEM_AVAILABLE else 40, 0)
    )

    # Footer content
    footer_content = ctk.CTkFrame(footer_frame, fg_color="transparent")
    footer_content.pack(fill="x", pady=get_spacing('sm') if DESIGN_SYSTEM_AVAILABLE else 10)

    # Copyright text
    footer_text = ctk.CTkLabel(
        footer_content,
        text="© 2024 Staff Allotment System",
        font=get_font('small') if DESIGN_SYSTEM_AVAILABLE else ctk.CTkFont(family="Arial", size=12),
        text_color=get_color('text_secondary') if DESIGN_SYSTEM_AVAILABLE else "#666666"
    )
    footer_text.pack(side="left", padx=get_spacing('lg') if DESIGN_SYSTEM_AVAILABLE else 20)

    # Version info
    version_text = ctk.CTkLabel(
        footer_content,
        text="Version 1.0.0",
        font=get_font('small') if DESIGN_SYSTEM_AVAILABLE else ctk.CTkFont(family="Arial", size=12),
        text_color=get_color('text_tertiary') if DESIGN_SYSTEM_AVAILABLE else "#999999"
    )
    version_text.pack(side="right", padx=get_spacing('lg') if DESIGN_SYSTEM_AVAILABLE else 20)
