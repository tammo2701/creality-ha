# Changelog

All notable changes to this project will be documented in this file.

## [1.0.0] - 2026-12-26

### Added
- Initial release of the **Creality 3D Printer** Home Assistant custom integration (`creality_printer`) supporting Ender-5 S1, Ender-3 V3, K1 series, and other Creality printers.
- Support for **Moonraker / Klipper** (default port `7125`) and **Creality Wi-Fi Box WebSocket** (default port `9999`).
- Print control buttons: **Start Print**, **Pause Print**, **Stop Print**.
- Sensors: Print status, Remaining time (duration), Remaining time (`HH:MM:SS`), ETA, Progress (`%`), Current file, Nozzle temperature, Bed temperature.
- Live camera entity supporting **MJPEG streams**, **JPEG snapshots**, and **RTSP/RTMP streams**.
- UI config flow and options flow with English and German translations.
- HACS metadata (`hacs.json`) and GitHub Actions validation workflow (`hassfest` & HACS).