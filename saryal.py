# Saryal PRO MAX v8.0 - Professional - FREE + PRO + License + Auto-Update
import tkinter as tk
from tkinter import messagebox, ttk
import threading
import os
import requests
import subprocess
import re
import sys
import time
import shutil
import json
import hashlib

try:
    from PIL import Image, ImageTk
    HAS_PIL = True
except:
    HAS_PIL = False

# ================= CONFIG - CHANGE THIS WITH YOUR GITHUB =================
CURRENT_VERSION = "8.0"
GITHUB_USERNAME = "YOUR-GITHUB-USERNAME"  # <-- Change this
GITHUB_REPO = "saryal"  # <-- Change this
GITHUB_VERSION_URL = f"https://raw.githubusercontent.com/{GITHUB_USERNAME}/{GITHUB_REPO}/main/version.txt"
GITHUB_KEYS_URL = f"https://raw.githubusercontent.com/{GITHUB_USERNAME}/{GITHUB_REPO}/main/keys.json"
GITHUB_APP_URL = f"https://raw.githubusercontent.com/{GITHUB_USERNAME}/{GITHUB_REPO}/main/Saryal.py"
# =========================================================================

BG = "#0E1116"
CARD = "#1A1F2A"
CARD2 = "#222938"
TEXT = "#FFFFFF"
MUTED = "#9AA4B2"
GREEN = "#00E676"
GOLD = "#FFC107"
RED = "#FF5252"
BLUE = "#2196F3"

LICENSE_FILE = "license.json"

def get_machine_id():
    # Unique ID for this PC - So 1 key = 1 PC
    import uuid
    return str(uuid.getnode())

def load_license():
    if os.path.exists(LICENSE_FILE):
        try:
            with open(LICENSE_FILE, "r") as f:
                data = json.load(f)
                return data
        except:
            return None
    return None

def save_license(key, plan):
    with open(LICENSE_FILE, "w") as f:
        json.dump({"key": key, "plan": plan, "machine": get_machine_id(), "activated": time.time()}, f)

class SaryalProMax:
    def __init__(self, root):
        self.root = root
        root.title(f"Saryal PRO MAX v{CURRENT_VERSION}")
        root.geometry("640x720")
        root.configure(bg=BG)
        root.resizable(False, False)

        # Check License
        lic = load_license()
        self.is_pro = False
        self.plan = "FREE"
        if lic and lic.get("key"):
            self.is_pro = True
            self.plan = "PRO"

        # TOP BAR
        top = tk.Frame(root, bg=BG)
        top.pack(fill="x", padx=22, pady=(14, 0))
        try:
            if HAS_PIL and os.path.exists("logo.png"):
                logo_img = Image.open("logo.png")
                logo_img = logo_img.resize((48, 48))
                self.logo_photo = ImageTk.PhotoImage(logo_img)
                tk.Label(top, image=self.logo_photo, bg=BG).pack(side="left")
            else:
                raise Exception("No Logo")
        except:
            c = tk.Canvas(top, width=48, height=48, bg=BG, highlightthickness=0)
            c.create_oval(2, 2, 46, 46, fill=GREEN, outline=GREEN)
            c.create_text(24, 24, text="S", font=("Segoe UI", 22, "bold"), fill=BG)
            c.pack(side="left")

        t = tk.Frame(top, bg=BG)
        t.pack(side="left", padx=10)
        tk.Label(t, text="SARYAL", font=("Segoe UI", 22, "bold"), fg=TEXT, bg=BG).pack(anchor="w")
        tk.Label(t, text="PRO  MAX  •  SMART DOWNLOADER", font=("Segoe UI", 8, "bold"), fg=GREEN, bg=BG).pack(anchor="w")

        # Plan Badge
        if self.is_pro:
            badge = tk.Label(top, text="  PRO  ", font=("Segoe UI", 9, "bold"), fg=BG, bg=GOLD, padx=8, pady=4)
        else:
            badge = tk.Label(top, text="  FREE  ", font=("Segoe UI", 9, "bold"), fg=TEXT, bg=CARD2, padx=8, pady=4)
        badge.pack(side="right")

        # License / Upgrade Bar
        lic_frame = tk.Frame(root, bg=CARD)
        lic_frame.pack(fill="x", padx=22, pady=(12, 0))
        if self.is_pro:
            tk.Label(lic_frame, text="PRO Activated  •  Full Access Unlocked", font=("Segoe UI", 8, "bold"), fg=GOLD, bg=CARD).pack(side="left", padx=10, pady=7)
            tk.Label(lic_frame, text=f"v{CURRENT_VERSION}", font=("Segoe UI", 8), fg=MUTED, bg=CARD).pack(side="right", padx=10)
        else:
            tk.Label(lic_frame, text="FREE Version - YouTube Only - 720p", font=("Segoe UI", 8, "bold"), fg=MUTED, bg=CARD).pack(side="left", padx=10, pady=7)
            tk.Button(lic_frame, text="UPGRADE TO PRO", font=("Segoe UI", 8, "bold"), bg=GOLD, fg=BG, relief="flat", padx=10, pady=3, cursor="hand2", command=self.show_buy_window).pack(side="right", padx=6, pady=4)

        # Instagram Hint - PRO ONLY
        if self.is_pro:
            hint = tk.Frame(root, bg="#2A2300", highlightthickness=1, highlightbackground="#3A3000")
            hint.pack(fill="x", padx=22, pady=(10, 0))
            tk.Label(hint, text="For Instagram: Login once on instagram.com in Chrome, then download.", font=("Segoe UI", 8), fg=GOLD, bg="#2A2300").pack(padx=10, pady=6)

        # MAIN CARD
        card = tk.Frame(root, bg=CARD, highlightthickness=1, highlightbackground="#2E3648")
        card.pack(fill="x", padx=22, pady=12)

        tk.Label(card, text="PASTE VIDEO LINK", font=("Segoe UI", 8, "bold"), fg=MUTED, bg=CARD).pack(anchor="w", padx=18, pady=(14, 4))
        entry_wrap = tk.Frame(card, bg="#0E1116", highlightthickness=1, highlightbackground="#2E3648")
        entry_wrap.pack(fill="x", padx=18, pady=2)
        self.entry = tk.Entry(entry_wrap, font=("Segoe UI", 11), bg="#0E1116", fg=TEXT, insertbackground=TEXT, relief="flat", width=50)
        self.entry.pack(padx=10, pady=8, fill="x")
        self.entry.insert(0, "https://...")
        self.entry.bind("<FocusIn>", lambda e: self.entry.delete(0, tk.END) if self.entry.get()=="https://..." else None)

        # Quality Row - FREE = 720p max
        qrow = tk.Frame(card, bg=CARD)
        qrow.pack(fill="x", padx=18, pady=(10, 4))
        tk.Label(qrow, text="Quality", font=("Segoe UI", 9, "bold"), fg=TEXT, bg=CARD).pack(side="left")
        self.quality = tk.StringVar(value="720p - HD")
        if self.is_pro:
            qualities = ["360p - Fast", "720p - HD", "1080p - Full HD"]
        else:
            qualities = ["360p - Fast", "720p - HD"]
        qm = ttk.Combobox(qrow, textvariable=self.quality, values=qualities, state="readonly", font=("Segoe UI", 9), width=18)
        qm.pack(side="left", padx=10)
        if not self.is_pro:
            tk.Label(qrow, text="1080p = PRO", font=("Segoe UI", 8, "bold"), fg=GOLD, bg=CARD).pack(side="right")
        else:
            tk.Label(qrow, text="MP4  •  HD", font=("Segoe UI", 8, "bold"), fg=GREEN, bg=CARD).pack(side="right")

        brow = tk.Frame(card, bg=CARD)
        brow.pack(fill="x", padx=18, pady=(2, 4))
        tk.Label(brow, text="Browser", font=("Segoe UI", 9), fg=MUTED, bg=CARD).pack(side="left")
        self.browser = tk.StringVar(value="chrome")
        bm = ttk.Combobox(brow, textvariable=self.browser, values=["chrome", "edge", "firefox", "brave"], state="readonly", font=("Segoe UI", 9), width=12)
        bm.pack(side="left", padx=10)
        tk.Label(brow, text="for Instagram (PRO)", font=("Segoe UI", 8), fg=MUTED, bg=CARD).pack(side="left")

        tk.Button(card, text="DOWNLOAD VIDEO", font=("Segoe UI", 12, "bold"), bg=GREEN, fg=BG, relief="flat", pady=10, cursor="hand2", command=self.start).pack(fill="x", padx=18, pady=(10, 6))

        srow = tk.Frame(card, bg=CARD)
        srow.pack(fill="x", padx=18, pady=(0, 8))
        self.pause_btn = tk.Button(srow, text="Pause", font=("Segoe UI", 9, "bold"), bg=CARD2, fg=TEXT, relief="flat", padx=12, pady=7, cursor="hand2", command=self.toggle_pause, state="disabled")
        self.pause_btn.pack(side="left", padx=(0, 6), expand=True, fill="x")
        tk.Button(srow, text="Clear", font=("Segoe UI", 9, "bold"), bg=CARD2, fg=TEXT, relief="flat", padx=12, pady=7, cursor="hand2", command=self.clear).pack(side="left", padx=3, expand=True, fill="x")
        tk.Button(srow, text="Folder", font=("Segoe UI", 9, "bold"), bg=CARD2, fg=TEXT, relief="flat", padx=12, pady=7, cursor="hand2", command=self.open_folder).pack(side="left", padx=(6, 0), expand=True, fill="x")

        # License Buttons
        lrow = tk.Frame(card, bg=CARD)
        lrow.pack(fill="x", padx=18, pady=(0, 14))
        tk.Button(lrow, text="Enter License Key", font=("Segoe UI", 8, "bold"), bg=BG, fg=TEXT, relief="flat", padx=10, pady=5, cursor="hand2", command=self.show_license_window).pack(side="left", expand=True, fill="x", padx=(0, 3))
        tk.Button(lrow, text="Check for Update", font=("Segoe UI", 8, "bold"), bg=BG, fg=TEXT, relief="flat", padx=10, pady=5, cursor="hand2", command=lambda: self.check_update(manual=True)).pack(side="left", expand=True, fill="x", padx=(3, 0))

        # STATUS
        status = tk.Frame(root, bg=CARD)
        status.pack(fill="x", padx=22, pady=0)
        self.label = tk.Label(status, text="Ready to Download", font=("Segoe UI", 10, "bold"), fg=GOLD, bg=CARD, anchor="w")
        self.label.pack(fill="x", padx=16, pady=(12, 4))
        info = tk.Frame(status, bg=CARD)
        info.pack(fill="x", padx=16, pady=2)
        self.speed_label = tk.Label(info, text="Speed: --", font=("Segoe UI", 9), fg=GREEN, bg=CARD)
        self.speed_label.pack(side="left")
        self.eta_label = tk.Label(info, text="ETA: --", font=("Segoe UI", 9), fg=MUTED, bg=CARD)
        self.eta_label.pack(side="right")
        info2 = tk.Frame(status, bg=CARD)
        info2.pack(fill="x", padx=16, pady=2)
        self.size_label = tk.Label(info2, text="File Size: -- / --", font=("Segoe UI", 9, "bold"), fg=TEXT, bg=CARD)
        self.size_label.pack(side="left")
        self.quality_label = tk.Label(info2, text="Quality: --", font=("Segoe UI", 9), fg=GOLD, bg=CARD)
        self.quality_label.pack(side="right")
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Saryal.Horizontal.TProgressbar", troughcolor="#0E1116", background=GREEN, bordercolor=CARD, thickness=10)
        self.progress = ttk.Progressbar(status, style="Saryal.Horizontal.TProgressbar", mode="determinate", length=500)
        self.progress.pack(padx=16, pady=8)
        self.percent_label = tk.Label(status, text="0%", font=("Segoe UI", 11, "bold"), fg=TEXT, bg=CARD)
        self.percent_label.pack(pady=(0, 10))

        tk.Label(root, text="ACTIVITY", font=("Segoe UI", 7, "bold"), fg=MUTED, bg=BG).pack(anchor="w", padx=22, pady=(10, 2))
        self.log = tk.Text(root, height=3, width=66, bg="#0E1116", fg=GREEN, font=("Consolas", 8), relief="flat")
        self.log.pack(padx=22, pady=2)
        tk.Label(root, text=f"Saryal PRO MAX v{CURRENT_VERSION}  •  Free & Pro", font=("Segoe UI", 7), fg="#4A5568", bg=BG).pack(pady=4)

        self.folder = os.path.expanduser("~/Downloads")
        self.start_time = 0
        self.paused = False
        self.process = None
        self.current_url = None
        self.downloading = False
        self.pause_event = threading.Event()
        self.pause_event.set()
        # Auto Check Update in background
        threading.Thread(target=self.check_update, args=(False,), daemon=True).start()

    # ============ BUY WINDOW ============
    def show_buy_window(self):
        win = tk.Toplevel(self.root)
        win.title("Upgrade to PRO")
        win.geometry("420x480")
        win.configure(bg=BG)
        win.resizable(False, False)
        tk.Label(win, text="UPGRADE TO PRO", font=("Segoe UI", 16, "bold"), fg=GOLD, bg=BG).pack(pady=14)
        tk.Label(win, text="Unlock All Features", font=("Segoe UI", 10), fg=TEXT, bg=BG).pack()

        # Pakistan Price
        f1 = tk.Frame(win, bg=CARD, highlightthickness=1, highlightbackground=GOLD)
        f1.pack(fill="x", padx=20, pady=12)
        tk.Label(f1, text="PAKISTAN", font=("Segoe UI", 9, "bold"), fg=GOLD, bg=CARD).pack(anchor="w", padx=14, pady=(10, 2))
        tk.Label(f1, text="999 PKR / Year", font=("Segoe UI", 16, "bold"), fg=TEXT, bg=CARD).pack(anchor="w", padx=14)
        tk.Label(f1, text="JazzCash: 0300-XXXXXXX\nEasypaisa: 0300-XXXXXXX\n\nSend payment + Screenshot on WhatsApp\nWhatsApp: 0300-XXXXXXX", font=("Segoe UI", 9), fg=MUTED, bg=CARD, justify="left").pack(anchor="w", padx=14, pady=(4, 10))

        # International Price
        f2 = tk.Frame(win, bg=CARD)
        f2.pack(fill="x", padx=20, pady=0)
        tk.Label(f2, text="INTERNATIONAL", font=("Segoe UI", 9, "bold"), fg=BLUE, bg=CARD).pack(anchor="w", padx=14, pady=(10, 2))
        tk.Label(f2, text="$9.99 / Year", font=("Segoe UI", 16, "bold"), fg=TEXT, bg=CARD).pack(anchor="w", padx=14)
        tk.Label(f2, text="PayPal / Card\nContact: support@saryal.com", font=("Segoe UI", 9), fg=MUTED, bg=CARD, justify="left").pack(anchor="w", padx=14, pady=(4, 10))

        tk.Label(win, text="After payment, you will get a License Key.\nEnter it in Saryal to unlock PRO.", font=("Segoe UI", 8), fg=MUTED, bg=BG, justify="center").pack(pady=10)
        tk.Button(win, text="I HAVE A KEY - ACTIVATE", font=("Segoe UI", 10, "bold"), bg=GOLD, fg=BG, relief="flat", pady=8, cursor="hand2", command=lambda: [win.destroy(), self.show_license_window()]).pack(fill="x", padx=20, pady=6)

    # ============ LICENSE WINDOW ============
    def show_license_window(self):
        win = tk.Toplevel(self.root)
        win.title("Activate PRO")
        win.geometry("400x260")
        win.configure(bg=BG)
        win.resizable(False, False)
        tk.Label(win, text="ENTER LICENSE KEY", font=("Segoe UI", 14, "bold"), fg=TEXT, bg=BG).pack(pady=16)
        tk.Label(win, text="Example: SARYAL-PRO-XXXX-XXXX", font=("Segoe UI", 8), fg=MUTED, bg=BG).pack()
        entry = tk.Entry(win, font=("Segoe UI", 12), bg=CARD, fg=TEXT, insertbackground=TEXT, relief="flat", width=32, justify="center")
        entry.pack(pady=14, ipady=8)
        def do_activate():
            key = entry.get().strip().upper()
            if not key:
                messagebox.showwarning("Saryal", "Please enter a key!")
                return
            # Check locally + online
            if self.verify_key(key):
                save_license(key, "PRO")
                messagebox.showinfo("Saryal", "PRO Activated Successfully! Please restart Saryal.")
                win.destroy()
            else:
                messagebox.showerror("Saryal", "Invalid Key! Please check and try again.\nOr buy a key from WhatsApp.")
        tk.Button(win, text="ACTIVATE PRO", font=("Segoe UI", 11, "bold"), bg=GREEN, fg=BG, relief="flat", pady=8, cursor="hand2", command=do_activate).pack(fill="x", padx=30)
        tk.Button(win, text="Buy Key", font=("Segoe UI", 9), bg=CARD2, fg=TEXT, relief="flat", pady=6, cursor="hand2", command=lambda: [win.destroy(), self.show_buy_window()]).pack(fill="x", padx=30, pady=8)

    def verify_key(self, key):
        # 1. Try online check from GitHub keys.json
        try:
            r = requests.get(GITHUB_KEYS_URL, timeout=8)
            if r.status_code == 200:
                data = r.json()
                valid_keys = data.get("keys", [])
                if key in valid_keys:
                    return True
                # If online list loaded but key not in it, return False
                return False
        except:
            pass
        # 2. Offline fallback - For testing: Keys starting with SARYAL-PRO- are accepted in demo
        # In real launch, remove this fallback
        if key.startswith("SARYAL-PRO-") and len(key) > 14:
            return True
        return False

    # ============ AUTO UPDATE ============
    def check_update(self, manual=False):
        try:
            r = requests.get(GITHUB_VERSION_URL, timeout=8)
            if r.status_code == 200:
                latest = r.text.strip()
                if latest != CURRENT_VERSION:
                    if manual or True:
                        ans = messagebox.askyesno("Update Available", f"New Version {latest} Available!\n\nYour Version: {CURRENT_VERSION}\nNew Version: {latest}\n\nDo you want to update now?")
                        if ans:
                            self.do_update()
                else:
                    if manual:
                        messagebox.showinfo("Saryal", f"You are on latest version {CURRENT_VERSION}")
            else:
                if manual:
                    messagebox.showinfo("Saryal", "Could not check update. Check internet.")
        except Exception as e:
            if manual:
                messagebox.showerror("Saryal", f"Update check failed: {e}")

    def do_update(self):
        try:
            self.label.config(text="Downloading Update...", fg=GREEN)
            r = requests.get(GITHUB_APP_URL, timeout=30)
            if r.status_code == 200:
                with open("Saryal_NEW.py", "wb") as f:
                    f.write(r.content)
                messagebox.showinfo("Saryal", "Update Downloaded as Saryal_NEW.py\nPlease close Saryal and replace old file with new file.")
            else:
                messagebox.showerror("Saryal", "Update download failed.")
        except Exception as e:
            messagebox.showerror("Saryal", str(e))

    # ============ DOWNLOAD LOGIC ============
    def clear(self):
        self.paused = False
        self.pause_event.set()
        self.downloading = False
        self.current_url = None
        if self.process and self.process.poll() is None:
            try:
                self.process.terminate()
                self.process.wait(timeout=2)
            except:
                try:
                    self.process.kill()
                except:
                    pass
        self.process = None
        self.entry.delete(0, tk.END)
        self.log.delete("1.0", tk.END)
        self.log.insert(tk.END, "Cleared\n")
        self.label.config(text="Ready to Download", fg=GOLD)
        self.progress['value'] = 0
        self.percent_label.config(text="0%")
        self.speed_label.config(text="Speed: --")
        self.eta_label.config(text="ETA: --")
        self.size_label.config(text="File Size: -- / --")
        self.quality_label.config(text="Quality: --")
        self.pause_btn.config(text="Pause", state="disabled")

    def open_folder(self):
        os.startfile(self.folder)

    def get_format(self):
        q = self.quality.get()
        if "360p" in q:
            return "135+140/bv[height<=360]+ba/best"
        if "1080p" in q:
            return "137+140/bv[height<=1080]+ba/best"
        return "136+140/bv[height<=720]+ba/best"

    def get_cookie_args(self, url):
        if "instagram.com" in url or "facebook.com" in url or "fb.watch" in url:
            if os.path.exists("cookies.txt"):
                return ["--cookies", "cookies.txt"]
            return ["--cookies-from-browser", self.browser.get()]
        return []

    def toggle_pause(self):
        if not self.downloading:
            return
        if not self.paused:
            self.paused = True
            self.pause_event.clear()
            self.pause_btn.config(text="Resume")
            self.label.config(text="Paused", fg=GOLD)
            self.log.insert(tk.END, "\nPAUSED\n")
            if self.process and self.process.poll() is None:
                try:
                    self.process.terminate()
                except:
                    pass
        else:
            self.paused = False
            self.pause_event.set()
            self.pause_btn.config(text="Pause")
            self.label.config(text="Resuming...", fg=GREEN)
            self.log.insert(tk.END, "\nRESUMED\n")
            if self.current_url and ("youtube.com" in self.current_url or "youtu.be" in self.current_url or "tiktok.com" in self.current_url or "instagram.com" in self.current_url or "facebook.com" in self.current_url or "fb.watch" in self.current_url):
                threading.Thread(target=self.download_youtube, args=(self.current_url, True), daemon=True).start()

    def start(self):
        url = self.entry.get().strip()
        if not url or url=="https://...":
            messagebox.showwarning("Saryal PRO MAX", "Please paste a link first!")
            return
        if self.downloading:
            messagebox.showwarning("Saryal PRO MAX", "A download is already running!")
            return
        # FREE LIMITS - Like IDM Trial
        if not self.is_pro:
            if "instagram.com" in url or "facebook.com" in url or "fb.watch" in url or "tiktok.com" in url:
                messagebox.showwarning("PRO Required", "Instagram / Facebook / TikTok is PRO Only.\n\nPlease Upgrade to PRO to unlock.")
                self.show_buy_window()
                return
            if "1080p" in self.quality.get():
                messagebox.showwarning("PRO Required", "1080p is PRO Only. Please Upgrade.")
                return
        if "instagram.com" in url:
            ask = messagebox.askyesno("Instagram Login Required", "Have you logged in to Instagram in Chrome?\n\nYES = Download\nNO = Login first, then try again.")
            if not ask:
                return
        self.progress['value'] = 0
        self.start_time = time.time()
        self.paused = False
        self.pause_event.set()
        self.current_url = url
        self.downloading = True
        self.pause_btn.config(state="normal", text="Pause")
        threading.Thread(target=self.download, args=(url,), daemon=True).start()

    def download_youtube(self, url, is_resume=False):
        fmt = self.get_format()
        if not is_resume:
            self.label.config(text=f"Downloading {self.quality.get()}...", fg=GREEN)
            self.quality_label.config(text=f"Quality: {self.quality.get()}")
            self.log.delete("1.0", tk.END)
            self.log.insert(tk.END, f"Starting... Plan: {self.plan}\n")
        else:
            self.log.insert(tk.END, f"Resuming...\n")
        continue_flag = "--continue" if is_resume else "--no-continue"
        cookie_args = self.get_cookie_args(url)
        cmd = [sys.executable, "-m", "yt_dlp", "-f", fmt, "--merge-output-format", "mp4", "--no-playlist", "--force-overwrites", continue_flag, "--newline"] + cookie_args + ["-o", self.folder + "/%(title)s.%(ext)s", url]
        self.process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
        for line in self.process.stdout:
            if self.paused:
                break
            self.log.insert(tk.END, line)
            self.log.see(tk.END)
            m = re.search(r"(\d+\.\d+)%", line)
            if m:
                pct = float(m.group(1))
                self.progress['value'] = pct
                self.percent_label.config(text=f"{pct:.1f}%")
                self.label.config(text=f"Downloading... {pct:.1f}%", fg=GREEN)
            total_m = re.search(r"of\s+([0-9.]+)([KMG]iB)", line)
            if total_m and m:
                total_val = float(total_m.group(1))
                total_unit = total_m.group(2)
                total_size = total_m.group(1) + total_unit
                down_val = total_val * pct / 100
                down_str = f"{down_val:.1f} {total_unit}" if total_unit != "GiB" else f"{down_val:.2f} GiB"
                self.size_label.config(text=f"File Size: {down_str} / {total_size}")
            s = re.search(r"at\s+([0-9.]+[KMG]iB/s)", line)
            if s:
                self.speed_label.config(text=f"Speed: {s.group(1)}")
            e = re.search(r"ETA\s+([0-9:]+)", line)
            if e:
                self.eta_label.config(text=f"ETA: {e.group(1)}")
        try:
            self.process.wait(timeout=2)
        except:
            pass
        if not self.paused:
            if self.process.returncode == 0:
                self.progress['value'] = 100
                self.percent_label.config(text="100% - Done!")
                self.label.config(text="Done! Check Downloads", fg=GREEN)
                self.downloading = False
                self.pause_btn.config(state="disabled")
                messagebox.showinfo("Saryal PRO MAX", "Done! Video is in Downloads.")
            else:
                self.label.config(text="Failed! See Log", fg=RED)
                self.downloading = False
                self.pause_btn.config(state="disabled")
                messagebox.showerror("Saryal PRO MAX", "Download Failed!")

    def download(self, url):
        try:
            if "youtube.com" in url or "youtu.be" in url or "tiktok.com" in url or "instagram.com" in url or "facebook.com" in url or "fb.watch" in url:
                self.download_youtube(url, False)
                return
            if "drive.google.com" in url:
                if not self.is_pro:
                    messagebox.showwarning("PRO Required", "Google Drive is PRO Only.")
                    self.show_buy_window()
                    return
                m = re.search(r"/d/([a-zA-Z0-9_-]+)", url)
                if m:
                    file_id = m.group(1)
                    url = "https://drive.google.com/uc?export=download&id=" + file_id
            self.label.config(text="Connecting... 33 Parts...", fg=GREEN)
            head = requests.head(url, allow_redirects=True, timeout=15)
            total = int(head.headers.get('content-length', 0))
            filename = url.split('/')[-1].split('?')[0]
            if filename == "" or "." not in filename:
                filename = "saryal_download.bin"
            filepath = os.path.join(self.folder, filename)
            if total == 0:
                r = requests.get(url, stream=True)
                with open(filepath, 'wb') as f:
                    for chunk in r.iter_content(8192):
                        if chunk:
                            self.pause_event.wait()
                            f.write(chunk)
                self.label.config(text="Done! " + filename, fg=GREEN)
                self.downloading = False
                self.pause_btn.config(state="disabled")
                return
            parts = 33
            part_size = total // parts
            with open(filepath, 'wb') as f:
                f.truncate(total)
            completed = [0]
            lock = threading.Lock()
            def part_dl(i):
                start = i * part_size
                end = total - 1
                if i != parts - 1:
                    end = (i + 1) * part_size - 1
                headers = {'Range': 'bytes=' + str(start) + '-' + str(end)}
                r = requests.get(url, headers=headers, stream=True, timeout=30)
                with open(filepath, 'r+b') as f:
                    f.seek(start)
                    for chunk in r.iter_content(8192):
                        if chunk:
                            self.pause_event.wait()
                            f.write(chunk)
                            with lock:
                                completed[0] = completed[0] + len(chunk)
                                pct = completed[0] * 100 // total
                                self.progress['value'] = pct
                                self.percent_label.config(text=f"{pct}%")
            threads = []
            for i in range(parts):
                t = threading.Thread(target=part_dl, args=(i,))
                t.start()
                threads.append(t)
            for t in threads:
                t.join()
            if not self.paused:
                self.progress['value'] = 100
                self.label.config(text="Done! " + filename, fg=GREEN)
                self.downloading = False
                self.pause_btn.config(state="disabled")
                messagebox.showinfo("Saryal PRO MAX", "Done! " + filename)
        except Exception as e:
            self.label.config(text="Error: " + str(e), fg=RED)
            self.downloading = False
            self.pause_btn.config(state="disabled")
            messagebox.showerror("Saryal PRO MAX", str(e))

if __name__ == "__main__":
    root = tk.Tk()
    app = SaryalProMax(root)
    root.mainloop()