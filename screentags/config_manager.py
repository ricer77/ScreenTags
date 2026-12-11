"""Gestión de configuración y persistencia de etiquetas.

La configuración se guarda en la carpeta del usuario (%APPDATA%\\ScreenTags),
nunca junto al ejecutable, y se valida al cargarla para que un archivo
dañado o manipulado no pueda romper la aplicación.
"""

from __future__ import annotations

import json
import os
import re
import tempfile
import uuid
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List

from . import i18n

APP_NAME = "ScreenTags"
MAX_LABELS = 50
MAX_TEXT_LENGTH = 200
MAX_CONFIG_BYTES = 512 * 1024
STATUS_DOTS = ("none", "green", "red", "yellow")
_HEX_COLOR = re.compile(r"^#[0-9A-Fa-f]{6}$")


def _config_dir() -> Path:
    base = os.environ.get("APPDATA") or str(Path.home())
    return Path(base) / APP_NAME


CONFIG_PATH = _config_dir() / "labels_config.json"


@dataclass
class LabelConfig:
    id: str
    text: str = "CAMERA 1"
    x: int = 40
    y: int = 40
    visible: bool = True
    uppercase: bool = True
    font_family: str = "Segoe UI"
    font_size: int = 24
    bold: bool = True
    bg_color: str = "#0B0D10"
    fg_color: str = "#FFFFFF"
    border_color: str = "#2A2F38"
    border_width: int = 2
    pad_x: int = 18
    pad_y: int = 8
    opacity: float = 0.92
    status_dot: str = "none"  # "none", "green", "red", "yellow"

    @classmethod
    def new_default(cls, text: str = "CAMERA 1", x: int = 40, y: int = 40) -> "LabelConfig":
        return cls(id=uuid.uuid4().hex[:8], text=text, x=x, y=y)


@dataclass
class AppConfig:
    locked: bool = False
    always_on_top: bool = True
    language: str = ""  # vacío = detectar idioma del sistema
    labels: List[LabelConfig] = field(default_factory=list)


# Las claves se traducen con i18n.t("preset.<clave>")
PRESETS: Dict[str, dict] = {
    "classic": {
        "bg_color": "#0B0D10", "fg_color": "#FFFFFF", "border_color": "#2A2F38",
        "border_width": 2, "opacity": 0.94, "status_dot": "none", "bold": True, "uppercase": True,
    },
    "live": {
        "bg_color": "#11161D", "fg_color": "#F3F6FA", "border_color": "#2B3645",
        "border_width": 1, "opacity": 0.85, "status_dot": "green", "bold": True, "uppercase": True,
    },
    "alert": {
        "bg_color": "#7F1D1D", "fg_color": "#FFFFFF", "border_color": "#EF4444",
        "border_width": 2, "opacity": 0.94, "status_dot": "red", "bold": True, "uppercase": True,
    },
    "subtle": {
        "bg_color": "#000000", "fg_color": "#E5E7EB", "border_color": "#000000",
        "border_width": 0, "opacity": 0.65, "status_dot": "none", "bold": False, "uppercase": False,
    },
}


# ---------- Validación ----------

def _int(value: Any, default: int, lo: int, hi: int) -> int:
    try:
        return max(lo, min(hi, int(value)))
    except (TypeError, ValueError):
        return default


def _float(value: Any, default: float, lo: float, hi: float) -> float:
    try:
        return max(lo, min(hi, float(value)))
    except (TypeError, ValueError):
        return default


def _color(value: Any, default: str) -> str:
    return value if isinstance(value, str) and _HEX_COLOR.match(value) else default


def _str(value: Any, default: str, max_len: int) -> str:
    return value[:max_len] if isinstance(value, str) else default


def _sanitize_label(raw: Any) -> LabelConfig:
    d = LabelConfig.new_default()
    if not isinstance(raw, dict):
        return d
    label_id = raw.get("id")
    return LabelConfig(
        id=label_id if isinstance(label_id, str) and re.fullmatch(r"[0-9a-f]{8}", label_id) else d.id,
        text=_str(raw.get("text"), d.text, MAX_TEXT_LENGTH),
        x=_int(raw.get("x"), d.x, -32000, 32000),
        y=_int(raw.get("y"), d.y, -32000, 32000),
        visible=bool(raw.get("visible", d.visible)),
        uppercase=bool(raw.get("uppercase", d.uppercase)),
        font_family=_str(raw.get("font_family"), d.font_family, 64),
        font_size=_int(raw.get("font_size"), d.font_size, 8, 120),
        bold=bool(raw.get("bold", d.bold)),
        bg_color=_color(raw.get("bg_color"), d.bg_color),
        fg_color=_color(raw.get("fg_color"), d.fg_color),
        border_color=_color(raw.get("border_color"), d.border_color),
        border_width=_int(raw.get("border_width"), d.border_width, 0, 20),
        pad_x=_int(raw.get("pad_x"), d.pad_x, 2, 100),
        pad_y=_int(raw.get("pad_y"), d.pad_y, 2, 100),
        opacity=_float(raw.get("opacity"), d.opacity, 0.15, 1.0),
        status_dot=raw.get("status_dot") if raw.get("status_dot") in STATUS_DOTS else "none",
    )


def _default_config() -> AppConfig:
    # Primera etiqueta en el idioma de Windows (el que usará la app al iniciar)
    text = i18n.t_for(i18n.detect_system_language(), "default.label", n=1)
    return AppConfig(labels=[LabelConfig.new_default(text=text)])


# ---------- Carga y guardado ----------

def load_config(path: Path = CONFIG_PATH) -> AppConfig:
    """Carga la configuración desde disco o crea una inicial."""
    if not path.exists():
        cfg = _default_config()
        save_config(cfg, path)
        return cfg

    try:
        if path.stat().st_size > MAX_CONFIG_BYTES:
            return _default_config()
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return _default_config()
    if not isinstance(raw, dict):
        return _default_config()

    raw_labels = raw.get("labels")
    labels = [_sanitize_label(item) for item in (raw_labels if isinstance(raw_labels, list) else [])]
    labels = labels[:MAX_LABELS] or [LabelConfig.new_default()]
    language = raw.get("language")
    return AppConfig(
        locked=bool(raw.get("locked", False)),
        always_on_top=bool(raw.get("always_on_top", True)),
        language=language if isinstance(language, str) and len(language) <= 5 else "",
        labels=labels,
    )


def save_config(cfg: AppConfig, path: Path = CONFIG_PATH) -> None:
    """Guarda la configuración de forma atómica (no se corrompe si se corta la luz)."""
    payload = {
        "locked": cfg.locked,
        "always_on_top": cfg.always_on_top,
        "language": cfg.language,
        "labels": [asdict(lbl) for lbl in cfg.labels],
    }
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=".tmp_", suffix=".json")
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=2, ensure_ascii=False)
        os.replace(tmp, path)
    except OSError:
        pass
