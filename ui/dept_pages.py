"""
Department Configuration Page

Maps each department to individual examination rooms.
Data model: data/dept_hall_mapping.json = {"CSE": ["F1", "F3", "S1"], ...}

Layout (squad-allotment style):
  Left  — stats panel: depts configured / rooms assigned / per-dept count
  Right — dept tabs → building filter pills → searchable room cards

Performance note:
  Checkboxes toggle their card visual IN PLACE (no full re-render).
  Full re-render only happens when the dept tab, building pill, or search changes.
"""

import json
import os
import tkinter as tk
from tkinter import messagebox

import customtkinter as ctk

from config import DB_FILES

try:
    from ui.design_system import get_color, get_font, get_button_style, get_spacing
    DESIGN_SYSTEM_AVAILABLE = True
except ImportError:
    DESIGN_SYSTEM_AVAILABLE = False

try:
    from ui.components import create_header, Breadcrumb, EmptyState
    COMPONENTS_AVAILABLE = True
except ImportError:
    COMPONENTS_AVAILABLE = False


# ---------------------------------------------------------------------------
# Style shorthands
# ---------------------------------------------------------------------------

def _gc(name, fallback):
    return get_color(name) if DESIGN_SYSTEM_AVAILABLE else fallback

def _gf(name, fallback=None):
    return get_font(name) if DESIGN_SYSTEM_AVAILABLE else (fallback or ctk.CTkFont(family="Arial", size=12))


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------

def show_dept_configuration(app):
    """Render the Department ↔ Room mapping page."""
    try:
        from ui.home_page import create_home_page

        for w in app.app.winfo_children():
            w.destroy()
        app.app.configure(fg_color=_gc('bg_main', '#ffffff'))

        main_container = ctk.CTkFrame(app.app, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=40, pady=30)

        # Breadcrumb + header
        if DESIGN_SYSTEM_AVAILABLE and COMPONENTS_AVAILABLE:
            Breadcrumb(main_container, [
                ("Home", lambda: create_home_page(app)),
                ("Configure Departments", None)
            ]).pack(anchor="w", pady=(0, get_spacing('md')))

        if COMPONENTS_AVAILABLE:
            create_header(main_container, "CONFIGURE DEPARTMENTS", app.UI_THEME)
        else:
            h = ctk.CTkFrame(main_container, fg_color="#000000",
                             corner_radius=10, height=60)
            h.pack(fill="x", pady=(0, 12))
            h.pack_propagate(False)
            ctk.CTkLabel(h, text="CONFIGURE DEPARTMENTS",
                         font=ctk.CTkFont(family="Arial", size=22, weight="bold"),
                         text_color="#ffffff").pack(expand=True)

        # ── Load data ────────────────────────────────────────────────────────

        halls_data: dict = {}
        try:
            with open(DB_FILES['halls'], 'r') as f:
                halls_data = json.load(f)
        except Exception:
            pass

        all_buildings: list = sorted(halls_data.keys())
        room_to_building: dict = {}
        all_rooms: list = []
        for bldg in all_buildings:
            for rm in halls_data.get(bldg, []):
                room_to_building[rm] = bldg
                all_rooms.append(rm)

        all_depts: list = []
        try:
            with open(DB_FILES['staff'], 'r') as f:
                staff_data = json.load(f)
            all_depts = sorted({
                s.get('staff_dept', '').strip()
                for s in staff_data if s.get('staff_dept', '').strip()
            })
        except Exception:
            pass

        saved_mapping: dict = {}
        try:
            with open(DB_FILES['dept_hall_mapping'], 'r') as f:
                raw = json.load(f)
            if isinstance(raw, dict):
                saved_mapping = raw
        except Exception:
            pass

        # ── Empty-state guard ────────────────────────────────────────────────
        if not all_depts or not all_rooms:
            msg = ("No staff data found. Please upload staff details first."
                   if not all_depts else
                   "No room data found. Please configure halls first.")
            ctk.CTkLabel(main_container, text=msg,
                         font=ctk.CTkFont(family="Arial", size=14),
                         text_color="#666666").pack(expand=True)
            _back_btn(main_container, lambda: create_home_page(app))
            return

        # ── Checkbox state ───────────────────────────────────────────────────
        # {dept: {room: BooleanVar}}
        check_vars: dict = {
            dept: {
                rm: tk.BooleanVar(value=(rm in saved_mapping.get(dept, [])))
                for rm in all_rooms
            }
            for dept in all_depts
        }

        active_dept = tk.StringVar(value=all_depts[0])
        active_bldg = tk.StringVar(value="All")
        search_var  = tk.StringVar()

        # ── Content card ─────────────────────────────────────────────────────
        content_frame = ctk.CTkFrame(
            main_container,
            fg_color=_gc('bg_card', '#ffffff'),
            corner_radius=15, border_width=2,
            border_color=_gc('border_default', '#000000')
        )
        content_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # ── LEFT: stats panel ─────────────────────────────────────────────────
        stats_panel = ctk.CTkFrame(
            content_frame,
            fg_color=_gc('bg_main', '#ffffff'),
            corner_radius=12, border_width=1,
            border_color=_gc('border_default', '#000000'),
            width=230
        )
        stats_panel.pack(side="left", fill="y", padx=(16, 8), pady=16)
        stats_panel.pack_propagate(False)

        ctk.CTkLabel(
            stats_panel, text="OVERVIEW",
            font=_gf('label', ctk.CTkFont(family="Arial", size=12, weight="bold")),
            text_color=_gc('text_secondary', '#666666')
        ).pack(anchor="w", padx=14, pady=(14, 4))

        def _stat_card(parent, label):
            card = ctk.CTkFrame(parent, fg_color=_gc('bg_main', '#ffffff'),
                                corner_radius=10, border_width=1,
                                border_color=_gc('border_default', '#000000'))
            card.pack(fill="x", padx=10, pady=6)
            num = ctk.CTkLabel(card, text="0",
                               font=ctk.CTkFont(family="Arial", size=36, weight="bold"),
                               text_color=_gc('text_primary', '#000000'))
            num.pack(anchor="w", padx=14, pady=(12, 2))
            ctk.CTkLabel(card, text=label,
                         font=_gf('small', ctk.CTkFont(family="Arial", size=11)),
                         text_color=_gc('text_secondary', '#666666')
                         ).pack(anchor="w", padx=14, pady=(0, 10))
            return num

        configured_num = _stat_card(stats_panel, "depts configured")
        rooms_num      = _stat_card(stats_panel, "rooms assigned")

        # By-dept breakdown — pre-create one label per dept, just update text
        bd_card = ctk.CTkFrame(stats_panel, fg_color=_gc('bg_main', '#ffffff'),
                               corner_radius=10, border_width=1,
                               border_color=_gc('border_default', '#000000'))
        bd_card.pack(fill="both", expand=True, padx=10, pady=6)
        ctk.CTkLabel(bd_card, text="BY DEPT",
                     font=_gf('small', ctk.CTkFont(family="Arial", size=11, weight="bold")),
                     text_color=_gc('text_secondary', '#666666')
                     ).pack(anchor="w", padx=12, pady=(10, 4))
        bd_scroll = ctk.CTkScrollableFrame(bd_card, fg_color="transparent", height=140)
        bd_scroll.pack(fill="both", expand=True, padx=4, pady=(0, 8))

        # Pre-create one label per dept
        bd_labels: dict = {}
        for d in all_depts:
            lbl = ctk.CTkLabel(
                bd_scroll,
                text=f"{d}: 0",
                font=_gf('small', ctk.CTkFont(family="Arial", size=11)),
                text_color=_gc('text_primary', '#000000'),
                anchor="w"
            )
            lbl.pack(anchor="w", padx=8, pady=1)
            bd_labels[d] = lbl

        def update_stats():
            """Update number labels and per-dept text. No widgets created or destroyed."""
            total_rooms = 0
            configured  = 0
            for d, rooms in check_vars.items():
                cnt = sum(1 for v in rooms.values() if v.get())
                total_rooms += cnt
                if cnt:
                    configured += 1
                bd_labels[d].configure(text=f"{d}: {cnt}")
            configured_num.configure(text=str(configured))
            rooms_num.configure(text=str(total_rooms))

        # ── RIGHT panel ───────────────────────────────────────────────────────
        right_panel = ctk.CTkFrame(content_frame, fg_color="transparent")
        right_panel.pack(side="left", fill="both", expand=True,
                         padx=(8, 16), pady=16)

        # ── Dept tabs ─────────────────────────────────────────────────────────
        dept_tab_scroll = ctk.CTkScrollableFrame(
            right_panel, fg_color="transparent",
            orientation="horizontal", height=46
        )
        dept_tab_scroll.pack(fill="x", pady=(0, 6))

        dept_tab_btns: dict = {}

        def _switch_dept(dept: str):
            active_dept.set(dept)
            for d, btn in dept_tab_btns.items():
                btn.configure(
                    fg_color="#000000" if d == dept else "#ffffff",
                    text_color="#ffffff" if d == dept else "#000000"
                )
            _full_render()

        for dept in all_depts:
            btn = ctk.CTkButton(
                dept_tab_scroll, text=dept,
                width=0, height=34,
                fg_color="#ffffff", text_color="#000000",
                hover_color="#f0f0f0",
                border_color="#000000", border_width=2,
                corner_radius=8,
                font=ctk.CTkFont(family="Arial", size=12, weight="bold"),
                command=lambda d=dept: _switch_dept(d)
            )
            btn.pack(side="left", padx=(0, 6))
            dept_tab_btns[dept] = btn

        # ── Building filter pills ─────────────────────────────────────────────
        bldg_pill_scroll = ctk.CTkScrollableFrame(
            right_panel, fg_color="transparent",
            orientation="horizontal", height=40
        )
        bldg_pill_scroll.pack(fill="x", pady=(0, 6))

        bldg_pill_btns: dict = {}

        def _switch_bldg(bldg: str):
            active_bldg.set(bldg)
            for b, btn in bldg_pill_btns.items():
                if b == bldg:
                    btn.configure(fg_color="#444444", text_color="#ffffff",
                                  border_color="#444444")
                else:
                    btn.configure(fg_color="#ffffff", text_color="#444444",
                                  border_color="#bbbbbb")
            _full_render()

        for pill_lbl in ["All"] + all_buildings:
            btn = ctk.CTkButton(
                bldg_pill_scroll, text=pill_lbl,
                width=0, height=28,
                fg_color="#ffffff", text_color="#444444",
                hover_color="#f0f0f0",
                border_color="#bbbbbb", border_width=1,
                corner_radius=14,
                font=ctk.CTkFont(family="Arial", size=11),
                command=lambda b=pill_lbl: _switch_bldg(b)
            )
            btn.pack(side="left", padx=(0, 5))
            bldg_pill_btns[pill_lbl] = btn

        # ── Search bar ────────────────────────────────────────────────────────
        search_row = ctk.CTkFrame(right_panel, fg_color="transparent")
        search_row.pack(fill="x", pady=(0, 6))

        search_entry = ctk.CTkEntry(
            search_row,
            placeholder_text="Search rooms...",
            textvariable=search_var,
            font=_gf('body', ctk.CTkFont(family="Arial", size=13)),
            height=36, border_width=2,
            border_color=_gc('border_default', '#000000'),
            corner_radius=8
        )
        search_entry.pack(fill="x")
        search_entry.bind('<FocusIn>',
            lambda e: search_entry.configure(border_color=_gc('border_focus', '#0066CC')))
        search_entry.bind('<FocusOut>',
            lambda e: search_entry.configure(border_color=_gc('border_default', '#000000')))

        # ── Select / Deselect visible ─────────────────────────────────────────
        ctrl_row = ctk.CTkFrame(right_panel, fg_color="transparent")
        ctrl_row.pack(fill="x", pady=(0, 8))

        _sec = {
            'fg_color': '#ffffff', 'text_color': '#000000',
            'hover_color': '#f0f0f0', 'border_color': '#000000',
            'border_width': 2, 'corner_radius': 8,
            'height': 32, 'width': 120,
            'font': ctk.CTkFont(family="Arial", size=12)
        }

        def _visible_rooms() -> list:
            bldg  = active_bldg.get()
            lower = search_var.get().strip().lower()
            pool  = all_rooms if bldg == "All" else halls_data.get(bldg, [])
            return [
                rm for rm in pool
                if not lower
                   or lower in rm.lower()
                   or lower in room_to_building.get(rm, '').lower()
            ]

        def select_all_visible():
            dept = active_dept.get()
            for rm in _visible_rooms():
                check_vars[dept][rm].set(True)
                _update_card_visual(rm, True)
            update_stats()

        def deselect_all_visible():
            dept = active_dept.get()
            for rm in _visible_rooms():
                check_vars[dept][rm].set(False)
                _update_card_visual(rm, False)
            update_stats()

        ctk.CTkButton(ctrl_row, text="Select All",
                      command=select_all_visible, **_sec).pack(side="left", padx=(0, 6))
        ctk.CTkButton(ctrl_row, text="Deselect All",
                      command=deselect_all_visible, **_sec).pack(side="left")

        # ── Room cards ────────────────────────────────────────────────────────
        cards_scroll = ctk.CTkScrollableFrame(right_panel, fg_color="transparent")
        cards_scroll.pack(fill="both", expand=True)

        # Persistent card references: room → CTkFrame
        # Rebuilt only on _full_render(); visuals updated in place on toggle.
        card_refs: dict = {}

        def _update_card_visual(rm: str, checked: bool):
            """Update a card's background/border without re-rendering anything."""
            card = card_refs.get(rm)
            if card:
                try:
                    card.configure(
                        fg_color="#F5F5F5" if checked else _gc('bg_main', '#ffffff'),
                        border_width=2 if checked else 1
                    )
                except Exception:
                    pass

        def _full_render():
            """
            Destroy and recreate cards.
            Called only when dept tab / building filter / search changes.
            NOT called on individual checkbox toggles.
            """
            card_refs.clear()
            for child in cards_scroll.winfo_children():
                child.destroy()

            dept    = active_dept.get()
            visible = _visible_rooms()

            if not visible:
                ctk.CTkLabel(
                    cards_scroll,
                    text="No rooms match your filter.",
                    font=_gf('body', ctk.CTkFont(family="Arial", size=13)),
                    text_color=_gc('text_secondary', '#666666')
                ).pack(pady=30)
                return

            for rm in visible:
                var        = check_vars[dept][rm]
                is_checked = var.get()
                bldg_name  = room_to_building.get(rm, '')

                card = ctk.CTkFrame(
                    cards_scroll,
                    fg_color="#F5F5F5" if is_checked else _gc('bg_main', '#ffffff'),
                    corner_radius=10,
                    border_width=2 if is_checked else 1,
                    border_color=_gc('border_default', '#000000')
                )
                card.pack(fill="x", pady=3)
                card_refs[rm] = card

                inner = ctk.CTkFrame(card, fg_color="transparent")
                inner.pack(fill="x", padx=10, pady=7)

                def _make_toggle(r, v):
                    def toggle():
                        # var already updated by CTkCheckBox; just sync visuals + stats
                        _update_card_visual(r, v.get())
                        update_stats()
                    return toggle

                chk = ctk.CTkCheckBox(
                    inner, text="", variable=var,
                    command=_make_toggle(rm, var),
                    width=20,
                    fg_color="#000000", hover_color="#333333",
                    checkmark_color="#ffffff", border_color="#000000",
                    checkbox_width=18, checkbox_height=18
                )
                chk.pack(side="left", padx=(0, 8))

                info = ctk.CTkFrame(inner, fg_color="transparent")
                info.pack(side="left", fill="x", expand=True)

                ctk.CTkLabel(
                    info, text=rm,
                    font=_gf('label', ctk.CTkFont(family="Arial", size=13, weight="bold")),
                    text_color=_gc('text_primary', '#000000'),
                    anchor="w"
                ).pack(anchor="w")

                ctk.CTkLabel(
                    info, text=bldg_name,
                    font=_gf('small', ctk.CTkFont(family="Arial", size=10)),
                    text_color=_gc('text_secondary', '#888888'),
                    anchor="w"
                ).pack(anchor="w")

                # Clicking the card background toggles (not re-render)
                def _card_click(e, r=rm, v=var):
                    v.set(not v.get())
                    _update_card_visual(r, v.get())
                    update_stats()

                card.bind("<Button-1>", _card_click)
                inner.bind("<Button-1>", _card_click)

        # Search triggers a full re-render (list of visible items changes)
        search_var.trace_add("write", lambda *_: _full_render())

        # ── Initial render ────────────────────────────────────────────────────
        _switch_dept(all_depts[0])
        _switch_bldg("All")
        update_stats()

        # ── Save / Clear ──────────────────────────────────────────────────────
        def save_mapping():
            new_mapping = {
                dept: [rm for rm, v in rooms.items() if v.get()]
                for dept, rooms in check_vars.items()
            }
            try:
                os.makedirs('data', exist_ok=True)
                with open(DB_FILES['dept_hall_mapping'], 'w') as f:
                    json.dump(new_mapping, f, indent=2)
                total_rooms = sum(len(v) for v in new_mapping.values())
                depts_with  = sum(1 for v in new_mapping.values() if v)
                messagebox.showinfo(
                    "Saved",
                    f"Mapping saved.\n"
                    f"{depts_with} dept(s) assigned to {total_rooms} room(s)."
                )
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save: {e}")

        def clear_mapping():
            if not messagebox.askyesno("Clear Mapping",
                                       "Clear all department-room assignments?"):
                return
            dept = active_dept.get()
            for rooms in check_vars.values():
                for v in rooms.values():
                    v.set(False)
            # Update all visible card visuals in place
            for rm in card_refs:
                _update_card_visual(rm, False)
            update_stats()
            try:
                os.makedirs('data', exist_ok=True)
                with open(DB_FILES['dept_hall_mapping'], 'w') as f:
                    json.dump({}, f)
                messagebox.showinfo("Cleared", "All assignments cleared.")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to clear: {e}")

        # ── Bottom action bar ─────────────────────────────────────────────────
        btn_bar = ctk.CTkFrame(main_container, fg_color="transparent")
        btn_bar.pack(fill="x", pady=(8, 0))

        back_style = (
            get_button_style('secondary', 'medium')
            if DESIGN_SYSTEM_AVAILABLE else {
                'width': 160, 'height': 40, 'fg_color': '#ffffff',
                'text_color': '#000000', 'hover_color': '#f0f0f0',
                'border_color': '#000000', 'border_width': 2,
                'corner_radius': 8,
                'font': ctk.CTkFont(family="Arial", size=13, weight="bold")
            }
        )
        save_style = (
            get_button_style('primary', 'medium')
            if DESIGN_SYSTEM_AVAILABLE else {
                'width': 200, 'height': 40, 'fg_color': '#000000',
                'text_color': '#ffffff', 'hover_color': '#333333',
                'border_color': '#000000', 'border_width': 2,
                'corner_radius': 8,
                'font': ctk.CTkFont(family="Arial", size=13, weight="bold")
            }
        )
        clear_style = {
            'width': 140, 'height': 40, 'fg_color': '#ffffff',
            'text_color': '#cc0000', 'hover_color': '#ffe5e5',
            'border_color': '#cc0000', 'border_width': 2,
            'corner_radius': 8,
            'font': ctk.CTkFont(family="Arial", size=13, weight="bold")
        }

        ctk.CTkButton(btn_bar, text="← Back",
                      command=lambda: create_home_page(app),
                      **back_style).pack(side="left", padx=(0, 10))
        ctk.CTkButton(btn_bar, text="Clear All",
                      command=clear_mapping, **clear_style).pack(side="left")
        ctk.CTkButton(btn_bar, text="Save All",
                      command=save_mapping, **save_style).pack(side="right")

    except Exception as e:
        import traceback
        print(f"Error in show_dept_configuration: {e}")
        print(traceback.format_exc())


def _back_btn(parent, command):
    ctk.CTkButton(
        parent, text="← Back to Home",
        width=160, height=38,
        fg_color="#ffffff", text_color="#000000",
        border_color="#000000", border_width=2,
        hover_color="#f0f0f0", command=command
    ).pack(pady=12)
