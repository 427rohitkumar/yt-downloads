import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
from PIL import Image, ImageTk
import requests
import threading
from io import BytesIO
from .downloader import YtDownloader
from .utils import format_speed, format_time, ensure_directories_exist

class CustomAlert(tk.Toplevel):
    def __init__(self, parent, title, message, bg_color, fg_color, accent_color, icon="✅", btn_text="Great!", btn_bg="#5da7f2", btn_hover="#4a90e2"):
        super().__init__(parent)
        self.parent = parent
        self.configure(bg=bg_color)
        self.overrideredirect(True)
        
        border_frame = tk.Frame(self, bg=accent_color)
        border_frame.pack(fill=tk.BOTH, expand=True)
        
        inner_frame = tk.Frame(border_frame, bg=bg_color)
        inner_frame.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        
        tk.Label(inner_frame, text=icon, font=("Segoe UI", 36), bg=bg_color).pack(pady=(20, 10))
        tk.Label(inner_frame, text=title, fg=accent_color, font=("Segoe UI", 16, "bold"), bg=bg_color).pack(pady=(0, 5))
        tk.Label(inner_frame, text=message, fg=fg_color, font=("Segoe UI", 11), bg=bg_color, wraplength=310, justify=tk.CENTER).pack(pady=(0, 20))
        

        
        def on_enter(e):
            btn.config(bg=btn_hover)
        def on_leave(e):
            btn.config(bg=btn_bg)
            
        btn = tk.Button(
            inner_frame, 
            text="Great!", 
            command=self.close_animation, 
            bg=btn_bg, 
            fg="white", 
            font=("Arial", 10, "bold"), 
            bd=0, 
            highlightthickness=0,
            activebackground=btn_hover, 
            activeforeground="white",
            cursor="hand2"
        )
        btn.pack(pady=20, ipadx=20, ipady=8)
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        
        self.update_idletasks()
        w = 350
        h = 280
        x = parent.winfo_rootx() + (parent.winfo_width() // 2) - (w // 2)
        y = parent.winfo_rooty() + (parent.winfo_height() // 2) - (h // 2)
        self.geometry(f"{w}x{h}+{x}+{y}")
        
        self.attributes('-alpha', 0.0)
        self.fade_in()
        
        self.transient(parent)
        self.grab_set()
        parent.wait_window(self)

    def fade_in(self, alpha=0.0):
        alpha += 0.1
        if alpha < 1.0:
            self.attributes('-alpha', alpha)
            self.after(15, self.fade_in, alpha)
        else:
            self.attributes('-alpha', 1.0)
            
    def close_animation(self, alpha=1.0):
        alpha -= 0.1
        if alpha > 0.0:
            self.attributes('-alpha', alpha)
            self.after(15, self.close_animation, alpha)
        else:
            self.destroy()

class AppUI:
    def __init__(self, root, base_dir):
        self.root = root
        self.base_dir = base_dir
        self.downloads_dir, _ = ensure_directories_exist(base_dir)

        self.root.title("Universal Media Downloader")
        self.root.geometry("600x600")
        self.root.resizable(False, False)
        
        icon_path = os.path.join(self.base_dir, 'yt-download.ico')
        try:
            if os.path.exists(icon_path):
                self.root.iconbitmap(icon_path)
        except Exception:
            pass
        
        self.fetch_timer = None
        
        # Apply modern styling
        self.setup_styles()
        
        # Downloader instance
        self.downloader = YtDownloader(
            download_dir=self.downloads_dir,
            progress_callback=self.on_progress,
            finished_callback=self.on_finished,
            error_callback=self.on_error
        )

        self.build_ui()
        
        # Handle clean exit
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    def setup_styles(self):
        # Configure colors and styles for a modern look
        self.bg_color = "#181818" # YouTube Dark Background
        self.fg_color = "#FFFFFF" # Text color
        self.accent_color = "#FF4444" # Softer Red to reduce eye strain
        self.entry_bg = "#2a2a2a" # Input box background
        
        self.root.configure(bg=self.bg_color)
        
        style = ttk.Style()
        style.theme_use('clam')
        
        # TFrame
        style.configure('TFrame', background=self.bg_color)
        
        # TLabel
        style.configure('TLabel', background=self.bg_color, foreground=self.fg_color, font=('Segoe UI', 10))
        style.configure('Title.TLabel', font=('Segoe UI', 18, 'bold'), foreground=self.fg_color)
        style.configure('Status.TLabel', font=('Segoe UI', 9), foreground="#AAAAAA")
        
        # TProgressbar
        style.configure('Red.Horizontal.TProgressbar', thickness=15, troughcolor=self.entry_bg, background=self.accent_color, bordercolor=self.bg_color, lightcolor=self.accent_color, darkcolor=self.accent_color)

    def build_ui(self):
        # Main Frame with padding
        main_frame = ttk.Frame(self.root, padding="30 20 30 20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Title
        title_label = ttk.Label(main_frame, text="Universal Media Downloader", style='Title.TLabel')
        title_label.pack(pady=(0, 5))
        
        # Supported platforms
        supported_label = ttk.Label(main_frame, text="Supported: YouTube, Instagram, FB, and more.", style='Status.TLabel')
        supported_label.pack(pady=(0, 15))

        # URL Frame
        url_frame = ttk.Frame(main_frame)
        url_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(url_frame, text="Video URL:").pack(anchor=tk.W, pady=(0, 5))
        self.url_var = tk.StringVar()
        self.url_var.trace_add("write", self.on_url_change)
        url_entry = tk.Entry(url_frame, textvariable=self.url_var, font=('Segoe UI', 11), bg=self.entry_bg, fg="white", bd=0, insertbackground="white")
        url_entry.pack(fill=tk.X, ipady=5)

        # Preview Frame
        self.preview_frame = tk.Frame(main_frame, bg=self.entry_bg, height=130)
        self.preview_frame.pack(fill=tk.X, pady=(0, 15))
        self.preview_frame.pack_propagate(False)
        
        self.thumbnail_label = tk.Label(self.preview_frame, bg=self.entry_bg)
        self.thumbnail_label.pack(side=tk.LEFT, padx=(10, 15), pady=9)
        
        self.video_title_label = tk.Label(self.preview_frame, text="Paste a link to see preview", bg=self.entry_bg, fg=self.fg_color, font=('Segoe UI', 10), wraplength=280, justify=tk.LEFT, anchor=tk.NW)
        self.video_title_label.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, pady=10, padx=(0, 10))

        # Format Selection Frame
        format_frame = ttk.Frame(main_frame)
        format_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(format_frame, text="Format:").pack(side=tk.LEFT, padx=(0, 10))
        self.format_var = tk.StringVar(value="mp3")
        
        rb_mp3 = tk.Radiobutton(
            format_frame, 
            text="MP3 (Audio Only)", 
            variable=self.format_var, 
            value="mp3", 
            command=self.on_format_change,
            bg=self.bg_color,
            fg=self.fg_color,
            activebackground=self.bg_color,
            activeforeground=self.accent_color,
            selectcolor=self.bg_color,
            font=('Segoe UI', 10)
        )
        rb_mp3.pack(side=tk.LEFT, padx=(0, 15))
        
        rb_mp4 = tk.Radiobutton(
            format_frame, 
            text="MP4 (Video + Audio)", 
            variable=self.format_var, 
            value="mp4", 
            command=self.on_format_change,
            bg=self.bg_color,
            fg=self.fg_color,
            activebackground=self.bg_color,
            activeforeground=self.accent_color,
            selectcolor=self.bg_color,
            font=('Segoe UI', 10)
        )
        rb_mp4.pack(side=tk.LEFT)
        
        ttk.Label(format_frame, text="Quality:").pack(side=tk.LEFT, padx=(20, 5))
        self.quality_var = tk.StringVar(value="Best Available")
        
        self.root.option_add('*TCombobox*Listbox.background', self.entry_bg)
        self.root.option_add('*TCombobox*Listbox.foreground', 'white')
        
        style = ttk.Style()
        style.configure('Dark.TCombobox', 
                        fieldbackground=self.entry_bg, 
                        background=self.entry_bg, 
                        foreground="white",
                        arrowcolor="white",
                        bordercolor=self.bg_color,
                        lightcolor=self.entry_bg,
                        darkcolor=self.entry_bg,
                        padding=5)
        
        style.map('Dark.TCombobox',
                  fieldbackground=[('readonly', self.entry_bg), ('hover', self.entry_bg), ('focus', self.entry_bg), ('disabled', self.bg_color)],
                  background=[('readonly', self.entry_bg), ('hover', self.entry_bg), ('active', self.entry_bg), ('disabled', self.bg_color)],
                  foreground=[('readonly', 'white'), ('hover', 'white'), ('focus', 'white'), ('disabled', '#AAAAAA')])
        
        self.quality_combo = ttk.Combobox(format_frame, textvariable=self.quality_var, values=['360p', '480p', '720p', '1080p', 'Best Available'], state='disabled', style='Dark.TCombobox', width=15, font=('Segoe UI', 10))
        self.quality_combo.pack(side=tk.LEFT, ipady=1)

        # Download Path Frame
        path_frame = ttk.Frame(main_frame)
        path_frame.pack(fill=tk.X, pady=(0, 20))
        
        ttk.Label(path_frame, text="Save to:").pack(anchor=tk.W, pady=(0, 5))
        
        path_inner_frame = ttk.Frame(path_frame)
        path_inner_frame.pack(fill=tk.X)
        
        self.path_var = tk.StringVar(value=self.downloads_dir)
        path_entry = tk.Entry(path_inner_frame, textvariable=self.path_var, font=('Segoe UI', 10), state='readonly', readonlybackground=self.entry_bg, fg="#AAAAAA", bd=0)
        path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10), ipady=5)
        
        browse_btn = tk.Button(path_inner_frame, text="Browse", command=self.browse_path, bg="#3a3a3a", fg="white", bd=0, font=('Segoe UI', 10, 'bold'), cursor="hand2", activebackground="#555555", activeforeground="white")
        browse_btn.pack(side=tk.RIGHT, ipadx=15, ipady=4)
        browse_btn.bind("<Enter>", lambda e: browse_btn.config(bg="#555555"))
        browse_btn.bind("<Leave>", lambda e: browse_btn.config(bg="#3a3a3a"))

        # Action Buttons Frame
        self.action_frame = ttk.Frame(main_frame)
        self.action_frame.pack(fill=tk.X, pady=(0, 20))
        
        self.download_btn = tk.Button(self.action_frame, text="DOWNLOAD MP3", command=self.start_download, bg="#CC0000", fg="white", bd=0, font=('Segoe UI', 11, 'bold'), cursor="hand2", activebackground="#990000", activeforeground="white")
        self.download_btn.pack(fill=tk.X, expand=True, ipady=8)
        self.download_btn.bind("<Enter>", lambda e: self.download_btn.config(bg="#990000"))
        self.download_btn.bind("<Leave>", lambda e: self.download_btn.config(bg="#CC0000"))
        
        self.cancel_btn = tk.Button(self.action_frame, text="CANCEL DOWNLOAD", command=self.cancel_download, bg="#3a3a3a", fg="white", bd=0, font=('Segoe UI', 11, 'bold'), cursor="hand2", activebackground="#555555", activeforeground="white")
        # Not packed initially
        self.cancel_btn.bind("<Enter>", lambda e: self.cancel_btn.config(bg="#555555"))
        self.cancel_btn.bind("<Leave>", lambda e: self.cancel_btn.config(bg="#3a3a3a"))

        # Progress Frame
        progress_frame = ttk.Frame(main_frame)
        progress_frame.pack(fill=tk.X)

        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var, maximum=100, mode='determinate', style='Red.Horizontal.TProgressbar')
        self.progress_bar.pack(fill=tk.X, pady=(0, 5))

        # Status Label
        self.status_var = tk.StringVar(value="Ready.")
        self.status_label = ttk.Label(progress_frame, textvariable=self.status_var, style='Status.TLabel', justify=tk.CENTER)
        self.status_label.pack()

    def on_url_change(self, *args):
        if self.fetch_timer:
            self.root.after_cancel(self.fetch_timer)
        self.fetch_timer = self.root.after(1000, self.trigger_preview_fetch)

    def trigger_preview_fetch(self):
        url = self.url_var.get().strip()
        if not url:
            self.thumbnail_label.config(image='')
            self.thumbnail_label.image = None
            self.video_title_label.config(text="Paste a link to see preview")
            return
            
        self.video_title_label.config(text="Fetching preview...")
        threading.Thread(target=self.fetch_preview, args=(url,), daemon=True).start()

    def fetch_preview(self, url):
        info = YtDownloader.get_video_info(url)
        if info and info.get('thumbnail'):
            try:
                response = requests.get(info['thumbnail'], timeout=5)
                if response.status_code == 200:
                    img_data = Image.open(BytesIO(response.content))
                    img_data = img_data.resize((200, 112), Image.Resampling.LANCZOS)
                    photo = ImageTk.PhotoImage(img_data)
                    self.root.after(0, self.update_preview_ui, photo, info['title'], info.get('resolutions', []))
                    return
            except Exception:
                pass
        self.root.after(0, self.update_preview_ui, None, "Preview unavailable (Invalid URL or error)", [])

    def update_preview_ui(self, photo, title, resolutions):
        if photo:
            self.thumbnail_label.config(image=photo)
            self.thumbnail_label.image = photo
        else:
            self.thumbnail_label.config(image='')
            self.thumbnail_label.image = None
        self.video_title_label.config(text=title)
        
        if resolutions:
            self.quality_combo.config(values=resolutions)
            if "Best Available" in resolutions:
                self.quality_var.set("Best Available")
            elif len(resolutions) > 0:
                self.quality_var.set(resolutions[-1])

    def on_format_change(self):
        format_val = self.format_var.get().upper()
        self.download_btn.config(text=f"DOWNLOAD {format_val}")
        if format_val == "MP4":
            self.quality_combo.config(state='readonly')
        else:
            self.quality_combo.config(state='disabled')

    def browse_path(self):
        selected_dir = filedialog.askdirectory(initialdir=self.path_var.get(), title="Select Download Directory")
        if selected_dir:
            self.path_var.set(selected_dir)
            self.downloader.download_dir = selected_dir

    def cancel_download(self):
        self.cancel_btn.config(state=tk.DISABLED, text="CANCELLING...")
        self.downloader.cancel()

    def start_download(self):
        url = self.url_var.get().strip()
        if not url:
            messagebox.showwarning("Input Error", "Please enter a valid YouTube URL.")
            return
            
        self.download_btn.pack_forget()
        self.cancel_btn.pack(fill=tk.X, expand=True, ipady=5)
        self.cancel_btn.config(state=tk.NORMAL, text="CANCEL DOWNLOAD")
        
        self.progress_var.set(0)
        self.status_var.set("Initializing download...")
        
        # Start in separate thread
        self.downloader.start_download_thread(url, format_type=self.format_var.get(), quality=self.quality_var.get())

    # --- Callbacks (Thread Safe Updates) ---
    def on_progress(self, data):
        # We must update Tkinter UI from the main thread
        self.root.after(0, self._update_progress_ui, data)

    def _update_progress_ui(self, data):
        if data['status'] == 'downloading':
            self.progress_var.set(data['percentage'])
            speed_str = format_speed(data['speed'])
            eta_str = format_time(data['eta'])
            self.status_var.set(f"Downloading... {data['percentage']:.1f}% | {speed_str} | ETA: {eta_str}")
        elif data['status'] == 'processing':
            self.progress_var.set(100)
            format_val = self.format_var.get().upper()
            if format_val == "MP4":
                self.status_var.set("Merging Video & Audio... Please wait.")
            else:
                self.status_var.set("Converting to MP3... Please wait.")

    def on_finished(self):
        self.root.after(0, self._update_finished_ui)

    def _update_finished_ui(self):
        self.cancel_btn.pack_forget()
        self.download_btn.pack(fill=tk.X, expand=True, ipady=5)
        self.progress_var.set(100)
        self.status_var.set("Download Complete!")
        format_val = self.format_var.get().upper()
        CustomAlert(self.root, "Download Complete!", f"{format_val} Downloaded successfully!", self.bg_color, self.fg_color, self.accent_color)
        self.url_var.set("") # Clear URL
        self.progress_var.set(0)
        self.status_var.set("Ready.")

    def on_error(self, error_msg):
        self.root.after(0, self._update_error_ui, error_msg)

    def _update_error_ui(self, error_msg):
        self.cancel_btn.pack_forget()
        self.download_btn.pack(fill=tk.X, expand=True, ipady=5)
        self.progress_var.set(0)
        
        if "cancelled" in error_msg.lower():
            self.status_var.set("Ready.")
            CustomAlert(self.root, "Cancelled", "The download was cancelled successfully.", self.bg_color, self.fg_color, "#f38ba8", icon="🛑", btn_text="OK", btn_bg="#f38ba8", btn_hover="#eba0ac")
        else:
            self.status_var.set("Error occurred.")
            CustomAlert(self.root, "Download Error", f"An error occurred:\n{error_msg}", self.bg_color, self.fg_color, "#f38ba8", icon="⚠️", btn_text="Close", btn_bg="#f38ba8", btn_hover="#eba0ac")

    def on_closing(self):
        if hasattr(self, 'downloader') and self.downloader:
            self.downloader.cancel()
        self.root.destroy()
        import os
        os._exit(0)
