<div align="center">

<img src="assets/hacker-banner.svg" width="100%" alt="WebScraper Recon Pro animated banner" />

<br />

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&amp;weight=700&amp;size=22&amp;pause=900&amp;color=00FF9D&amp;center=true&amp;vCenter=true&amp;random=false&amp;width=850&amp;lines=%F0%9F%95%B7%EF%B8%8F+Map+the+web.+See+what+others+miss.;%F0%9F%92%BB+14-phase+automated+recon+workspace;%F0%9F%94%8D+Extract+%E2%80%A2+Analyze+%E2%80%A2+Export;%E2%9A%A1+Built+with+Python+%2B+PySide6" alt="Animated typing introduction" />

<p>
  <img src="https://img.shields.io/badge/Python-3.10%2B-00ff9d?style=for-the-badge&amp;logo=python&amp;logoColor=020617" alt="Python 3.10+" />
  <img src="https://img.shields.io/badge/PySide6-Neon_UI-00d9ff?style=for-the-badge&amp;logo=qt&amp;logoColor=020617" alt="PySide6" />
  <img src="https://img.shields.io/badge/Platform-Windows-b026ff?style=for-the-badge&amp;logo=windows&amp;logoColor=white" alt="Windows" />
  <img src="https://img.shields.io/badge/License-Apache_2.0-f97316?style=for-the-badge&amp;logo=apache&amp;logoColor=white" alt="Apache License 2.0" />
  <img src="https://img.shields.io/badge/Status-READY-22c55e?style=for-the-badge" alt="Status ready" />
</p>

<h3>🟢 SYSTEM ONLINE • 🔵 TARGET LOCKED • 🟣 DATA FLOWING</h3>

<p><strong>Desktop web scraping + reconnaissance workspace with a responsive neon interface.</strong></p>

[⚡ Quick Start](#-quick-start) • [🧩 Features](#-feature-matrix) • [🛠️ Build EXE](#%EF%B8%8F-build-the-exe) • [🛡️ Ethics](#%EF%B8%8F-legal--ethical-use)

</div>

---

## 🕶️ What is this?

**WebScraper Recon Pro** is a dark-themed desktop workspace for structured web extraction and authorized reconnaissance. Feed it a target URL, choose a mode, inspect the findings, filter categories, and export the result. No browser-tab chaos. No terminal-wall anxiety. Just signal. 📡

```text
┌──[operator@recon]─[~]
└─$ target → scan → inspect → filter → export
     🕸️       ⚡        👁️        🔎       📦
```

> [!CAUTION]
> This tool can perform active network and web reconnaissance. Use it only on systems you own or where you have explicit written authorization.

## 🌈 Interface preview

<div align="center">
  <img src="ui-preview.png" width="92%" alt="WebScraper Recon Pro desktop interface" />
  <br />
  <sub>🧬 Neon dark UI • flexible workspace • horizontal navigation for long results</sub>
</div>

## 🧩 Feature matrix

| Signal | Module                 | What it does                                                             |
| :----: | ---------------------- | ------------------------------------------------------------------------ |
|   🤖   | **Full Auto**          | Runs the complete reconnaissance pipeline from one URL                   |
|   🎯   | **Custom Selector**    | Extracts text or attributes using CSS selectors                          |
|   📊   | **Table Extract**      | Converts HTML tables into structured rows and columns                    |
|   🧬   | **Multi Selector**     | Collects multiple named selectors in one operation                       |
|   🧠   | **Page Intelligence**  | Maps metadata, technology clues, content, links, and assets              |
|   📡   | **Network Recon**      | Collects WHOIS, DNS, port, OS, and TLS signals                           |
|   🕳️   | **Hidden Data Mining** | Finds comments, `data-*` attributes, internal IPs, and exposed patterns  |
|   🧯   | **Security Review**    | Checks headers, misconfiguration clues, CVE signals, and attack surface  |
|   🔎   | **Live Filters**       | Narrows Full Auto findings by category                                   |
|   📦   | **Export Engine**      | Writes collected results to CSV or JSON                                  |
|   ↔️   | **Flexible UI**        | Scrolls horizontally when controls or result columns exceed the viewport |
|   🧾   | **Activity Log**       | Shows scan progress and keeps operational feedback separate from results |

<details>
<summary><strong>🛰️ Expand the reconnaissance flow</strong></summary>

```mermaid
flowchart LR
    A[🎯 Target URL] --> B{🧠 Scan Mode}
    B -->|Full Auto| C[⚡ Recon Pipeline]
    B -->|Selector| D[🕷️ DOM Extraction]
    B -->|Table| E[📊 Structured Rows]
    B -->|Multiple| F[🧬 Named Fields]
    C --> G[🔎 Filter Findings]
    D --> G
    E --> G
    F --> G
    G --> H[📦 CSV / JSON]
```

</details>

## ⚡ Quick start

### 1️⃣ Clone and enter the matrix

```powershell
git clone https://github.com/HenokhYeremia/webscraper-recon-pro.git
cd webscraper-recon-pro
```

### 2️⃣ Create an isolated environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 3️⃣ Launch 🚀

```powershell
python main.py
```

## 🛠️ Build the EXE

Fast path:

```powershell
.\build_exe.bat
```

Reproducible non-interactive path:

```powershell
python -m PyInstaller build.spec --clean --noconfirm
```

The executable is generated at `dist/WebScraperPro.exe`. Build products are intentionally ignored by Git; publish the EXE through **GitHub Releases**, not source history. 📦

## 🗂️ Project layout

```text
SCRAPING-DATA/
├── 🖥️ main.py                  # PySide6 interface and worker lifecycle
├── 🕷️ scraper.py               # Public scraper facade
├── 🧱 scraper_core.py          # Core extraction and export logic
├── 🧠 scraper_recon.py         # Automated reconnaissance phases
├── 📡 scraper_network.py       # Network intelligence helpers
├── 🏗️ build.spec               # Canonical PyInstaller build
├── 📦 requirements.txt         # Python dependencies
├── 🎨 assets/                  # README visuals
└── 🧪 .github/workflows/       # Automated syntax verification
```

## 🧪 Pre-push check

```powershell
python -m py_compile main.py scraper.py scraper_core.py scraper_recon.py scraper_network.py
git status --short
```

Expected Git hygiene:

- ✅ Source, workflow, README, build spec, and UI preview are tracked.
- 🚫 Local CSV/JSON scan results remain ignored.
- 🚫 `.env`, virtual environments, cache, `build/`, `dist/`, and EXE files remain ignored.
- 🔐 Never commit target data, credentials, tokens, or private assessment reports.

## 🛡️ Legal & ethical use

```diff
+ Scan assets you own.
+ Get explicit permission before testing third-party systems.
+ Respect scope, rate limits, privacy, and local law.
- Do not use collected information for unauthorized access.
- Do not publish secrets or personal data discovered during a scan.
```

The operator is responsible for every target and action. This project is intended for authorized security assessment, defensive research, education, and legitimate data extraction. 🛡️

## 🤝 Contributing

Issues and pull requests are welcome when they include a clear reproduction, scoped change, and verification notes. Keep modules focused, preserve the worker-thread UI model, and run the pre-push check before opening a PR. 🧪

## 📜 License

Licensed under the **Apache License 2.0**. You may use, modify, and distribute this project under its terms. Keep the license and attribution notices with redistributed copies. See [LICENSE](LICENSE) and [NOTICE](NOTICE).

The license grants software rights; it does not authorize scanning systems without permission. The legal and ethical requirements above still apply to every operator. 🛡️

---

<div align="center">

### `> CONNECTION CLOSED — LEAVE NO DIRTY WORKTREE_` 👾

![Made with Python](https://img.shields.io/badge/MADE_WITH-PYTHON-00ff9d?style=flat-square)
![Hacker vibe](https://img.shields.io/badge/VIBE-HACKER-b026ff?style=flat-square)
![Authorized use only](https://img.shields.io/badge/ACCESS-AUTHORIZED_ONLY-ff3366?style=flat-square)

<sub>🕸️ Observe carefully. Extract responsibly. Document everything. 🕸️</sub>

</div>
