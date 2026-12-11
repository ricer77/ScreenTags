# Security Policy / Política de seguridad

## Supported versions

| Version | Supported |
|---------|-----------|
| 1.x     | ✅        |

## Reporting a vulnerability / Reportar una vulnerabilidad

Please **do not open a public issue** for security problems.
Use GitHub's private reporting instead: **Security → Report a vulnerability** in this repository.

Por favor **no abras un issue público** para problemas de seguridad.
Usa el reporte privado de GitHub: **Security → Report a vulnerability** en este repositorio.

## Security design / Diseño de seguridad

- 100% offline: no network access, no telemetry, no external dependencies (Python standard library only).
- User settings are stored in `%APPDATA%\ScreenTags\labels_config.json`, never next to the executable.
- The configuration file is validated on load (types, ranges, colors, size limit), so a corrupted or tampered file cannot crash the app or inject unexpected values.
- Settings are written atomically to avoid corruption.
- Release executables are built **without UPX** to reduce antivirus false positives.
