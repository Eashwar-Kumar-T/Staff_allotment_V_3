"""
Reusable UI components for Staff Allotment System

This module contains reusable UI components and widgets that can be used
across different pages of the Staff Allotment application.
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
from PIL import Image as PILImage
from typing import List, Optional, Dict, Callable
from config import UI_THEME, ASSETS

# Import design system
try:
    from ui.design_system import (
        COLORS, TYPOGRAPHY, SPACING, BUTTON_STYLES, BUTTON_SIZES,
        INPUT_STYLES, CARD_STYLES, get_font, get_button_style,
        get_input_style, get_card_style, get_spacing, get_color
    )
    DESIGN_SYSTEM_AVAILABLE = True
except ImportError:
    DESIGN_SYSTEM_AVAILABLE = False
    print("Warning: design_system.py not found, using fallback styles")


class DateSelectionDialog(ctk.CTkToplevel):
    """
    Modal dialog for selecting multiple dates from a list.

    This dialog presents a list of dates with checkboxes, allowing users to
    select multiple dates at once. It provides Select All, Cancel, and Apply
    buttons for user interaction.

    Attributes:
        dates (List[str]): List of available dates to select from
        selected_dates (List[str]): List of dates selected by the user
        date_vars (Dict[str, tk.BooleanVar]): Dictionary mapping dates to their checkbox variables
    """

    def __init__(self, parent: ctk.CTk, dates: List[str]):
        """
        Initialize the DateSelectionDialog.

        Args:
            parent: Parent window/widget
            dates: List of date strings to display as options
        """
        super().__init__(parent)

        self.title("Select Dates")
        self.geometry("500x600")

        # Center the dialog
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'+{x}+{y}')

        # Make dialog modal
        self.transient(parent)
        self.grab_set()

        # Store dates
        self.dates = dates
        self.selected_dates = []

        # Configure grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # Create UI
        self.create_widgets()

    def create_widgets(self):
        """Create and layout all widgets in the dialog."""
        # Title
        title_label = ctk.CTkLabel(
            self,
            text="Select Dates for Configuration",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.grid(row=0, column=0, pady=(20, 10), padx=20, sticky="ew")

        # Subtitle
        subtitle_label = ctk.CTkLabel(
            self,
            text="Choose the dates to apply this configuration to:",
            font=ctk.CTkFont(size=16)
        )
        subtitle_label.grid(row=1, column=0, pady=(0, 20), padx=20, sticky="ew")

        # Create scrollable frame
        scroll_frame = ctk.CTkScrollableFrame(self)
        scroll_frame.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 20))
        scroll_frame.grid_columnconfigure(0, weight=1)

        # Create checkboxes for dates
        self.date_vars = {}
        for i, date in enumerate(sorted(self.dates)):
            frame = ctk.CTkFrame(scroll_frame)
            frame.grid(row=i, column=0, sticky="ew", pady=5)
            frame.grid_columnconfigure(0, weight=1)

            var = tk.BooleanVar()
            cb = ctk.CTkCheckBox(
                frame,
                text=date,
                variable=var,
                font=ctk.CTkFont(size=14),
                height=40,
                checkbox_width=24,
                checkbox_height=24
            )
            cb.grid(row=0, column=0, padx=10, sticky="w")
            self.date_vars[date] = var

        # Button frame
        btn_frame = ctk.CTkFrame(self)
        btn_frame.grid(row=3, column=0, sticky="ew", padx=20, pady=20)
        btn_frame.grid_columnconfigure((0, 1, 2), weight=1)

        # Select All button
        def select_all():
            select_all_state = not all(var.get() for var in self.date_vars.values())
            for var in self.date_vars.values():
                var.set(select_all_state)

        select_all_btn = ctk.CTkButton(
            btn_frame,
            text="Select All",
            command=select_all,
            font=ctk.CTkFont(size=14),
            width=120,
            height=40
        )
        select_all_btn.grid(row=0, column=0, padx=10)

        # Cancel button
        cancel_btn = ctk.CTkButton(
            btn_frame,
            text="Cancel",
            command=self.cancel,
            font=ctk.CTkFont(size=14),
            width=120,
            height=40,
            fg_color="#FF5555",
            hover_color="#FF3333"
        )
        cancel_btn.grid(row=0, column=1, padx=10)

        # Apply button
        apply_btn = ctk.CTkButton(
            btn_frame,
            text="Apply",
            command=self.apply,
            font=ctk.CTkFont(size=14),
            width=120,
            height=40,
            fg_color="#00B056",
            hover_color="#009048"
        )
        apply_btn.grid(row=0, column=2, padx=10)

    def cancel(self):
        """Cancel the dialog without selecting any dates."""
        self.selected_dates = []
        self.destroy()

    def apply(self):
        """Apply the selected dates and close the dialog."""
        self.selected_dates = [date for date, var in self.date_vars.items() if var.get()]
        if not self.selected_dates:
            messagebox.showerror("Error", "Please select at least one date")
            return
        self.destroy()


def create_header(container: ctk.CTkFrame, title_text: str, theme: Optional[Dict] = None) -> ctk.CTkFrame:
    """
    Create a consistent header with logos and title.

    This function creates a standardized header frame with left logo, centered title,
    and right logo. The header uses the application's theme colors.

    Args:
        container: The parent container to place the header in
        title_text: The text to display in the header title
        theme: Optional theme dictionary. If not provided, uses UI_THEME from config

    Returns:
        The created header frame

    Example:
        >>> header = create_header(main_frame, "Staff Details")
    """
    if theme is None:
        theme = UI_THEME

    header_frame = ctk.CTkFrame(
        container,
        fg_color=theme['header_bg'],
        corner_radius=15
    )
    header_frame.pack(fill="x", padx=20, pady=(0, 40))

    header_content = ctk.CTkFrame(header_frame, fg_color="transparent")
    header_content.pack(fill="x", pady=15, padx=20)
    header_content.grid_columnconfigure(1, weight=1)

    # Left logo
    try:
        left_logo = PILImage.open(ASSETS['left_logo'])
        left_logo = left_logo.resize((60, 60))
        left_logo_ctk = ctk.CTkImage(light_image=left_logo, size=(60, 60))
        left_logo_label = ctk.CTkLabel(header_content, image=left_logo_ctk, text="")
        left_logo_label.grid(row=0, column=0, padx=(0, 20))
    except Exception as e:
        print(f"Error loading left logo: {e}")

    # Title
    title = ctk.CTkLabel(
        header_content,
        text=title_text,
        font=ctk.CTkFont(family="Arial", size=28, weight="bold"),
        text_color=theme['header_fg']
    )
    title.grid(row=0, column=1)

    # Right logo
    try:
        right_logo = PILImage.open(ASSETS['right_logo'])
        right_logo = right_logo.resize((60, 60))
        right_logo_ctk = ctk.CTkImage(light_image=right_logo, size=(60, 60))
        right_logo_label = ctk.CTkLabel(header_content, image=right_logo_ctk, text="")
        right_logo_label.grid(row=0, column=2, padx=(20, 0))
    except Exception as e:
        print(f"Error loading right logo: {e}")

    return header_frame


def create_styled_button(
    parent: ctk.CTkFrame,
    text: str,
    command: callable,
    width: int = 200,
    height: int = 40,
    fg_color: Optional[str] = None,
    hover_color: Optional[str] = None,
    **kwargs
) -> ctk.CTkButton:
    """
    Create a styled button with consistent appearance.

    This helper function creates a button with the application's standard styling,
    allowing for easy customization of specific properties.

    Args:
        parent: Parent widget to place the button in
        text: Button text
        command: Callback function when button is clicked
        width: Button width in pixels (default: 200)
        height: Button height in pixels (default: 40)
        fg_color: Foreground color (default: from UI_THEME)
        hover_color: Hover color (default: from UI_THEME)
        **kwargs: Additional arguments to pass to CTkButton

    Returns:
        The created CTkButton widget

    Example:
        >>> btn = create_styled_button(frame, "Submit", on_submit_click)
    """
    if fg_color is None:
        fg_color = UI_THEME['button_bg']
    if hover_color is None:
        hover_color = UI_THEME['button_hover']

    button = ctk.CTkButton(
        parent,
        text=text,
        command=command,
        width=width,
        height=height,
        corner_radius=8,
        font=ctk.CTkFont(family="Arial", size=14, weight="bold"),
        fg_color=fg_color,
        text_color=UI_THEME['button_fg'],
        hover_color=hover_color,
        border_color=UI_THEME['button_border'],
        border_width=2,
        **kwargs
    )

    return button


def create_action_button(
    parent: ctk.CTkFrame,
    text: str,
    command: callable,
    button_type: str = "default",
    **kwargs
) -> ctk.CTkButton:
    """
    Create an action button with predefined color schemes.

    This function creates buttons with predefined color schemes for common actions:
    - default: Standard button colors
    - success: Green colors for success actions
    - error: Red colors for error/cancel actions
    - warning: Orange colors for warning actions

    Args:
        parent: Parent widget to place the button in
        text: Button text
        command: Callback function when button is clicked
        button_type: Type of button ('default', 'success', 'error', 'warning')
        **kwargs: Additional arguments to pass to create_styled_button

    Returns:
        The created CTkButton widget

    Example:
        >>> save_btn = create_action_button(frame, "Save", on_save, "success")
        >>> cancel_btn = create_action_button(frame, "Cancel", on_cancel, "error")
    """
    color_schemes = {
        'default': {
            'fg_color': UI_THEME['button_bg'],
            'hover_color': UI_THEME['button_hover']
        },
        'success': {
            'fg_color': "#00B056",
            'hover_color': "#009048"
        },
        'error': {
            'fg_color': "#FF5555",
            'hover_color': "#FF3333"
        },
        'warning': {
            'fg_color': "#FFA500",
            'hover_color': "#FF8C00"
        }
    }

    scheme = color_schemes.get(button_type, color_schemes['default'])

    return create_styled_button(
        parent,
        text,
        command,
        fg_color=scheme['fg_color'],
        hover_color=scheme['hover_color'],
        **kwargs
    )


def create_labeled_entry(
    parent: ctk.CTkFrame,
    label_text: str,
    variable: Optional[tk.StringVar] = None,
    width: int = 300,
    **kwargs
) -> tuple[ctk.CTkLabel, ctk.CTkEntry]:
    """
    Create a label-entry pair with consistent styling.

    Args:
        parent: Parent widget
        label_text: Text for the label
        variable: Optional StringVar to bind to the entry
        width: Width of the entry widget
        **kwargs: Additional arguments for the entry widget

    Returns:
        Tuple of (label, entry) widgets

    Example:
        >>> label, entry = create_labeled_entry(frame, "Name:", name_var)
    """
    label = ctk.CTkLabel(
        parent,
        text=label_text,
        font=ctk.CTkFont(size=14, weight="bold")
    )

    entry = ctk.CTkEntry(
        parent,
        textvariable=variable,
        width=width,
        font=ctk.CTkFont(size=14),
        **kwargs
    )

    return label, entry


def create_section_frame(
    parent: ctk.CTkFrame,
    title: Optional[str] = None,
    fg_color: str = "transparent",
    corner_radius: int = 10
) -> ctk.CTkFrame:
    """
    Create a section frame with optional title.

    This creates a frame that can be used to group related UI elements,
    optionally with a title label at the top.

    Args:
        parent: Parent widget
        title: Optional title text for the section
        fg_color: Foreground color for the frame
        corner_radius: Corner radius for rounded corners

    Returns:
        The created frame (with title label inside if title provided)

    Example:
        >>> section = create_section_frame(container, "Staff Information")
    """
    frame = ctk.CTkFrame(parent, fg_color=fg_color, corner_radius=corner_radius)

    if title:
        title_label = ctk.CTkLabel(
            frame,
            text=title,
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title_label.pack(pady=(10, 15), padx=10)

    return frame


# ============================================================================
# ENHANCED COMPONENTS (from components_enhanced.py)
# ============================================================================

# Import enhanced components for easier access
try:
    from ui.components_enhanced import (
        create_styled_entry,
        create_form_label,
        create_section_card,
        InlineMessage,
        EmptyState,
        ProgressIndicator,
        Breadcrumb,
        ConfirmationDialog,
        LoadingOverlay,
    )

    # Re-export for convenience
    __all__ = [
        'DateSelectionDialog',
        'create_header',
        'create_styled_button',
        'create_action_button',
        'create_labeled_entry',
        'create_section_frame',
        # Enhanced components
        'create_styled_entry',
        'create_form_label',
        'create_section_card',
        'InlineMessage',
        'EmptyState',
        'ProgressIndicator',
        'Breadcrumb',
        'ConfirmationDialog',
        'LoadingOverlay',
    ]
except ImportError as e:
    print(f"Warning: Could not import enhanced components: {e}")
    __all__ = [
        'DateSelectionDialog',
        'create_header',
        'create_styled_button',
        'create_action_button',
        'create_labeled_entry',
        'create_section_frame',
    ]
