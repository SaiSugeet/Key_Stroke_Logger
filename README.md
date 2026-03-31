# ⌨️ KeyLogger Pro

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/Platform-Linux-informational?style=for-the-badge&logo=linux&logoColor=white)
![GUI](https://img.shields.io/badge/GUI-Tkinter-orange?style=for-the-badge)
![License](https://img.shields.io/badge/License-Personal%20Use-red?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Active-brightgreen?style=for-the-badge)
![Version](https://img.shields.io/badge/Version-1.0.0-blueviolet?style=for-the-badge)

> A professional, feature-rich GUI-based keystroke logger built with Python and Tkinter.  
> Designed for personal use, productivity analysis, and typing habit research — on your own device.

---

## 📌 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Screenshots](#-screenshots)
- [Tech Stack](#-tech-stack)
- [Installation](#-installation)
- [Usage](#-usage)
- [Export Formats](#-export-formats)
- [Session Storage](#-session-storage)
- [Roadmap](#-roadmap)
- [Legal & Ethical Notice](#-legal--ethical-notice)
- [Author](#-author)

---

## 🧠 Overview

**KeyLogger Pro** is a dual-mode (GUI) keystroke logging tool built entirely in Python. It captures every keypress in real time, logs it with timestamps and metadata, and presents everything through a clean, dark/light themed graphical interface.

It was built as a personal productivity and security research tool — to understand typing habits, measure speed, and analyze key usage patterns over time. All session data is stored locally on your machine.

---

## ✨ Features

### 🎯 Core Capture Engine
- Real-time keystroke capture using `pynput`
- Captures **key press** and **key release** events separately
- Handles **alphanumeric, symbol, special, and modifier keys** with readable labels
- Session-based logging — each recording is its own named session with start/end timestamps
- Fully threaded — capture runs in the background while the GUI stays smooth and responsive

### 📋 Live Feed Tab
- Scrollable real-time feed showing every keypress as it happens
- **Color-coded** key types:
  - Normal keys — default text color
  - Symbol keys — highlighted in yellow
  - Special keys (Enter, Backspace, Tab, arrows) — highlighted in accent blue
  - Modifier keys (Ctrl, Shift, Alt) — highlighted in orange
- **Idle markers** — automatically inserted when no key is pressed for 5+ seconds
- **Milestone banners** — displayed at 100, 250, 500, 1000, 2500, 5000 and 10,000 keystrokes
- **Clipboard snapshot** — when Ctrl+C or Ctrl+V is detected, the clipboard content is captured and shown inline
- **Auto-scroll toggle** — pin to bottom or scroll freely

### 📊 Statistics Tab
- **Total Keystrokes** — live count for the current session
- **Words Per Minute (WPM)** — calculated in real time using space-press frequency
- **Session Duration** — live timer showing elapsed time
- **Backspace Count** — tracks deletion frequency
- **Top Keys Table** — sortable table showing the most frequently pressed keys with count and percentage

### 🔥 Heatmap Tab
- Full **keyboard heatmap** rendered on a canvas
- Each key on a QWERTY layout is colored by press frequency
- Color intensity scales from cool (unused) to hot (most pressed)
- Updates live as you type
- Redraws automatically on window resize

### 🗂️ Session History Tab
- Lists all saved sessions with name, date, duration, and keystroke count
- **Double-click** any session to preview its full log in a popup window
- **Export** any past session to JSON, TXT, or CSV
- **Delete** individual sessions directly from the UI
- One-click **Refresh** to reload from disk

### 🔒 Security & Privacy
- Optional **Session Password Lock** — prompts for a password before starting or viewing sessions
- Password is stored as a **SHA-256 hash** — never in plain text
- All data is saved **locally only** — no network calls, no telemetry, no cloud

### 🌗 Theme
- Full **Dark / Light theme** toggle
- Implemented entirely via `ttk.Style` — no direct `bg=` on ttk widgets (fully compatible with Python 3.13 + tkinter 8.6)

### 💾 Auto-Save
- Active sessions are **automatically saved to disk every 30 seconds**
- Prevents data loss on crash or accidental close

### 🔍 Search & Filter
- Live filter bar above the feed — filter displayed keystrokes by key name or active window
- Filters update in real time as you type

### 🏷️ App Context Tagging
- Each keypress is tagged with the **active window title** at the time of the press
- Uses `xdotool` under the hood (Linux native)
- Visible in the live feed, statistics table, and all export formats

---

## 📸 Screenshots

> Screenshots will be added after the first public release.

---

## 🛠️ Tech Stack

| Component | Technology |
|---|---|
| Language | Python 3.10+ |
| GUI Framework | Tkinter + ttk (clam theme) |
| Keyboard Capture | pynput |
| Window Detection | xdotool (subprocess) |
| Clipboard Access | xclip (subprocess) |
| Data Storage | JSON (stdlib) |
| Export Formats | JSON, TXT, CSV (stdlib) |
| Password Hashing | hashlib SHA-256 (stdlib) |
| Threading | threading (stdlib) |
| WPM Graph *(planned)* | matplotlib *(future release)* |

---

## ⚙️ Installation

### Prerequisites

- Python 3.10 or higher
- Linux (tested on **Parrot OS MATE** and **Kali Linux**)
- `xdotool` and `xclip` for window detection and clipboard features

### Step 1 — Clone the Repository

```bash
git clone https://github.com/SaiSugeet/Key_Stroke_Logger.git
cd Key_Stroke_Logger
```

### Step 2 — Install System Dependencies

```bash
sudo apt-get update
sudo apt-get install python3-tk xdotool xclip -y --fix-missing
```

> **Parrot OS / Kali Linux Note:**  
> These distros ship without `python3-tk` by default. The `--fix-missing` flag skips any broken mirror packages and installs only what is needed.

### Step 3 — Install Python Dependencies

```bash
pip install pynput --break-system-packages
```

### Step 4 — Run

```bash
python3 keylogger.py
```

---

## 🚀 Usage

### Starting a Session

1. Launch the app with `python3 keylogger.py`
2. Optionally enter a **session name** in the input field (auto-named if left blank)
3. Click **START** — the status indicator will change to `RECORDING`
4. Type anywhere on your system — all keystrokes are captured globally
5. Click **PAUSE** to temporarily suspend capture without ending the session
6. Click **STOP** to end the session — it is automatically saved to disk

### Viewing Live Data

- Switch between tabs: **Live Feed**, **Statistics**, **Heatmap**, **History**
- Use the **Filter** bar to search keystrokes by key name or window name
- Toggle **Auto-scroll** to pin the feed to the latest entry

### Exporting a Session

- Click **[^] Export** in the top bar to export the **current active session**
- Or go to the **History** tab, select a past session, and click **Export**
- Choose your format: `json`, `txt`, or `csv`
- A file dialog will open to choose the save location

### Setting a Password Lock

- Click **[#] Set Lock** in the top bar
- Enter a password — it is hashed with SHA-256 and stored in memory for the session
- The lock prompt will appear each time you click **START**
- Leave the password blank to remove the lock

---

## 📁 Export Formats

### JSON
Fully structured export with all metadata per keystroke.

```json
{
  "session_id": "20260331_142200",
  "session_name": "my_session",
  "started": "2026-03-31T14:22:00",
  "ended": "2026-03-31T14:45:00",
  "total_keystrokes": 843,
  "duration_seconds": 1380.0,
  "keystrokes": [
    {
      "id": 1,
      "timestamp": "2026-03-31T14:22:03.221",
      "key": "h",
      "key_type": "alpha",
      "event": "press",
      "window": "Visual Studio Code"
    }
  ],
  "idle_gaps": []
}
```

### TXT
Clean, human-readable log file. One line per keypress with timestamp, key, and active window.

```
Session: my_session
Started: 2026-03-31T14:22:00
Total keystrokes: 843
Duration: 23:00
============================================================

[14:22:03] h                    Visual Studio Code
[14:22:03] e                    Visual Studio Code
[14:22:04] l                    Visual Studio Code
```

### CSV
Spreadsheet-ready format. One row per keystroke event — compatible with Excel, LibreOffice, and pandas.

```
id,timestamp,key,key_type,event,window,clipboard
1,2026-03-31T14:22:03.221,h,alpha,press,Visual Studio Code,
2,2026-03-31T14:22:03.310,e,alpha,press,Visual Studio Code,
```

---

## 💾 Session Storage

All sessions are automatically saved to:

```
~/.keylogger_pro/sessions/
```

Each session is stored as a `.json` file named by its timestamp ID (e.g. `20260331_142200.json`).  
Sessions persist across app restarts and can be previewed, exported, or deleted from the **History** tab at any time.

---

## 🛣️ Roadmap

| Feature | Status |
|---|---|
| Real-time keystroke capture | ✅ Complete |
| Live Feed with color coding | ✅ Complete |
| Key Heatmap | ✅ Complete |
| Statistics panel | ✅ Complete |
| Session History | ✅ Complete |
| Export (JSON / TXT / CSV) | ✅ Complete |
| App Context Tagging | ✅ Complete |
| Idle Detection | ✅ Complete |
| Session Password Lock | ✅ Complete |
| Dark / Light Theme | ✅ Complete |
| Auto-save | ✅ Complete |
| Search & Filter | ✅ Complete |
| Clipboard Snapshot | ✅ Complete |
| Keystroke Milestones | ✅ Complete |
| **WPM Graph (matplotlib)** | 🔜 Planned — v1.1.0 |
| **Word cloud of most typed words** | 🔜 Planned — v1.2.0 |
| **CLI mode** | 🔜 Planned — v1.2.0 |
| **Export to HTML report** | 🔜 Planned — v1.2.0 |

> **Note on WPM Graph:**  
> The WPM Graph tab is included in the current UI. It requires `matplotlib` to render the live chart. If `matplotlib` is not installed, the tab displays a placeholder message. Full matplotlib integration with an embedded live WPM-over-time chart is planned for **v1.1.0**.
>
> To install matplotlib ahead of time:
> ```bash
> pip install matplotlib --break-system-packages
> ```

---

## ⚖️ Legal & Ethical Notice

> ⚠️ **Please read carefully before use.**

This tool was built for **personal use only** — on devices and systems that **you own**.

### ✅ Acceptable Use
- Monitoring your own typing habits and productivity
- Measuring your own WPM and key usage patterns
- Security research in isolated or personal lab environments
- Learning and experimentation on your own machine

### ❌ Not Acceptable
- Installing or running this tool on **any device you do not own**
- Capturing keystrokes of **any person without their explicit consent**
- Using this tool for credential harvesting, surveillance, or any malicious purpose
- Deploying on shared, public, or corporate systems without authorization

### 📜 Legal Reference
Unauthorized keystroke logging may violate:
- **IT Act 2000** — India
- **Computer Fraud and Abuse Act (CFAA)** — United States
- **Computer Misuse Act 1990** — United Kingdom
- **EU Directive on Attacks Against Information Systems**

**The author (SaiSugeet) accepts no responsibility whatsoever for misuse of this tool. You are solely and fully accountable for ensuring your use is lawful.**

---

## 👤 Author

**SaiSugeet**

- GitHub: [@SaiSugeet](https://github.com/SaiSugeet)
- Email: [saisugeet20044@gmail.com](mailto:saisugeet20044@gmail.com)
- Repository: [Key_Stroke_Logger](https://github.com/SaiSugeet/Key_Stroke_Logger)

---

## 🤝 Contributing

This is a personal project. Suggestions, bug reports, and feature ideas are welcome.

1. Fork the repository
2. Create a feature branch:
   ```bash
   git checkout -b feature/your-feature-name
   ```
3. Make focused, well-commented changes
4. Test on your local Linux environment
5. Open a pull request with a clear description of what was changed and why

---

## 📝 Changelog

### v1.0.0 — Initial Release

**Features shipped:**
- Real-time keystroke capture via pynput
- Live Feed with color-coded key types (alpha, symbol, special, modifier)
- Key Heatmap — canvas-rendered QWERTY keyboard with frequency-based color intensity
- Statistics panel — total keys, WPM, duration, backspace count, top keys table
- Session History — list, preview, export, delete past sessions
- Export to JSON, TXT, and CSV
- App Context Tagging via xdotool
- Idle Detection with 5-second threshold and feed markers
- Session Password Lock with SHA-256 hashing
- Dark / Light theme via ttk.Style (Python 3.13 + tkinter 8.6 compatible)
- Auto-save every 30 seconds
- Live Search & Filter on the feed
- Clipboard Snapshot on Ctrl+C / Ctrl+V detection
- Keystroke Milestones at 100, 250, 500, 1000, 2500, 5000, 10000

**Known limitations in v1.0.0:**
- WPM Graph tab requires matplotlib — shows placeholder if not installed (planned for v1.1.0)

---

<div align="center">
  <sub>Built with Python on Parrot OS | Personal use only | © 2026 SaiSugeet</sub>
</div>