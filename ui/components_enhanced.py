"""
Enhanced UI Components - Part 2
Additional components using design system for Staff Allotment System
This file contains the new accessibility-focused components
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox
from typing import Optional, Callable, List
from ui.design_system import (
    COLORS, get_font, get_button_style, get_input_style,
    get_card_style, get_spacing, get_color
)


# ============================================================================
# ENHANCED FORM COMPONENTS
# ============================================================================

def create_styled_entry(
    parent: ctk.CTkFrame,
    placeholder: str = "",
    width: int = 300,
    required: bool = False,
    **kwargs
) -> ctk.CTkEntry:
    """
    Create an accessible form input with consistent styling and focus states.

    Args:
        parent: Parent widget
        placeholder: Placeholder text
        width: Entry width in pixels
        required: Whether the field is required
        **kwargs: Additional CTkEntry arguments

    Returns:
        Styled CTkEntry widget

    Example:
        >>> entry = create_styled_entry(frame, placeholder="Enter name", required=True)
    """
    input_style = get_input_style('default')

    entry = ctk.CTkEntry(
        parent,
        width=width,
        height=input_style['height'],
        corner_radius=input_style['corner_radius'],
        border_width=input_style['border_width'],
        border_color=input_style['border_color'],
        fg_color=input_style['fg_color'],
        text_color=input_style['text_color'],
        placeholder_text=placeholder,
        placeholder_text_color=input_style['placeholder_text_color'],
        font=get_font('body'),
        **kwargs
    )

    # Add focus event handlers for accessibility
    def on_focus_in(event):
        entry.configure(border_color=get_color('border_focus'))

    def on_focus_out(event):
        # Validate required field
        if required and not entry.get().strip():
            entry.configure(border_color=get_color('error'))
        else:
            entry.configure(border_color=get_color('border_default'))

    entry.bind("<FocusIn>", on_focus_in)
    entry.bind("<FocusOut>", on_focus_out)

    return entry


def create_form_label(
    parent: ctk.CTkFrame,
    text: str,
    required: bool = False,
    **kwargs
) -> ctk.CTkLabel:
    """
    Create a consistent form label with optional required indicator.

    Args:
        parent: Parent widget
        text: Label text
        required: Whether to show required indicator (*)
        **kwargs: Additional CTkLabel arguments

    Returns:
        Styled CTkLabel widget

    Example:
        >>> label = create_form_label(frame, "Name:", required=True)
    """
    label_text = f"{text} *" if required else text

    label = ctk.CTkLabel(
        parent,
        text=label_text,
        font=get_font('label'),
        text_color=get_color('text_primary'),
        **kwargs
    )

    return label


# ============================================================================
# CARD COMPONENTS
# ============================================================================

def create_section_card(
    parent: ctk.CTkFrame,
    title: Optional[str] = None,
    style: str = 'default',
    **kwargs
) -> ctk.CTkFrame:
    """
    Create an elevated content card with optional title.

    Args:
        parent: Parent widget
        title: Optional title for the card
        style: Card style ('default', 'elevated', 'outlined')
        **kwargs: Additional CTkFrame arguments

    Returns:
        Styled CTkFrame widget

    Example:
        >>> card = create_section_card(container, title="Statistics")
    """
    card_style = get_card_style(style)

    card = ctk.CTkFrame(
        parent,
        fg_color=card_style['fg_color'],
        corner_radius=card_style['corner_radius'],
        border_width=card_style['border_width'],
        border_color=card_style['border_color'],
        **kwargs
    )

    if title:
        title_label = ctk.CTkLabel(
            card,
            text=title,
            font=get_font('section_title'),
            text_color=get_color('text_primary')
        )
        title_label.pack(pady=(get_spacing('md'), get_spacing('sm')), padx=get_spacing('md'), anchor="w")

    return card


# ============================================================================
# FEEDBACK COMPONENTS
# ============================================================================

class InlineMessage(ctk.CTkFrame):
    """
    Inline message component for success/error/warning/info messages.
    Replaces some modal message boxes for better UX.
    """

    def __init__(
        self,
        parent: ctk.CTkFrame,
        message: str,
        message_type: str = "info",
        dismissible: bool = True,
        **kwargs
    ):
        """
        Initialize inline message.

        Args:
            parent: Parent widget
            message: Message text
            message_type: Type of message ('success', 'error', 'warning', 'info')
            dismissible: Whether message can be dismissed
        """
        super().__init__(parent, **kwargs)

        # Color mapping
        colors = {
            'success': (get_color('success'), get_color('primary_white')),
            'error': (get_color('error'), get_color('primary_white')),
            'warning': (get_color('warning'), get_color('primary_black')),
            'info': (get_color('info'), get_color('primary_white')),
        }

        bg_color, text_color = colors.get(message_type, colors['info'])

        self.configure(
            fg_color=bg_color,
            corner_radius=8,
            border_width=0
        )

        # Create message label
        msg_label = ctk.CTkLabel(
            self,
            text=message,
            font=get_font('body'),
            text_color=text_color,
            wraplength=500
        )
        msg_label.pack(side="left", padx=get_spacing('md'), pady=get_spacing('sm'))

        # Add dismiss button if dismissible
        if dismissible:
            dismiss_btn = ctk.CTkButton(
                self,
                text="✕",
                width=30,
                height=30,
                fg_color="transparent",
                hover_color=bg_color,
                text_color=text_color,
                font=get_font('body'),
                command=self.dismiss
            )
            dismiss_btn.pack(side="right", padx=get_spacing('sm'), pady=get_spacing('sm'))

    def dismiss(self):
        """Remove the message from display."""
        self.destroy()


class EmptyState(ctk.CTkFrame):
    """
    Empty state component to show helpful messages when lists/data are empty.
    """

    def __init__(
        self,
        parent: ctk.CTkFrame,
        title: str,
        message: str,
        action_text: Optional[str] = None,
        action_command: Optional[Callable] = None,
        **kwargs
    ):
        """
        Initialize empty state.

        Args:
            parent: Parent widget
            title: Title text
            message: Descriptive message
            action_text: Optional action button text
            action_command: Optional action button command
        """
        super().__init__(parent, fg_color="transparent", **kwargs)

        # Title
        title_label = ctk.CTkLabel(
            self,
            text=title,
            font=get_font('section_title'),
            text_color=get_color('text_primary')
        )
        title_label.pack(pady=(get_spacing('xl'), get_spacing('sm')))

        # Message
        message_label = ctk.CTkLabel(
            self,
            text=message,
            font=get_font('body'),
            text_color=get_color('text_secondary'),
            wraplength=400
        )
        message_label.pack(pady=get_spacing('sm'))

        # Optional action button
        if action_text and action_command:
            action_config = get_button_style('primary', 'medium')
            action_btn = ctk.CTkButton(
                self,
                text=action_text,
                command=action_command,
                **action_config
            )
            action_btn.pack(pady=get_spacing('lg'))


# ============================================================================
# PROGRESS & NAVIGATION COMPONENTS
# ============================================================================

class ProgressIndicator(ctk.CTkFrame):
    """
    Multi-step progress indicator showing current step in a workflow.
    """

    def __init__(
        self,
        parent: ctk.CTkFrame,
        steps: List[str],
        current_step: int = 0,
        **kwargs
    ):
        """
        Initialize progress indicator.

        Args:
            parent: Parent widget
            steps: List of step names
            current_step: Current step index (0-based)
        """
        super().__init__(parent, fg_color="transparent", **kwargs)

        self.steps = steps
        self.current_step = current_step

        # Create steps
        for i, step in enumerate(steps):
            step_frame = ctk.CTkFrame(self, fg_color="transparent")
            step_frame.pack(side="left", padx=get_spacing('sm'))

            # Step number/indicator
            is_completed = i < current_step
            is_current = i == current_step

            if is_completed:
                indicator_text = "✓"
                indicator_color = get_color('success')
            elif is_current:
                indicator_text = str(i + 1)
                indicator_color = get_color('primary_black')
            else:
                indicator_text = str(i + 1)
                indicator_color = get_color('text_tertiary')

            indicator = ctk.CTkLabel(
                step_frame,
                text=indicator_text,
                width=32,
                height=32,
                fg_color=indicator_color if is_current else "transparent",
                text_color=get_color('primary_white') if is_current else indicator_color,
                font=get_font('button'),
                corner_radius=16
            )
            indicator.pack()

            # Step label
            label = ctk.CTkLabel(
                step_frame,
                text=step,
                font=get_font('small'),
                text_color=get_color('text_primary') if is_current else get_color('text_secondary')
            )
            label.pack(pady=(get_spacing('xs'), 0))

            # Add connector line (except for last step)
            if i < len(steps) - 1:
                connector = ctk.CTkFrame(
                    self,
                    width=40,
                    height=2,
                    fg_color=get_color('primary_black') if i < current_step else get_color('text_tertiary')
                )
                connector.pack(side="left", padx=get_spacing('xs'))


class Breadcrumb(ctk.CTkFrame):
    """
    Breadcrumb navigation component showing current location.
    """

    def __init__(
        self,
        parent: ctk.CTkFrame,
        items: List[tuple[str, Optional[Callable]]],
        **kwargs
    ):
        """
        Initialize breadcrumb.

        Args:
            parent: Parent widget
            items: List of (label, command) tuples. command=None for current page
        """
        super().__init__(parent, fg_color="transparent", **kwargs)

        for i, (label, command) in enumerate(items):
            if i > 0:
                # Add separator
                separator = ctk.CTkLabel(
                    self,
                    text=">",
                    font=get_font('body'),
                    text_color=get_color('text_secondary')
                )
                separator.pack(side="left", padx=get_spacing('xs'))

            # Add breadcrumb item
            if command:  # Clickable
                item = ctk.CTkButton(
                    self,
                    text=label,
                    command=command,
                    fg_color="transparent",
                    hover_color=get_color('hover_bg'),
                    text_color=get_color('text_secondary'),
                    font=get_font('body'),
                    width=0,  # Auto width
                    height=24
                )
                item.pack(side="left")
            else:  # Current page (not clickable)
                item = ctk.CTkLabel(
                    self,
                    text=label,
                    font=ctk.CTkFont(family="Arial", size=14, weight="bold"),
                    text_color=get_color('text_primary')
                )
                item.pack(side="left")


# ============================================================================
# DIALOG COMPONENTS
# ============================================================================

class ConfirmationDialog(ctk.CTkToplevel):
    """
    Modal confirmation dialog for destructive actions.
    """

    def __init__(
        self,
        parent: ctk.CTk,
        title: str,
        message: str,
        confirm_text: str = "Confirm",
        cancel_text: str = "Cancel",
        danger: bool = False
    ):
        """
        Initialize confirmation dialog.

        Args:
            parent: Parent window
            title: Dialog title
            message: Confirmation message
            confirm_text: Text for confirm button
            cancel_text: Text for cancel button
            danger: Whether this is a dangerous action (uses red button)
        """
        super().__init__(parent)

        self.title(title)
        self.geometry("400x200")
        self.result = False

        # Center dialog
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - 200
        y = (self.winfo_screenheight() // 2) - 100
        self.geometry(f'+{x}+{y}')

        # Make modal
        self.transient(parent)
        self.grab_set()

        # Configure grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Title
        title_label = ctk.CTkLabel(
            self,
            text=title,
            font=get_font('section_title')
        )
        title_label.grid(row=0, column=0, pady=(get_spacing('lg'), get_spacing('sm')), padx=get_spacing('lg'), sticky="w")

        # Message
        message_label = ctk.CTkLabel(
            self,
            text=message,
            font=get_font('body'),
            text_color=get_color('text_secondary'),
            wraplength=350,
            justify="left"
        )
        message_label.grid(row=1, column=0, padx=get_spacing('lg'), sticky="nw")

        # Buttons
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.grid(row=2, column=0, pady=get_spacing('lg'), padx=get_spacing('lg'), sticky="ew")
        btn_frame.grid_columnconfigure((0, 1), weight=1)

        # Cancel button
        cancel_config = get_button_style('secondary', 'medium')
        cancel_btn = ctk.CTkButton(
            btn_frame,
            text=cancel_text,
            command=self.cancel,
            **cancel_config
        )
        cancel_btn.grid(row=0, column=0, padx=(0, get_spacing('sm')), sticky="ew")

        # Confirm button
        confirm_style = 'danger' if danger else 'primary'
        confirm_config = get_button_style(confirm_style, 'medium')
        confirm_btn = ctk.CTkButton(
            btn_frame,
            text=confirm_text,
            command=self.confirm,
            **confirm_config
        )
        confirm_btn.grid(row=0, column=1, padx=(get_spacing('sm'), 0), sticky="ew")

        # Keyboard bindings
        self.bind('<Return>', lambda e: self.confirm())
        self.bind('<Escape>', lambda e: self.cancel())

        # Focus confirm button
        confirm_btn.focus()

    def confirm(self):
        """Confirm action."""
        self.result = True
        self.destroy()

    def cancel(self):
        """Cancel action."""
        self.result = False
        self.destroy()


class LoadingOverlay(ctk.CTkFrame):
    """
    Loading overlay with spinner for async operations.
    """

    def __init__(
        self,
        parent: ctk.CTkFrame,
        message: str = "Loading...",
        **kwargs
    ):
        """
        Initialize loading overlay.

        Args:
            parent: Parent widget
            message: Loading message
        """
        super().__init__(
            parent,
            fg_color=("gray90", "gray10"),  # Semi-transparent
            corner_radius=0,
            **kwargs
        )

        # Center content
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        content_frame = ctk.CTkFrame(self, fg_color=get_color('bg_main'), corner_radius=12)
        content_frame.grid(row=0, column=0, padx=get_spacing('xxl'), pady=get_spacing('xxl'))

        # Loading message
        message_label = ctk.CTkLabel(
            content_frame,
            text=message,
            font=get_font('body')
        )
        message_label.pack(padx=get_spacing('xl'), pady=get_spacing('xl'))

        # Progress bar (indeterminate)
        progress = ctk.CTkProgressBar(content_frame, mode="indeterminate")
        progress.pack(padx=get_spacing('xl'), pady=(0, get_spacing('xl')), fill="x")
        progress.start()

        self.progress = progress

    def update_message(self, message: str):
        """Update loading message."""
        # Find message label and update
        for child in self.winfo_children():
            if isinstance(child, ctk.CTkFrame):
                for subchild in child.winfo_children():
                    if isinstance(subchild, ctk.CTkLabel):
                        subchild.configure(text=message)
                        break
                break

    def show(self):
        """Display the loading overlay on top of all other widgets."""
        self.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.lift()

    def hide(self):
        """Remove the loading overlay."""
        self.stop()

    def stop(self):
        """Stop and remove loading overlay."""
        self.progress.stop()
        self.destroy()


# ============================================================================
# EXPORTS
# ============================================================================

__all__ = [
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
