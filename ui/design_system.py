"""
Design System for Staff Allotment System
Contains all design tokens, constants, and style definitions for consistent UI
"""

import customtkinter as ctk

# ============================================================================
# COLOR PALETTE
# ============================================================================

COLORS = {
    # Primary Colors
    'primary_black': '#000000',
    'primary_white': '#FFFFFF',

    # Backgrounds
    'bg_main': '#FFFFFF',
    'bg_secondary': '#F5F5F5',
    'bg_header': '#000000',
    'bg_card': '#FFFFFF',

    # Text Colors
    'text_primary': '#000000',
    'text_secondary': '#4D4D4D',  # Improved contrast (7:1)
    'text_tertiary': '#666666',
    'text_inverse': '#FFFFFF',
    'text_placeholder': '#4D4D4D',  # Improved from #666666 for better contrast

    # Interactive States
    'border_default': '#000000',
    'border_focus': '#0066CC',  # Blue for focus states
    'hover_bg': '#F0F0F0',
    'active_bg': '#E0E0E0',
    'focus_ring': '#0066CC',

    # Status Colors
    'success': '#00B056',
    'success_hover': '#009048',
    'error': '#FF5555',
    'error_hover': '#FF3333',
    'warning': '#FFA500',
    'warning_hover': '#FF8C00',
    'info': '#0066CC',
    'info_hover': '#0052A3',

    # Disabled States
    'disabled_bg': '#E0E0E0',
    'disabled_text': '#999999',
    'disabled_border': '#CCCCCC',
}

# ============================================================================
# TYPOGRAPHY
# ============================================================================

TYPOGRAPHY = {
    'page_title': {
        'family': 'Arial',
        'size': 28,
        'weight': 'bold'
    },
    'section_title': {
        'family': 'Arial',
        'size': 18,
        'weight': 'bold'
    },
    'subsection_title': {
        'family': 'Arial',
        'size': 16,
        'weight': 'bold'
    },
    'label': {
        'family': 'Arial',
        'size': 14,
        'weight': 'bold'
    },
    'body': {
        'family': 'Arial',
        'size': 14,
        'weight': 'normal'
    },
    'small': {
        'family': 'Arial',
        'size': 12,
        'weight': 'normal'
    },
    'button': {
        'family': 'Arial',
        'size': 14,
        'weight': 'bold'
    },
}

# ============================================================================
# SPACING SYSTEM
# ============================================================================

SPACING = {
    'xs': 4,
    'sm': 8,
    'md': 16,
    'lg': 24,
    'xl': 32,
    'xxl': 40,
}

# ============================================================================
# BUTTON SIZES
# ============================================================================

BUTTON_SIZES = {
    'small': {
        'width': 120,
        'height': 36
    },
    'medium': {
        'width': 160,
        'height': 40
    },
    'large': {
        'width': 200,
        'height': 48
    },
    'xlarge': {
        'width': 250,
        'height': 56
    },
}

# ============================================================================
# BUTTON STYLES
# ============================================================================

BUTTON_STYLES = {
    'primary': {
        'fg_color': COLORS['primary_black'],
        'text_color': COLORS['primary_white'],
        'hover_color': '#333333',
        'border_color': COLORS['primary_black'],
        'border_width': 2,
        'corner_radius': 8,
    },
    'secondary': {
        'fg_color': COLORS['primary_white'],
        'text_color': COLORS['primary_black'],
        'hover_color': COLORS['hover_bg'],
        'border_color': COLORS['border_default'],
        'border_width': 2,
        'corner_radius': 8,
    },
    'danger': {
        'fg_color': COLORS['error'],
        'text_color': COLORS['primary_white'],
        'hover_color': COLORS['error_hover'],
        'border_color': COLORS['error'],
        'border_width': 2,
        'corner_radius': 8,
    },
    'success': {
        'fg_color': COLORS['success'],
        'text_color': COLORS['primary_white'],
        'hover_color': COLORS['success_hover'],
        'border_color': COLORS['success'],
        'border_width': 2,
        'corner_radius': 8,
    },
    'ghost': {
        'fg_color': 'transparent',
        'text_color': COLORS['text_primary'],
        'hover_color': COLORS['hover_bg'],
        'border_color': 'transparent',
        'border_width': 0,
        'corner_radius': 8,
    },
}

# ============================================================================
# INPUT STYLES
# ============================================================================

INPUT_STYLES = {
    'default': {
        'height': 40,
        'corner_radius': 8,
        'border_width': 2,
        'border_color': COLORS['border_default'],
        'fg_color': COLORS['bg_main'],
        'text_color': COLORS['text_primary'],
        'placeholder_text_color': COLORS['text_placeholder'],
    },
    'large': {
        'height': 48,
        'corner_radius': 8,
        'border_width': 2,
        'border_color': COLORS['border_default'],
        'fg_color': COLORS['bg_main'],
        'text_color': COLORS['text_primary'],
        'placeholder_text_color': COLORS['text_placeholder'],
    },
}

# ============================================================================
# CARD STYLES
# ============================================================================

CARD_STYLES = {
    'default': {
        'fg_color': COLORS['bg_card'],
        'corner_radius': 12,
        'border_width': 2,
        'border_color': COLORS['border_default'],
    },
    'elevated': {
        'fg_color': COLORS['bg_card'],
        'corner_radius': 12,
        'border_width': 1,
        'border_color': COLORS['border_default'],
    },
    'outlined': {
        'fg_color': 'transparent',
        'corner_radius': 12,
        'border_width': 2,
        'border_color': COLORS['border_default'],
    },
}

# ============================================================================
# LAYOUT CONSTANTS
# ============================================================================

LAYOUT = {
    'container_padding_x': 40,
    'container_padding_y': 30,
    'content_padding_x': 20,
    'content_padding_y': 20,
    'header_height': 100,
    'min_window_width': 1024,
    'min_window_height': 768,
}

# ============================================================================
# ANIMATION/TRANSITION SETTINGS
# ============================================================================

TRANSITIONS = {
    'fast': 150,  # ms
    'normal': 250,  # ms
    'slow': 400,  # ms
}

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_font(style_name: str) -> ctk.CTkFont:
    """
    Create a CTkFont object from typography style definition.

    Args:
        style_name: Key from TYPOGRAPHY dictionary

    Returns:
        CTkFont object with specified properties

    Example:
        >>> title_font = get_font('page_title')
    """
    if style_name not in TYPOGRAPHY:
        style_name = 'body'  # Default fallback

    style = TYPOGRAPHY[style_name]
    return ctk.CTkFont(
        family=style['family'],
        size=style['size'],
        weight=style['weight']
    )


def get_color(color_name: str, fallback: str = '#000000') -> str:
    """
    Get color value from COLORS dictionary with fallback.

    Args:
        color_name: Key from COLORS dictionary
        fallback: Fallback color if key doesn't exist

    Returns:
        Color hex string

    Example:
        >>> primary_color = get_color('primary_black')
    """
    return COLORS.get(color_name, fallback)


def get_button_style(style_name: str, size: str = 'medium') -> dict:
    """
    Get complete button configuration combining style and size.

    Args:
        style_name: Key from BUTTON_STYLES ('primary', 'secondary', etc.)
        size: Key from BUTTON_SIZES ('small', 'medium', 'large')

    Returns:
        Dictionary with all button properties

    Example:
        >>> btn_config = get_button_style('primary', 'large')
        >>> button = ctk.CTkButton(parent, **btn_config, text="Click Me")
    """
    if style_name not in BUTTON_STYLES:
        style_name = 'secondary'  # Default fallback
    if size not in BUTTON_SIZES:
        size = 'medium'  # Default fallback

    style = BUTTON_STYLES[style_name].copy()
    dimensions = BUTTON_SIZES[size]

    return {
        **style,
        **dimensions,
        'font': get_font('button'),
    }


def get_input_style(style_name: str = 'default') -> dict:
    """
    Get complete input field configuration.

    Args:
        style_name: Key from INPUT_STYLES

    Returns:
        Dictionary with all input properties

    Example:
        >>> entry_config = get_input_style()
        >>> entry = ctk.CTkEntry(parent, **entry_config)
    """
    if style_name not in INPUT_STYLES:
        style_name = 'default'

    return INPUT_STYLES[style_name].copy()


def get_card_style(style_name: str = 'default') -> dict:
    """
    Get complete card/frame configuration.

    Args:
        style_name: Key from CARD_STYLES

    Returns:
        Dictionary with all card properties

    Example:
        >>> card_config = get_card_style('elevated')
        >>> card = ctk.CTkFrame(parent, **card_config)
    """
    if style_name not in CARD_STYLES:
        style_name = 'default'

    return CARD_STYLES[style_name].copy()


def get_spacing(size: str) -> int:
    """
    Get spacing value from SPACING dictionary.

    Args:
        size: Key from SPACING ('xs', 'sm', 'md', 'lg', 'xl', 'xxl')

    Returns:
        Spacing value in pixels

    Example:
        >>> padding = get_spacing('md')  # Returns 16
    """
    return SPACING.get(size, SPACING['md'])  # Default to 'md'


# ============================================================================
# CONSTANTS EXPORT
# ============================================================================

__all__ = [
    'COLORS',
    'TYPOGRAPHY',
    'SPACING',
    'BUTTON_SIZES',
    'BUTTON_STYLES',
    'INPUT_STYLES',
    'CARD_STYLES',
    'LAYOUT',
    'TRANSITIONS',
    'get_font',
    'get_color',
    'get_button_style',
    'get_input_style',
    'get_card_style',
    'get_spacing',
]
