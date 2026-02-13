"""
Special roles pages for Staff Allotment System
Contains UI functions for managing Squad Members, Subject Experts, and Subject-Staff assignments
"""
import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox, ttk
import json
import os
import re
import traceback


def _natural_sort_key(s):
    """Sort key that orders strings with embedded numbers naturally (D1, D2, D10 not D1, D10, D2)."""
    return [int(c) if c.isdigit() else c.lower() for c in re.split(r'(\d+)', str(s))]


# Database file paths
DB_FILES = {
    'staff': 'data/staff.json',
    'classes': 'data/classes.json',
    'allotment': 'data/allotment.json',
    'settings': 'data/settings.json',
    'halls': 'data/halls.json',
    'subject_classes': 'data/subject_classes.json',
    'subject_handlers': 'data/subject_handlers.json'
}

# Import design system and enhanced components
try:
    from ui.design_system import get_font, get_button_style, get_spacing, get_color, get_input_style
    from ui.components import Breadcrumb, EmptyState, ConfirmationDialog, LoadingOverlay, create_form_label
    DESIGN_SYSTEM_AVAILABLE = True
except ImportError:
    DESIGN_SYSTEM_AVAILABLE = False
    print("Warning: design_system.py or components_enhanced.py not available, using fallback styles")


def show_squad_allotment(app):
    """
    Display the Squad Allotment UI — two-column layout with stats panel + card-style staff list.

    Left panel: live stats (selected count, total eligible, by-department breakdown).
    Right panel: searchable, scrollable staff cards with checkbox selection.
    """
    try:
        from ui.home_page import create_home_page
        from ui.components import create_header

        for widget in app.app.winfo_children():
            widget.destroy()

        # ── Outer container ──────────────────────────────────────────────
        main_container = ctk.CTkFrame(app.app, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=40, pady=30)

        # Breadcrumb
        if DESIGN_SYSTEM_AVAILABLE:
            Breadcrumb(main_container, [
                ("Home", lambda: create_home_page(app)),
                ("Squad Allotment", None)
            ]).pack(anchor="w", pady=(0, get_spacing('md')))

        create_header(main_container, "SQUAD ALLOTMENT", app.UI_THEME)

        # ── Load data ────────────────────────────────────────────────────
        try:
            with open(DB_FILES['staff'], 'r') as f:
                all_staff = json.load(f)
        except Exception:
            all_staff = []

        squad_staff = [s for s in all_staff if str(s.get('staff_role', '')).strip().lower() == "squad"]

        save_file = "data/squad_members.json"
        os.makedirs("data", exist_ok=True)
        if not os.path.exists(save_file):
            with open(save_file, 'w') as f:
                json.dump([], f)
        try:
            with open(save_file, 'r') as f:
                prev_raw = json.load(f)
        except Exception:
            prev_raw = []
        previously_selected = {
            item['staff_name'] if isinstance(item, dict) else str(item)
            for item in prev_raw
        }

        checkbox_vars = {}

        # ── Main content frame ───────────────────────────────────────────
        content_frame = ctk.CTkFrame(
            main_container,
            fg_color=get_color('bg_card') if DESIGN_SYSTEM_AVAILABLE else "#ffffff",
            corner_radius=15,
            border_width=2,
            border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000"
        )
        content_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # ── Empty state ──────────────────────────────────────────────────
        if not squad_staff:
            if DESIGN_SYSTEM_AVAILABLE:
                EmptyState(
                    content_frame,
                    title="No Squad Staff Found",
                    message="Staff members with 'Squad' role will appear here once staff data is uploaded."
                ).pack(expand=True, fill="both", padx=20, pady=40)
            else:
                ctk.CTkLabel(content_frame, text="No squad-eligible staff found",
                             font=ctk.CTkFont(size=16)).pack(expand=True, pady=40)

            btn_f = ctk.CTkFrame(main_container, fg_color="transparent")
            btn_f.pack(pady=20)
            back_style = get_button_style('secondary', 'medium') if DESIGN_SYSTEM_AVAILABLE else {}
            eb = ctk.CTkButton(btn_f, text="← Back", command=lambda: create_home_page(app), **back_style)
            eb.pack()
            eb.bind('<Return>', lambda e: create_home_page(app))
            eb.bind('<Escape>', lambda e: create_home_page(app))
            eb.focus_set()
            return

        # ── Two-column split ─────────────────────────────────────────────
        # Left stats panel (fixed width)
        stats_panel = ctk.CTkFrame(
            content_frame,
            fg_color=get_color('bg_main') if DESIGN_SYSTEM_AVAILABLE else "#ffffff",
            corner_radius=12,
            border_width=1,
            border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000",
            width=230
        )
        stats_panel.pack(side="left", fill="y", padx=(16, 8), pady=16)
        stats_panel.pack_propagate(False)

        # Right list panel
        right_panel = ctk.CTkFrame(content_frame, fg_color="transparent")
        right_panel.pack(side="left", fill="both", expand=True, padx=(8, 16), pady=16)

        # ── Stat card helper ─────────────────────────────────────────────
        def make_stat_card(parent, label_text):
            """Create a stat card; returns (number_label, card_frame)."""
            card = ctk.CTkFrame(
                parent,
                fg_color=get_color('bg_main') if DESIGN_SYSTEM_AVAILABLE else "#ffffff",
                corner_radius=10,
                border_width=1,
                border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000"
            )
            card.pack(fill="x", padx=10, pady=6)
            num_lbl = ctk.CTkLabel(
                card,
                text="0",
                font=ctk.CTkFont(family="Arial", size=36, weight="bold"),
                text_color=get_color('text_primary') if DESIGN_SYSTEM_AVAILABLE else "#000000"
            )
            num_lbl.pack(anchor="w", padx=14, pady=(12, 2))
            ctk.CTkLabel(
                card,
                text=label_text,
                font=get_font('small') if DESIGN_SYSTEM_AVAILABLE else ctk.CTkFont(family="Arial", size=11),
                text_color=get_color('text_secondary') if DESIGN_SYSTEM_AVAILABLE else "#666666"
            ).pack(anchor="w", padx=14, pady=(0, 10))
            return num_lbl

        # Stats panel title
        ctk.CTkLabel(
            stats_panel,
            text="OVERVIEW",
            font=get_font('label') if DESIGN_SYSTEM_AVAILABLE else ctk.CTkFont(family="Arial", size=12, weight="bold"),
            text_color=get_color('text_secondary') if DESIGN_SYSTEM_AVAILABLE else "#666666"
        ).pack(anchor="w", padx=14, pady=(14, 4))

        selected_num = make_stat_card(stats_panel, "selected")
        eligible_num = make_stat_card(stats_panel, "eligible total")
        eligible_num.configure(text=str(len(squad_staff)))

        # Dept breakdown card
        dept_card = ctk.CTkFrame(
            stats_panel,
            fg_color=get_color('bg_main') if DESIGN_SYSTEM_AVAILABLE else "#ffffff",
            corner_radius=10,
            border_width=1,
            border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000"
        )
        dept_card.pack(fill="both", expand=True, padx=10, pady=6)
        ctk.CTkLabel(
            dept_card,
            text="BY DEPARTMENT",
            font=get_font('small') if DESIGN_SYSTEM_AVAILABLE else ctk.CTkFont(family="Arial", size=11, weight="bold"),
            text_color=get_color('text_secondary') if DESIGN_SYSTEM_AVAILABLE else "#666666"
        ).pack(anchor="w", padx=12, pady=(10, 4))
        dept_scroll = ctk.CTkScrollableFrame(dept_card, fg_color="transparent", height=120)
        dept_scroll.pack(fill="both", expand=True, padx=4, pady=(0, 8))
        dept_labels = {}  # dept → CTkLabel

        def update_stats():
            """Refresh the stats panel from current checkbox state."""
            count = sum(1 for var in checkbox_vars.values() if var.get())
            selected_num.configure(text=str(count))

            # Dept breakdown for selected staff
            dept_counts = {}
            for staff in squad_staff:
                nm = staff.get('staff_name', '').strip()
                dept = staff.get('staff_dept', '').strip() or "Unknown"
                if checkbox_vars.get(nm, tk.BooleanVar(value=False)).get():
                    dept_counts[dept] = dept_counts.get(dept, 0) + 1

            # Rebuild dept labels
            for lbl in dept_labels.values():
                lbl.destroy()
            dept_labels.clear()
            for dept, cnt in sorted(dept_counts.items()):
                lbl = ctk.CTkLabel(
                    dept_scroll,
                    text=f"{dept}: {cnt}",
                    font=get_font('small') if DESIGN_SYSTEM_AVAILABLE else ctk.CTkFont(family="Arial", size=11),
                    text_color=get_color('text_primary') if DESIGN_SYSTEM_AVAILABLE else "#000000",
                    anchor="w"
                )
                lbl.pack(anchor="w", padx=8, pady=1)
                dept_labels[dept] = lbl

        # ── Right panel: search + controls + cards ───────────────────────
        # Search bar
        search_var = tk.StringVar()
        search_row = ctk.CTkFrame(right_panel, fg_color="transparent")
        search_row.pack(fill="x", pady=(0, 8))

        search_entry = ctk.CTkEntry(
            search_row,
            placeholder_text="Search by name or department...",
            textvariable=search_var,
            font=get_font('body') if DESIGN_SYSTEM_AVAILABLE else ctk.CTkFont(family="Arial", size=13),
            height=38,
            border_width=2,
            border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000",
            corner_radius=8
        )
        search_entry.pack(fill="x")
        search_entry.bind('<FocusIn>', lambda e: search_entry.configure(
            border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC"))
        search_entry.bind('<FocusOut>', lambda e: search_entry.configure(
            border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000"))
        search_entry.focus_set()

        # Select-all / Deselect-all row
        ctrl_row = ctk.CTkFrame(right_panel, fg_color="transparent")
        ctrl_row.pack(fill="x", pady=(0, 10))

        def select_all():
            for var in checkbox_vars.values():
                var.set(True)
            update_stats()
            render_cards(search_var.get())

        def deselect_all():
            for var in checkbox_vars.values():
                var.set(False)
            update_stats()
            render_cards(search_var.get())

        if DESIGN_SYSTEM_AVAILABLE:
            sec_style = get_button_style('secondary', 'small')
            sec_style['width'] = 110  # override width after getting style dict
        else:
            sec_style = {'fg_color': '#ffffff', 'text_color': '#000000', 'hover_color': '#f0f0f0',
                         'border_color': '#000000', 'border_width': 2, 'corner_radius': 8,
                         'height': 32, 'width': 110}
        ctk.CTkButton(ctrl_row, text="Select All", command=select_all, **sec_style).pack(side="left", padx=(0, 6))
        ctk.CTkButton(ctrl_row, text="Deselect All", command=deselect_all, **sec_style).pack(side="left")

        # Scrollable card list
        cards_frame = ctk.CTkScrollableFrame(right_panel, fg_color="transparent")
        cards_frame.pack(fill="both", expand=True)

        card_widgets = {}  # name → card CTkFrame

        def render_cards(filter_text=""):
            """Render staff cards, filtered by search text."""
            for child in cards_frame.winfo_children():
                child.destroy()
            card_widgets.clear()

            lower = filter_text.lower()
            visible = [
                s for s in sorted(squad_staff, key=lambda x: x.get('staff_name', '').lower())
                if not filter_text
                or lower in s.get('staff_name', '').lower()
                or lower in s.get('staff_dept', '').lower()
            ]

            if not visible:
                ctk.CTkLabel(
                    cards_frame,
                    text="No staff match your search.",
                    font=get_font('body') if DESIGN_SYSTEM_AVAILABLE else ctk.CTkFont(size=13),
                    text_color=get_color('text_secondary') if DESIGN_SYSTEM_AVAILABLE else "#666666"
                ).pack(pady=30)
                return

            for staff in visible:
                name = staff.get('staff_name', '').strip()
                dept = staff.get('staff_dept', '').strip()
                gender = staff.get('staff_gender', '').strip()

                if name not in checkbox_vars:
                    checkbox_vars[name] = tk.BooleanVar(value=name in previously_selected)

                var = checkbox_vars[name]
                is_checked = var.get()

                card = ctk.CTkFrame(
                    cards_frame,
                    fg_color="#F5F5F5" if is_checked else (get_color('bg_main') if DESIGN_SYSTEM_AVAILABLE else "#ffffff"),
                    corner_radius=10,
                    border_width=2 if is_checked else 1,
                    border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000"
                )
                card.pack(fill="x", pady=4)
                card_widgets[name] = card

                inner = ctk.CTkFrame(card, fg_color="transparent")
                inner.pack(fill="x", padx=12, pady=10)

                def make_toggle(n, v, c):
                    def toggle():
                        v.set(not v.get())
                        update_stats()
                        render_cards(search_var.get())
                    return toggle

                chk = ctk.CTkCheckBox(
                    inner, text="", variable=var,
                    command=make_toggle(name, var, card),
                    width=20
                )
                chk.pack(side="left", padx=(0, 12))

                info = ctk.CTkFrame(inner, fg_color="transparent")
                info.pack(side="left", fill="x", expand=True)

                ctk.CTkLabel(
                    info, text=name,
                    font=get_font('label') if DESIGN_SYSTEM_AVAILABLE else ctk.CTkFont(family="Arial", size=13, weight="bold"),
                    text_color=get_color('text_primary') if DESIGN_SYSTEM_AVAILABLE else "#000000",
                    anchor="w"
                ).pack(anchor="w")

                sub_text = dept
                if gender:
                    sub_text += f"  |  {gender}"
                ctk.CTkLabel(
                    info, text=sub_text,
                    font=get_font('small') if DESIGN_SYSTEM_AVAILABLE else ctk.CTkFont(family="Arial", size=11),
                    text_color=get_color('text_secondary') if DESIGN_SYSTEM_AVAILABLE else "#666666",
                    anchor="w"
                ).pack(anchor="w")

                # Make entire card clickable
                card.bind("<Button-1>", lambda e, n=name, v=var: (v.set(not v.get()), update_stats(), render_cards(search_var.get())))
                inner.bind("<Button-1>", lambda e, n=name, v=var: (v.set(not v.get()), update_stats(), render_cards(search_var.get())))

        render_cards()
        update_stats()

        search_var.trace_add("write", lambda *_: render_cards(search_var.get()))

        # ── Save logic ───────────────────────────────────────────────────
        def save_selection():
            selected = []
            for nm, var in checkbox_vars.items():
                if var.get():
                    dept = next((s.get('staff_dept', '') for s in squad_staff if s.get('staff_name', '').strip() == nm), '')
                    gender = next((s.get('staff_gender', '') for s in squad_staff if s.get('staff_name', '').strip() == nm), '')
                    selected.append({'staff_name': nm, 'staff_dept': dept, 'staff_gender': gender})

            if DESIGN_SYSTEM_AVAILABLE:
                def on_confirm():
                    try:
                        loading = LoadingOverlay(app.app, "Saving squad selections...")
                        loading.show()
                        app.app.update()
                        with open(save_file, 'w') as f:
                            json.dump(selected, f, indent=4)
                        loading.hide()
                        messagebox.showinfo("Success", f"Saved {len(selected)} squad member(s).")
                    except Exception as e:
                        loading.hide()
                        messagebox.showerror("Error", f"Failed to save: {str(e)}")

                dlg = ConfirmationDialog(app.app, title="Save Squad Selections",
                                        message=f"Save {len(selected)} squad member(s)?")
                app.app.wait_window(dlg)
                if dlg.result:
                    on_confirm()
            else:
                try:
                    with open(save_file, 'w') as f:
                        json.dump(selected, f, indent=4)
                    messagebox.showinfo("Success", f"Saved {len(selected)} squad member(s).")
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to save: {str(e)}")

        # ── Bottom action bar ────────────────────────────────────────────
        btn_bar = ctk.CTkFrame(main_container, fg_color="transparent")
        btn_bar.pack(fill="x", pady=(8, 0))

        back_style = get_button_style('secondary', 'medium') if DESIGN_SYSTEM_AVAILABLE else {
            'width': 160, 'height': 40, 'fg_color': '#ffffff', 'text_color': '#000000',
            'hover_color': '#f0f0f0', 'border_color': '#000000', 'border_width': 2,
            'corner_radius': 8, 'font': ctk.CTkFont(family="Arial", size=13, weight="bold")}
        save_style = get_button_style('success', 'medium') if DESIGN_SYSTEM_AVAILABLE else {
            'width': 200, 'height': 40, 'fg_color': '#00B056', 'text_color': '#ffffff',
            'hover_color': '#009448', 'border_color': '#00B056', 'border_width': 2,
            'corner_radius': 8, 'font': ctk.CTkFont(family="Arial", size=13, weight="bold")}

        clear_squad_style = {
            'width': 140, 'height': 40, 'fg_color': '#ffffff', 'text_color': '#cc0000',
            'hover_color': '#ffe5e5', 'border_color': '#cc0000', 'border_width': 2,
            'corner_radius': 8, 'font': ctk.CTkFont(family="Arial", size=13, weight="bold")
        }

        def clear_squad():
            try:
                with open(save_file, 'w') as _f:
                    json.dump([], _f)
                for _var in checkbox_vars.values():
                    _var.set(False)
                update_stats()
                render_cards(search_var.get())
                messagebox.showinfo("Cleared", "Squad member selections have been cleared.")
            except Exception as _e:
                messagebox.showerror("Error", f"Failed to clear: {_e}")

        ctk.CTkButton(btn_bar, text="← Back", command=lambda: create_home_page(app), **back_style).pack(side="left", padx=(0, 10))
        ctk.CTkButton(btn_bar, text="Clear All", command=clear_squad, **clear_squad_style).pack(side="left")
        ctk.CTkButton(btn_bar, text="Save Squad Selection", command=save_selection, **save_style).pack(side="right")

    except Exception as e:
        print(f"Error in show_squad_allotment: {str(e)}")
        print(f"Details: {traceback.format_exc()}")
        messagebox.showerror("Error", f"Error displaying squad allotment page: {str(e)}")


def show_subject_experts(app):
    """
    Display the Subject Experts selection UI matching squad page styling.

    This function creates a page where users can select staff members who have the 'subexp'
    (subject expert) role. The page includes:
    - A searchable list of all subject expert-eligible staff
    - Checkboxes for selecting/deselecting staff members
    - Previous selections are loaded and pre-checked
    - Save functionality to persist selections to data/subject_experts.json

    Args:
        app: ExamDutyApp instance containing UI theme and navigation methods
    """
    try:
        # Clear widgets
        for widget in app.app.winfo_children():
            widget.destroy()

        main_container = ctk.CTkFrame(app.app, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=40, pady=30)

        # Add breadcrumb navigation
        if DESIGN_SYSTEM_AVAILABLE:
            from ui.home_page import create_home_page
            breadcrumb_items = [
                ("Home", lambda: create_home_page(app)),
                ("Subject Experts", None)
            ]
            Breadcrumb(main_container, breadcrumb_items).pack(anchor="w", pady=(0, get_spacing('md')))

        # Header
        from ui.components import create_header
        create_header(main_container, "SUBJECT EXPERTS", app.UI_THEME)

        # Content frame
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
                fg_color=app.UI_THEME['content_bg'],
                corner_radius=15,
                border_width=2,
                border_color=app.UI_THEME['button_border']
            )
        content_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # Search bar
        search_var = tk.StringVar()
        if DESIGN_SYSTEM_AVAILABLE:
            search_style = get_input_style()
            search_entry = ctk.CTkEntry(
                content_frame,
                placeholder_text="Search staff by name or department...",
                textvariable=search_var,
                font=get_font('body'),
                **search_style
            )
        else:
            search_entry = ctk.CTkEntry(
                content_frame,
                placeholder_text="Search staff...",
                textvariable=search_var,
                font=ctk.CTkFont(family=app.BUTTON_FONT['family'], size=app.BUTTON_FONT['size'], weight=app.BUTTON_FONT['weight']),
                height=40
            )
        search_entry.pack(pady=(20, 10), padx=20, fill="x")

        # Add focus handlers for search entry
        def on_experts_search_focus_in(event):
            search_entry.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")

        def on_experts_search_focus_out(event):
            search_entry.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000")

        search_entry.bind('<FocusIn>', on_experts_search_focus_in)
        search_entry.bind('<FocusOut>', on_experts_search_focus_out)

        # Set initial focus
        search_entry.focus_set()

        # Load staff data
        try:
            with open(DB_FILES['staff'], 'r') as f:
                staff_list = json.load(f)
        except Exception:
            staff_list = []

        experts = [s for s in staff_list if str(s.get('staff_role', '')).strip().lower() == "subexp"]

        # Show empty state if no subject experts available
        if not experts:
            if DESIGN_SYSTEM_AVAILABLE:
                EmptyState(
                    content_frame,
                    title="No Subject Experts Found",
                    message="Staff members with 'SubExp' role will appear here once staff data is uploaded."
                ).pack(expand=True, fill="both", padx=20, pady=40)
            else:
                ctk.CTkLabel(
                    content_frame,
                    text="No subject expert staff found",
                    font=ctk.CTkFont(size=16)
                ).pack(expand=True, pady=40)

            # Back button
            btn_frame = ctk.CTkFrame(main_container, fg_color="transparent")
            btn_frame.pack(pady=20)
            from ui.home_page import create_home_page
            back_btn_style = get_button_style('secondary') if DESIGN_SYSTEM_AVAILABLE else app.BUTTON_STYLE
            empty_exp_back_btn = ctk.CTkButton(btn_frame, text="← Back", command=lambda: create_home_page(app), **back_btn_style)
            empty_exp_back_btn.pack()

            # Add keyboard navigation for empty-state back button
            def on_empty_exp_back_fi(event):
                empty_exp_back_btn.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")
            def on_empty_exp_back_fo(event):
                empty_exp_back_btn.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000")
            def on_empty_exp_back_act(event):
                create_home_page(app)
            empty_exp_back_btn.bind('<FocusIn>', on_empty_exp_back_fi)
            empty_exp_back_btn.bind('<FocusOut>', on_empty_exp_back_fo)
            empty_exp_back_btn.bind('<Return>', on_empty_exp_back_act)
            empty_exp_back_btn.bind('<space>', on_empty_exp_back_act)
            empty_exp_back_btn.bind('<Escape>', on_empty_exp_back_act)
            empty_exp_back_btn.focus_set()
            return

        # Scrollable list frame
        list_frame = ctk.CTkScrollableFrame(content_frame, fg_color="transparent")
        list_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        # Prep save file and previously selected
        os.makedirs("data", exist_ok=True)
        save_file = "data/subject_experts.json"
        if not os.path.exists(save_file):
            with open(save_file, 'w') as f:
                json.dump([], f)
        try:
            with open(save_file, 'r') as f:
                prev_raw = json.load(f)
        except Exception:
            prev_raw = []
        previously_selected = {item['staff_name'] if isinstance(item, dict) else str(item) for item in prev_raw}

        checkbox_vars = {}

        # Selection counter label
        counter_text = tk.StringVar(value=f"{len(previously_selected)} staff member(s) selected")
        if DESIGN_SYSTEM_AVAILABLE:
            counter_label = ctk.CTkLabel(
                content_frame,
                textvariable=counter_text,
                font=get_font('body'),
                text_color=get_color('text_secondary')
            )
        else:
            counter_label = ctk.CTkLabel(
                content_frame,
                textvariable=counter_text,
                font=ctk.CTkFont(size=14)
            )
        counter_label.pack(pady=(10, 5), padx=20)

        def update_counter():
            """Update the selection counter."""
            count = sum(1 for var in checkbox_vars.values() if var.get())
            counter_text.set(f"{count} staff member(s) selected")

        def render_list(filter_text=""):
            """Populate the scrollable list based on filter text."""
            for child in list_frame.winfo_children():
                child.destroy()

            # Table headers
            if DESIGN_SYSTEM_AVAILABLE:
                header_font = get_font('label')
                header_color = get_color('text_primary')
            else:
                header_font = ctk.CTkFont(family="Arial", size=14, weight="bold")
                header_color = app.UI_THEME['button_fg']

            header_kwargs = {"font": header_font, "text_color": header_color, "anchor": "w"}
            ctk.CTkLabel(list_frame, text="Select", **header_kwargs).grid(row=0, column=0, padx=(10, 10), pady=(0, 6), sticky="w")
            ctk.CTkLabel(list_frame, text="Name", **header_kwargs).grid(row=0, column=1, padx=(0, 10), pady=(0, 6), sticky="w")
            ctk.CTkLabel(list_frame, text="Department", **header_kwargs).grid(row=0, column=2, pady=(0, 6), sticky="w")

            list_frame.grid_columnconfigure(1, weight=1)
            list_frame.grid_columnconfigure(2, weight=1)

            lower = filter_text.lower()
            row_index = 1

            if DESIGN_SYSTEM_AVAILABLE:
                body_font = get_font('body')
                body_color = get_color('text_primary')
            else:
                body_font = ctk.CTkFont(family="Arial", size=14)
                body_color = app.UI_THEME['button_fg']

            for staff in sorted(experts, key=lambda s: s.get('staff_name', '').lower()):
                name = staff.get('staff_name', '').strip()
                dept = staff.get('staff_dept', '').strip()
                if filter_text and (lower not in name.lower() and lower not in dept.lower()):
                    continue
                if name not in checkbox_vars:
                    checkbox_vars[name] = tk.BooleanVar(value=name in previously_selected)
                chk = ctk.CTkCheckBox(list_frame, text="", variable=checkbox_vars[name], command=update_counter)
                chk.grid(row=row_index, column=0, padx=(10, 10), pady=4, sticky="w")

                # Add focus handlers for subject expert checkbox
                def make_exp_chk_handlers(cb):
                    def on_focus_in(event):
                        cb.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")
                    def on_focus_out(event):
                        cb.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000")
                    return on_focus_in, on_focus_out

                exp_fi, exp_fo = make_exp_chk_handlers(chk)
                chk.bind('<FocusIn>', exp_fi)
                chk.bind('<FocusOut>', exp_fo)

                ctk.CTkLabel(list_frame, text=name, font=body_font, text_color=body_color, anchor="w").grid(row=row_index, column=1, padx=(0, 10), sticky="w")
                ctk.CTkLabel(list_frame, text=dept, font=body_font, text_color=body_color, anchor="w").grid(row=row_index, column=2, sticky="w")
                row_index += 1

        render_list()
        search_var.trace_add("write", lambda *_: render_list(search_var.get()))

        # Buttons
        btn_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        btn_frame.pack(pady=20)

        def select_all_toggle():
            """Toggle select all/deselect all."""
            all_selected = all(var.get() for var in checkbox_vars.values())
            for var in checkbox_vars.values():
                var.set(not all_selected)
            update_counter()
            render_list(search_var.get())

        def save_selection():
            """Save selected subject experts to file."""
            sel = []
            for name, var in checkbox_vars.items():
                if var.get():
                    dept = next((s.get('staff_dept', '') for s in experts if s.get('staff_name', '').strip() == name), '')
                    gender = next((s.get('staff_gender', '') for s in experts if s.get('staff_name', '').strip() == name), '')
                    sel.append({'staff_name': name, 'staff_dept': dept, 'staff_gender': gender})

            # Show confirmation dialog
            if DESIGN_SYSTEM_AVAILABLE:
                def on_confirm():
                    try:
                        loading = LoadingOverlay(app.app, "Saving subject expert selections...")
                        loading.show()
                        app.app.update()

                        with open(save_file, 'w') as f:
                            json.dump(sel, f, indent=4)

                        loading.hide()
                        messagebox.showinfo("Success", f"Subject Expert selections saved successfully!\n{len(sel)} expert(s) selected.")
                    except Exception as e:
                        loading.hide()
                        messagebox.showerror("Error", f"Failed to save selections: {str(e)}")

                dialog = ConfirmationDialog(
                    app.app,
                    title="Save Subject Expert Selections",
                    message=f"Save {len(sel)} subject expert(s)?"
                )
                app.app.wait_window(dialog)
                if dialog.result:
                    on_confirm()
            else:
                try:
                    with open(save_file, 'w') as f:
                        json.dump(sel, f, indent=4)
                    messagebox.showinfo("Success", "Subject Expert selections saved successfully!")
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to save selections: {str(e)}")

        # Select All/Deselect All button
        if DESIGN_SYSTEM_AVAILABLE:
            select_all_btn = ctk.CTkButton(btn_frame, text="Select All / Deselect All", command=select_all_toggle, **get_button_style('secondary', 'medium'))
        else:
            select_all_btn = ctk.CTkButton(btn_frame, text="Select All", command=select_all_toggle, **app.BUTTON_STYLE)
        select_all_btn.pack(side="left", padx=10)

        # Add keyboard navigation for select all button
        def on_exp_select_all_focus_in(event):
            select_all_btn.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")

        def on_exp_select_all_focus_out(event):
            select_all_btn.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000")

        def on_exp_select_all_activate(event):
            select_all_toggle()

        select_all_btn.bind('<FocusIn>', on_exp_select_all_focus_in)
        select_all_btn.bind('<FocusOut>', on_exp_select_all_focus_out)
        select_all_btn.bind('<Return>', on_exp_select_all_activate)
        select_all_btn.bind('<space>', on_exp_select_all_activate)

        # Save button
        if DESIGN_SYSTEM_AVAILABLE:
            save_btn = ctk.CTkButton(btn_frame, text="Save", command=save_selection, **get_button_style('success', 'medium'))
        else:
            save_btn = ctk.CTkButton(btn_frame, text="Save", command=save_selection, **app.BUTTON_STYLE)
        save_btn.pack(side="left", padx=10)

        # Add keyboard navigation for save button
        def on_exp_save_focus_in(event):
            save_btn.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")

        def on_exp_save_focus_out(event):
            save_btn.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000")

        def on_exp_save_activate(event):
            save_selection()

        save_btn.bind('<FocusIn>', on_exp_save_focus_in)
        save_btn.bind('<FocusOut>', on_exp_save_focus_out)
        save_btn.bind('<Return>', on_exp_save_activate)
        save_btn.bind('<space>', on_exp_save_activate)

        # Clear Subject Experts button
        def clear_subject_experts():
            try:
                with open(save_file, 'w') as _f:
                    json.dump([], _f)
                for _var in checkbox_vars.values():
                    _var.set(False)
                update_counter()
                render_list(search_var.get())
                messagebox.showinfo("Cleared", "Subject expert selections have been cleared.")
            except Exception as _e:
                messagebox.showerror("Error", f"Failed to clear: {_e}")

        clear_sh_style = {
            'width': 160, 'height': 40, 'fg_color': '#ffffff', 'text_color': '#cc0000',
            'hover_color': '#ffe5e5', 'border_color': '#cc0000', 'border_width': 2,
            'corner_radius': 8, 'font': ctk.CTkFont(family="Arial", size=13, weight="bold")
        }
        clear_sh_btn = ctk.CTkButton(btn_frame, text="Clear All",
                                     command=clear_subject_experts, **clear_sh_style)
        clear_sh_btn.pack(side="left", padx=10)

        # Back button
        from ui.home_page import create_home_page
        if DESIGN_SYSTEM_AVAILABLE:
            back_btn = ctk.CTkButton(btn_frame, text="← Back", command=lambda: create_home_page(app), **get_button_style('secondary', 'medium'))
        else:
            back_btn = ctk.CTkButton(btn_frame, text="← Back", command=lambda: create_home_page(app), **app.BUTTON_STYLE)
        back_btn.pack(side="left", padx=10)

        # Add keyboard navigation for back button
        def on_exp_back_focus_in(event):
            back_btn.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")

        def on_exp_back_focus_out(event):
            back_btn.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else "#000000")

        def on_exp_back_activate(event):
            create_home_page(app)

        back_btn.bind('<FocusIn>', on_exp_back_focus_in)
        back_btn.bind('<FocusOut>', on_exp_back_focus_out)
        back_btn.bind('<Return>', on_exp_back_activate)
        back_btn.bind('<space>', on_exp_back_activate)
        back_btn.bind('<Escape>', on_exp_back_activate)

    except Exception as e:
        print(f"Error in show_subject_experts: {str(e)}")
        print(f"Details: {traceback.format_exc()}")
        messagebox.showerror("Error", f"Error displaying subject experts page: {str(e)}")


def _show_role_page(app, role_key, title, save_file):
    """
    Internal generic method to display role selection page with Treeview table.

    This is a reusable function for displaying staff selection pages based on role.
    It provides a consistent UI with:
    - Search functionality to filter staff
    - Treeview table showing staff name and department
    - Double-click to toggle selection
    - Visual feedback for selected items
    - Save functionality to persist selections

    Args:
        app: ExamDutyApp instance
        role_key (str): The role identifier to filter staff (e.g., 'squad', 'subexp')
        title (str): Page title to display in header
        save_file (str): Path to JSON file where selections will be saved
    """
    try:
        # Ensure data directory exists
        os.makedirs("data", exist_ok=True)
        if not os.path.exists(save_file):
            with open(save_file, 'w') as f:
                json.dump([], f)

        # Load previously saved selections
        try:
            with open(save_file, 'r') as f:
                raw_prev = json.load(f)
                # Support older format (list of strings) and new format (list of dicts)
                previously_selected = {
                    item['staff_name'] if isinstance(item, dict) else str(item)
                    for item in raw_prev
                }
        except Exception:
            previously_selected = set()

        # Clear UI
        for widget in app.app.winfo_children():
            widget.destroy()

        main_container = ctk.CTkFrame(app.app, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=40, pady=30)

        # Header
        from ui.components import create_header
        create_header(main_container, title)

        # Load staff data
        try:
            with open(DB_FILES['staff'], 'r') as f:
                staff_list = json.load(f)
        except Exception:
            staff_list = []

        # Filter staff by role
        role_filtered = [s for s in staff_list if str(s.get('staff_role', '')).strip().lower() == role_key.lower()]

        if not role_filtered:
            ctk.CTkLabel(main_container, text="No staff found for the selected category.", font=ctk.CTkFont(size=16)).pack(pady=20)
            from ui.home_page import create_home_page
            back_btn = ctk.CTkButton(main_container, text="← Back", command=lambda: create_home_page(app))
            back_btn.pack(pady=10)
            return

        # --------------------------------------------------
        # Centre content frame
        # --------------------------------------------------
        content_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        content_frame.pack(fill="both", expand=True)
        content_frame.grid_rowconfigure(1, weight=1)
        content_frame.grid_columnconfigure(0, weight=1)

        # --------------------------------------------------
        # Search box
        # --------------------------------------------------
        search_var = tk.StringVar()
        search_entry = ctk.CTkEntry(content_frame, placeholder_text="Search staff...", textvariable=search_var,
                                    font=ctk.CTkFont(family="Arial", size=14))
        search_entry.grid(row=0, column=0, pady=(10, 5), padx=20, sticky="ew")

        # --------------------------------------------------
        # Table (Treeview) with scrollbar
        # --------------------------------------------------
        table_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        table_frame.grid(row=1, column=0, sticky="nsew", pady=10)

        # Configure Treeview style
        tv_style = ttk.Style()
        tv_style.configure("Role.Treeview", font=("Arial", 12), rowheight=28, background="#F9F9F9", fieldbackground="#F9F9F9")
        tv_style.configure("Role.Treeview.Heading", font=("Arial", 14, "bold"), foreground="#ffffff", background=app.UI_THEME['header_bg'])
        tv_style.map("Role.Treeview", background=[('selected', '#cce5ff')])

        columns = ("name", "dept")
        tree = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="none", style="Role.Treeview")
        tree.heading("name", text="Staff Name", anchor="center")
        tree.heading("dept", text="Department", anchor="center")
        tree.column("name", width=250, anchor="center")
        tree.column("dept", width=200, anchor="center")

        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=vsb.set)
        tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")

        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        # Map of staff name -> BooleanVar to track selection
        checkbox_vars = {}

        def _ensure_var(name):
            """Ensure checkbox variable exists for given staff name."""
            if name not in checkbox_vars:
                checkbox_vars[name] = tk.BooleanVar(value=name in previously_selected)
            return checkbox_vars[name]

        def populate_tree(filter_text=""):
            """Populate the treeview based on filter text."""
            tree.delete(*tree.get_children())
            lower_filter = filter_text.lower()
            for staff in sorted(role_filtered, key=lambda s: s.get('staff_name', '').lower()):
                name = staff.get('staff_name', '').strip()
                dept = staff.get('staff_dept', '').strip()
                if lower_filter and lower_filter not in name.lower() and lower_filter not in dept.lower():
                    continue
                tree.insert("", "end", iid=name, values=(name, dept))
                # Restore visual selection state
                if _ensure_var(name).get():
                    tree.item(name, tags=("selected",))
            tree.tag_configure("selected", background="#cce5ff")

        populate_tree()

        # Filter on typing
        def on_search(*args):
            populate_tree(search_var.get())
        search_var.trace_add("write", lambda *args: on_search())

        # Toggle selection on double-click
        def toggle_select(event):
            """Handle double-click to toggle staff selection."""
            item = tree.identify_row(event.y)
            if not item:
                return
            var = _ensure_var(item)
            var.set(not var.get())
            # Update row background for visual feedback
            if var.get():
                tree.item(item, tags=("selected",))
            else:
                tree.item(item, tags=())
        tree.bind("<Double-1>", toggle_select)

        # Save and back buttons
        btn_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        btn_frame.pack(pady=20)

        def save_selection():
            """Save selected staff to file."""
            # Build list with both name and department
            selected = []
            for name, var in checkbox_vars.items():
                if var.get():
                    # Find department from staff_list
                    dept = next((s.get('staff_dept', '') for s in staff_list if s.get('staff_name', '').strip() == name), '')
                    gender = next((s.get('staff_gender', '') for s in staff_list if s.get('staff_name', '').strip() == name), '')
                    selected.append({'staff_name': name, 'staff_dept': dept, 'staff_gender': gender})
            try:
                with open(save_file, 'w') as f:
                    json.dump(selected, f, indent=4)
                messagebox.showinfo("Success", "Selections saved successfully!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save selections: {str(e)}")

        save_btn = ctk.CTkButton(btn_frame, text="Save", command=save_selection,
                                 fg_color=app.UI_THEME['button_bg'],
                                 text_color=app.UI_THEME['button_fg'],
                                 hover_color=app.UI_THEME['button_hover'],
                                 width=150, height=40)
        save_btn.pack(side="left", padx=10)

        # Add keyboard navigation for save button
        def on_role_save_focus_in(event):
            save_btn.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")

        def on_role_save_focus_out(event):
            save_btn.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else app.UI_THEME['button_border'])

        def on_role_save_activate(event):
            save_selection()

        save_btn.bind('<FocusIn>', on_role_save_focus_in)
        save_btn.bind('<FocusOut>', on_role_save_focus_out)
        save_btn.bind('<Return>', on_role_save_activate)
        save_btn.bind('<space>', on_role_save_activate)

        from ui.home_page import create_home_page
        back_btn = ctk.CTkButton(btn_frame, text="← Back", command=lambda: create_home_page(app),
                                 fg_color=app.UI_THEME['button_bg'],
                                 text_color=app.UI_THEME['button_fg'],
                                 hover_color=app.UI_THEME['button_hover'],
                                 width=150, height=40)
        back_btn.pack(side="left", padx=10)

        # Add keyboard navigation for back button
        def on_role_back_focus_in(event):
            back_btn.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")

        def on_role_back_focus_out(event):
            back_btn.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else app.UI_THEME['button_border'])

        def on_role_back_activate(event):
            create_home_page(app)

        back_btn.bind('<FocusIn>', on_role_back_focus_in)
        back_btn.bind('<FocusOut>', on_role_back_focus_out)
        back_btn.bind('<Return>', on_role_back_activate)
        back_btn.bind('<space>', on_role_back_activate)
        back_btn.bind('<Escape>', on_role_back_activate)

    except Exception as e:
        print(f"Error in _show_role_page: {str(e)}")
        print(f"Details: {traceback.format_exc()}")
        messagebox.showerror("Error", f"Error displaying role page: {str(e)}")


def show_subject_class_selection(app):
    """
    Step 1: Select classes/halls for each subject code and save to subject_classes.json.

    This function creates a page where users can map subject codes to specific examination halls/classes.
    For each unique subject code found in staff data:
    - Displays checkboxes for all configured classes
    - Allows multi-selection of classes per subject
    - Loads and displays previously saved mappings
    - Validates that classes have been configured before proceeding

    The mapping is saved to data/subject_classes.json as:
    {
        "SUBJECT_CODE": ["Class1", "Class2", ...],
        ...
    }

    Args:
        app: ExamDutyApp instance
    """
    try:
        # Validate we have class selections
        selected_classes = [name for name, var in getattr(app, 'class_vars', {}).items() if var.get()]
        if not selected_classes:
            messagebox.showerror("Error", "No classes selected. Please configure classes first.")
            from ui.home_page import create_home_page
            create_home_page(app)
            return

        # Prepare variables
        app.subject_class_vars = {}
        subject_codes = _extract_unique_subject_codes(app)
        if not subject_codes:
            messagebox.showwarning("No Subjects", "No subject codes found in staff data. You can still proceed.")

        # Load existing mapping if any
        try:
            with open(DB_FILES['subject_classes'], 'r') as f:
                existing_map = json.load(f)
                if not isinstance(existing_map, dict):
                    existing_map = {}
        except Exception:
            existing_map = {}

        # Clear window
        for w in app.app.winfo_children():
            w.destroy()

        # Container and header
        main_container = ctk.CTkFrame(app.app, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=40, pady=30)

        # Add breadcrumb navigation
        if DESIGN_SYSTEM_AVAILABLE:
            from ui.home_page import create_home_page
            breadcrumb_items = [
                ("Home", lambda: create_home_page(app)),
                ("Generate Allotment", None),
                ("Configure Classes", None),
                ("Subject-Class Selection", None)
            ]
            Breadcrumb(main_container, breadcrumb_items).pack(anchor="w", pady=(0, get_spacing('md')))

        from ui.components import create_header
        create_header(main_container, "SUBJECT – CLASS SELECTION", app.UI_THEME)

        if DESIGN_SYSTEM_AVAILABLE:
            content = ctk.CTkFrame(main_container, fg_color=get_color('bg_card'), corner_radius=15,
                                   border_width=2, border_color=get_color('border_default'))
        else:
            content = ctk.CTkFrame(main_container, fg_color=app.UI_THEME['content_bg'], corner_radius=15,
                                   border_width=2, border_color=app.UI_THEME['button_border'])
        content.pack(fill="both", expand=True, padx=20, pady=10)

        scroll = ctk.CTkScrollableFrame(content, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=20, pady=20)

        # Build per-subject blocks
        for idx, sub in enumerate(subject_codes or ['(No Subjects Detected)']):
            if DESIGN_SYSTEM_AVAILABLE:
                frame = ctk.CTkFrame(scroll, fg_color=get_color('bg_card'), corner_radius=8,
                                     border_width=1, border_color=get_color('border_default'))
            else:
                frame = ctk.CTkFrame(scroll, fg_color=app.UI_THEME['content_bg'], corner_radius=8,
                                     border_width=1, border_color=app.UI_THEME['button_border'])
            frame.pack(fill="x", pady=6)

            if DESIGN_SYSTEM_AVAILABLE:
                title = ctk.CTkLabel(frame, text=f"Subject: {sub}",
                                     font=get_font('subsection_title'),
                                     text_color=get_color('text_primary'))
            else:
                title = ctk.CTkLabel(frame, text=f"Subject: {sub}",
                                     font=ctk.CTkFont(family="Arial", size=14, weight="bold"),
                                     text_color=app.UI_THEME['button_fg'])
            title.pack(anchor="w", padx=12, pady=(10, 4))

            # Classes grid
            grid = ctk.CTkFrame(frame, fg_color="transparent")
            grid.pack(fill="x", padx=12, pady=(0, 12))
            grid.grid_columnconfigure((0, 1, 2), weight=1)

            app.subject_class_vars[sub] = {}
            preset = set(existing_map.get(sub, []))
            for i, cls in enumerate(sorted(selected_classes, key=_natural_sort_key)):
                row, col = divmod(i, 3)
                if DESIGN_SYSTEM_AVAILABLE:
                    holder = ctk.CTkFrame(grid, fg_color=get_color('bg_card'))
                else:
                    holder = ctk.CTkFrame(grid, fg_color=app.UI_THEME['content_bg'])
                holder.grid(row=row, column=col, padx=4, pady=4, sticky="ew")
                var = tk.BooleanVar(value=(cls in preset))
                if DESIGN_SYSTEM_AVAILABLE:
                    cb = ctk.CTkCheckBox(holder, text=cls, variable=var,
                                         font=get_font('body'),
                                         text_color=get_color('text_primary'),
                                         fg_color=get_color('primary_black'), hover_color="#333333",
                                         border_color=get_color('border_default'), border_width=2,
                                         checkmark_color=get_color('primary_white'))
                else:
                    cb = ctk.CTkCheckBox(holder, text=cls, variable=var,
                                         font=ctk.CTkFont(family="Arial", size=12),
                                         text_color=app.UI_THEME['button_fg'],
                                         fg_color="#000000", hover_color="#333333",
                                         border_color=app.UI_THEME['button_border'], border_width=2,
                                         checkmark_color="#ffffff")
                cb.pack(anchor="w", padx=6, pady=4)
                app.subject_class_vars[sub][cls] = var

                # Add focus handlers for subject-class checkbox
                def make_subj_cls_cb_handlers(checkbox):
                    def on_focus_in(event):
                        checkbox.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")
                    def on_focus_out(event):
                        checkbox.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else app.UI_THEME['button_border'])
                    return on_focus_in, on_focus_out

                cb_fi, cb_fo = make_subj_cls_cb_handlers(cb)
                cb.bind('<FocusIn>', cb_fi)
                cb.bind('<FocusOut>', cb_fo)

        # Buttons
        btn_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=(8, 0))
        btn_frame.grid_columnconfigure((0, 1, 2), weight=1)

        def _next_from_subject_classes():
            save_subject_classes(app)
            # If nothing was mapped to any subject, skip handler assignment entirely
            has_any = any(
                any(v.get() for v in vars_dict.values())
                for vars_dict in getattr(app, 'subject_class_vars', {}).values()
            )
            if has_any:
                show_subject_staff_assignment(app)
            else:
                # No classes selected for any subject — clear any stale handler data
                try:
                    with open(DB_FILES['subject_handlers'], 'w') as _f:
                        json.dump({}, _f)
                except Exception:
                    pass
                app.add_exam_details()

        from ui.room_pages import configure_selected_classes as _go_back_to_classes

        if DESIGN_SYSTEM_AVAILABLE:
            back_btn = ctk.CTkButton(btn_frame, text="← Back", command=lambda: _go_back_to_classes(app),
                                     **get_button_style('secondary', 'medium'))
            save_btn = ctk.CTkButton(btn_frame, text="Save", command=lambda: save_subject_classes(app),
                                     **get_button_style('primary', 'medium'))
            next_btn = ctk.CTkButton(btn_frame, text="Next →",
                                     command=_next_from_subject_classes,
                                     **get_button_style('primary', 'medium'))
        else:
            btn_style = {
                "font": ctk.CTkFont(family="Arial", size=14, weight="bold"),
                "width": 150, "height": 40, "corner_radius": 8,
                "fg_color": app.UI_THEME['button_bg'], "text_color": app.UI_THEME['button_fg'],
                "hover_color": app.UI_THEME['button_hover'], "border_color": app.UI_THEME['button_border'],
                "border_width": 2
            }
            back_btn = ctk.CTkButton(btn_frame, text="← Back", command=lambda: _go_back_to_classes(app), **btn_style)
            save_btn = ctk.CTkButton(btn_frame, text="Save", command=lambda: save_subject_classes(app), **btn_style)
            next_btn = ctk.CTkButton(btn_frame, text="Next →",
                                     command=_next_from_subject_classes, **btn_style)

        back_btn.grid(row=0, column=0, padx=6, sticky="w")
        save_btn.grid(row=0, column=1, padx=6)
        next_btn.grid(row=0, column=2, padx=6, sticky="e")

        # Add keyboard navigation for all three buttons
        def on_scls_back_fi(event):
            back_btn.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")
        def on_scls_back_fo(event):
            back_btn.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else app.UI_THEME['button_border'])
        def on_scls_back_act(event):
            _go_back_to_classes(app)
        back_btn.bind('<FocusIn>', on_scls_back_fi)
        back_btn.bind('<FocusOut>', on_scls_back_fo)
        back_btn.bind('<Return>', on_scls_back_act)
        back_btn.bind('<space>', on_scls_back_act)
        back_btn.bind('<Escape>', on_scls_back_act)

        def on_scls_save_fi(event):
            save_btn.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")
        def on_scls_save_fo(event):
            save_btn.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else app.UI_THEME['button_border'])
        def on_scls_save_act(event):
            save_subject_classes(app)
        save_btn.bind('<FocusIn>', on_scls_save_fi)
        save_btn.bind('<FocusOut>', on_scls_save_fo)
        save_btn.bind('<Return>', on_scls_save_act)
        save_btn.bind('<space>', on_scls_save_act)

        def on_scls_next_fi(event):
            next_btn.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")
        def on_scls_next_fo(event):
            next_btn.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else app.UI_THEME['button_border'])
        def on_scls_next_act(event):
            _next_from_subject_classes()
        next_btn.bind('<FocusIn>', on_scls_next_fi)
        next_btn.bind('<FocusOut>', on_scls_next_fo)
        next_btn.bind('<Return>', on_scls_next_act)
        next_btn.bind('<space>', on_scls_next_act)

    except Exception as e:
        print(f"Error in show_subject_class_selection: {str(e)}")
        print(traceback.format_exc())
        messagebox.showerror("Error", f"Failed to load Subject-Class selection: {str(e)}")


def save_subject_classes(app):
    """
    Persist mapping of subject -> [classes] to subject_classes.json.

    This function saves the subject-to-classes mapping configured in show_subject_class_selection.
    Only subjects with at least one selected class are saved.
    Subjects without selections are removed from the file.

    Args:
        app: ExamDutyApp instance containing subject_class_vars attribute
    """
    try:
        mapping = {}
        for sub, classes_dict in getattr(app, 'subject_class_vars', {}).items():
            selected = [cls for cls, var in classes_dict.items() if var.get()]
            # Only include subjects that have at least one hall selected
            if selected:
                mapping[sub] = selected

        # Load existing data
        try:
            with open(DB_FILES['subject_classes'], 'r') as f:
                existing = json.load(f)
                if not isinstance(existing, dict):
                    existing = {}
        except Exception:
            existing = {}

        # Remove subjects that are being updated but have no halls selected
        current_subjects = set(getattr(app, 'subject_class_vars', {}).keys())
        for sub in current_subjects:
            if sub not in mapping:
                # Subject was in the UI but has no halls selected, remove it
                existing.pop(sub, None)

        # Update with new mappings
        existing.update(mapping)
        with open(DB_FILES['subject_classes'], 'w') as f:
            json.dump(existing, f, indent=4)
    except Exception as e:
        print(f"Error saving subject classes: {str(e)}")
        print(traceback.format_exc())
        messagebox.showerror("Error", f"Failed to save subject-class mapping: {str(e)}")


def show_subject_staff_assignment(app):
    """
    Step 2: Assign staff to each subject code and save to subject_handlers.json.

    This function creates a page where users can assign staff members to specific subjects.
    For each subject (that has classes assigned):
    - Shows the subject code and assigned halls
    - Displays checkboxes for eligible staff (those who teach that subject)
    - Excludes staff already assigned to squad duty
    - Allows multi-selection of staff per subject

    The assignment is saved to data/subject_handlers.json as:
    {
        "SUBJECT_CODE": [
            {"name": "Staff Name", "dept": "Department"},
            ...
        ],
        ...
    }

    Args:
        app: ExamDutyApp instance
    """
    try:
        # Load subject->classes mapping
        try:
            with open(DB_FILES['subject_classes'], 'r') as f:
                subj_map = json.load(f)
                if not isinstance(subj_map, dict):
                    subj_map = {}
        except Exception:
            subj_map = {}

        # If no subjects were mapped to any classes, skip handler assignment
        if not subj_map:
            # Clear any stale handler data from previous runs
            try:
                with open(DB_FILES['subject_handlers'], 'w') as _f:
                    json.dump({}, _f)
            except Exception:
                pass
            app.add_exam_details()
            return

        # Load staff
        try:
            with open(DB_FILES['staff'], 'r') as f:
                staff_list = json.load(f)
        except Exception:
            staff_list = []

        # Build lookup for subject->eligible staff
        def subjects_for(stf):
            """Extract subject codes from staff's subject field."""
            raw = str(stf.get('staff_subject', '') or '').upper()
            parts = []
            for token in raw.replace(',', '/').replace(';', '/').split('/'):
                token = token.strip()
                if token and token not in ('NAN', 'NONE', 'NULL', '-'):
                    parts.append(token)
            return set(parts)

        # Load squad exclusions (union across all dates)
        # Use name-only matching — dept may be stored inconsistently across files
        squad_excluded_pairs = _load_squad_exclusions(app)
        squad_excluded_names = {pair[0] for pair in squad_excluded_pairs}

        eligible = {}
        for sub in sorted(subj_map.keys()):
            elig = []
            for s in staff_list:
                # Skip staff if assigned to squad (name-only match is more robust)
                nm = s.get('staff_name', '').strip().lower()
                if nm in squad_excluded_names:
                    continue
                if sub in subjects_for(s):
                    elig.append(s)
            eligible[sub] = elig

        # Clear window
        for w in app.app.winfo_children():
            w.destroy()

        # UI containers
        main_container = ctk.CTkFrame(app.app, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=40, pady=30)

        # Add breadcrumb navigation
        if DESIGN_SYSTEM_AVAILABLE:
            from ui.home_page import create_home_page
            breadcrumb_items = [
                ("Home", lambda: create_home_page(app)),
                ("Generate Allotment", None),
                ("Configure Classes", None),
                ("Subject-Staff Assignment", None)
            ]
            Breadcrumb(main_container, breadcrumb_items).pack(anchor="w", pady=(0, get_spacing('md')))

        from ui.components import create_header
        create_header(main_container, "SUBJECT – STAFF ASSIGNMENT", app.UI_THEME)

        if DESIGN_SYSTEM_AVAILABLE:
            content = ctk.CTkFrame(main_container, fg_color=get_color('bg_card'), corner_radius=15,
                                   border_width=2, border_color=get_color('border_default'))
        else:
            content = ctk.CTkFrame(main_container, fg_color=app.UI_THEME['content_bg'], corner_radius=15,
                                   border_width=2, border_color=app.UI_THEME['button_border'])
        content.pack(fill="both", expand=True, padx=20, pady=10)

        scroll = ctk.CTkScrollableFrame(content, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=20, pady=20)

        # Selection vars
        app.subject_staff_vars = {}
        for sub in sorted(subj_map.keys()):
            if DESIGN_SYSTEM_AVAILABLE:
                block = ctk.CTkFrame(scroll, fg_color=get_color('bg_card'), corner_radius=8,
                                     border_width=1, border_color=get_color('border_default'))
            else:
                block = ctk.CTkFrame(scroll, fg_color=app.UI_THEME['content_bg'], corner_radius=8,
                                     border_width=1, border_color=app.UI_THEME['button_border'])
            block.pack(fill="x", pady=6)

            if DESIGN_SYSTEM_AVAILABLE:
                title = ctk.CTkLabel(block, text=f"Subject: {sub} | Halls: {', '.join(subj_map.get(sub, []))}",
                                     font=get_font('subsection_title'),
                                     text_color=get_color('text_primary'))
            else:
                title = ctk.CTkLabel(block, text=f"Subject: {sub} | Halls: {', '.join(subj_map.get(sub, []))}",
                                     font=ctk.CTkFont(family="Arial", size=14, weight="bold"),
                                     text_color=app.UI_THEME['button_fg'])
            title.pack(anchor="w", padx=12, pady=(10, 6))

            # Show empty state if no eligible staff
            eligible_staff = eligible.get(sub, [])
            if not eligible_staff:
                if DESIGN_SYSTEM_AVAILABLE:
                    empty_label = ctk.CTkLabel(
                        block,
                        text="No eligible staff found for this subject",
                        font=get_font('small'),
                        text_color=get_color('text_secondary')
                    )
                else:
                    empty_label = ctk.CTkLabel(
                        block,
                        text="No eligible staff found for this subject",
                        font=ctk.CTkFont(size=12),
                        text_color="#666666"
                    )
                empty_label.pack(padx=12, pady=12)
                continue

            # Staff list (checkboxes)
            grid = ctk.CTkFrame(block, fg_color="transparent")
            grid.pack(fill="x", padx=12, pady=(0, 12))
            grid.grid_columnconfigure((0, 1, 2), weight=1)

            app.subject_staff_vars[sub] = {}
            for i, s in enumerate(sorted(eligible_staff, key=lambda x: (x.get('staff_dept', ''), x.get('staff_name', '')))):
                row, col = divmod(i, 3)
                if DESIGN_SYSTEM_AVAILABLE:
                    holder = ctk.CTkFrame(grid, fg_color=get_color('bg_card'))
                else:
                    holder = ctk.CTkFrame(grid, fg_color=app.UI_THEME['content_bg'])
                holder.grid(row=row, column=col, padx=4, pady=4, sticky="ew")
                label = f"{s.get('staff_name', '')} ({s.get('staff_dept', '')})"
                var = tk.BooleanVar(value=False)
                if DESIGN_SYSTEM_AVAILABLE:
                    cb = ctk.CTkCheckBox(holder, text=label, variable=var,
                                         font=get_font('body'),
                                         text_color=get_color('text_primary'),
                                         fg_color=get_color('primary_black'), hover_color="#333333",
                                         border_color=get_color('border_default'), border_width=2,
                                         checkmark_color=get_color('primary_white'))
                else:
                    cb = ctk.CTkCheckBox(holder, text=label, variable=var,
                                         font=ctk.CTkFont(family="Arial", size=12),
                                         text_color=app.UI_THEME['button_fg'],
                                         fg_color="#000000", hover_color="#333333",
                                         border_color=app.UI_THEME['button_border'], border_width=2,
                                         checkmark_color="#ffffff")
                cb.pack(anchor="w", padx=6, pady=4)
                app.subject_staff_vars[sub][s.get('staff_name', '')] = var

                # Add focus handlers for staff-assignment checkbox
                def make_staff_assign_cb_handlers(checkbox):
                    def on_focus_in(event):
                        checkbox.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")
                    def on_focus_out(event):
                        checkbox.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else app.UI_THEME['button_border'])
                    return on_focus_in, on_focus_out

                sa_fi, sa_fo = make_staff_assign_cb_handlers(cb)
                cb.bind('<FocusIn>', sa_fi)
                cb.bind('<FocusOut>', sa_fo)

        # Buttons
        btn_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=(8, 0))
        btn_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        def clear_subject_handlers():
            try:
                with open(DB_FILES['subject_handlers'], 'w') as _f:
                    json.dump({}, _f)
                # Uncheck all vars in memory
                for _sub_vars in getattr(app, 'subject_staff_vars', {}).values():
                    for _var in _sub_vars.values():
                        _var.set(False)
                messagebox.showinfo("Cleared", "Subject handler assignments have been cleared.")
            except Exception as _e:
                messagebox.showerror("Error", f"Failed to clear: {_e}")

        clear_style = {
            "font": ctk.CTkFont(family="Arial", size=14, weight="bold"),
            "width": 150, "height": 40, "corner_radius": 8,
            "fg_color": "#ffffff", "text_color": "#cc0000",
            "hover_color": "#ffe5e5", "border_color": "#cc0000",
            "border_width": 2
        }

        if DESIGN_SYSTEM_AVAILABLE:
            back_btn = ctk.CTkButton(btn_frame, text="← Back", command=lambda: show_subject_class_selection(app),
                                     **get_button_style('secondary', 'medium'))
            clear_btn = ctk.CTkButton(btn_frame, text="Clear All", command=clear_subject_handlers, **clear_style)
            save_btn = ctk.CTkButton(btn_frame, text="Save", command=lambda: save_subject_handlers(app),
                                     **get_button_style('primary', 'medium'))
            next_btn = ctk.CTkButton(btn_frame, text="Next →",
                                     command=lambda: [save_subject_handlers(app), app.add_exam_details()],
                                     **get_button_style('primary', 'medium'))
        else:
            btn_style = {
                "font": ctk.CTkFont(family="Arial", size=14, weight="bold"),
                "width": 150, "height": 40, "corner_radius": 8,
                "fg_color": app.UI_THEME['button_bg'], "text_color": app.UI_THEME['button_fg'],
                "hover_color": app.UI_THEME['button_hover'], "border_color": app.UI_THEME['button_border'],
                "border_width": 2
            }
            back_btn = ctk.CTkButton(btn_frame, text="← Back", command=lambda: show_subject_class_selection(app), **btn_style)
            clear_btn = ctk.CTkButton(btn_frame, text="Clear All", command=clear_subject_handlers, **clear_style)
            save_btn = ctk.CTkButton(btn_frame, text="Save", command=lambda: save_subject_handlers(app), **btn_style)
            next_btn = ctk.CTkButton(btn_frame, text="Next →",
                                     command=lambda: [save_subject_handlers(app), app.add_exam_details()], **btn_style)

        back_btn.grid(row=0, column=0, padx=6, sticky="w")
        clear_btn.grid(row=0, column=1, padx=6)
        save_btn.grid(row=0, column=2, padx=6)
        next_btn.grid(row=0, column=3, padx=6, sticky="e")

        # Add keyboard navigation for all three buttons
        def on_sass_back_fi(event):
            back_btn.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")
        def on_sass_back_fo(event):
            back_btn.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else app.UI_THEME['button_border'])
        def on_sass_back_act(event):
            show_subject_class_selection(app)
        back_btn.bind('<FocusIn>', on_sass_back_fi)
        back_btn.bind('<FocusOut>', on_sass_back_fo)
        back_btn.bind('<Return>', on_sass_back_act)
        back_btn.bind('<space>', on_sass_back_act)
        back_btn.bind('<Escape>', on_sass_back_act)

        def on_sass_save_fi(event):
            save_btn.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")
        def on_sass_save_fo(event):
            save_btn.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else app.UI_THEME['button_border'])
        def on_sass_save_act(event):
            save_subject_handlers(app)
        save_btn.bind('<FocusIn>', on_sass_save_fi)
        save_btn.bind('<FocusOut>', on_sass_save_fo)
        save_btn.bind('<Return>', on_sass_save_act)
        save_btn.bind('<space>', on_sass_save_act)

        def on_sass_next_fi(event):
            next_btn.configure(border_color=get_color('border_focus') if DESIGN_SYSTEM_AVAILABLE else "#0066CC")
        def on_sass_next_fo(event):
            next_btn.configure(border_color=get_color('border_default') if DESIGN_SYSTEM_AVAILABLE else app.UI_THEME['button_border'])
        def on_sass_next_act(event):
            save_subject_handlers(app)
            app.add_exam_details()
        next_btn.bind('<FocusIn>', on_sass_next_fi)
        next_btn.bind('<FocusOut>', on_sass_next_fo)
        next_btn.bind('<Return>', on_sass_next_act)
        next_btn.bind('<space>', on_sass_next_act)

    except Exception as e:
        print(f"Error in show_subject_staff_assignment: {str(e)}")
        print(traceback.format_exc())
        messagebox.showerror("Error", f"Failed to load Subject-Staff assignment: {str(e)}")


def save_subject_handlers(app):
    """
    Persist mapping of subject -> [staff entries] to subject_handlers.json.

    This function saves the subject-to-staff assignment configured in show_subject_staff_assignment.
    For each subject with selected staff, it saves a list of staff objects with name and department.

    The data structure is:
    {
        "SUBJECT_CODE": [
            {"name": "Staff Name", "dept": "Department"},
            ...
        ]
    }

    Args:
        app: ExamDutyApp instance containing subject_staff_vars attribute
    """
    try:
        # Build staff lookup for departments
        try:
            with open(DB_FILES['staff'], 'r') as f:
                staff_list = json.load(f)
        except Exception:
            staff_list = []
        dept_lookup = {s.get('staff_name', '').strip(): s.get('staff_dept', '').strip() for s in staff_list}

        mapping = {}
        total_assigned = 0
        for sub, staff_dict in getattr(app, 'subject_staff_vars', {}).items():
            selected = [name for name, var in staff_dict.items() if var.get()]
            # Always write the subject (even if empty) so stale assignments are cleared
            mapping[sub] = [{
                'name': nm,
                'dept': dept_lookup.get(nm, '')
            } for nm in selected]
            total_assigned += len(selected)

        # Always overwrite the entire file — never merge with old data.
        # Using update() would keep stale entries for subjects not in the current session.
        with open(DB_FILES['subject_handlers'], 'w') as f:
            json.dump(mapping, f, indent=4)
        assigned_count = sum(1 for v in mapping.values() if v)
        if assigned_count > 0:
            messagebox.showinfo("Saved", f"Subject-staff assignments saved.\n{assigned_count} subject(s) with staff assigned.")

    except Exception as e:
        print(f"Error saving subject handlers: {str(e)}")
        print(traceback.format_exc())
        messagebox.showerror("Error", f"Failed to save subject-staff mapping: {str(e)}")


# Helper functions

def _extract_unique_subject_codes(app):
    """
    Extract all unique subject codes from staff data.

    Parses the 'staff_subject' field for each staff member, splits by common delimiters
    (comma, semicolon, slash), and returns a sorted list of unique subject codes.
    Filters out common placeholder values like NAN, NONE, NULL, etc.

    Args:
        app: ExamDutyApp instance

    Returns:
        list: Sorted list of unique subject codes (uppercase)
    """
    try:
        with open(DB_FILES['staff'], 'r') as f:
            staff_list = json.load(f)
    except Exception:
        return []

    subjects = set()
    for s in staff_list:
        raw = str(s.get('staff_subject', '') or '').strip()
        if not raw or raw.upper() in ('NAN', 'NONE', 'NULL', '-'):
            continue
        # Split by '/', ',', ';' and whitespace
        parts = []
        for token in raw.replace(',', '/').replace(';', '/').split('/'):
            token = token.strip().upper()
            if token and token not in ('NAN', 'NONE', 'NULL', '-'):
                parts.append(token)
        subjects.update(parts)
    return sorted(subjects)


def _load_squad_exclusions(app, date=None):
    """
    Return a set of (name_lower, dept_lower) for staff assigned to squad duty or subject handlers.

    This function loads staff who should be excluded from general allotment because they are:
    1. Assigned to squad duty (from squad_allotment.json or squad_members.json)
    2. Assigned as subject handlers (from subject_handlers.json)

    Supports both date-mapped data (dict format) and flat list format.
    If 'date' is provided and the file is date-mapped, only that date is considered;
    otherwise union of all dates is returned.

    Args:
        app: ExamDutyApp instance (unused but kept for compatibility)
        date (str, optional): Specific date to check (format: YYYY-MM-DD)

    Returns:
        set: Set of tuples (name_lower, dept_lower) for excluded staff
    """
    try:
        candidates = [os.path.join('data', 'squad_allotment.json'), os.path.join('data', 'squad_members.json')]
        excluded = set()

        def _pair(item):
            """Convert staff item to (name, dept) tuple."""
            if isinstance(item, dict):
                return (
                    str(item.get('staff_name', '')).strip().lower(),
                    str(item.get('staff_dept', '')).strip().lower(),
                )
            return (str(item).strip().lower(), '')

        for path in candidates:
            # Create the file if it doesn't exist
            if not os.path.exists(path):
                try:
                    os.makedirs(os.path.dirname(path), exist_ok=True)
                    with open(path, 'w') as f:
                        json.dump([], f)
                except Exception:
                    continue

            # Read file
            try:
                with open(path, 'r') as f:
                    data = json.load(f)
            except Exception:
                data = []

            # Parse
            if isinstance(data, dict):
                # date -> list mapping
                if date and date in data:
                    items = data.get(date, [])
                    if isinstance(items, list):
                        for it in items:
                            excluded.add(_pair(it))
                else:
                    for items in data.values():
                        if isinstance(items, list):
                            for it in items:
                                excluded.add(_pair(it))
            elif isinstance(data, list):
                for it in data:
                    excluded.add(_pair(it))

        # Also load Subject Handler staff from subject_handlers.json
        try:
            subject_handlers_path = DB_FILES['subject_handlers']
            if not os.path.exists(subject_handlers_path):
                with open(subject_handlers_path, 'w') as f:
                    json.dump({}, f)

            with open(subject_handlers_path, 'r') as f:
                subject_handlers = json.load(f)

            # Extract staff from subject handlers - handle both data structures
            if isinstance(subject_handlers, dict):
                for subject_code, subject_data in subject_handlers.items():
                    # Handle new structure: {"SUBJECT_CODE": {"halls": [...], "staff": ["Name1", ...]}}
                    if isinstance(subject_data, dict) and 'staff' in subject_data:
                        staff_list = subject_data.get('staff', [])
                        if isinstance(staff_list, list):
                            for staff_name in staff_list:
                                if isinstance(staff_name, str) and staff_name.strip():
                                    # For string names, we don't have dept info, so use empty string
                                    excluded.add((staff_name.strip().lower(), ''))
                    # Handle old structure: {"SUBJECT_CODE": [{"name": "Name1", "dept": "Dept1"}]}
                    elif isinstance(subject_data, list):
                        for staff_item in subject_data:
                            if isinstance(staff_item, dict):
                                excluded.add(_pair(staff_item))
        except Exception:
            pass  # Continue even if subject handlers file has issues

        return excluded
    except Exception:
        return set()
