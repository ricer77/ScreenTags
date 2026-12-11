"""Traducciones de la interfaz (español, inglés y portugués)."""

from __future__ import annotations

import ctypes
import locale
from typing import Dict

DEFAULT_LANGUAGE = "en"

LANGUAGES: Dict[str, str] = {
    "es": "Español",
    "en": "English",
    "pt": "Português",
}

_STRINGS: Dict[str, Dict[str, str]] = {
    "es": {
        "app.title": "ScreenTags — Etiquetas sobre pantallas",
        "app.header": "Etiquetas sobre pantallas",
        "btn.minimize": "Minimizar panel",
        "chk.topmost": "Siempre encima",
        "btn.locked": "🔒 Bloqueado (click-through)",
        "btn.unlocked": "🔓 Desbloqueado (arrastrable)",
        "lbl.language": "Idioma:",
        "list.title": "Etiquetas activas",
        "list.empty_text": "(Sin texto)",
        "btn.new": "+ Nueva",
        "btn.duplicate": "Duplicar",
        "btn.toggle": "Mostrar / Ocultar",
        "btn.delete": "Eliminar",
        "sec.text": "Texto de la etiqueta",
        "chk.uppercase": "MAYÚSCULAS",
        "lbl.presets": "Estilos rápidos:",
        "sec.appearance": "Apariencia",
        "lbl.font": "Fuente:",
        "lbl.size": "Tamaño:",
        "chk.bold": "Negrita",
        "lbl.dot": "Punto:",
        "lbl.bg": "Fondo:",
        "lbl.fg": "Texto:",
        "lbl.border": "Borde:",
        "lbl.opacity": "Opacidad:",
        "lbl.padding": "Relleno X/Y:",
        "sec.monitor": "Monitor y posición",
        "lbl.screen": "Pantalla:",
        "btn.detect": "↻ Detectar",
        "lbl.margin": "Margen:",
        "snap.tl": "↖ Arriba izq.",
        "snap.tc": "↑ Arriba centro",
        "snap.tr": "↗ Arriba der.",
        "snap.bl": "↙ Abajo izq.",
        "snap.bc": "↓ Abajo centro",
        "snap.br": "↘ Abajo der.",
        "btn.apply_xy": "Aplicar X/Y",
        "hint": "Tip: con las etiquetas desbloqueadas puedes arrastrarlas con el mouse a cualquier pantalla.",
        "dot.none": "Ninguno",
        "dot.green": "Verde (en vivo)",
        "dot.red": "Rojo (alerta)",
        "dot.yellow": "Amarillo (aviso)",
        "preset.classic": "Clásico",
        "preset.live": "En vivo",
        "preset.alert": "Alerta roja",
        "preset.subtle": "Discreto",
        "color.title": "Seleccionar color",
        "msg.title": "Etiquetas",
        "msg.keep_one": "Debe quedar al menos una etiqueta en la lista.",
        "menu.edit": "Editar en el panel",
        "menu.hide": "Ocultar etiqueta",
        "monitor.name": "Monitor {index}: {width}x{height}",
        "monitor.primary": " (principal)",
        "default.label": "CÁMARA {n}",
    },
    "en": {
        "app.title": "ScreenTags — On-screen labels",
        "app.header": "On-screen labels",
        "btn.minimize": "Minimize panel",
        "chk.topmost": "Always on top",
        "btn.locked": "🔒 Locked (click-through)",
        "btn.unlocked": "🔓 Unlocked (draggable)",
        "lbl.language": "Language:",
        "list.title": "Active labels",
        "list.empty_text": "(No text)",
        "btn.new": "+ New",
        "btn.duplicate": "Duplicate",
        "btn.toggle": "Show / Hide",
        "btn.delete": "Delete",
        "sec.text": "Label text",
        "chk.uppercase": "UPPERCASE",
        "lbl.presets": "Quick styles:",
        "sec.appearance": "Appearance",
        "lbl.font": "Font:",
        "lbl.size": "Size:",
        "chk.bold": "Bold",
        "lbl.dot": "Dot:",
        "lbl.bg": "Background:",
        "lbl.fg": "Text:",
        "lbl.border": "Border:",
        "lbl.opacity": "Opacity:",
        "lbl.padding": "Padding X/Y:",
        "sec.monitor": "Monitor and position",
        "lbl.screen": "Screen:",
        "btn.detect": "↻ Detect",
        "lbl.margin": "Margin:",
        "snap.tl": "↖ Top left",
        "snap.tc": "↑ Top center",
        "snap.tr": "↗ Top right",
        "snap.bl": "↙ Bottom left",
        "snap.bc": "↓ Bottom center",
        "snap.br": "↘ Bottom right",
        "btn.apply_xy": "Apply X/Y",
        "hint": "Tip: while unlocked, you can drag labels with the mouse onto any screen.",
        "dot.none": "None",
        "dot.green": "Green (live)",
        "dot.red": "Red (alert)",
        "dot.yellow": "Yellow (warning)",
        "preset.classic": "Classic",
        "preset.live": "Live",
        "preset.alert": "Red alert",
        "preset.subtle": "Subtle",
        "color.title": "Choose color",
        "msg.title": "Labels",
        "msg.keep_one": "At least one label must remain in the list.",
        "menu.edit": "Edit in panel",
        "menu.hide": "Hide label",
        "monitor.name": "Monitor {index}: {width}x{height}",
        "monitor.primary": " (primary)",
        "default.label": "CAMERA {n}",
    },
    "pt": {
        "app.title": "ScreenTags — Etiquetas na tela",
        "app.header": "Etiquetas na tela",
        "btn.minimize": "Minimizar painel",
        "chk.topmost": "Sempre no topo",
        "btn.locked": "🔒 Bloqueado (click-through)",
        "btn.unlocked": "🔓 Desbloqueado (arrastável)",
        "lbl.language": "Idioma:",
        "list.title": "Etiquetas ativas",
        "list.empty_text": "(Sem texto)",
        "btn.new": "+ Nova",
        "btn.duplicate": "Duplicar",
        "btn.toggle": "Mostrar / Ocultar",
        "btn.delete": "Excluir",
        "sec.text": "Texto da etiqueta",
        "chk.uppercase": "MAIÚSCULAS",
        "lbl.presets": "Estilos rápidos:",
        "sec.appearance": "Aparência",
        "lbl.font": "Fonte:",
        "lbl.size": "Tamanho:",
        "chk.bold": "Negrito",
        "lbl.dot": "Ponto:",
        "lbl.bg": "Fundo:",
        "lbl.fg": "Texto:",
        "lbl.border": "Borda:",
        "lbl.opacity": "Opacidade:",
        "lbl.padding": "Espaçamento X/Y:",
        "sec.monitor": "Monitor e posição",
        "lbl.screen": "Tela:",
        "btn.detect": "↻ Detectar",
        "lbl.margin": "Margem:",
        "snap.tl": "↖ Superior esq.",
        "snap.tc": "↑ Superior centro",
        "snap.tr": "↗ Superior dir.",
        "snap.bl": "↙ Inferior esq.",
        "snap.bc": "↓ Inferior centro",
        "snap.br": "↘ Inferior dir.",
        "btn.apply_xy": "Aplicar X/Y",
        "hint": "Dica: com as etiquetas desbloqueadas você pode arrastá-las com o mouse para qualquer tela.",
        "dot.none": "Nenhum",
        "dot.green": "Verde (ao vivo)",
        "dot.red": "Vermelho (alerta)",
        "dot.yellow": "Amarelo (aviso)",
        "preset.classic": "Clássico",
        "preset.live": "Ao vivo",
        "preset.alert": "Alerta vermelho",
        "preset.subtle": "Discreto",
        "color.title": "Selecionar cor",
        "msg.title": "Etiquetas",
        "msg.keep_one": "Deve restar pelo menos uma etiqueta na lista.",
        "menu.edit": "Editar no painel",
        "menu.hide": "Ocultar etiqueta",
        "monitor.name": "Monitor {index}: {width}x{height}",
        "monitor.primary": " (principal)",
        "default.label": "CÂMERA {n}",
    },
}

_current = DEFAULT_LANGUAGE


def detect_system_language() -> str:
    """Devuelve el idioma del sistema si está soportado; si no, inglés."""
    code = ""
    try:
        lang_id = ctypes.windll.kernel32.GetUserDefaultUILanguage()
        code = locale.windows_locale.get(lang_id, "")
    except (AttributeError, OSError):
        code = (locale.getlocale()[0] or "")
    prefix = code[:2].lower()
    return prefix if prefix in LANGUAGES else DEFAULT_LANGUAGE


def set_language(code: str) -> str:
    global _current
    _current = code if code in LANGUAGES else DEFAULT_LANGUAGE
    return _current


def get_language() -> str:
    return _current


def t_for(language: str, key: str, **kwargs: object) -> str:
    """Traduce una clave a un idioma concreto (con respaldo en inglés)."""
    text = _STRINGS.get(language, {}).get(key) or _STRINGS[DEFAULT_LANGUAGE].get(key, key)
    return text.format(**kwargs) if kwargs else text


def t(key: str, **kwargs: object) -> str:
    """Traduce una clave al idioma actual (con respaldo en inglés)."""
    return t_for(_current, key, **kwargs)
