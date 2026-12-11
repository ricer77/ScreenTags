"""Pruebas de configuración (validación/seguridad) y de traducciones."""

import json
import tempfile
import unittest
from pathlib import Path

from screentags import i18n
from screentags.config_manager import MAX_LABELS, MAX_TEXT_LENGTH, load_config, save_config


class ConfigTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "labels_config.json"

    def tearDown(self):
        self.tmp.cleanup()

    def test_creates_default_when_missing(self):
        cfg = load_config(self.path)
        self.assertEqual(len(cfg.labels), 1)
        self.assertTrue(self.path.exists())
        expected = i18n.t_for(i18n.detect_system_language(), "default.label", n=1)
        self.assertEqual(cfg.labels[0].text, expected)

    def test_roundtrip(self):
        cfg = load_config(self.path)
        cfg.labels[0].text = "Entrada norte"
        cfg.language = "pt"
        save_config(cfg, self.path)
        again = load_config(self.path)
        self.assertEqual(again.labels[0].text, "Entrada norte")
        self.assertEqual(again.language, "pt")

    def test_corrupted_file_falls_back(self):
        self.path.write_text("{ esto no es json", encoding="utf-8")
        self.assertEqual(len(load_config(self.path).labels), 1)

    def test_malicious_values_are_sanitized(self):
        bad = {
            "labels": [{
                "id": "../../etc",
                "text": "A" * 1_000,
                "x": "abc",
                "font_size": 99999,
                "bg_color": "red; rm -rf /",
                "opacity": -5,
                "status_dot": "purple",
            }] * (MAX_LABELS + 20),
        }
        self.path.write_text(json.dumps(bad), encoding="utf-8")
        cfg = load_config(self.path)
        self.assertEqual(len(cfg.labels), MAX_LABELS)
        lbl = cfg.labels[0]
        self.assertRegex(lbl.id, r"^[0-9a-f]{8}$")
        self.assertEqual(len(lbl.text), MAX_TEXT_LENGTH)
        self.assertEqual(lbl.x, 40)
        self.assertEqual(lbl.font_size, 120)
        self.assertEqual(lbl.bg_color, "#0B0D10")
        self.assertEqual(lbl.opacity, 0.15)
        self.assertEqual(lbl.status_dot, "none")


class I18nTests(unittest.TestCase):
    def test_all_languages_have_same_keys(self):
        base = set(i18n._STRINGS[i18n.DEFAULT_LANGUAGE])
        for code in i18n.LANGUAGES:
            self.assertEqual(set(i18n._STRINGS[code]), base, code)

    def test_translate_and_fallback(self):
        i18n.set_language("es")
        self.assertEqual(i18n.t("btn.delete"), "Eliminar")
        self.assertEqual(i18n.t("default.label", n=3), "CÁMARA 3")
        self.assertEqual(i18n.set_language("xx"), i18n.DEFAULT_LANGUAGE)


if __name__ == "__main__":
    unittest.main()
