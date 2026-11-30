#!/usr/bin/env python3
"""
NEXUS DOWNLOADER  —  All-in-one video downloader (GUI)
YouTube · Facebook · TikTok · Instagram · និងគេហទំព័រជាង 1000 ផ្សេងទៀត

ដំឡើង:   pip install -U yt-dlp      (និងដំឡើង ffmpeg)
ដំណើរការ: python nexus_downloader.py

មុខងារ:
  • គុណភាពរហូតដល់ 8K / 4K / 2K / 1080p ... / MP3
  • Auto-paste: copy link ហើយ app ដាក់ចូលប្រអប់ដោយស្វ័យប្រវត្តិ (+ Auto-start)
  • ជ្រើសថតរក្សាទុក (Choose folder) + បើកថតបន្ទាប់ពីរួច
  • ដោនឡូតទាំង Profile / Channel / Page ដោយមួយ link
  • ផ្ទុកបញ្ជី link ពីឯកសារ .txt
  • ភាគរយ ល្បឿន ETA ទំហំ ជាមួយ animation
សូមដោនឡូតតែមាតិការបស់ខ្លួនឯង ឬមាតិកាដែលមានសិទ្ធិ ហើយគោរពច្បាប់រក្សាសិទ្ធិ។
"""
import math
import os
import queue
import random
import re
import shutil
import subprocess
import sys
import threading
import time
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import importlib.abc
import importlib.machinery
import json

APP_NAME = "NEXUS DOWNLOADER"
APP_VERSION = "1.0"
APP_DIR = os.path.dirname(os.path.abspath(sys.executable if getattr(sys, "frozen", False) else __file__))
DATA_DIR = os.path.join(os.path.expanduser("~"), ".nexus_downloader")   # ទិន្នន័យអ្នកប្រើ (មិនត្រូវការ admin)
LIBS_DIR = os.path.join(DATA_DIR, "libs")                               # yt-dlp ដែលបាន update
CONFIG_PATH = os.path.join(DATA_DIR, "config.json")


class _LibsFirst(importlib.abc.MetaPathFinder):
    """ប្រើ yt-dlp ដែលបាន update ក្នុង LIBS_DIR មុន yt-dlp ដែលភ្ជាប់ក្នុង .exe"""

    def find_spec(self, name, path=None, target=None):
        if name.split(".")[0] == "yt_dlp" and os.path.isdir(os.path.join(LIBS_DIR, "yt_dlp")):
            return importlib.machinery.PathFinder.find_spec(name, [LIBS_DIR] if path is None else path, target)
        return None


if os.path.isdir(LIBS_DIR):
    sys.meta_path.insert(0, _LibsFirst())
    sys.path.insert(0, LIBS_DIR)

try:
    import yt_dlp
    from yt_dlp import YoutubeDL
    from yt_dlp.utils import DownloadCancelled
except ImportError:
    yt_dlp = None

# ───────────────────────── theme ─────────────────────────
BG, PANEL, PANEL2, EDGE = "#070b16", "#0e1528", "#131d36", "#1f2f55"
CYAN, PURPLE, PINK, GREEN, AMBER = "#00e5ff", "#a855f7", "#ff2e93", "#22ff88", "#ffc400"
TEXT, MUTED = "#e6f0ff", "#7b8bb0"
FONT = "Segoe UI"

QUALITIES = [
    ("8K", "8K", "bv*[height<=4320]+ba/b[height<=4320]/b"),
    ("4K", "4K", "bv*[height<=2160]+ba/b[height<=2160]/b"),
    ("2K", "2K", "bv*[height<=1440]+ba/b[height<=1440]/b"),
    ("1080p", "1080p", "bv*[height<=1080]+ba/b[height<=1080]/b"),
    ("720p", "720p", "bv*[height<=720]+ba/b[height<=720]/b"),
    ("480p", "480p", "bv*[height<=480]+ba/b[height<=480]/b"),
    ("MP3", "MP3", "ba/b"),
]
PLATFORMS = [
    ("YouTube", ("youtube.com", "youtu.be"), "#ff4d4d"),
    ("Facebook", ("facebook.com", "fb.watch", "fb.com"), "#4d8dff"),
    ("TikTok", ("tiktok.com",), "#22e6d6"),
    ("Instagram", ("instagram.com",), "#ff4fa3"),
    ("Other", (), "#a0aec0"),
]
URL_RE = re.compile(r"https?://[^\s]+")


def mix(c1, c2, t):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def rrect(cv, x1, y1, x2, y2, r, **kw):
    pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
           x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
    return cv.create_polygon(pts, smooth=True, **kw)


def fmt_bytes(n):
    if not n:
        return "—"
    for u in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024:
            return f"{n:.1f} {u}"
        n /= 1024
    return f"{n:.1f} PB"


def fmt_eta(s):
    if s is None:
        return "—"
    s = int(s)
    h, r = divmod(s, 3600)
    m, s = divmod(r, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def find_local_ffmpeg():
    """រក ffmpeg ក្បែរ app (ថត ffmpeg/ ឬ bin/) បើមិនមានក្នុង PATH — អ្នកផ្សេងមិនចាំបាច់ដំឡើងអ្វីទាំងអស់"""
    if shutil.which("ffmpeg"):
        return None
    exe = "ffmpeg.exe" if sys.platform.startswith("win") else "ffmpeg"
    for d in (APP_DIR, os.path.join(APP_DIR, "ffmpeg"), os.path.join(APP_DIR, "ffmpeg", "bin"),
              os.path.join(APP_DIR, "bin")):
        if os.path.isfile(os.path.join(d, exe)):
            return d
    return None


def normalize_url(url):
    """សម្អាត link TikTok: ដកប៉ារ៉ាម៉ែត្រ ?is_from_webapp=... និងបំប្លែង link ខ្លី vm./vt. ទៅ link វែង"""
    if "tiktok.com" not in url.lower():
        return url
    try:
        if re.match(r"https?://(vm|vt)\.tiktok\.com/", url, re.I):
            import urllib.request
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=15) as r:
                url = r.geturl()
    except Exception:
        pass
    return url.split("?")[0].rstrip("/")


class _QLogger:
    """បញ្ជូន error/warning ពិតរបស់ yt-dlp ទៅ log ក្នុង app"""

    def __init__(self, q):
        self.q = q

    def debug(self, msg):
        pass

    def info(self, msg):
        pass

    @staticmethod
    def clean(msg):
        return re.sub(r"(\x1b)?\[[0-9;]*m", "", str(msg))

    def warning(self, msg):
        msg = self.clean(msg)
        self.q.put(("log", "⚠ " + msg[:220], AMBER))
        if "impersonat" in msg.lower():
            self.q.put(("log", "💡 ចុចប៊ូតុង ⟳ Update yt-dlp ដើម្បីដំឡើង curl-cffi", CYAN))

    def error(self, msg):
        msg = self.clean(msg)
        self.q.put(("log", "✖ " + msg[:300], PINK))
        if "Unexpected response from webpage" in msg or "TikTok" in msg:
            self.q.put(("log", "💡 TikTok: ចុច ⟳ Update yt-dlp រួចសាកម្តងទៀត "
                               "(ឬជ្រើស Login cookies ជា browser ដែលបាន login TikTok)", CYAN))


# ───────────────────────── widgets ─────────────────────────
class NeonButton(tk.Canvas):
    def __init__(self, master, text, command, color=CYAN, w=150, h=42, size=11, **kw):
        super().__init__(master, width=w, height=h, bg=kw.pop("bg", PANEL), highlightthickness=0, **kw)
        self.text, self.command, self.color, self.w, self.h, self.size = text, command, color, w, h, size
        self.hover, self.enabled = False, True
        self.bind("<Enter>", lambda e: self._set(hover=True))
        self.bind("<Leave>", lambda e: self._set(hover=False))
        self.bind("<Button-1>", self._click)
        self.draw()

    def _set(self, hover):
        self.hover = hover
        self.draw()

    def _click(self, _):
        if self.enabled and self.command:
            self.command()

    def set_enabled(self, v):
        self.enabled = v
        self.draw()

    def set_text(self, t):
        self.text = t
        self.draw()

    def draw(self):
        self.delete("all")
        c = self.color if self.enabled else "#3a4565"
        if self.hover and self.enabled:
            rrect(self, 1, 1, self.w - 1, self.h - 1, 12, fill=mix(PANEL, c, 0.35), outline=c, width=2)
        else:
            rrect(self, 1, 1, self.w - 1, self.h - 1, 12, fill=mix(PANEL, c, 0.12), outline=c, width=1)
        self.create_text(self.w / 2, self.h / 2, text=self.text, fill=c if not self.hover else "#ffffff",
                         font=(FONT, self.size, "bold"))


class Chip(tk.Canvas):
    """selectable quality / mode chip"""

    def __init__(self, master, text, on_click, w=64, h=34, color=CYAN):
        super().__init__(master, width=w, height=h, bg=PANEL, highlightthickness=0, cursor="hand2")
        self.text, self.w, self.h, self.color, self.on = text, w, h, color, False
        self.on_click = on_click
        self.bind("<Button-1>", lambda e: on_click(self))
        self.bind("<Enter>", lambda e: self.draw(True))
        self.bind("<Leave>", lambda e: self.draw(False))
        self.draw()

    def set(self, v):
        self.on = v
        self.draw()

    def draw(self, hover=False):
        self.delete("all")
        if self.on:
            rrect(self, 1, 1, self.w - 1, self.h - 1, 10, fill=mix(PANEL, self.color, 0.45), outline=self.color, width=2)
            fg = "#ffffff"
        else:
            rrect(self, 1, 1, self.w - 1, self.h - 1, 10, fill=PANEL2 if not hover else mix(PANEL2, self.color, 0.2),
                  outline=EDGE if not hover else self.color)
            fg = MUTED if not hover else TEXT
        self.create_text(self.w / 2, self.h / 2, text=self.text, fill=fg, font=(FONT, 10, "bold"))


# ───────────────────────── app ─────────────────────────
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"{APP_NAME}  v{APP_VERSION}")
        self.geometry("1000x820")
        self.minsize(900, 760)
        self.configure(bg=BG)
        try:  # icon របស់ window (Windows)
            ico = os.path.join(APP_DIR, "nexus.ico")
            if sys.platform.startswith("win") and os.path.isfile(ico):
                self.iconbitmap(ico)
        except tk.TclError:
            pass

        self.q = queue.Queue()
        self.running = False
        self.cancel = False
        self.t0 = time.time()
        self.last_clip = ""
        self.quality = "4K"
        self.mode = "video"
        self.cur_pct, self.shown_pct = 0.0, 0.0
        self.all_pct, self.shown_all = 0.0, 0.0
        self.phase = "idle"
        self.save_dir = tk.StringVar(value=os.path.join(os.path.expanduser("~"), "Downloads", "NexusDownloader"))
        self.auto_paste = tk.BooleanVar(value=True)
        self.auto_start = tk.BooleanVar(value=False)
        self.open_when_done = tk.BooleanVar(value=True)
        self.thumb = tk.BooleanVar(value=False)
        self.browser = tk.StringVar(value="none")
        self.max_items = tk.StringVar(value="")
        self.cookies_file = tk.StringVar(value="")
        self.load_config()

        self._build()
        if self.cookies_file.get():
            self.ck_lbl.config(text="✔ " + os.path.basename(self.cookies_file.get()))
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.particles = [[random.uniform(0, 1000), random.uniform(0, 130),
                           random.uniform(-.5, .5), random.uniform(-.4, .4)] for _ in range(46)]
        self.after(30, self.tick)
        self.after(60, self.pump)
        self.after(700, self.watch_clipboard)
        if yt_dlp is None:
            self.after(400, lambda: messagebox.showerror(
                "yt-dlp not found", "សូមដំឡើងជាមុនសិន:\n\npip install -U yt-dlp"))
        elif not shutil.which("ffmpeg") and not find_local_ffmpeg():
            self.log("⚠ រកមិនឃើញ ffmpeg — 4K/1080p/MP3 ត្រូវការវា។ Windows: បើក Command Prompt ហើយវាយ "
                     "winget install ffmpeg   (ឬដាក់ ffmpeg.exe ក្នុងថតជាមួយ app)", AMBER)

    # ─── UI ───
    def _build(self):
        self.header = tk.Canvas(self, height=130, bg=BG, highlightthickness=0)
        self.header.pack(fill="x")

        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=22, pady=(4, 16))

        # link panel
        p1 = self.panel(body, "◈  LINKS  —  បិទភ្ជាប់ link (Auto-paste ដោយស្វ័យប្រវត្តិ)")
        row = tk.Frame(p1, bg=PANEL)
        row.pack(fill="x", padx=14, pady=(2, 6))
        self.urls = tk.Text(row, height=3, bg=PANEL2, fg=TEXT, insertbackground=CYAN, relief="flat",
                            font=("Consolas", 11), highlightthickness=1, highlightbackground=EDGE,
                            highlightcolor=CYAN, padx=10, pady=8, wrap="word")
        self.urls.pack(side="left", fill="x", expand=True)
        self.urls.bind("<KeyRelease>", lambda e: self.update_platforms())
        col = tk.Frame(row, bg=PANEL)
        col.pack(side="left", padx=(10, 0))
        NeonButton(col, "⧉ Paste", self.paste_now, PURPLE, 110, 34, 10).pack(pady=(0, 6))
        NeonButton(col, "✕ Clear", self.clear_urls, PINK, 110, 34, 10).pack()

        prow = tk.Frame(p1, bg=PANEL)
        prow.pack(fill="x", padx=14, pady=(0, 8))
        tk.Label(prow, text="Detected:", bg=PANEL, fg=MUTED, font=(FONT, 9)).pack(side="left")
        self.plat_lbl = {}
        for name, _, colr in PLATFORMS:
            l = tk.Label(prow, text="● " + name, bg=PANEL, fg="#2a3558", font=(FONT, 9, "bold"))
            l.pack(side="left", padx=8)
            self.plat_lbl[name] = (l, colr)
        tk.Checkbutton(prow, text="Auto-paste", variable=self.auto_paste, **self.cb()).pack(side="right")
        tk.Checkbutton(prow, text="Auto-start", variable=self.auto_start, **self.cb()).pack(side="right", padx=8)
        NeonButton(prow, "📄 Load .txt", self.load_txt, CYAN, 110, 28, 9).pack(side="right", padx=8)

        # mode + quality
        p2 = self.panel(body, "◈  MODE & QUALITY")
        r2 = tk.Frame(p2, bg=PANEL)
        r2.pack(fill="x", padx=14, pady=(2, 6))
        tk.Label(r2, text="Mode", bg=PANEL, fg=MUTED, font=(FONT, 9, "bold"), width=8, anchor="w").pack(side="left")
        self.mode_chips = {}
        for key, label, colr in (("video", "🎬 Video", CYAN), ("profile", "👤 Full Profile", PURPLE)):
            c = Chip(r2, label, self.pick_mode, 140, 34, colr)
            c.key = key
            c.pack(side="left", padx=4)
            self.mode_chips[key] = c
        self.mode_chips["video"].set(True)
        tk.Label(r2, text="Max items", bg=PANEL, fg=MUTED, font=(FONT, 9)).pack(side="left", padx=(24, 6))
        tk.Entry(r2, textvariable=self.max_items, width=6, bg=PANEL2, fg=TEXT, insertbackground=CYAN,
                 relief="flat", highlightthickness=1, highlightbackground=EDGE, highlightcolor=CYAN,
                 font=(FONT, 10), justify="center").pack(side="left")
        tk.Label(r2, text="(ទទេ = ទាំងអស់)", bg=PANEL, fg=MUTED, font=(FONT, 8)).pack(side="left", padx=6)

        r3 = tk.Frame(p2, bg=PANEL)
        r3.pack(fill="x", padx=14, pady=(2, 10))
        tk.Label(r3, text="Quality", bg=PANEL, fg=MUTED, font=(FONT, 9, "bold"), width=8, anchor="w").pack(side="left")
        self.q_chips = {}
        for key, label, _ in QUALITIES:
            c = Chip(r3, label, self.pick_quality, 70, 34, AMBER if key in ("8K", "4K") else CYAN)
            c.key = key
            c.pack(side="left", padx=4)
            self.q_chips[key] = c
        self.q_chips[self.quality].set(True)

        # save panel
        p3 = self.panel(body, "◈  SAVE TO  —  កន្លែងរក្សាទុក")
        r4 = tk.Frame(p3, bg=PANEL)
        r4.pack(fill="x", padx=14, pady=(2, 6))
        tk.Entry(r4, textvariable=self.save_dir, bg=PANEL2, fg=TEXT, insertbackground=CYAN, relief="flat",
                 font=("Consolas", 10), highlightthickness=1, highlightbackground=EDGE,
                 highlightcolor=CYAN).pack(side="left", fill="x", expand=True, ipady=7)
        NeonButton(r4, "📁 Choose folder", self.choose_dir, CYAN, 150, 34, 10).pack(side="left", padx=(10, 0))
        NeonButton(r4, "↗ Open", self.open_dir, GREEN, 80, 34, 10).pack(side="left", padx=(8, 0))
        r5 = tk.Frame(p3, bg=PANEL)
        r5.pack(fill="x", padx=14, pady=(0, 10))
        tk.Checkbutton(r5, text="បើកថតពេលរួច", variable=self.open_when_done, **self.cb()).pack(side="left")
        tk.Checkbutton(r5, text="រក្សា thumbnail", variable=self.thumb, **self.cb()).pack(side="left", padx=10)
        tk.Label(r5, text="Login cookies:", bg=PANEL, fg=MUTED, font=(FONT, 9)).pack(side="left", padx=(24, 6))
        om = tk.OptionMenu(r5, self.browser, "none", "chrome", "firefox", "edge", "brave", "opera", "safari")
        om.config(bg=PANEL2, fg=TEXT, activebackground=EDGE, activeforeground=CYAN, relief="flat",
                  highlightthickness=0, font=(FONT, 9), width=8)
        om["menu"].config(bg=PANEL2, fg=TEXT, font=(FONT, 9))
        om.pack(side="left")
        NeonButton(r5, "🍪 cookies.txt", self.choose_cookies, AMBER, 120, 28, 9).pack(side="left", padx=(10, 4))
        self.ck_lbl = tk.Label(r5, text="", bg=PANEL, fg=GREEN, font=(FONT, 8))
        self.ck_lbl.pack(side="left")

        # progress panel
        p4 = self.panel(body, "◈  PROGRESS")
        top = tk.Frame(p4, bg=PANEL)
        top.pack(fill="x", padx=14, pady=(0, 2))
        self.pct_lbl = tk.Label(top, text="0%", bg=PANEL, fg=CYAN, font=(FONT, 34, "bold"))
        self.pct_lbl.pack(side="left")
        info = tk.Frame(top, bg=PANEL)
        info.pack(side="left", fill="x", expand=True, padx=16)
        self.title_lbl = tk.Label(info, text="Ready — រង់ចាំ link...", bg=PANEL, fg=TEXT,
                                  font=(FONT, 11, "bold"), anchor="w")
        self.title_lbl.pack(fill="x")
        self.stat_lbl = tk.Label(info, text="Speed —   ·   ETA —   ·   Size —", bg=PANEL, fg=MUTED,
                                 font=(FONT, 10), anchor="w")
        self.stat_lbl.pack(fill="x")
        self.item_lbl = tk.Label(info, text="", bg=PANEL, fg=PURPLE, font=(FONT, 9, "bold"), anchor="w")
        self.item_lbl.pack(fill="x")
        self.bar = tk.Canvas(p4, height=26, bg=PANEL, highlightthickness=0)
        self.bar.pack(fill="x", padx=14, pady=(2, 4))
        self.bar2 = tk.Canvas(p4, height=8, bg=PANEL, highlightthickness=0)
        self.bar2.pack(fill="x", padx=14, pady=(0, 10))

        # buttons
        brow = tk.Frame(body, bg=BG)
        brow.pack(fill="x", pady=(10, 6))
        self.start_btn = NeonButton(brow, "⬇  START DOWNLOAD", self.start, GREEN, 270, 52, 13, bg=BG)
        self.start_btn.pack(side="left")
        self.cancel_btn = NeonButton(brow, "■ Cancel", self.do_cancel, PINK, 120, 52, 11, bg=BG)
        self.cancel_btn.pack(side="left", padx=12)
        self.cancel_btn.set_enabled(False)
        self.upd_btn = NeonButton(brow, "⟳ Update yt-dlp", self.update_ytdlp, PURPLE, 170, 52, 11, bg=BG)
        self.upd_btn.pack(side="left")

        # log
        lf = tk.Frame(body, bg=PANEL, highlightthickness=1, highlightbackground=EDGE)
        lf.pack(fill="both", expand=True)
        self.logbox = tk.Text(lf, height=5, bg="#050810", fg=MUTED, relief="flat", font=("Consolas", 9),
                              state="disabled", padx=10, pady=6)
        sb = tk.Scrollbar(lf, command=self.logbox.yview)
        self.logbox.config(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.logbox.pack(fill="both", expand=True)
        for name, colr in (("cyan", CYAN), ("green", GREEN), ("pink", PINK), ("amber", AMBER), ("muted", MUTED)):
            self.logbox.tag_config(name, foreground=colr)

    def cb(self):
        return dict(bg=PANEL, fg=TEXT, selectcolor=PANEL2, activebackground=PANEL, activeforeground=CYAN,
                    font=(FONT, 9), highlightthickness=0, bd=0)

    def panel(self, parent, title):
        f = tk.Frame(parent, bg=PANEL, highlightthickness=1, highlightbackground=EDGE)
        f.pack(fill="x", pady=5)
        tk.Label(f, text=title, bg=PANEL, fg=CYAN, font=(FONT, 9, "bold"), anchor="w").pack(fill="x", padx=14, pady=(8, 4))
        return f

    # ─── actions ───
    def pick_quality(self, chip):
        self.quality = chip.key
        for k, c in self.q_chips.items():
            c.set(k == chip.key)

    def pick_mode(self, chip):
        self.mode = chip.key
        for k, c in self.mode_chips.items():
            c.set(k == chip.key)

    def get_urls(self):
        return list(dict.fromkeys(URL_RE.findall(self.urls.get("1.0", "end"))))

    def set_urls_append(self, url):
        cur = self.urls.get("1.0", "end").strip()
        if url in cur:
            return
        self.urls.insert("end", ("\n" if cur else "") + url)
        self.update_platforms()

    def paste_now(self):
        try:
            txt = self.clipboard_get()
        except tk.TclError:
            return
        for u in URL_RE.findall(txt):
            self.set_urls_append(u)

    def clear_urls(self):
        self.urls.delete("1.0", "end")
        self.update_platforms()

    def load_txt(self):
        p = filedialog.askopenfilename(title="ជ្រើសឯកសារ .txt មាន link", filetypes=[("Text", "*.txt"), ("All", "*.*")])
        if p:
            try:
                with open(p, encoding="utf-8", errors="ignore") as f:
                    for u in URL_RE.findall(f.read()):
                        self.set_urls_append(u)
                self.log(f"Loaded links from {os.path.basename(p)}", CYAN)
            except OSError as e:
                messagebox.showerror("Error", str(e))

    def choose_dir(self):
        d = filedialog.askdirectory(title="ជ្រើសថតរក្សាទុកវីដេអូ", initialdir=self.save_dir.get() or os.path.expanduser("~"))
        if d:
            self.save_dir.set(d)

    # ─── settings (ចងចាំការកំណត់) ───
    def load_config(self):
        try:
            with open(CONFIG_PATH, encoding="utf-8") as f:
                c = json.load(f)
        except (OSError, ValueError):
            return
        if c.get("quality") in {k for k, _, _ in QUALITIES}:
            self.quality = c["quality"]
        for key, var in (("save_dir", self.save_dir), ("browser", self.browser), ("cookies_file", self.cookies_file),
                         ("auto_paste", self.auto_paste), ("auto_start", self.auto_start),
                         ("open_when_done", self.open_when_done), ("thumb", self.thumb)):
            if key in c:
                try:
                    var.set(c[key])
                except tk.TclError:
                    pass

    def save_config(self):
        try:
            os.makedirs(DATA_DIR, exist_ok=True)
            with open(CONFIG_PATH, "w", encoding="utf-8") as f:
                json.dump({
                    "quality": self.quality, "save_dir": self.save_dir.get(), "browser": self.browser.get(),
                    "cookies_file": self.cookies_file.get(), "auto_paste": self.auto_paste.get(),
                    "auto_start": self.auto_start.get(), "open_when_done": self.open_when_done.get(),
                    "thumb": self.thumb.get(),
                }, f, ensure_ascii=False, indent=2)
        except OSError:
            pass

    def on_close(self):
        self.save_config()
        self.destroy()

    def choose_cookies(self):
        p = filedialog.askopenfilename(title="ជ្រើសឯកសារ cookies.txt (Netscape format)",
                                       filetypes=[("cookies.txt", "*.txt"), ("All", "*.*")])
        if p:
            self.cookies_file.set(p)
            self.ck_lbl.config(text="✔ " + os.path.basename(p))
            self.log("Loaded cookies: " + os.path.basename(p), GREEN)

    def open_dir(self):
        d = self.save_dir.get()
        os.makedirs(d, exist_ok=True)
        try:
            if sys.platform.startswith("win"):
                os.startfile(d)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", d])
            else:
                subprocess.Popen(["xdg-open", d])
        except Exception as e:
            self.log(f"Cannot open folder: {e}", PINK)

    def update_platforms(self):
        text = " ".join(self.get_urls()).lower()
        found = set()
        for name, keys, _ in PLATFORMS[:-1]:
            if any(k in text for k in keys):
                found.add(name)
        if text and not found:
            found.add("Other")
        elif text and any(not any(k in u.lower() for _, ks, _ in PLATFORMS[:-1] for k in ks) for u in self.get_urls()):
            found.add("Other")
        for name, (lbl, colr) in self.plat_lbl.items():
            lbl.config(fg=colr if name in found else "#2a3558")

    def watch_clipboard(self):
        if self.auto_paste.get() and not self.running:
            try:
                txt = self.clipboard_get().strip()
            except tk.TclError:
                txt = ""
            if txt and txt != self.last_clip:
                self.last_clip = txt
                found = URL_RE.findall(txt)
                if found:
                    for u in found:
                        self.set_urls_append(u)
                    self.log("⚡ Auto-pasted: " + found[0][:70], CYAN)
                    if self.auto_start.get():
                        self.after(300, self.start)
        self.after(800, self.watch_clipboard)

    def log(self, msg, color=MUTED):
        tag = {CYAN: "cyan", GREEN: "green", PINK: "pink", AMBER: "amber"}.get(color, "muted")
        self.logbox.config(state="normal")
        self.logbox.insert("end", time.strftime("[%H:%M:%S] ") + msg + "\n", tag)
        self.logbox.see("end")
        self.logbox.config(state="disabled")

    # ─── download ───
    def start(self):
        if self.running or yt_dlp is None:
            return
        urls = self.get_urls()
        if not urls:
            self.log("សូមដាក់ link ជាមុនសិន", AMBER)
            return
        out = self.save_dir.get().strip()
        try:
            os.makedirs(out, exist_ok=True)
        except OSError as e:
            messagebox.showerror("Folder error", str(e))
            return
        self.running, self.cancel = True, False
        self.cur_pct = self.shown_pct = self.all_pct = self.shown_all = 0.0
        self.phase = "run"
        self.start_btn.set_enabled(False)
        self.cancel_btn.set_enabled(True)
        self.log(f"▶ Start · {len(urls)} link · {self.quality} · {self.mode}", GREEN)
        threading.Thread(target=self.worker, args=(urls, out), daemon=True).start()

    def update_ytdlp(self):
        if self.running:
            return
        self.upd_btn.set_enabled(False)
        self.log("⟳ កំពុង update yt-dlp (+ curl-cffi) ... សូមរង់ចាំ", CYAN)

        def job():
            try:
                py = sys.executable
                if getattr(sys, "frozen", False):  # ក្នុង .exe ត្រូវការ Python ក្នុងប្រព័ន្ធ ដើម្បីរត់ pip
                    py = shutil.which("python") or shutil.which("python3") or shutil.which("py")
                if not py:
                    raise RuntimeError("ត្រូវដំឡើង Python (python.org) ដើម្បី update ក្នុង app ឬទាញយក app ជំនាន់ថ្មី")
                os.makedirs(LIBS_DIR, exist_ok=True)
                cmd = [py, "-m", "pip", "install", "-U", "--pre", "--target", LIBS_DIR, "yt-dlp[default,curl-cffi]"]
                r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
                if r.returncode == 0:
                    self.q.put(("log", "✔ Update រួច! សូមបិទ app ហើយបើកឡើងវិញ ទើបមានប្រសិទ្ធភាព", GREEN))
                else:
                    self.q.put(("log", "✖ Update បរាជ័យ: " + (r.stderr or r.stdout)[-200:], PINK))
            except Exception as e:  # noqa
                self.q.put(("log", f"✖ Update error: {e}", PINK))
            self.after(0, lambda: self.upd_btn.set_enabled(True))

        threading.Thread(target=job, daemon=True).start()

    def do_cancel(self):
        self.cancel = True
        self.log("Cancelling...", AMBER)

    def build_opts(self, out, profile, hook):
        fmt = next(f for k, _, f in QUALITIES if k == self.quality)
        base = os.path.join(out, "%(extractor_key)s")
        if profile:
            base = os.path.join(base, "%(uploader,channel,uploader_id,playlist_uploader|unknown)s")
        o = {
            "format": fmt,
            "outtmpl": os.path.join(base, "%(title).110B [%(id)s].%(ext)s"),
            "merge_output_format": "mp4",
            "noplaylist": not profile,
            "ignoreerrors": profile,
            "retries": 10, "fragment_retries": 10, "continuedl": True,
            "windowsfilenames": True, "quiet": True, "no_warnings": True, "noprogress": True,
            "progress_hooks": [hook],
            "logger": _QLogger(self.q),
            "writethumbnail": self.thumb.get(),
            "concurrent_fragment_downloads": 4,
        }
        if self.quality in ("8K", "4K", "2K"):
            o["format_sort"] = ["res", "fps", "vcodec:vp9", "acodec"]
        if profile:
            o["download_archive"] = os.path.join(out, "archive.txt")
            o["sleep_interval"], o["max_sleep_interval"] = 1, 3
            m = self.max_items.get().strip()
            if m.isdigit() and int(m) > 0:
                o["playlistend"] = int(m)
        try:  # ធ្វើត្រាប់ជា Chrome (ត្រូវការ curl-cffi) — ជួយឆ្លងកាត់ការទប់ស្កាត់របស់ TikTok
            import curl_cffi  # noqa: F401
            from yt_dlp.networking.impersonate import ImpersonateTarget
            o["impersonate"] = ImpersonateTarget.from_str("chrome")
        except Exception:
            pass
        o["http_headers"] = {"Accept-Language": "en-US,en;q=0.9"}
        ff = find_local_ffmpeg()
        if ff:
            o["ffmpeg_location"] = ff
        if self.cookies_file.get() and os.path.isfile(self.cookies_file.get()):
            o["cookiefile"] = self.cookies_file.get()
        elif self.browser.get() != "none":
            o["cookiesfrombrowser"] = (self.browser.get(),)
        if self.quality == "MP3":
            o.pop("merge_output_format")
            o["postprocessors"] = [{"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "320"}]
        return o

    def worker(self, urls, out):
        profile = self.mode == "profile"
        n = len(urls)
        ok = fail = 0
        for i, url in enumerate(urls):
            if self.cancel:
                break
            url = normalize_url(url)
            if "tiktok.com" in url.lower() and self.browser.get() == "none" and not self.cookies_file.get():
                self.q.put(("log", "ℹ TikTok ភាគច្រើនត្រូវការ cookies (ជ្រើស Login cookies ឬ 🍪 cookies.txt)", CYAN))
            self.q.put(("item", f"Link {i + 1}/{n}", ""))

            def hook(d, i=i):
                if self.cancel:
                    raise DownloadCancelled("cancelled")
                info = d.get("info_dict") or {}
                pidx, pn = info.get("playlist_index"), info.get("n_entries") or info.get("playlist_count")
                if d["status"] == "downloading":
                    tot = d.get("total_bytes") or d.get("total_bytes_estimate")
                    done = d.get("downloaded_bytes", 0)
                    frac = (done / tot) if tot else 0
                    inner = ((pidx - 1 + frac) / pn) if (profile and pidx and pn) else frac
                    self.q.put(("prog", frac * 100, (i + inner) / n * 100, d.get("speed"), d.get("eta"), tot,
                                info.get("title") or os.path.basename(d.get("filename", "")),
                                f"Link {i + 1}/{n}" + (f"  ·  Video {pidx}/{pn}" if pidx and pn else "")))
                elif d["status"] == "finished":
                    self.q.put(("phase", "merge"))
                    self.q.put(("log", "✔ " + (info.get("title") or "file")[:80], GREEN))

            try:
                with YoutubeDL(self.build_opts(out, profile, hook)) as ydl:
                    rc = ydl.download([url])
                ok += 1 if not rc else 0
                fail += 1 if rc else 0
            except DownloadCancelled:
                break
            except Exception as e:  # noqa
                fail += 1
                self.q.put(("log", f"✖ {url[:60]}  →  {str(e)[:140]}", PINK))
            self.q.put(("all", (i + 1) / n * 100))
        self.q.put(("done", ok, fail, self.cancel, out))

    def pump(self):
        try:
            while True:
                m = self.q.get_nowait()
                k = m[0]
                if k == "prog":
                    _, pct, allp, spd, eta, tot, title, item = m
                    self.phase = "run"
                    self.cur_pct, self.all_pct = pct, allp
                    self.title_lbl.config(text=(title or "")[:90])
                    self.stat_lbl.config(text=f"Speed {fmt_bytes(spd)}/s   ·   ETA {fmt_eta(eta)}   ·   Size {fmt_bytes(tot)}")
                    self.item_lbl.config(text=item)
                elif k == "item":
                    self.item_lbl.config(text=m[1])
                elif k == "phase":
                    self.phase = "merge"
                    self.stat_lbl.config(text="Processing / merging with ffmpeg ...")
                elif k == "all":
                    self.all_pct = m[1]
                elif k == "log":
                    self.log(m[1], m[2])
                elif k == "done":
                    _, ok, fail, cancelled, out = m
                    self.running = False
                    self.start_btn.set_enabled(True)
                    self.cancel_btn.set_enabled(False)
                    if cancelled:
                        self.phase = "idle"
                        self.title_lbl.config(text="Cancelled")
                        self.log("■ Cancelled", AMBER)
                    else:
                        self.phase = "done"
                        self.cur_pct = self.all_pct = 100
                        self.title_lbl.config(text=f"✔ Completed  —  {ok} ok · {fail} failed")
                        self.stat_lbl.config(text=f"Saved to: {out}")
                        self.log(f"✔ DONE · {ok} ok · {fail} failed", GREEN)
                        if self.open_when_done.get() and ok:
                            self.open_dir()
        except queue.Empty:
            pass
        self.after(50, self.pump)

    # ─── animation ───
    def tick(self):
        t = time.time() - self.t0
        self.draw_header(t)
        self.shown_pct += (self.cur_pct - self.shown_pct) * 0.18
        self.shown_all += (self.all_pct - self.shown_all) * 0.18
        self.draw_bar(t)
        col = GREEN if self.phase == "done" else (AMBER if self.phase == "merge" else CYAN)
        self.pct_lbl.config(text=f"{int(round(self.shown_pct))}%", fg=col)
        self.after(33, self.tick)

    def draw_header(self, t):
        c = self.header
        c.delete("all")
        w = max(c.winfo_width(), 400)
        for i in range(0, 130, 2):  # gradient bg
            c.create_rectangle(0, i, w, i + 2, fill=mix("#0b1330", BG, i / 130), width=0)
        for x in range(0, w, 40):  # grid
            c.create_line(x, 0, x, 130, fill="#0e1838")
        for p in self.particles:
            p[0] = (p[0] + p[2]) % w
            p[1] += p[3]
            if p[1] < 0 or p[1] > 130:
                p[3] *= -1
        for i, a in enumerate(self.particles):
            for b in self.particles[i + 1:]:
                d = math.hypot(a[0] - b[0], a[1] - b[1])
                if d < 85:
                    c.create_line(a[0], a[1], b[0], b[1], fill=mix(BG, CYAN, 0.5 * (1 - d / 85) ** 1.5))
        for p in self.particles:
            c.create_oval(p[0] - 1.6, p[1] - 1.6, p[0] + 1.6, p[1] + 1.6, fill=CYAN, width=0)
        # animated icon
        cx, cy = 70, 65
        active = self.running
        for k in range(3):
            ph = ((t * (1.2 if active else 0.5)) + k / 3) % 1
            r = 26 + ph * 26
            c.create_oval(cx - r, cy - r, cx + r, cy + r, outline=mix(BG, PURPLE if k % 2 else CYAN, 1 - ph), width=2)
        c.create_oval(cx - 30, cy - 30, cx + 30, cy + 30, fill="#0c1a3c", outline=CYAN, width=2)
        a0 = (t * (260 if active else 60)) % 360
        c.create_arc(cx - 36, cy - 36, cx + 36, cy + 36, start=a0, extent=70, style="arc", outline=PURPLE, width=3)
        c.create_arc(cx - 36, cy - 36, cx + 36, cy + 36, start=a0 + 180, extent=70, style="arc", outline=PINK, width=3)
        bob = math.sin(t * (7 if active else 2.5)) * 3.5
        c.create_line(cx, cy - 14 + bob, cx, cy + 8 + bob, fill=CYAN, width=5, capstyle="round")
        c.create_polygon(cx - 12, cy + 2 + bob, cx + 12, cy + 2 + bob, cx, cy + 16 + bob, fill=CYAN, outline=CYAN)
        c.create_line(cx - 16, cy + 22, cx + 16, cy + 22, fill=GREEN, width=3, capstyle="round")
        # title
        glow = 0.6 + 0.4 * math.sin(t * 2)
        c.create_text(131, 50, text="NEXUS", anchor="w", fill=mix(BG, CYAN, glow), font=(FONT, 34, "bold"))
        c.create_text(131 + 160, 56, text="DOWNLOADER", anchor="w", fill=TEXT, font=(FONT, 20, "bold"))
        c.create_text(133, 92, anchor="w", fill=MUTED, font=("Consolas", 10),
                      text="YouTube · Facebook · TikTok · Instagram · 1000+ sites   ▸ up to 8K/4K")
        st = "● DOWNLOADING" if self.running else "● ONLINE"
        c.create_text(w - 24, 28, text=st, anchor="e", font=(FONT, 10, "bold"),
                      fill=AMBER if self.running and int(t * 2) % 2 else (GREEN if not self.running else CYAN))
        # scan line
        sx = (t * 160) % (w + 200) - 100
        c.create_line(sx, 0, sx - 40, 130, fill=mix(BG, CYAN, 0.18), width=2)

    def draw_bar(self, t):
        c = self.bar
        c.delete("all")
        w = max(c.winfo_width(), 100)
        h = 26
        rrect(c, 1, 1, w - 1, h - 1, 12, fill="#080d1c", outline=EDGE)
        fw = (w - 6) * min(self.shown_pct, 100) / 100
        if fw > 6:
            steps = max(int(fw // 6), 1)
            seg = fw / steps
            for i in range(steps):
                col = mix(CYAN, PURPLE, i / steps) if self.phase != "done" else mix(GREEN, CYAN, i / steps)
                if self.phase == "merge":
                    col = mix(AMBER, PINK, i / steps)
                c.create_rectangle(3 + i * seg, 4, 3 + (i + 1) * seg + 1, h - 4, fill=col, width=0)
            if self.running:  # shine sweep
                sx = 3 + ((t * 0.9) % 1) * fw
                c.create_rectangle(sx - 18, 4, min(sx + 18, 3 + fw), h - 4, fill=mix(CYAN, "#ffffff", 0.45), width=0, stipple="gray50")
                c.create_oval(3 + fw - 7, h / 2 - 7, 3 + fw + 7, h / 2 + 7, fill="#ffffff", outline=CYAN, width=2)
        for i in range(1, 10):
            x = w * i / 10
            c.create_line(x, h - 7, x, h - 3, fill=EDGE)
        c2 = self.bar2
        c2.delete("all")
        w2 = max(c2.winfo_width(), 100)
        rrect(c2, 0, 0, w2, 8, 4, fill="#080d1c", outline=EDGE)
        f2 = w2 * min(self.shown_all, 100) / 100
        if f2 > 8:
            rrect(c2, 0, 0, f2, 8, 4, fill=PURPLE if self.phase != "done" else GREEN, outline="")


if __name__ == "__main__":
    App().mainloop()
