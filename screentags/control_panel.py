"""Panel de control principal para gestionar etiquetas sobre pantallas de monitoreo."""

from __future__ import annotations

import copy
import tkinter as tk
from tkinter import colorchooser, messagebox, ttk
from typing import Dict, List, Optional

from . import i18n
from .config_manager import PRESETS, AppConfig, LabelConfig, load_config, save_config
from .i18n import LANGUAGES, t
from .overlay_window import OverlayLabelWindow
from .win32_utils import MonitorInfo, get_monitors

BG_MAIN = "#11151B"
BG_CARD = "#1A2029"
BG_INPUT = "#242C38"
BORDER_SUBTLE = "#2D3748"
TEXT_PRIMARY = "#F3F4F6"
TEXT_MUTED = "#9CA3AF"
ACCENT_BLUE = "#2563EB"
ACCENT_GREEN = "#16A34A"
ACCENT_RED = "#DC2626"

FONT_CHOICES = [
    "Segoe UI",
    "Arial",
    "Consolas",
    "Calibri",
    "Tahoma",
    "Verdana",
    "Impact",
]

DOT_CODES = ["none", "green", "red", "yellow"]


class MonitorLabelApp(tk.Tk):
    """Ventana principal de administración de etiquetas."""

    def __init__(self) -> None:
        super().__init__()
        self.geometry("880x620")
        self.minsize(820, 580)
        self.configure(bg=BG_MAIN)

        self.app_config: AppConfig = load_config()
        i18n.set_language(self.app_config.language or i18n.detect_system_language())
        self.title(t("app.title"))
        self.monitors: List[MonitorInfo] = get_monitors()
        self.overlays: Dict[str, OverlayLabelWindow] = {}
        self.selected_id: Optional[str] = (
            self.app_config.labels[0].id if self.app_config.labels else None
        )
        self._loading_form = False

        self._configure_ttk_style()
        self._build_ui()
        self._sync_all_overlays()
        self._refresh_label_list()
        self._load_selected_into_form()

        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.after(1500, self._periodic_topmost_loop)

    def _configure_ttk_style(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(
            "TCombobox",
            fieldbackground=BG_INPUT,
            background=BG_INPUT,
            foreground=TEXT_PRIMARY,
            bordercolor=BORDER_SUBTLE,
            arrowcolor=TEXT_PRIMARY,
        )
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", BG_INPUT)],
            selectbackground=[("readonly", BG_INPUT)],
            selectforeground=[("readonly", TEXT_PRIMARY)],
        )

    def _build_ui(self) -> None:
        # Barra superior
        top_bar = tk.Frame(self, bg=BG_CARD, highlightbackground=BORDER_SUBTLE, highlightthickness=1)
        top_bar.pack(fill="x", padx=12, pady=(12, 8))

        title_lbl = tk.Label(
            top_bar,
            text=t("app.header"),
            bg=BG_CARD,
            fg=TEXT_PRIMARY,
            font=("Segoe UI", 13, "bold"),
        )
        title_lbl.pack(side="left", padx=14, pady=10)

        self.btn_minimize = tk.Button(
            top_bar,
            text=t("btn.minimize"),
            bg=BG_INPUT,
            fg=TEXT_PRIMARY,
            activebackground="#334155",
            activeforeground=TEXT_PRIMARY,
            relief="flat",
            padx=12,
            pady=6,
            cursor="hand2",
            command=self.iconify,
        )
        self.btn_minimize.pack(side="right", padx=(6, 12), pady=8)

        self.var_language = tk.StringVar(value=LANGUAGES[i18n.get_language()])
        cmb_lang = ttk.Combobox(
            top_bar,
            textvariable=self.var_language,
            values=list(LANGUAGES.values()),
            state="readonly",
            width=10,
        )
        cmb_lang.pack(side="right", padx=(4, 8))
        cmb_lang.bind("<<ComboboxSelected>>", lambda _e: self._on_language_change())
        tk.Label(top_bar, text=t("lbl.language"), bg=BG_CARD, fg=TEXT_MUTED).pack(side="right")

        self.var_topmost = tk.BooleanVar(value=self.app_config.always_on_top)
        chk_top = tk.Checkbutton(
            top_bar,
            text=t("chk.topmost"),
            variable=self.var_topmost,
            bg=BG_CARD,
            fg=TEXT_PRIMARY,
            selectcolor=BG_INPUT,
            activebackground=BG_CARD,
            activeforeground=TEXT_PRIMARY,
            command=self._on_toggle_topmost,
        )
        chk_top.pack(side="right", padx=8)

        self.btn_lock = tk.Button(
            top_bar,
            text="",
            relief="flat",
            padx=14,
            pady=6,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
            command=self._on_toggle_lock,
        )
        self.btn_lock.pack(side="right", padx=8, pady=8)
        self._update_lock_button()

        # Contenedor principal
        body = tk.Frame(self, bg=BG_MAIN)
        body.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        # Columna izquierda: lista de etiquetas
        left_col = tk.Frame(
            body,
            bg=BG_CARD,
            width=250,
            highlightbackground=BORDER_SUBTLE,
            highlightthickness=1,
        )
        left_col.pack(side="left", fill="y", padx=(0, 10))
        left_col.pack_propagate(False)

        tk.Label(
            left_col,
            text=t("list.title"),
            bg=BG_CARD,
            fg=TEXT_MUTED,
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w", padx=12, pady=(10, 6))

        self.listbox = tk.Listbox(
            left_col,
            bg=BG_INPUT,
            fg=TEXT_PRIMARY,
            selectbackground=ACCENT_BLUE,
            selectforeground="#FFFFFF",
            bd=0,
            highlightthickness=0,
            font=("Segoe UI", 10),
            activestyle="none",
        )
        self.listbox.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.listbox.bind("<<ListboxSelect>>", self._on_listbox_select)

        btn_grid = tk.Frame(left_col, bg=BG_CARD)
        btn_grid.pack(fill="x", padx=10, pady=(0, 10))
        btn_grid.columnconfigure(0, weight=1)
        btn_grid.columnconfigure(1, weight=1)

        self._make_btn(btn_grid, t("btn.new"), ACCENT_BLUE, self._add_label).grid(
            row=0, column=0, sticky="ew", padx=(0, 4), pady=(0, 6)
        )
        self._make_btn(btn_grid, t("btn.duplicate"), BG_INPUT, self._duplicate_label).grid(
            row=0, column=1, sticky="ew", padx=(4, 0), pady=(0, 6)
        )
        self._make_btn(btn_grid, t("btn.toggle"), BG_INPUT, self._toggle_visibility).grid(
            row=1, column=0, sticky="ew", padx=(0, 4)
        )
        self._make_btn(btn_grid, t("btn.delete"), ACCENT_RED, self._delete_label).grid(
            row=1, column=1, sticky="ew", padx=(4, 0)
        )

        # Columna derecha: editor
        right_col = tk.Frame(
            body,
            bg=BG_CARD,
            highlightbackground=BORDER_SUBTLE,
            highlightthickness=1,
        )
        right_col.pack(side="left", fill="both", expand=True)

        self._build_editor(right_col)

    def _build_editor(self, parent: tk.Frame) -> None:
        container = tk.Frame(parent, bg=BG_CARD)
        container.pack(fill="both", expand=True, padx=16, pady=12)

        # Sección 1: Texto y Presets
        tk.Label(
            container,
            text=t("sec.text"),
            bg=BG_CARD,
            fg=TEXT_MUTED,
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w")

        text_row = tk.Frame(container, bg=BG_CARD)
        text_row.pack(fill="x", pady=(4, 10))

        self.txt_content = tk.Text(
            text_row,
            height=2,
            bg=BG_INPUT,
            fg=TEXT_PRIMARY,
            insertbackground=TEXT_PRIMARY,
            bd=0,
            font=("Segoe UI", 11, "bold"),
            padx=8,
            pady=6,
        )
        self.txt_content.pack(side="left", fill="x", expand=True)
        self.txt_content.bind("<KeyRelease>", lambda _e: self._on_form_change())

        self.var_uppercase = tk.BooleanVar(value=True)
        tk.Checkbutton(
            text_row,
            text=t("chk.uppercase"),
            variable=self.var_uppercase,
            bg=BG_CARD,
            fg=TEXT_PRIMARY,
            selectcolor=BG_INPUT,
            activebackground=BG_CARD,
            activeforeground=TEXT_PRIMARY,
            command=self._on_form_change,
        ).pack(side="left", padx=(10, 0))

        # Presets rápidos
        preset_row = tk.Frame(container, bg=BG_CARD)
        preset_row.pack(fill="x", pady=(0, 12))
        tk.Label(
            preset_row,
            text=t("lbl.presets"),
            bg=BG_CARD,
            fg=TEXT_MUTED,
            font=("Segoe UI", 9),
        ).pack(side="left", padx=(0, 8))

        for preset_name in PRESETS:
            tk.Button(
                preset_row,
                text=t(f"preset.{preset_name}"),
                bg=BG_INPUT,
                fg=TEXT_PRIMARY,
                activebackground="#334155",
                activeforeground=TEXT_PRIMARY,
                relief="flat",
                font=("Segoe UI", 8, "bold"),
                padx=8,
                pady=4,
                cursor="hand2",
                command=lambda n=preset_name: self._apply_preset(n),
            ).pack(side="left", padx=(0, 6))

        # Sección 2: Apariencia
        tk.Label(
            container,
            text=t("sec.appearance"),
            bg=BG_CARD,
            fg=TEXT_MUTED,
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w", pady=(2, 4))

        app_grid = tk.Frame(container, bg=BG_CARD)
        app_grid.pack(fill="x", pady=(0, 12))

        # Fila 0: Fuente, Tamaño, Negrita, Indicador
        tk.Label(app_grid, text=t("lbl.font"), bg=BG_CARD, fg=TEXT_PRIMARY).grid(
            row=0, column=0, sticky="w", pady=4
        )
        self.var_font = tk.StringVar(value="Segoe UI")
        cmb_font = ttk.Combobox(
            app_grid, textvariable=self.var_font, values=FONT_CHOICES, state="readonly", width=13
        )
        cmb_font.grid(row=0, column=1, sticky="w", padx=(6, 14), pady=4)
        cmb_font.bind("<<ComboboxSelected>>", lambda _e: self._on_form_change())

        tk.Label(app_grid, text=t("lbl.size"), bg=BG_CARD, fg=TEXT_PRIMARY).grid(
            row=0, column=2, sticky="w", pady=4
        )
        self.var_size = tk.IntVar(value=24)
        spn_size = tk.Spinbox(
            app_grid,
            from_=10,
            to=96,
            textvariable=self.var_size,
            width=5,
            bg=BG_INPUT,
            fg=TEXT_PRIMARY,
            buttonbackground=BG_INPUT,
            bd=0,
            command=self._on_form_change,
        )
        spn_size.grid(row=0, column=3, sticky="w", padx=(6, 14), pady=4)
        spn_size.bind("<KeyRelease>", lambda _e: self._on_form_change())

        self.var_bold = tk.BooleanVar(value=True)
        tk.Checkbutton(
            app_grid,
            text=t("chk.bold"),
            variable=self.var_bold,
            bg=BG_CARD,
            fg=TEXT_PRIMARY,
            selectcolor=BG_INPUT,
            activebackground=BG_CARD,
            activeforeground=TEXT_PRIMARY,
            command=self._on_form_change,
        ).grid(row=0, column=4, sticky="w", padx=(0, 14), pady=4)

        tk.Label(app_grid, text=t("lbl.dot"), bg=BG_CARD, fg=TEXT_PRIMARY).grid(
            row=0, column=5, sticky="w", pady=4
        )
        self.var_dot = tk.StringVar()
        self.cmb_dot = ttk.Combobox(
            app_grid,
            textvariable=self.var_dot,
            values=[t(f"dot.{code}") for code in DOT_CODES],
            state="readonly",
            width=16,
        )
        self.cmb_dot.grid(row=0, column=6, sticky="w", padx=(6, 0), pady=4)
        self.cmb_dot.current(0)
        self.cmb_dot.bind("<<ComboboxSelected>>", lambda _e: self._on_form_change())

        # Fila 1: Colores y Borde
        tk.Label(app_grid, text=t("lbl.bg"), bg=BG_CARD, fg=TEXT_PRIMARY).grid(
            row=1, column=0, sticky="w", pady=6
        )
        self.btn_bg_col = self._make_color_btn(app_grid, lambda: self._pick_color("bg_color"))
        self.btn_bg_col.grid(row=1, column=1, sticky="w", padx=(6, 14), pady=6)

        tk.Label(app_grid, text=t("lbl.fg"), bg=BG_CARD, fg=TEXT_PRIMARY).grid(
            row=1, column=2, sticky="w", pady=6
        )
        self.btn_fg_col = self._make_color_btn(app_grid, lambda: self._pick_color("fg_color"))
        self.btn_fg_col.grid(row=1, column=3, sticky="w", padx=(6, 14), pady=6)

        tk.Label(app_grid, text=t("lbl.border"), bg=BG_CARD, fg=TEXT_PRIMARY).grid(
            row=1, column=4, sticky="w", pady=6
        )
        border_box = tk.Frame(app_grid, bg=BG_CARD)
        border_box.grid(row=1, column=5, columnspan=2, sticky="w", pady=6)
        self.btn_border_col = self._make_color_btn(border_box, lambda: self._pick_color("border_color"))
        self.btn_border_col.pack(side="left", padx=(0, 8))

        self.var_border_w = tk.IntVar(value=2)
        spn_bw = tk.Spinbox(
            border_box,
            from_=0,
            to=12,
            textvariable=self.var_border_w,
            width=4,
            bg=BG_INPUT,
            fg=TEXT_PRIMARY,
            buttonbackground=BG_INPUT,
            bd=0,
            command=self._on_form_change,
        )
        spn_bw.pack(side="left")
        spn_bw.bind("<KeyRelease>", lambda _e: self._on_form_change())
        tk.Label(border_box, text="px", bg=BG_CARD, fg=TEXT_MUTED).pack(side="left", padx=(4, 0))

        # Fila 2: Opacidad y Padding
        tk.Label(app_grid, text=t("lbl.opacity"), bg=BG_CARD, fg=TEXT_PRIMARY).grid(
            row=2, column=0, sticky="w", pady=6
        )
        self.var_opacity = tk.DoubleVar(value=92)
        scl_op = tk.Scale(
            app_grid,
            from_=20,
            to=100,
            orient="horizontal",
            variable=self.var_opacity,
            bg=BG_CARD,
            fg=TEXT_PRIMARY,
            troughcolor=BG_INPUT,
            highlightthickness=0,
            length=140,
            command=lambda _v: self._on_form_change(),
        )
        scl_op.grid(row=2, column=1, columnspan=2, sticky="w", padx=(6, 10), pady=2)

        tk.Label(app_grid, text=t("lbl.padding"), bg=BG_CARD, fg=TEXT_PRIMARY).grid(
            row=2, column=3, columnspan=2, sticky="w", pady=6
        )
        pad_box = tk.Frame(app_grid, bg=BG_CARD)
        pad_box.grid(row=2, column=5, columnspan=2, sticky="w", pady=6)
        self.var_pad_x = tk.IntVar(value=18)
        self.var_pad_y = tk.IntVar(value=8)
        for var in (self.var_pad_x, self.var_pad_y):
            sp = tk.Spinbox(
                pad_box,
                from_=2,
                to=80,
                textvariable=var,
                width=4,
                bg=BG_INPUT,
                fg=TEXT_PRIMARY,
                buttonbackground=BG_INPUT,
                bd=0,
                command=self._on_form_change,
            )
            sp.pack(side="left", padx=(0, 6))
            sp.bind("<KeyRelease>", lambda _e: self._on_form_change())

        # Sección 3: Monitor y Posición
        tk.Label(
            container,
            text=t("sec.monitor"),
            bg=BG_CARD,
            fg=TEXT_MUTED,
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w", pady=(4, 4))

        mon_row = tk.Frame(container, bg=BG_CARD)
        mon_row.pack(fill="x", pady=(0, 8))

        tk.Label(mon_row, text=t("lbl.screen"), bg=BG_CARD, fg=TEXT_PRIMARY).pack(side="left")
        self.var_monitor = tk.StringVar()
        self.cmb_monitor = ttk.Combobox(
            mon_row,
            textvariable=self.var_monitor,
            values=[m.label for m in self.monitors],
            state="readonly",
            width=30,
        )
        self.cmb_monitor.pack(side="left", padx=(8, 8))
        if self.monitors:
            self.cmb_monitor.current(0)

        self._make_btn(mon_row, t("btn.detect"), BG_INPUT, self._refresh_monitors).pack(
            side="left", padx=(0, 12)
        )

        tk.Label(mon_row, text=t("lbl.margin"), bg=BG_CARD, fg=TEXT_PRIMARY).pack(side="left")
        self.var_margin = tk.IntVar(value=24)
        tk.Spinbox(
            mon_row,
            from_=0,
            to=200,
            textvariable=self.var_margin,
            width=5,
            bg=BG_INPUT,
            fg=TEXT_PRIMARY,
            buttonbackground=BG_INPUT,
            bd=0,
        ).pack(side="left", padx=(6, 0))

        # Botones de acoplamiento rápido (6 posiciones)
        snap_grid = tk.Frame(container, bg=BG_CARD)
        snap_grid.pack(fill="x", pady=(4, 10))
        for c in range(3):
            snap_grid.columnconfigure(c, weight=1)

        snaps = [("tl", 0, 0), ("tc", 0, 1), ("tr", 0, 2), ("bl", 1, 0), ("bc", 1, 1), ("br", 1, 2)]
        for code, r, c in snaps:
            tk.Button(
                snap_grid,
                text=t(f"snap.{code}"),
                bg=BG_INPUT,
                fg=TEXT_PRIMARY,
                activebackground=ACCENT_BLUE,
                activeforeground="#FFFFFF",
                relief="flat",
                pady=6,
                cursor="hand2",
                command=lambda pos=code: self._snap_to_monitor(pos),
            ).grid(row=r, column=c, sticky="ew", padx=3, pady=3)

        # Coordenadas manuales
        coord_row = tk.Frame(container, bg=BG_CARD)
        coord_row.pack(fill="x", pady=(2, 0))

        tk.Label(coord_row, text="X:", bg=BG_CARD, fg=TEXT_PRIMARY).pack(side="left")
        self.var_x = tk.IntVar(value=40)
        tk.Entry(
            coord_row, textvariable=self.var_x, width=7, bg=BG_INPUT, fg=TEXT_PRIMARY, bd=0
        ).pack(side="left", padx=(6, 12), ipady=3)

        tk.Label(coord_row, text="Y:", bg=BG_CARD, fg=TEXT_PRIMARY).pack(side="left")
        self.var_y = tk.IntVar(value=40)
        tk.Entry(
            coord_row, textvariable=self.var_y, width=7, bg=BG_INPUT, fg=TEXT_PRIMARY, bd=0
        ).pack(side="left", padx=(6, 12), ipady=3)

        self._make_btn(coord_row, t("btn.apply_xy"), ACCENT_BLUE, self._apply_manual_coords).pack(
            side="left"
        )

        # Nota de ayuda inferior
        self.lbl_hint = tk.Label(
            container,
            text=t("hint"),
            bg=BG_CARD,
            fg=TEXT_MUTED,
            font=("Segoe UI", 8),
        )
        self.lbl_hint.pack(anchor="w", side="bottom", pady=(8, 0))

    @staticmethod
    def _make_btn(parent: tk.Misc, text: str, bg: str, cmd) -> tk.Button:
        return tk.Button(
            parent,
            text=text,
            bg=bg,
            fg="#FFFFFF",
            activebackground="#334155",
            activeforeground="#FFFFFF",
            relief="flat",
            padx=10,
            pady=6,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
            command=cmd,
        )

    @staticmethod
    def _make_color_btn(parent: tk.Misc, cmd) -> tk.Button:
        return tk.Button(
            parent,
            text="   ",
            width=5,
            relief="solid",
            bd=1,
            cursor="hand2",
            command=cmd,
        )

    def _get_selected_label(self) -> Optional[LabelConfig]:
        if not self.selected_id:
            return None
        for lbl in self.app_config.labels:
            if lbl.id == self.selected_id:
                return lbl
        return None

    def _sync_all_overlays(self) -> None:
        valid_ids = {lbl.id for lbl in self.app_config.labels}
        for lid in list(self.overlays.keys()):
            if lid not in valid_ids:
                self.overlays[lid].destroy()
                del self.overlays[lid]

        for lbl in self.app_config.labels:
            if lbl.id in self.overlays:
                self.overlays[lbl.id].apply_config(
                    lbl, self.app_config.locked, self.app_config.always_on_top
                )
            else:
                self.overlays[lbl.id] = OverlayLabelWindow(
                    self,
                    lbl,
                    self.app_config.locked,
                    self.app_config.always_on_top,
                    on_move=self._on_overlay_moved,
                    on_select=self._on_overlay_selected,
                    on_hide=self._on_overlay_hidden,
                )

    def _refresh_label_list(self) -> None:
        self.listbox.delete(0, "end")
        sel_idx = 0
        for idx, lbl in enumerate(self.app_config.labels):
            eye = "👁" if lbl.visible else "🚫"
            preview = lbl.text.replace("\n", " ").strip() or t("list.empty_text")
            if len(preview) > 22:
                preview = preview[:22] + "…"
            self.listbox.insert("end", f"{eye}  {preview}")
            if lbl.id == self.selected_id:
                sel_idx = idx
        if self.app_config.labels:
            self.listbox.selection_clear(0, "end")
            self.listbox.selection_set(sel_idx)
            self.listbox.activate(sel_idx)

    def _load_selected_into_form(self) -> None:
        lbl = self._get_selected_label()
        if not lbl:
            return
        self._loading_form = True
        try:
            self.txt_content.delete("1.0", "end")
            self.txt_content.insert("1.0", lbl.text)
            self.var_uppercase.set(lbl.uppercase)
            self.var_font.set(lbl.font_family)
            self.var_size.set(lbl.font_size)
            self.var_bold.set(lbl.bold)
            dot = lbl.status_dot if lbl.status_dot in DOT_CODES else "none"
            self.cmb_dot.current(DOT_CODES.index(dot))
            self.btn_bg_col.configure(bg=lbl.bg_color)
            self.btn_fg_col.configure(bg=lbl.fg_color)
            self.btn_border_col.configure(bg=lbl.border_color)
            self.var_border_w.set(lbl.border_width)
            self.var_opacity.set(round(lbl.opacity * 100))
            self.var_pad_x.set(lbl.pad_x)
            self.var_pad_y.set(lbl.pad_y)
            self.var_x.set(lbl.x)
            self.var_y.set(lbl.y)
        finally:
            self._loading_form = False

    def _on_form_change(self) -> None:
        if self._loading_form:
            return
        lbl = self._get_selected_label()
        if not lbl:
            return
        try:
            lbl.text = self.txt_content.get("1.0", "end-1c")
            lbl.uppercase = self.var_uppercase.get()
            lbl.font_family = self.var_font.get()
            lbl.font_size = max(8, min(120, int(self.var_size.get())))
            lbl.bold = self.var_bold.get()
            dot_idx = self.cmb_dot.current()
            lbl.status_dot = DOT_CODES[dot_idx] if 0 <= dot_idx < len(DOT_CODES) else "none"
            lbl.border_width = max(0, min(20, int(self.var_border_w.get())))
            lbl.opacity = max(0.15, min(1.0, float(self.var_opacity.get()) / 100.0))
            lbl.pad_x = max(2, min(100, int(self.var_pad_x.get())))
            lbl.pad_y = max(2, min(100, int(self.var_pad_y.get())))
        except (ValueError, tk.TclError):
            return

        self._sync_all_overlays()
        self._refresh_label_list()
        save_config(self.app_config)

    def _pick_color(self, field_name: str) -> None:
        lbl = self._get_selected_label()
        if not lbl:
            return
        initial = getattr(lbl, field_name)
        chosen = colorchooser.askcolor(color=initial, title=t("color.title"), parent=self)
        if chosen and chosen[1]:
            setattr(lbl, field_name, chosen[1])
            self._load_selected_into_form()
            self._sync_all_overlays()
            save_config(self.app_config)

    def _apply_preset(self, preset_name: str) -> None:
        lbl = self._get_selected_label()
        if not lbl:
            return
        for k, v in PRESETS[preset_name].items():
            setattr(lbl, k, v)
        self._load_selected_into_form()
        self._sync_all_overlays()
        save_config(self.app_config)

    def _on_listbox_select(self, _event: tk.Event) -> None:
        sel = self.listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        if 0 <= idx < len(self.app_config.labels):
            self.selected_id = self.app_config.labels[idx].id
            self._load_selected_into_form()

    def _add_label(self) -> None:
        idx = len(self.app_config.labels) + 1
        mon = self._selected_monitor()
        x = mon.x + 40 + ((idx - 1) * 20) % 160
        y = mon.y + 40 + ((idx - 1) * 20) % 160
        new_lbl = LabelConfig.new_default(text=t("default.label", n=idx), x=x, y=y)
        self.app_config.labels.append(new_lbl)
        self.selected_id = new_lbl.id
        self._sync_all_overlays()
        self._refresh_label_list()
        self._load_selected_into_form()
        save_config(self.app_config)

    def _duplicate_label(self) -> None:
        lbl = self._get_selected_label()
        if not lbl:
            return
        dup = copy.deepcopy(lbl)
        dup.id = LabelConfig.new_default().id
        dup.x += 30
        dup.y += 30
        self.app_config.labels.append(dup)
        self.selected_id = dup.id
        self._sync_all_overlays()
        self._refresh_label_list()
        self._load_selected_into_form()
        save_config(self.app_config)

    def _toggle_visibility(self) -> None:
        lbl = self._get_selected_label()
        if not lbl:
            return
        lbl.visible = not lbl.visible
        self._sync_all_overlays()
        self._refresh_label_list()
        save_config(self.app_config)

    def _delete_label(self) -> None:
        if len(self.app_config.labels) <= 1:
            messagebox.showinfo(
                t("msg.title"), t("msg.keep_one"), parent=self
            )
            return
        lbl = self._get_selected_label()
        if not lbl:
            return
        self.app_config.labels = [x for x in self.app_config.labels if x.id != lbl.id]
        self.selected_id = self.app_config.labels[0].id
        self._sync_all_overlays()
        self._refresh_label_list()
        self._load_selected_into_form()
        save_config(self.app_config)

    def _selected_monitor(self) -> MonitorInfo:
        idx = self.cmb_monitor.current()
        if 0 <= idx < len(self.monitors):
            return self.monitors[idx]
        return self.monitors[0]

    def _refresh_monitors(self) -> None:
        self.monitors = get_monitors()
        self.cmb_monitor.configure(values=[m.label for m in self.monitors])
        if self.monitors:
            self.cmb_monitor.current(0)

    def _snap_to_monitor(self, pos: str) -> None:
        lbl = self._get_selected_label()
        if not lbl:
            return
        mon = self._selected_monitor()
        overlay = self.overlays.get(lbl.id)
        if not overlay:
            return
        w, h = overlay.get_size()
        try:
            margin = max(0, int(self.var_margin.get()))
        except (ValueError, tk.TclError):
            margin = 24

        if pos.endswith("l"):
            x = mon.x + margin
        elif pos.endswith("c"):
            x = mon.x + (mon.width - w) // 2
        else:
            x = mon.x + mon.width - w - margin

        if pos.startswith("t"):
            y = mon.y + margin
        else:
            y = mon.y + mon.height - h - margin

        lbl.x, lbl.y = int(x), int(y)
        self.var_x.set(lbl.x)
        self.var_y.set(lbl.y)
        self._sync_all_overlays()
        save_config(self.app_config)

    def _apply_manual_coords(self) -> None:
        lbl = self._get_selected_label()
        if not lbl:
            return
        try:
            lbl.x = int(self.var_x.get())
            lbl.y = int(self.var_y.get())
        except (ValueError, tk.TclError):
            return
        self._sync_all_overlays()
        save_config(self.app_config)

    def _on_toggle_lock(self) -> None:
        self.app_config.locked = not self.app_config.locked
        self._update_lock_button()
        self._sync_all_overlays()
        save_config(self.app_config)

    def _update_lock_button(self) -> None:
        if self.app_config.locked:
            self.btn_lock.configure(
                text=t("btn.locked"),
                bg=ACCENT_GREEN,
                fg="#FFFFFF",
                activebackground="#15803D",
            )
        else:
            self.btn_lock.configure(
                text=t("btn.unlocked"),
                bg="#D97706",
                fg="#FFFFFF",
                activebackground="#B45309",
            )

    def _on_language_change(self) -> None:
        name = self.var_language.get()
        code = next((c for c, n in LANGUAGES.items() if n == name), i18n.get_language())
        if code == i18n.get_language():
            return
        i18n.set_language(code)
        self.app_config.language = code
        save_config(self.app_config)

        # Reconstruye el panel sin tocar las etiquetas flotantes
        overlay_windows = set(self.overlays.values())
        for child in list(self.winfo_children()):
            if child not in overlay_windows:
                child.destroy()
        self.title(t("app.title"))
        self._build_ui()
        self._refresh_label_list()
        self._load_selected_into_form()
        for overlay in overlay_windows:
            overlay.refresh_language()

    def _on_toggle_topmost(self) -> None:
        self.app_config.always_on_top = self.var_topmost.get()
        self._sync_all_overlays()
        save_config(self.app_config)

    def _on_overlay_moved(self, label_id: str, new_x: int, new_y: int) -> None:
        for lbl in self.app_config.labels:
            if lbl.id == label_id:
                lbl.x = new_x
                lbl.y = new_y
                if label_id == self.selected_id:
                    self.var_x.set(new_x)
                    self.var_y.set(new_y)
                break
        save_config(self.app_config)

    def _on_overlay_selected(self, label_id: str) -> None:
        self.selected_id = label_id
        self._refresh_label_list()
        self._load_selected_into_form()

    def _on_overlay_hidden(self, label_id: str) -> None:
        for lbl in self.app_config.labels:
            if lbl.id == label_id:
                lbl.visible = False
                break
        self._sync_all_overlays()
        self._refresh_label_list()
        save_config(self.app_config)

    def _periodic_topmost_loop(self) -> None:
        if self.app_config.always_on_top:
            for overlay in self.overlays.values():
                overlay.ensure_topmost()
        self.after(1500, self._periodic_topmost_loop)

    def _on_close(self) -> None:
        save_config(self.app_config)
        self.destroy()
