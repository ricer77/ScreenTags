<h1 align="center">🏷️ ScreenTags</h1>

<p align="center">
  <b>Etiquetas flotantes siempre visibles sobre pantallas de monitoreo · multi-monitor · multiidioma</b><br>
  <i>Always-on-top floating labels for monitoring screens · multi-monitor · multi-language</i>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6?logo=windows&logoColor=white" />
  <img src="https://img.shields.io/badge/dependencias-0-success" />
  <img src="https://img.shields.io/badge/i18n-ES%20%7C%20EN%20%7C%20PT-blueviolet" />
  <img src="https://img.shields.io/github/license/ricer77/ScreenTags" />
  <img src="https://github.com/ricer77/ScreenTags/actions/workflows/ci.yml/badge.svg" />
</p>

<p align="center">
  <img src="docs/screenshot.png" alt="ScreenTags — panel de control y etiqueta flotante" width="820" />
</p>

<p align="center">
  <a href="#-español">Español</a> · <a href="#-english">English</a> · <a href="#-português">Português</a>
</p>

---

## 🇪🇸 Español

Aplicación de escritorio para Windows que superpone etiquetas flotantes **siempre encima**, incluso sobre cámaras o reproductores en pantalla completa. Ideal para centrales de monitoreo, salas de control y videowalls.

### Funciones
- **Siempre encima**, incluso sobre pantalla completa.
- **Multi-monitor:** detecta todas las pantallas y acopla etiquetas a esquinas o centro.
- **Modo click-through:** los clics atraviesan las etiquetas y llegan a la aplicación de fondo.
- **Estilos:** fuente, tamaño, colores, borde, opacidad, relleno y punto de estado (verde/rojo/amarillo).
- **Multiidioma:** español, inglés y portugués; detecta el idioma de Windows y se cambia desde el panel.
- **Persistencia segura:** la configuración se guarda en `%APPDATA%\ScreenTags`.

### Uso
```powershell
git clone https://github.com/ricer77/ScreenTags.git
cd ScreenTags
python main.py
```
También puedes hacer doble clic en `ScreenTags.vbs` (sin ventana de consola).

### Compilar ejecutable
```powershell
pip install pyinstaller
pyinstaller ScreenTags.spec
```

---

## 🇬🇧 English

Windows desktop app that shows floating labels **always on top**, even over full-screen cameras or video players. Built for monitoring centers, control rooms and video walls.

**Features:** always on top · multi-monitor snapping · click-through mode · custom styles and status dot · Spanish / English / Portuguese UI (auto-detected) · settings stored safely in `%APPDATA%\ScreenTags`.

```powershell
python main.py
```

---

## 🇧🇷 Português

Aplicativo para Windows que mostra etiquetas flutuantes **sempre no topo**, mesmo sobre câmeras ou players em tela cheia. Ideal para centrais de monitoramento e salas de controle.

**Recursos:** sempre no topo · vários monitores · modo click-through · estilos personalizáveis · interface em espanhol / inglês / português · configurações salvas em `%APPDATA%\ScreenTags`.

```powershell
python main.py
```

---

## 🌍 Agregar un idioma / Add a language

Edita [`screentags/i18n.py`](screentags/i18n.py): agrega el código en `LANGUAGES` y un diccionario con las mismas claves en `_STRINGS`. Las pruebas verifican que no falte ninguna clave.

## 🔒 Seguridad / Security

Sin conexión a internet, sin telemetría y sin dependencias externas. Ver [SECURITY.md](SECURITY.md).

## 👤 Autor / Author

**Cristóbal Delgado Solis** — [@ricer77](https://github.com/ricer77) · [LinkedIn](https://www.linkedin.com/in/cristobal-delgado-solis/)

## 📄 Licencia / License

[MIT](LICENSE) © 2026 Cristóbal Delgado Solis
