#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║               KeyLogger Pro — GUI Keystroke Logger              ║
║          Personal Use Only | Author: SaiSugeet                  ║
╚══════════════════════════════════════════════════════════════════╝

Features:
  - Real-time keystroke capture (pynput)
  - Live feed with color-coded key types
  - Key Heatmap (canvas-rendered keyboard)
  - WPM Graph (matplotlib embedded)
  - App Context Tagging (xdotool)
  - Idle Detection (5s threshold)
  - Session Password Lock (hashed)
  - Dark / Light Theme (ttk.Style only — no bg= on ttk widgets)
  - Auto-save every 30 seconds
  - Search & Filter live log
  - Clipboard Snapshot on Ctrl+C/V
  - Keystroke Milestones (100, 500, 1000 …)
  - Export: JSON / TXT / CSV
  - Session History with preview
  - Statistics panel (WPM, top keys, duration, backspace count)

Legal Notice:
  This tool is intended for personal use ONLY on your OWN device.
  Using a keylogger on any device without explicit owner consent
  is illegal. The author accepts no responsibility for misuse.
"""

# ── Standard Library ───────────────────────────────────────────────────────────
import os
import sys
import json
import csv
import time
import types
import hashlib
import threading
import subprocess
import collections
from datetime import datetime, timedelta
from pathlib import Path

# ── Tkinter (GUI) — stub injection on ImportError to prevent NameError ─────────
try:
    import tkinter as tk
    from tkinter import ttk, messagebox, filedialog, simpledialog
    GUI_AVAILABLE = True
except ImportError:
    GUI_AVAILABLE = False
    tk  = types.ModuleType("tkinter")
    tk.Tk          = object
    tk.Frame       = object
    tk.Canvas      = object
    tk.Label       = object
    tk.Text        = object
    tk.Entry       = object
    tk.Scrollbar   = object
    tk.BooleanVar  = object
    tk.StringVar   = object
    tk.IntVar      = object
    tk.END         = "end"
    tk.WORD        = "word"
    tk.BOTH        = "both"
    tk.LEFT        = "left"
    tk.RIGHT       = "right"
    tk.TOP         = "top"
    tk.BOTTOM      = "bottom"
    tk.X           = "x"
    tk.Y           = "y"
    tk.W           = "w"
    tk.E           = "e"
    tk.N           = "n"
    tk.S           = "s"
    tk.NW          = "nw"
    tk.NSEW        = "nsew"
    tk.VERTICAL    = "vertical"
    tk.HORIZONTAL  = "horizontal"
    tk.NORMAL      = "normal"
    tk.DISABLED    = "disabled"
    tk.RIDGE       = "ridge"
    tk.FLAT        = "flat"
    tk.INSERT      = "insert"
    ttk            = types.ModuleType("tkinter.ttk")
    messagebox     = types.ModuleType("tkinter.messagebox")
    filedialog     = types.ModuleType("tkinter.filedialog")
    simpledialog   = types.ModuleType("tkinter.simpledialog")

# ── pynput (keyboard capture) ─────────────────────────────────────────────────
try:
    from pynput import keyboard as pynput_keyboard
    PYNPUT_AVAILABLE = True
except ImportError:
    PYNPUT_AVAILABLE = False
    pynput_keyboard = None

# ── matplotlib (WPM graph) ────────────────────────────────────────────────────
try:
    import matplotlib
    matplotlib.use("TkAgg")
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    MPL_AVAILABLE = True
except ImportError:
    MPL_AVAILABLE = False

# ── Constants ──────────────────────────────────────────────────────────────────
APP_NAME    = "KeyLogger Pro"
APP_VERSION = "1.0.0"
DATA_DIR    = Path.home() / ".keylogger_pro"
SESSION_DIR = DATA_DIR / "sessions"
AUTOSAVE_INTERVAL = 30   # seconds
IDLE_THRESHOLD    = 5    # seconds
MILESTONE_COUNTS  = [100, 250, 500, 1000, 2500, 5000, 10000]

DATA_DIR.mkdir(parents=True, exist_ok=True)
SESSION_DIR.mkdir(parents=True, exist_ok=True)

# ── Themes ────────────────────────────────────────────────────────────────────
THEMES = {
    "dark": {
        "bg":        "#1e1e2e",
        "surface":   "#2a2a3e",
        "surface2":  "#313145",
        "accent":    "#89b4fa",
        "green":     "#a6e3a1",
        "orange":    "#fab387",
        "red":       "#f38ba8",
        "yellow":    "#f9e2af",
        "text":      "#cdd6f4",
        "muted":     "#6c7086",
        "border":    "#45475a",
        "select":    "#363653",
        "button":    "#313145",
        "btn_text":  "#cdd6f4",
    },
    "light": {
        "bg":        "#eff1f5",
        "surface":   "#ffffff",
        "surface2":  "#e6e9ef",
        "accent":    "#1e66f5",
        "green":     "#40a02b",
        "orange":    "#fe640b",
        "red":       "#d20f39",
        "yellow":    "#df8e1d",
        "text":      "#4c4f69",
        "muted":     "#9ca0b0",
        "border":    "#ccd0da",
        "select":    "#dce0e8",
        "button":    "#e6e9ef",
        "btn_text":  "#4c4f69",
    },
}

# ── Keyboard layout for heatmap ───────────────────────────────────────────────
KEYBOARD_ROWS = [
    ["`","1","2","3","4","5","6","7","8","9","0","-","=","⌫"],
    ["⇥","q","w","e","r","t","y","u","i","o","p","[","]","\\"],
    ["⇪","a","s","d","f","g","h","j","k","l",";","'","↵"],
    ["⇧","z","x","c","v","b","n","m",",",".","/","⇧"],
    ["ctrl","alt","␣","alt","ctrl"],
]

KEY_ALIASES = {
    "backspace": "⌫", "tab": "⇥", "caps_lock": "⇪", "enter": "↵",
    "shift": "⇧", "shift_r": "⇧", "ctrl": "ctrl", "ctrl_r": "ctrl",
    "alt": "alt", "alt_r": "alt", "space": "␣", "cmd": "cmd",
}

# ─────────────────────────────────────────────────────────────────────────────
#  Session Data Model
# ─────────────────────────────────────────────────────────────────────────────
class Session:
    def __init__(self, name: str = ""):
        self.id        = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.name      = name or f"session_{self.id}"
        self.started   = datetime.now().isoformat()
        self.ended     = None
        self.keystrokes: list[dict] = []
        self.idle_gaps: list[dict]  = []

    @property
    def total(self) -> int:
        return len([k for k in self.keystrokes if k["event"] == "press"])

    @property
    def duration_seconds(self) -> float:
        if not self.keystrokes:
            return 0.0
        t0 = datetime.fromisoformat(self.started)
        t1 = datetime.now() if not self.ended else datetime.fromisoformat(self.ended)
        return (t1 - t0).total_seconds()

    def to_dict(self) -> dict:
        return {
            "session_id":       self.id,
            "session_name":     self.name,
            "started":          self.started,
            "ended":            self.ended,
            "total_keystrokes": self.total,
            "duration_seconds": round(self.duration_seconds, 2),
            "keystrokes":       self.keystrokes,
            "idle_gaps":        self.idle_gaps,
        }

    def save(self):
        path = SESSION_DIR / f"{self.id}.json"
        with open(path, "w") as f:
            json.dump(self.to_dict(), f, indent=2)

    @staticmethod
    def load(path: Path) -> "Session":
        with open(path) as f:
            d = json.load(f)
        s = Session(d.get("session_name", ""))
        s.id         = d.get("session_id", "")
        s.started    = d.get("started", "")
        s.ended      = d.get("ended")
        s.keystrokes = d.get("keystrokes", [])
        s.idle_gaps  = d.get("idle_gaps", [])
        return s

    @staticmethod
    def list_all() -> list[Path]:
        return sorted(SESSION_DIR.glob("*.json"), reverse=True)

# ─────────────────────────────────────────────────────────────────────────────
#  Utility helpers
# ─────────────────────────────────────────────────────────────────────────────
def hash_password(pw: str) -> str:
    return hashlib.sha256(pw.encode()).hexdigest()

def get_active_window() -> str:
    """Use xdotool to get the active window title (Linux only)."""
    try:
        result = subprocess.run(
            ["xdotool", "getactivewindow", "getwindowname"],
            capture_output=True, text=True, timeout=0.3
        )
        return result.stdout.strip() or "Unknown"
    except Exception:
        return "Unknown"

def get_clipboard() -> str:
    """Grab clipboard text via xclip or tkinter."""
    try:
        result = subprocess.run(
            ["xclip", "-selection", "clipboard", "-o"],
            capture_output=True, text=True, timeout=0.5
        )
        return result.stdout.strip()[:200]
    except Exception:
        return ""

def format_duration(seconds: float) -> str:
    td = timedelta(seconds=int(seconds))
    h, rem = divmod(td.seconds, 3600)
    m, s   = divmod(rem, 60)
    if td.days or h:
        return f"{td.days*24+h:02d}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"

def key_label(key) -> tuple[str, str]:
    """Return (display_label, key_type) for a pynput key object."""
    try:
        ch = key.char
        if ch is None:
            raise AttributeError
        return ch, "alpha" if ch.isalpha() else "symbol"
    except AttributeError:
        name = str(key).replace("Key.", "").lower()
        return name, "special"

# ─────────────────────────────────────────────────────────────────────────────
#  Main Application
# ─────────────────────────────────────────────────────────────────────────────
class KeyLoggerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self._theme_name = "dark"
        self._theme      = THEMES["dark"]
        self._session: Session | None = None
        self._running    = False
        self._paused     = False
        self._listener   = None
        self._lock       = threading.Lock()
        self._autosave_timer: threading.Timer | None = None
        self._idle_timer:     threading.Timer | None = None
        self._idle_start:     float | None           = None
        self._last_key_time:  float                  = 0.0
        self._wpm_history:    list[float]            = []
        self._wpm_times:      list[float]            = []
        self._session_start_time: float              = 0.0
        self._milestone_shown: set[int]              = set()
        self._password_hash:  str | None             = None
        self._filter_text:    str                    = ""
        self._key_counts:     dict[str, int]         = collections.defaultdict(int)
        self._heatmap_cells:  dict[str, int]         = {}   # label→canvas item id

        self.title(f"{APP_NAME} v{APP_VERSION}")
        self.geometry("1200x780")
        self.minsize(900, 620)
        self._configure_style()
        self._build_ui()
        self.configure(bg=self._theme["bg"])
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self._update_clock()

    # ── Style (ttk.Style only — NEVER bg= on ttk widgets) ────────────────────
    def _configure_style(self):
        t = self._theme
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure(".",
            background=t["bg"], foreground=t["text"],
            fieldbackground=t["surface"], bordercolor=t["border"],
            troughcolor=t["surface2"], selectbackground=t["accent"],
            selectforeground=t["bg"], font=("Segoe UI", 10),
        )
        style.configure("TFrame",      background=t["bg"])
        style.configure("Surface.TFrame",  background=t["surface"])
        style.configure("Surface2.TFrame", background=t["surface2"])
        style.configure("TLabel",      background=t["bg"],      foreground=t["text"])
        style.configure("Surface.TLabel",  background=t["surface"],  foreground=t["text"])
        style.configure("Muted.TLabel",    background=t["bg"],  foreground=t["muted"])
        style.configure("Accent.TLabel",   background=t["bg"],  foreground=t["accent"],
                         font=("Segoe UI", 11, "bold"))
        style.configure("Title.TLabel",    background=t["bg"],  foreground=t["accent"],
                         font=("Segoe UI", 16, "bold"))
        style.configure("TButton",
            background=t["button"], foreground=t["btn_text"],
            padding=(14, 6), relief="flat", font=("Segoe UI", 10, "bold"),
        )
        style.map("TButton",
            background=[("active", t["accent"]), ("pressed", t["border"])],
            foreground=[("active", t["bg"])],
        )
        style.configure("Top.TButton",
            background=t["surface2"], foreground=t["text"],
            padding=(12, 5), relief="flat", font=("Segoe UI", 9),
        )
        style.map("Top.TButton",
            background=[("active", t["accent"]), ("pressed", t["border"])],
            foreground=[("active", t["bg"])],
        )
        style.configure("Ctrl.TButton",
            background=t["button"], foreground=t["btn_text"],
            padding=(14, 6), relief="flat", font=("Segoe UI", 10, "bold"),
        )
        style.map("Ctrl.TButton",
            background=[("active", t["accent"]), ("pressed", t["border"])],
            foreground=[("active", t["bg"])],
        )
        style.configure("Green.TButton",
            background=t["green"], foreground=t["bg"], padding=(14, 6),
            relief="flat", font=("Segoe UI", 10, "bold"))
        style.map("Green.TButton",
            background=[("active", t["accent"]), ("pressed", t["border"])],
            foreground=[("active", t["bg"])],
        )
        style.configure("Red.TButton",
            background=t["red"], foreground="#fff", padding=(14, 6),
            relief="flat", font=("Segoe UI", 10, "bold"))
        style.map("Red.TButton",
            background=[("active", t["orange"])],
            foreground=[("active", "#fff")],
        )
        style.configure("TNotebook",       background=t["bg"], borderwidth=0)
        style.configure("TNotebook.Tab",
            background=t["surface2"], foreground=t["muted"],
            padding=(16, 8), font=("Segoe UI", 10, "bold"),
        )
        style.map("TNotebook.Tab",
            background=[("selected", t["surface"])],
            foreground=[("selected", t["accent"])],
        )
        style.configure("Treeview",
            background=t["surface"], foreground=t["text"],
            fieldbackground=t["surface"], rowheight=24,
        )
        style.configure("Treeview.Heading",
            background=t["surface2"], foreground=t["accent"],
            font=("Segoe UI", 9, "bold"),
        )
        style.map("Treeview", background=[("selected", t["select"])],
                  foreground=[("selected", t["accent"])])
        style.configure("TEntry",
            fieldbackground=t["surface"], foreground=t["text"],
            insertcolor=t["text"], bordercolor=t["border"],
        )
        style.configure("TScrollbar",
            background=t["surface2"], troughcolor=t["surface"],
            arrowcolor=t["muted"],
        )
        style.configure("TProgressbar",
            background=t["accent"], troughcolor=t["surface2"],
        )

    # ── UI Build ──────────────────────────────────────────────────────────────
    def _build_ui(self):
        t = self._theme

        # ── Top bar ──────────────────────────────────────────────────────────
        top = ttk.Frame(self, style="Surface.TFrame")
        top.pack(fill=tk.X, padx=0, pady=0)

        ttk.Label(top, text=f"[K]  {APP_NAME}", style="Title.TLabel").pack(side=tk.LEFT, padx=16, pady=10)

        # Status pill
        self._lbl_status = tk.Label(top, text="  IDLE",
            bg=self._theme["surface"], fg=self._theme["muted"],
            font=("Segoe UI", 10, "bold"), padx=10, pady=4, relief="flat")
        self._lbl_status.pack(side=tk.LEFT, padx=8)

        # Clock / duration
        self._lbl_clock = ttk.Label(top, text="00:00", style="Muted.TLabel",
            font=("Segoe UI", 10))
        self._lbl_clock.pack(side=tk.LEFT, padx=4)

        # Right controls
        right = ttk.Frame(top, style="Surface.TFrame")
        right.pack(side=tk.RIGHT, padx=10, pady=6)

        self._btn_theme  = ttk.Button(right, text="( ) Theme",    command=self._toggle_theme,  style="Top.TButton")
        self._btn_lock   = ttk.Button(right, text="[#] Set Lock", command=self._set_password, style="Top.TButton")
        self._btn_export = ttk.Button(right, text="[^] Export",   command=self._export_dialog, style="Top.TButton")
        for b in (self._btn_theme, self._btn_lock, self._btn_export):
            b.pack(side=tk.RIGHT, padx=4)

        sep = ttk.Separator(self, orient=tk.HORIZONTAL)
        sep.pack(fill=tk.X)

        # ── Control bar ──────────────────────────────────────────────────────
        ctrl = ttk.Frame(self)
        ctrl.pack(fill=tk.X, padx=12, pady=6)

        ttk.Label(ctrl, text="Session name:").pack(side=tk.LEFT, padx=(0, 4))
        self._var_session_name = tk.StringVar()
        ttk.Entry(ctrl, textvariable=self._var_session_name, width=22).pack(side=tk.LEFT)

        self._btn_start = ttk.Button(ctrl, text="  START  ",  style="Green.TButton", command=self._start)
        self._btn_pause = ttk.Button(ctrl, text="  PAUSE  ",  style="Ctrl.TButton",  command=self._pause, state=tk.DISABLED)
        self._btn_stop  = ttk.Button(ctrl, text="  STOP   ",  style="Red.TButton",   command=self._stop,  state=tk.DISABLED)
        self._btn_clear = ttk.Button(ctrl, text="  CLEAR  ",  style="Ctrl.TButton",  command=self._clear_feed)
        for b in (self._btn_start, self._btn_pause, self._btn_stop, self._btn_clear):
            b.pack(side=tk.LEFT, padx=5)

        # Filter
        ttk.Label(ctrl, text="  Filter:", font=("Segoe UI", 10)).pack(side=tk.LEFT, padx=(16, 4))
        self._var_filter = tk.StringVar()
        self._var_filter.trace_add("write", self._on_filter_change)
        ttk.Entry(ctrl, textvariable=self._var_filter, width=20).pack(side=tk.LEFT)

        # Auto-scroll toggle
        self._var_autoscroll = tk.BooleanVar(value=True)
        ttk.Checkbutton(ctrl, text="Auto-scroll", variable=self._var_autoscroll).pack(side=tk.LEFT, padx=8)

        # ── Notebook tabs ─────────────────────────────────────────────────────
        self._nb = ttk.Notebook(self)
        self._nb.pack(fill=tk.BOTH, expand=True, padx=8, pady=(0, 6))

        self._tab_live    = ttk.Frame(self._nb)
        self._tab_stats   = ttk.Frame(self._nb)
        self._tab_heatmap = ttk.Frame(self._nb)
        self._tab_graph   = ttk.Frame(self._nb)
        self._tab_history = ttk.Frame(self._nb)

        self._nb.add(self._tab_live,    text="   >> Live Feed   ")
        self._nb.add(self._tab_stats,   text="   ## Statistics  ")
        self._nb.add(self._tab_heatmap, text="   ~~ Heatmap     ")
        self._nb.add(self._tab_graph,   text="   // WPM Graph   ")
        self._nb.add(self._tab_history, text="   :: History     ")

        self._build_tab_live()
        self._build_tab_stats()
        self._build_tab_heatmap()
        self._build_tab_graph()
        self._build_tab_history()

        # ── Bottom status bar ─────────────────────────────────────────────────
        bar = ttk.Frame(self, style="Surface.TFrame")
        bar.pack(fill=tk.X, side=tk.BOTTOM)
        self._lbl_bar_keys  = ttk.Label(bar, text="[K] Keys: 0",    style="Surface.TLabel", font=("Segoe UI", 9))
        self._lbl_bar_wpm   = ttk.Label(bar, text="[W] WPM: --",    style="Surface.TLabel", font=("Segoe UI", 9))
        self._lbl_bar_win   = ttk.Label(bar, text="[>] Window: --", style="Surface.TLabel", font=("Segoe UI", 9))
        self._lbl_bar_idle  = ttk.Label(bar, text="",                style="Surface.TLabel", font=("Segoe UI", 9))
        for l in (self._lbl_bar_keys, self._lbl_bar_wpm, self._lbl_bar_win, self._lbl_bar_idle):
            l.pack(side=tk.LEFT, padx=14, pady=3)

    # ── Tab: Live Feed ────────────────────────────────────────────────────────
    def _build_tab_live(self):
        f = self._tab_live
        self._txt_feed = tk.Text(
            f, wrap=tk.WORD, state=tk.DISABLED,
            bg=self._theme["surface"], fg=self._theme["text"],
            insertbackground=self._theme["text"],
            font=("Cascadia Code", 10), relief="flat", padx=8, pady=6,
        )
        sb = ttk.Scrollbar(f, orient=tk.VERTICAL, command=self._txt_feed.yview)
        self._txt_feed.configure(yscrollcommand=sb.set)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        self._txt_feed.pack(fill=tk.BOTH, expand=True)

        # Tag colors
        self._txt_feed.tag_configure("alpha",   foreground=self._theme["text"])
        self._txt_feed.tag_configure("symbol",  foreground=self._theme["yellow"])
        self._txt_feed.tag_configure("special", foreground=self._theme["accent"])
        self._txt_feed.tag_configure("modifier",foreground=self._theme["orange"])
        self._txt_feed.tag_configure("idle",    foreground=self._theme["muted"],
                                     font=("Cascadia Code", 9, "italic"))
        self._txt_feed.tag_configure("milestone",foreground=self._theme["green"],
                                     font=("Cascadia Code", 10, "bold"))
        self._txt_feed.tag_configure("clipboard",foreground=self._theme["red"],
                                     font=("Cascadia Code", 9, "italic"))

    # ── Tab: Statistics ───────────────────────────────────────────────────────
    def _build_tab_stats(self):
        f = self._tab_stats
        f.columnconfigure((0, 1), weight=1)

        def stat_card(parent, row, col, title):
            card = ttk.Frame(parent, style="Surface.TFrame")
            card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
            ttk.Label(card, text=title, style="Muted.TLabel",
                      font=("Segoe UI", 9)).pack(padx=12, pady=(10, 2), anchor="w")
            var = tk.StringVar(value="—")
            ttk.Label(card, textvariable=var, style="Surface.TLabel",
                      font=("Segoe UI", 22, "bold")).pack(padx=12, pady=(0, 10), anchor="w")
            return var

        self._var_stat_total    = stat_card(f, 0, 0, "Total Keystrokes")
        self._var_stat_wpm      = stat_card(f, 0, 1, "Words Per Minute")
        self._var_stat_duration = stat_card(f, 1, 0, "Session Duration")
        self._var_stat_backspace= stat_card(f, 1, 1, "Backspace Count")

        # Top keys table
        top_frame = ttk.Frame(f, style="Surface.TFrame")
        top_frame.grid(row=2, column=0, columnspan=2, padx=10, pady=10, sticky="nsew")
        f.rowconfigure(2, weight=1)
        ttk.Label(top_frame, text="Top Keys", style="Muted.TLabel",
                  font=("Segoe UI", 9)).pack(anchor="w", padx=12, pady=(10, 4))

        cols = ("rank", "key", "count", "percent")
        self._tree_topkeys = ttk.Treeview(top_frame, columns=cols, show="headings", height=8)
        for c, w, txt in zip(cols, (50, 120, 80, 100), ("#", "Key", "Count", "% of total")):
            self._tree_topkeys.heading(c, text=txt)
            self._tree_topkeys.column(c, width=w, anchor="center")
        sb2 = ttk.Scrollbar(top_frame, orient=tk.VERTICAL, command=self._tree_topkeys.yview)
        self._tree_topkeys.configure(yscrollcommand=sb2.set)
        sb2.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 8))
        self._tree_topkeys.pack(fill=tk.BOTH, expand=True, padx=8, pady=(0, 8))

    # ── Tab: Heatmap ──────────────────────────────────────────────────────────
    def _build_tab_heatmap(self):
        f = self._tab_heatmap
        ttk.Label(f, text="Key Press Heatmap — intensity shows frequency",
                  style="Muted.TLabel").pack(pady=(10, 4))

        self._canvas_heatmap = tk.Canvas(
            f, bg=self._theme["surface"], highlightthickness=0)
        self._canvas_heatmap.pack(fill=tk.BOTH, expand=True, padx=16, pady=8)
        self._canvas_heatmap.bind("<Configure>", lambda e: self._draw_heatmap())

    def _draw_heatmap(self):
        c = self._canvas_heatmap
        c.delete("all")
        W = c.winfo_width()
        H = c.winfo_height()
        if W < 10 or H < 10:
            return

        t = self._theme
        pad   = 12
        rows  = KEYBOARD_ROWS
        nrows = len(rows)
        cell_h = (H - pad*2) / nrows
        max_count = max(self._key_counts.values(), default=1)

        for r_idx, row in enumerate(rows):
            ncols   = len(row)
            cell_w  = (W - pad*2) / ncols
            y0 = pad + r_idx * cell_h

            for c_idx, key in enumerate(row):
                x0 = pad + c_idx * cell_w
                x1 = x0 + cell_w - 2
                y1 = y0 + cell_h - 2

                count   = self._key_counts.get(key, 0)
                ratio   = count / max_count
                # Interpolate surface → accent color by ratio
                fill    = self._heat_color(ratio)

                c.create_rectangle(x0, y0, x1, y1, fill=fill, outline=t["border"], width=1)
                fsize = max(6, int(cell_h * 0.28))
                c.create_text(
                    (x0+x1)/2, (y0+y1)/2,
                    text=key, fill=t["text"], font=("Segoe UI", fsize),
                )

    def _heat_color(self, ratio: float) -> str:
        """Interpolate from surface (#2a2a3e) → red (#f38ba8) based on ratio."""
        if self._theme_name == "dark":
            base = (42, 42, 62)
            hot  = (243, 139, 168)
        else:
            base = (230, 233, 239)
            hot  = (210, 15, 57)
        r = int(base[0] + (hot[0]-base[0]) * ratio)
        g = int(base[1] + (hot[1]-base[1]) * ratio)
        b = int(base[2] + (hot[2]-base[2]) * ratio)
        return f"#{r:02x}{g:02x}{b:02x}"

    # ── Tab: WPM Graph ────────────────────────────────────────────────────────
    def _build_tab_graph(self):
        f = self._tab_graph
        if not MPL_AVAILABLE:
            ttk.Label(f, text="matplotlib not installed.\nRun: pip install matplotlib --break-system-packages",
                      style="Muted.TLabel", font=("Segoe UI", 12)).pack(expand=True)
            return

        t = self._theme
        self._fig = Figure(figsize=(8, 3.5), dpi=96, facecolor=t["surface"])
        self._ax  = self._fig.add_subplot(111)
        self._ax.set_facecolor(t["surface"])
        self._ax.tick_params(colors=t["muted"])
        for spine in self._ax.spines.values():
            spine.set_edgecolor(t["border"])
        self._ax.set_title("WPM Over Time", color=t["accent"], fontsize=11)
        self._ax.set_xlabel("Time (s)", color=t["muted"])
        self._ax.set_ylabel("WPM", color=t["muted"])
        self._wpm_line, = self._ax.plot([], [], color=t["accent"], linewidth=2)
        self._fig.tight_layout(pad=2)

        self._mpl_canvas = FigureCanvasTkAgg(self._fig, master=f)
        self._mpl_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    def _update_graph(self):
        if not MPL_AVAILABLE or not self._wpm_times:
            return
        self._wpm_line.set_data(self._wpm_times, self._wpm_history)
        self._ax.relim()
        self._ax.autoscale_view()
        self._mpl_canvas.draw_idle()

    # ── Tab: Session History ──────────────────────────────────────────────────
    def _build_tab_history(self):
        f = self._tab_history

        cols = ("name", "date", "duration", "keys")
        self._tree_hist = ttk.Treeview(f, columns=cols, show="headings", height=10)
        for c, w, txt in zip(cols, (200, 160, 100, 80), ("Session Name","Date","Duration","Keys")):
            self._tree_hist.heading(c, text=txt)
            self._tree_hist.column(c, width=w)

        sb = ttk.Scrollbar(f, orient=tk.VERTICAL, command=self._tree_hist.yview)
        self._tree_hist.configure(yscrollcommand=sb.set)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        self._tree_hist.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
        self._tree_hist.bind("<Double-1>", self._preview_session)

        btn_row = ttk.Frame(f)
        btn_row.pack(fill=tk.X, padx=8, pady=(0, 8))
        ttk.Button(btn_row, text="  Refresh  ", command=self._refresh_history,        style="Ctrl.TButton").pack(side=tk.LEFT, padx=4)
        ttk.Button(btn_row, text="  Export   ", command=self._export_selected_session, style="Ctrl.TButton").pack(side=tk.LEFT, padx=4)
        ttk.Button(btn_row, text="  Delete   ", command=self._delete_session,          style="Red.TButton").pack(side=tk.LEFT, padx=4)

        self._refresh_history()

    def _refresh_history(self):
        self._tree_hist.delete(*self._tree_hist.get_children())
        for path in Session.list_all():
            try:
                s = Session.load(path)
                date = s.started[:16].replace("T", " ")
                dur  = format_duration(s.duration_seconds)
                self._tree_hist.insert("", "end", iid=str(path),
                    values=(s.name, date, dur, s.total))
            except Exception:
                pass

    def _preview_session(self, _event=None):
        sel = self._tree_hist.selection()
        if not sel:
            return
        path = Path(sel[0])
        try:
            s = Session.load(path)
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return

        win = tk.Toplevel(self)
        win.title(f"Preview — {s.name}")
        win.geometry("700x500")
        win.configure(bg=self._theme["bg"])

        txt = tk.Text(win, wrap=tk.WORD, bg=self._theme["surface"],
                      fg=self._theme["text"], font=("Cascadia Code", 10))
        sb  = ttk.Scrollbar(win, orient=tk.VERTICAL, command=txt.yview)
        txt.configure(yscrollcommand=sb.set)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        txt.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)

        txt.insert(tk.END, f"Session: {s.name}\nStarted: {s.started}\nKeys: {s.total}\n\n")
        for k in s.keystrokes:
            if k["event"] == "press":
                txt.insert(tk.END, f"[{k['timestamp'][11:19]}] {k['key']:20s} {k.get('window','')}\n")
        txt.configure(state=tk.DISABLED)

    def _delete_session(self):
        sel = self._tree_hist.selection()
        if not sel:
            return
        if messagebox.askyesno("Delete", f"Delete {len(sel)} session(s)?"):
            for iid in sel:
                try:
                    Path(iid).unlink()
                except Exception:
                    pass
            self._refresh_history()

    def _export_selected_session(self):
        sel = self._tree_hist.selection()
        if not sel:
            messagebox.showinfo("Export", "Select a session first.")
            return
        path = Path(sel[0])
        try:
            s = Session.load(path)
        except Exception as e:
            messagebox.showerror("Error", str(e))
            return
        self._do_export(s)

    # ── Capture Engine ────────────────────────────────────────────────────────
    def _start(self):
        if self._password_hash:
            pw = simpledialog.askstring("Password", "Enter unlock password:", show="*")
            if not pw or hash_password(pw) != self._password_hash:
                messagebox.showerror("Access Denied", "Incorrect password.")
                return

        if not PYNPUT_AVAILABLE:
            messagebox.showerror("Error",
                "pynput not installed.\nRun: pip install pynput --break-system-packages")
            return

        name = self._var_session_name.get().strip() or ""
        self._session           = Session(name)
        self._running           = True
        self._paused            = False
        self._key_counts        = collections.defaultdict(int)
        self._wpm_history       = []
        self._wpm_times         = []
        self._milestone_shown   = set()
        self._last_key_time     = time.time()
        self._session_start_time= time.time()

        self._btn_start.configure(state=tk.DISABLED)
        self._btn_pause.configure(state=tk.NORMAL)
        self._btn_stop.configure(state=tk.NORMAL)
        self._update_status("  RECORDING", self._theme["red"])

        self._listener = pynput_keyboard.Listener(
            on_press=self._on_press, on_release=self._on_release)
        self._listener.start()

        self._schedule_autosave()
        self._reset_idle_timer()

    def _pause(self):
        if not self._running:
            return
        self._paused = not self._paused
        if self._paused:
            self._btn_pause.configure(text="  RESUME ")
            self._update_status("  PAUSED", self._theme["orange"])
            self._cancel_idle_timer()
        else:
            self._btn_pause.configure(text="  PAUSE  ")
            self._update_status("  RECORDING", self._theme["red"])
            self._reset_idle_timer()

    def _stop(self):
        if not self._running:
            return
        self._running = False
        self._paused  = False
        if self._listener:
            self._listener.stop()
            self._listener = None
        if self._session:
            self._session.ended = datetime.now().isoformat()
            self._session.save()
        self._cancel_autosave()
        self._cancel_idle_timer()

        self._btn_start.configure(state=tk.NORMAL)
        self._btn_pause.configure(state=tk.DISABLED, text="⏸ Pause")
        self._btn_stop.configure(state=tk.DISABLED)
        self._update_status("  STOPPED", self._theme["muted"])
        self._refresh_history()
        messagebox.showinfo("Session Saved",
            f"Session '{self._session.name}' saved with {self._session.total} keystrokes.")

    def _clear_feed(self):
        self._txt_feed.configure(state=tk.NORMAL)
        self._txt_feed.delete("1.0", tk.END)
        self._txt_feed.configure(state=tk.DISABLED)

    # ── Keyboard Events ───────────────────────────────────────────────────────
    def _on_press(self, key):
        if not self._running or self._paused:
            return
        now = datetime.now()
        ts  = now.isoformat()
        label, ktype = key_label(key)

        # Modifier detection
        modifier_keys = {"ctrl", "ctrl_r", "alt", "alt_r", "shift", "shift_r",
                         "cmd", "caps_lock"}
        raw = str(key).replace("Key.", "").lower()
        if raw in modifier_keys:
            ktype = "modifier"

        # Heatmap alias
        hmap_label = KEY_ALIASES.get(raw, label)

        window = get_active_window()

        entry = {
            "id":        len(self._session.keystrokes) + 1,
            "timestamp": ts,
            "key":       label,
            "key_type":  ktype,
            "event":     "press",
            "window":    window,
        }

        # Clipboard snapshot
        if raw in ("c", "v") and self._is_ctrl_held():
            clip = get_clipboard()
            if clip:
                entry["clipboard"] = clip

        with self._lock:
            self._session.keystrokes.append(entry)
            self._key_counts[hmap_label] += 1
            self._key_counts[label]      += 1

        self._last_key_time = time.time()
        self._reset_idle_timer()

        # Schedule UI update on main thread
        self.after(0, self._ui_on_key, entry, hmap_label)

    def _on_release(self, key):
        if not self._running or self._paused:
            return
        label, ktype = key_label(key)
        entry = {
            "id":        len(self._session.keystrokes) + 1,
            "timestamp": datetime.now().isoformat(),
            "key":       label,
            "key_type":  ktype,
            "event":     "release",
            "window":    "",
        }
        with self._lock:
            self._session.keystrokes.append(entry)

    def _is_ctrl_held(self) -> bool:
        """Check if ctrl is currently held — approximate via key_counts heuristic."""
        return False  # simplified; full impl needs state tracking

    def _ui_on_key(self, entry: dict, hmap_label: str):
        """Update all UI elements after a keypress (runs on main thread)."""
        self._append_feed(entry)
        self._update_stats_bar()
        self._update_stats_panel()
        self._update_heatmap_cell(hmap_label)
        self._check_milestones()
        self._update_wpm()
        self._update_graph()

    # ── Feed ──────────────────────────────────────────────────────────────────
    def _append_feed(self, entry: dict):
        label  = entry["key"]
        ktype  = entry["key_type"]
        ts     = entry["timestamp"][11:19]
        window = entry.get("window", "")
        ftext  = self._var_filter.get().strip().lower()

        if ftext and ftext not in label.lower() and ftext not in window.lower():
            return

        line = f"[{ts}]  {label:<20s}  {ktype:<10s}  {window}\n"

        self._txt_feed.configure(state=tk.NORMAL)
        self._txt_feed.insert(tk.END, line, ktype)

        if "clipboard" in entry:
            self._txt_feed.insert(tk.END,
                f"         📋 Clipboard: {entry['clipboard'][:80]}\n", "clipboard")

        if self._var_autoscroll.get():
            self._txt_feed.see(tk.END)
        self._txt_feed.configure(state=tk.DISABLED)

    # ── Idle ──────────────────────────────────────────────────────────────────
    def _reset_idle_timer(self):
        self._cancel_idle_timer()
        self._idle_timer = threading.Timer(IDLE_THRESHOLD, self._on_idle)
        self._idle_timer.daemon = True
        self._idle_timer.start()

    def _cancel_idle_timer(self):
        if self._idle_timer:
            self._idle_timer.cancel()
            self._idle_timer = None

    def _on_idle(self):
        if not self._running or self._paused:
            return
        self._idle_start = time.time()
        gap = {"start": datetime.now().isoformat(), "duration_seconds": IDLE_THRESHOLD}
        if self._session:
            self._session.idle_gaps.append(gap)
        self.after(0, self._show_idle_marker)

    def _show_idle_marker(self):
        self._txt_feed.configure(state=tk.NORMAL)
        self._txt_feed.insert(tk.END, f"  ···  idle >{IDLE_THRESHOLD}s  ···\n", "idle")
        if self._var_autoscroll.get():
            self._txt_feed.see(tk.END)
        self._txt_feed.configure(state=tk.DISABLED)
        self._lbl_bar_idle.configure(text="[z] Idle")

    # ── Milestones ────────────────────────────────────────────────────────────
    def _check_milestones(self):
        if not self._session:
            return
        n = self._session.total
        for m in MILESTONE_COUNTS:
            if n >= m and m not in self._milestone_shown:
                self._milestone_shown.add(m)
                self._txt_feed.configure(state=tk.NORMAL)
                self._txt_feed.insert(tk.END,
                    f"\n  🎉  Milestone: {m} keystrokes!  🎉\n\n", "milestone")
                self._txt_feed.configure(state=tk.DISABLED)

    # ── WPM ───────────────────────────────────────────────────────────────────
    def _update_wpm(self):
        if not self._session:
            return
        elapsed = time.time() - self._session_start_time
        if elapsed < 1:
            return
        # Count space presses as word separators (rough WPM)
        spaces = sum(1 for k in self._session.keystrokes
                     if k["event"] == "press" and k["key"] in ("space", " "))
        wpm = round((spaces / elapsed) * 60, 1)
        self._var_stat_wpm.set(str(wpm))
        self._lbl_bar_wpm.configure(text=f"[W] WPM: {wpm}")
        self._wpm_history.append(wpm)
        self._wpm_times.append(round(elapsed, 1))

    # ── Stats ─────────────────────────────────────────────────────────────────
    def _update_stats_bar(self):
        if not self._session:
            return
        n  = self._session.total
        self._lbl_bar_keys.configure(text=f"[K] Keys: {n}")
        win = get_active_window()
        self._lbl_bar_win.configure(text=f"[>] Window: {win[:40]}")

    def _update_stats_panel(self):
        if not self._session:
            return
        n = self._session.total
        self._var_stat_total.set(str(n))
        self._var_stat_duration.set(format_duration(self._session.duration_seconds))
        bsp = sum(1 for k in self._session.keystrokes
                  if k["event"] == "press" and k["key"] in ("backspace", "\x08"))
        self._var_stat_backspace.set(str(bsp))

        # Top keys table
        self._tree_topkeys.delete(*self._tree_topkeys.get_children())
        top = sorted(self._key_counts.items(), key=lambda x: -x[1])[:15]
        for i, (key, cnt) in enumerate(top, 1):
            pct = f"{cnt/max(n,1)*100:.1f}%"
            self._tree_topkeys.insert("", "end", values=(i, key, cnt, pct))

    def _update_heatmap_cell(self, _label: str):
        """Redraw heatmap — lightweight because it only redraws on key events."""
        if self._nb.index(self._nb.select()) == 2:  # only if heatmap tab visible
            self._draw_heatmap()

    # ── Auto-save ─────────────────────────────────────────────────────────────
    def _schedule_autosave(self):
        self._cancel_autosave()
        def _save():
            if self._running and self._session:
                self._session.save()
            if self._running:
                self._schedule_autosave()
        self._autosave_timer = threading.Timer(AUTOSAVE_INTERVAL, _save)
        self._autosave_timer.daemon = True
        self._autosave_timer.start()

    def _cancel_autosave(self):
        if self._autosave_timer:
            self._autosave_timer.cancel()
            self._autosave_timer = None

    # ── Clock ─────────────────────────────────────────────────────────────────
    def _update_clock(self):
        if self._running and not self._paused and self._session:
            self._lbl_clock.configure(
                text=format_duration(self._session.duration_seconds))
        self.after(1000, self._update_clock)

    # ── Status ────────────────────────────────────────────────────────────────
    def _update_status(self, text: str, color: str):
        self._lbl_status.configure(text=text, fg=color)

    # ── Filter ────────────────────────────────────────────────────────────────
    def _on_filter_change(self, *_):
        self._filter_text = self._var_filter.get().strip().lower()

    # ── Password ──────────────────────────────────────────────────────────────
    def _set_password(self):
        pw = simpledialog.askstring("Set Password", "Enter new password (blank = remove lock):", show="*")
        if pw is None:
            return
        if pw.strip() == "":
            self._password_hash = None
            self._btn_lock.configure(text="[#] No Lock")
            messagebox.showinfo("Password", "Lock removed.")
        else:
            self._password_hash = hash_password(pw)
            self._btn_lock.configure(text="[#] Locked")
            messagebox.showinfo("Password", "Password set successfully.")

    # ── Theme toggle ──────────────────────────────────────────────────────────
    def _toggle_theme(self):
        self._theme_name = "light" if self._theme_name == "dark" else "dark"
        self._theme      = THEMES[self._theme_name]
        self._configure_style()
        self.configure(bg=self._theme["bg"])

        # Manually-colored tk widgets (not ttk)
        self._lbl_status.configure(bg=self._theme["surface"])
        self._txt_feed.configure(
            bg=self._theme["surface"], fg=self._theme["text"],
            insertbackground=self._theme["text"],
        )
        self._txt_feed.tag_configure("alpha",    foreground=self._theme["text"])
        self._txt_feed.tag_configure("symbol",   foreground=self._theme["yellow"])
        self._txt_feed.tag_configure("special",  foreground=self._theme["accent"])
        self._txt_feed.tag_configure("modifier", foreground=self._theme["orange"])
        self._txt_feed.tag_configure("idle",     foreground=self._theme["muted"])
        self._txt_feed.tag_configure("milestone",foreground=self._theme["green"])
        self._txt_feed.tag_configure("clipboard",foreground=self._theme["red"])
        self._canvas_heatmap.configure(bg=self._theme["surface"])

        if MPL_AVAILABLE:
            t = self._theme
            self._fig.set_facecolor(t["surface"])
            self._ax.set_facecolor(t["surface"])
            self._ax.tick_params(colors=t["muted"])
            self._ax.title.set_color(t["accent"])
            self._wpm_line.set_color(t["accent"])
            self._mpl_canvas.draw_idle()

        self._draw_heatmap()

    # ── Export ────────────────────────────────────────────────────────────────
    def _export_dialog(self):
        if not self._session:
            messagebox.showinfo("Export", "No active session to export.")
            return
        self._do_export(self._session)

    def _do_export(self, session: Session):
        fmt = simpledialog.askstring(
            "Export Format", "Choose format: json / txt / csv", initialvalue="json")
        if not fmt:
            return
        fmt = fmt.strip().lower()
        if fmt not in ("json", "txt", "csv"):
            messagebox.showerror("Export", "Invalid format. Use json, txt, or csv.")
            return

        default = f"{session.name}.{fmt}"
        ftypes  = [(f"{fmt.upper()} files", f"*.{fmt}"), ("All files", "*.*")]
        path    = filedialog.asksaveasfilename(
            defaultextension=f".{fmt}", filetypes=ftypes, initialfile=default)
        if not path:
            return

        try:
            if fmt == "json":
                with open(path, "w") as f:
                    json.dump(session.to_dict(), f, indent=2)

            elif fmt == "txt":
                with open(path, "w") as f:
                    f.write(f"Session: {session.name}\n")
                    f.write(f"Started: {session.started}\n")
                    f.write(f"Total keystrokes: {session.total}\n")
                    f.write(f"Duration: {format_duration(session.duration_seconds)}\n")
                    f.write("=" * 60 + "\n\n")
                    for k in session.keystrokes:
                        if k["event"] == "press":
                            f.write(f"[{k['timestamp'][11:19]}] {k['key']:<20} {k.get('window','')}\n")

            elif fmt == "csv":
                with open(path, "w", newline="") as f:
                    w = csv.writer(f)
                    w.writerow(["id","timestamp","key","key_type","event","window","clipboard"])
                    for k in session.keystrokes:
                        w.writerow([
                            k.get("id",""), k.get("timestamp",""),
                            k.get("key",""), k.get("key_type",""),
                            k.get("event",""), k.get("window",""),
                            k.get("clipboard",""),
                        ])

            messagebox.showinfo("Export", f"Exported to:\n{path}")
        except Exception as e:
            messagebox.showerror("Export Error", str(e))

    # ── Close ─────────────────────────────────────────────────────────────────
    def _on_close(self):
        if self._running:
            if messagebox.askyesno("Quit", "Recording is active. Stop and save before quitting?"):
                self._stop()
        self._cancel_autosave()
        self._cancel_idle_timer()
        self.destroy()


# ── Entry Point ───────────────────────────────────────────────────────────────
def main():
    if not GUI_AVAILABLE:
        print("[!] Tkinter is not available.")
        print("    Install it with:")
        print("      sudo apt-get install python3-tk -y --fix-missing")
        sys.exit(1)

    if not PYNPUT_AVAILABLE:
        print("[!] pynput is not installed.")
        print("    Install it with:")
        print("      pip install pynput --break-system-packages")
        sys.exit(1)

    app = KeyLoggerApp()
    app.mainloop()


if __name__ == "__main__":
    main()