"""Punto de entrada: python -m screentags"""

from __future__ import annotations

from .win32_utils import enable_dpi_awareness


def main() -> None:
    enable_dpi_awareness()
    from .control_panel import MonitorLabelApp

    app = MonitorLabelApp()
    app.mainloop()


if __name__ == "__main__":
    main()
