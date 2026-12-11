"""Ventana flotante (overlay) para cada etiqueta sobre la pantalla."""

from __future__ import annotations

import tkinter as tk
from typing import Callable, Optional

from .config_manager import LabelConfig
from .i18n import t
from .win32_utils import get_hwnd, reinforce_topmost, set_overlay_styles

DOT_COLORS = {
    "green": "#22C55E",
    "red": "#EF4444",
    "yellow": "#FACC15",
}


class OverlayLabelWindow(tk.Toplevel):
    """Ventana sin bordes siempre encima que muestra una etiqueta."""

    def __init__(
        self,
        master: tk.Misc,
        config: LabelConfig,
        locked: bool,
        always_on_top: bool,
        on_move: Callable[[str, int, int], None],
        on_select: Callable[[str], None],
        on_hide: Callable[[str], None],
    ) -> None:
        super().__init__(master)
        self.config_data = config
        self.locked = locked
        self.always_on_top = always_on_top
        self.on_move = on_move
        self.on_select = on_select
        self.on_hide = on_hide

        self._drag_start_x = 0
        self._drag_start_y = 0
        self._win_start_x = 0
        self._win_start_y = 0
        self._dragging = False
        self._hwnd: Optional[int] = None

        self.overrideredirect(True)
        self.withdraw()

        self._border_frame = tk.Frame(self, bd=0, highlightthickness=0)
        self._border_frame.pack(fill="both", expand=True)

        self._inner_frame = tk.Frame(self._border_frame, bd=0, highlightthickness=0)
        self._inner_frame.pack(fill="both", expand=True)

        self._dot_canvas = tk.Canvas(
            self._inner_frame,
            width=14,
            height=14,
            bd=0,
            highlightthickness=0,
        )
        self._text_label = tk.Label(self._inner_frame, justify="left", bd=0)

        self._context_menu = tk.Menu(self, tearoff=0)
        self._context_menu.add_command(
            label=t("menu.edit"),
            command=lambda: self.on_select(self.config_data.id),
        )
        self._context_menu.add_command(
            label=t("menu.hide"),
            command=lambda: self.on_hide(self.config_data.id),
        )

        for widget in (self, self._border_frame, self._inner_frame, self._dot_canvas, self._text_label):
            widget.bind("<ButtonPress-1>", self._on_press)
            widget.bind("<B1-Motion>", self._on_drag)
            widget.bind("<ButtonRelease-1>", self._on_release)
            widget.bind("<Double-Button-1>", self._on_double_click)
            widget.bind("<Button-3>", self._on_right_click)

        self.apply_config(config, locked, always_on_top)

    def apply_config(self, config: LabelConfig, locked: bool, always_on_top: bool) -> None:
        self.config_data = config
        self.locked = locked
        self.always_on_top = always_on_top

        bw = max(0, int(config.border_width))
        border_col = config.border_color if bw > 0 else config.bg_color
        self._border_frame.configure(bg=border_col)
        self._inner_frame.pack_configure(padx=bw, pady=bw)
        self._inner_frame.configure(bg=config.bg_color)

        display_text = config.text.upper() if config.uppercase else config.text
        weight = "bold" if config.bold else "normal"
        font_tuple = (config.font_family, max(8, int(config.font_size)), weight)

        # Indicador de estado opcional
        self._dot_canvas.pack_forget()
        self._text_label.pack_forget()

        if config.status_dot in DOT_COLORS:
            dot_size = max(10, min(22, int(config.font_size * 0.55)))
            self._dot_canvas.configure(
                width=dot_size,
                height=dot_size,
                bg=config.bg_color,
            )
            self._dot_canvas.delete("all")
            pad = 2
            self._dot_canvas.create_oval(
                pad,
                pad,
                dot_size - pad,
                dot_size - pad,
                fill=DOT_COLORS[config.status_dot],
                outline="",
            )
            self._dot_canvas.pack(
                side="left",
                padx=(config.pad_x, max(6, config.pad_x // 2)),
                pady=config.pad_y,
            )
            text_left_pad = 0
        else:
            text_left_pad = config.pad_x

        self._text_label.configure(
            text=display_text if display_text.strip() else " ",
            bg=config.bg_color,
            fg=config.fg_color,
            font=font_tuple,
        )
        self._text_label.pack(
            side="left",
            padx=(text_left_pad, config.pad_x),
            pady=config.pad_y,
        )

        cursor = "arrow" if locked else "fleur"
        for widget in (self, self._border_frame, self._inner_frame, self._dot_canvas, self._text_label):
            widget.configure(cursor=cursor)

        self.wm_attributes("-alpha", max(0.15, min(1.0, float(config.opacity))))
        self.wm_attributes("-topmost", always_on_top)

        self.update_idletasks()
        self.geometry(f"+{int(config.x)}+{int(config.y)}")

        if config.visible:
            self.deiconify()
            self.update_idletasks()
            self._hwnd = get_hwnd(self)
            set_overlay_styles(self._hwnd, click_through=locked, topmost=always_on_top)
        else:
            self.withdraw()

    def refresh_language(self) -> None:
        """Actualiza los textos del menú contextual tras cambiar de idioma."""
        self._context_menu.entryconfigure(0, label=t("menu.edit"))
        self._context_menu.entryconfigure(1, label=t("menu.hide"))

    def ensure_topmost(self) -> None:
        if self.config_data.visible and self.always_on_top:
            if not self._hwnd:
                self._hwnd = get_hwnd(self)
            reinforce_topmost(self._hwnd)

    def get_size(self) -> tuple[int, int]:
        self.update_idletasks()
        return self.winfo_reqwidth(), self.winfo_reqheight()

    def _on_press(self, event: tk.Event) -> None:
        if self.locked:
            return
        self._dragging = True
        self._drag_start_x = event.x_root
        self._drag_start_y = event.y_root
        self._win_start_x = self.winfo_x()
        self._win_start_y = self.winfo_y()
        self.on_select(self.config_data.id)

    def _on_drag(self, event: tk.Event) -> None:
        if self.locked or not self._dragging:
            return
        dx = event.x_root - self._drag_start_x
        dy = event.y_root - self._drag_start_y
        new_x = self._win_start_x + dx
        new_y = self._win_start_y + dy
        self.geometry(f"+{new_x}+{new_y}")

    def _on_release(self, event: tk.Event) -> None:
        if self.locked or not self._dragging:
            return
        self._dragging = False
        self.on_move(self.config_data.id, self.winfo_x(), self.winfo_y())

    def _on_double_click(self, event: tk.Event) -> None:
        if not self.locked:
            self.on_select(self.config_data.id)

    def _on_right_click(self, event: tk.Event) -> None:
        if not self.locked:
            self._context_menu.tk_popup(event.x_root, event.y_root)
