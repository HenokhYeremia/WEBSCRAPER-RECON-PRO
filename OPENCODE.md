# OPENCODE.md — Project Reference

## Root Structure

```
D:\Python-Project\
├── SCRAPING-DATA\          # WebScraper Recon Pro (main project)
├── WIFI-HACK\              # Empty / placeholder
└── OPENCODE.md             # This file
```

---

## SCRAPING-DATA — WebScraper Recon Pro

GUI-based web reconnaissance & penetration testing tool (PySide6).

### Architecture

| File | Role |
|------|------|
| `main.py` | Entry point. `MainWindow` (PySide6 QMainWindow), dark theme GUI, 4 tabs, `ScrapeWorker` QThread. |
| `scraper.py` | Glue: merges `WebScraperBase` + `ReconMixin` into `WebScraper`. |
| `scraper_core.py` | Core engine: `ScrapeResult` dataclass, `WebScraperBase` (fetch, scrape, export CSV/JSON). |
| `scraper_recon.py` | Recon logic: `ReconMixin` with `scrape_auto()` — 14 recon phases, directory wordlist, CVE map. |
| `scraper_network.py` | Network utils: `whois_lookup`, `dns_records`, `scan_ports`, `ssl_audit` (raw sockets). |

### Build & Config

| File | Purpose |
|------|---------|
| `requirements.txt` | `requests`, `beautifulsoup4`, `PySide6`, `pyinstaller`, `lxml` |
| `build.spec` / `WebScraperPro.spec` | PyInstaller specs |
| `build_exe.bat` | One-click EXE build script |
| `.gitignore` | Python gitignore |

### Conventions

- **Language**: Indonesian (comments, UI labels, variable names)
- **UI**: PySide6 (Qt), dark theme, gradient buttons, color-coded result rows
- **Threading**: `QThread` + signals for background scraping
- **Export**: CSV via `csv.DictWriter`, JSON via `json.dump`
- **Networking**: `requests` for HTTP, raw sockets for WHOIS/SSL, subprocess for DNS
- **Error handling**: try/except with user notifications via `QMessageBox`

### Coding Patterns

- Classes: `WebScraperBase`, `ReconMixin`, `WebScraper(WebScraperBase, ReconMixin)`
- Signals: `update_status`, `update_result`, `update_progress`, `finished`
- Recon phases: numbered list (1–14), each yielding `ScrapeResult` dicts
- All scraping runs through `ScrapeWorker` → `WebScraper` instance

### Sample CSV Data

- `test.csv` — Mojokerto civil registry
- `disduk surabaya.csv` — Surabaya civil registry (284 rows, richest dataset)
- `test 2.csv` — Gresik village info system

---

## WIFI-HACK

Empty. No files. Placeholder / future project.

---

## Workflow Notes

- **Build**: `build_exe.bat` → produces `dist\WebScraperPro.exe`
- **Output**: All export files land in `SCRAPING-DATA\`
- **Dependencies**: Install via `pip install -r requirements.txt`
