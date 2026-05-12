import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
from PIL import Image, ImageTk, ImageDraw
import requests
import threading
from io import BytesIO
from .downloader import YtDownloader
from .utils import format_speed, format_time, ensure_directories_exist
from .image_processor import process_background_removal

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

        self.root.title("Universal Media Downloader & Creator Suite")
        self.root.geometry("800x650")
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
        
        # TNotebook
        style.configure('TNotebook', background=self.bg_color, borderwidth=0)
        style.configure('TNotebook.Tab', background=self.entry_bg, foreground=self.fg_color, padding=[15, 8], font=('Segoe UI', 10, 'bold'))
        style.map('TNotebook.Tab', background=[('selected', self.accent_color)], foreground=[('selected', 'white')])


    def build_ui(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.dl_tab = ttk.Frame(self.notebook, style='TFrame')
        self.ai_tab = ttk.Frame(self.notebook, style='TFrame')
        
        self.notebook.add(self.dl_tab, text="Media Downloader")
        self.notebook.add(self.ai_tab, text="AI Tools")
        
        self.build_downloader_ui(self.dl_tab)
        self.build_ai_ui(self.ai_tab)

    def build_downloader_ui(self, parent):
        # Main Frame with padding
        main_frame = ttk.Frame(parent, padding="30 20 30 20")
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
        url_container = tk.Frame(url_frame, bg=self.entry_bg)
        url_container.pack(fill=tk.X)
        url_entry = tk.Entry(url_container, textvariable=self.url_var, font=('Segoe UI', 11), bg=self.entry_bg, fg="white", bd=0, insertbackground="white")
        url_entry.pack(fill=tk.X, padx=10, ipady=5)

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
        path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10, ipady=5)
        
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
        selected_dir = filedialog.askdirectory(parent=self.root, initialdir=self.path_var.get(), title="Select Download Directory")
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


    # --- AI Tools Section ---
    def build_ai_ui(self, parent):
        self.ai_notebook = ttk.Notebook(parent)
        self.ai_notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.bg_tab = tk.Frame(self.ai_notebook, bg=self.bg_color)
        self.upscale_tab = tk.Frame(self.ai_notebook, bg=self.bg_color)
        
        self.ai_notebook.add(self.bg_tab, text="Background Removal")
        self.ai_notebook.add(self.upscale_tab, text="Image Enhancer")
        
        self.build_bg_removal_ui(self.bg_tab)
        self.build_upscaler_ui(self.upscale_tab)

    def build_bg_removal_ui(self, parent):
        main_frame = ttk.Frame(parent, padding="20 20 20 20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Header
        header_label = tk.Label(main_frame, text="AI Background Removal", font=('Segoe UI', 20, 'bold'), bg=self.bg_color, fg=self.fg_color)
        header_label.pack(pady=(0, 5))
        
        desc_label = tk.Label(main_frame, text="Remove background from images locally using AI.", font=('Segoe UI', 10), bg=self.bg_color, fg="#aaaaaa")
        desc_label.pack(pady=(0, 20))
        
        # Unified Toolbar Frame
        toolbar_container = tk.Frame(main_frame, bg=self.entry_bg, highlightbackground="#444444", highlightthickness=1)
        toolbar_container.pack(fill=tk.X, pady=(0, 15), ipadx=10, ipady=5)
        
        self.ai_tool_mode = tk.StringVar(value="erase")
        
        # Brush Tools
        brush_frame = tk.Frame(toolbar_container, bg=self.entry_bg)
        brush_frame.pack(side=tk.LEFT, fill=tk.Y)
        
        tk.Label(brush_frame, text="Fine-Tuning:", bg=self.entry_bg, fg=self.fg_color, font=('Segoe UI', 10, 'bold')).pack(side=tk.LEFT, padx=(0, 10))
        
        tk.Radiobutton(brush_frame, text="Erase", variable=self.ai_tool_mode, value="erase", bg=self.entry_bg, fg=self.fg_color, selectcolor="#ff4444", activebackground=self.entry_bg, activeforeground=self.accent_color, indicatoron=0, width=8, cursor="hand2").pack(side=tk.LEFT, padx=(0, 5))
        tk.Radiobutton(brush_frame, text="Restore", variable=self.ai_tool_mode, value="restore", bg=self.entry_bg, fg=self.fg_color, selectcolor="#44ff44", activebackground=self.entry_bg, activeforeground=self.accent_color, indicatoron=0, width=8, cursor="hand2").pack(side=tk.LEFT, padx=(0, 15))
        
        tk.Label(brush_frame, text="Size:", bg=self.entry_bg, fg=self.fg_color, font=('Segoe UI', 9)).pack(side=tk.LEFT, padx=(0, 5))
        self.brush_size = tk.IntVar(value=20)
        self.brush_slider = ttk.Scale(brush_frame, from_=5, to=100, variable=self.brush_size, orient=tk.HORIZONTAL, length=80)
        self.brush_slider.pack(side=tk.LEFT)
        
        # Reset Button
        self.reset_edits_btn = tk.Button(toolbar_container, text="RESET EDITS", command=self.reset_ai_mask, bg="#553a3a", fg="white", bd=0, font=('Segoe UI', 9, 'bold'), cursor="hand2", state=tk.DISABLED, width=12)
        self.reset_edits_btn.pack(side=tk.RIGHT, ipady=2)
        
        # Status Area (Packed at bottom first to ensure visibility)
        status_frame = tk.Frame(main_frame, bg=self.entry_bg)
        status_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=(10, 0), ipadx=10, ipady=5)
        self.ai_status_var = tk.StringVar(value="Ready.")
        self.ai_status_label = tk.Label(status_frame, textvariable=self.ai_status_var, bg=self.entry_bg, fg=self.fg_color, font=('Segoe UI', 9, 'italic'))
        self.ai_status_label.pack(side=tk.LEFT)
        self.ai_progress_bar = ttk.Progressbar(status_frame, mode='indeterminate', length=150)

        # Actions Area (Packed at bottom second)
        action_frame = tk.Frame(main_frame, bg=self.bg_color)
        action_frame.pack(side=tk.BOTTOM, fill=tk.X)
        self.upload_btn = tk.Button(action_frame, text="UPLOAD IMAGE", command=self.upload_ai_image, bg="#3a3a3a", fg="white", bd=0, font=('Segoe UI', 10, 'bold'), cursor="hand2")
        self.upload_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5), ipady=5)
        self.process_btn = tk.Button(action_frame, text="REMOVE BACKGROUND", command=self.process_ai_image, bg=self.accent_color, fg="white", bd=0, font=('Segoe UI', 10, 'bold'), cursor="hand2", state=tk.DISABLED)
        self.process_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5, ipady=5)
        self.save_btn = tk.Button(action_frame, text="SAVE AS PNG", command=self.save_ai_image, bg="#3a3a3a", fg="white", bd=0, font=('Segoe UI', 10, 'bold'), cursor="hand2", state=tk.DISABLED)
        self.save_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0), ipady=5)

        # Image Preview Area (Packed TOP so it takes remaining space)
        preview_container = tk.Frame(main_frame, bg=self.bg_color)
        preview_container.pack(side=tk.TOP, fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Original Image
        orig_frame = tk.Frame(preview_container, bg=self.entry_bg)
        orig_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        tk.Label(orig_frame, text="Original Image", bg=self.entry_bg, fg=self.fg_color, font=('Segoe UI', 10, 'bold')).pack(pady=5)
        
        self.orig_img_label = tk.Label(orig_frame, bg=self.entry_bg, highlightbackground="#444444", highlightthickness=1)
        self.orig_img_label.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Result Image
        res_frame = tk.Frame(preview_container, bg=self.entry_bg)
        res_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0))
        tk.Label(res_frame, text="Result Image (Draw to Edit)", bg=self.entry_bg, fg=self.fg_color, font=('Segoe UI', 10, 'bold')).pack(pady=5)
        
        self.res_img_canvas = tk.Canvas(res_frame, bg=self.entry_bg, bd=0, highlightbackground="#444444", highlightthickness=1, width=300, height=300, cursor="crosshair")
        self.res_img_canvas.pack(padx=10, pady=10, expand=True)
        
        self.res_img_canvas.bind("<ButtonPress-1>", self.on_canvas_click)
        self.res_img_canvas.bind("<B1-Motion>", self.on_canvas_drag)
        self.res_img_canvas.bind("<Motion>", self.on_canvas_motion)
        self.res_img_canvas.bind("<Leave>", self.on_canvas_leave)
        
        self.original_pil_image = None
        self.base_ai_mask = None
        self.current_mask = None
        self.canvas_image_ref = None
        self.display_scale = 1.0
        self.display_offset = (0, 0)
        self.last_draw_pos = None
        self.ai_input_path = None
        self.ai_result_image = None

    def build_upscaler_ui(self, parent):
        main_frame = ttk.Frame(parent, padding="20 20 20 20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Header
        header_label = tk.Label(main_frame, text="AI Image Enhancer", font=('Segoe UI', 20, 'bold'), bg=self.bg_color, fg=self.fg_color)
        header_label.pack(pady=(0, 5))
        
        desc_label = tk.Label(main_frame, text="Upscale and sharpen images locally using FSRCNN.", font=('Segoe UI', 10), bg=self.bg_color, fg="#aaaaaa")
        desc_label.pack(pady=(0, 20))
        
        # Unified Toolbar
        toolbar_container = tk.Frame(main_frame, bg=self.entry_bg, highlightbackground="#444444", highlightthickness=1)
        toolbar_container.pack(fill=tk.X, pady=(0, 15), ipadx=10, ipady=5)
        
        tk.Label(toolbar_container, text="Enhancement Level:", bg=self.entry_bg, fg=self.fg_color, font=('Segoe UI', 10, 'bold')).pack(side=tk.LEFT, padx=(0, 10))
        
        self.upscale_2x_btn = tk.Button(toolbar_container, text="2x (HD)", command=lambda: self.process_upscale(2), bg="#3a3a3a", fg="white", bd=0, font=('Segoe UI', 9, 'bold'), cursor="hand2", state=tk.DISABLED, width=10)
        self.upscale_2x_btn.pack(side=tk.LEFT, ipady=2, padx=(0, 10))
        
        self.upscale_4x_btn = tk.Button(toolbar_container, text="4x (Ultra HD)", command=lambda: self.process_upscale(4), bg="#3a3a3a", fg="white", bd=0, font=('Segoe UI', 9, 'bold'), cursor="hand2", state=tk.DISABLED, width=12)
        self.upscale_4x_btn.pack(side=tk.LEFT, ipady=2)
        
        # Status Area (Packed BOTTOM first)
        status_frame = tk.Frame(main_frame, bg=self.entry_bg)
        status_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=(10, 0), ipadx=10, ipady=5)
        self.up_status_var = tk.StringVar(value="Ready.")
        self.up_status_label = tk.Label(status_frame, textvariable=self.up_status_var, bg=self.entry_bg, fg=self.fg_color, font=('Segoe UI', 9, 'italic'))
        self.up_status_label.pack(side=tk.LEFT)
        self.up_progress_bar = ttk.Progressbar(status_frame, mode='indeterminate', length=150)

        # Actions Area (Packed BOTTOM second)
        action_frame = tk.Frame(main_frame, bg=self.bg_color)
        action_frame.pack(side=tk.BOTTOM, fill=tk.X)
        self.up_upload_btn = tk.Button(action_frame, text="UPLOAD IMAGE", command=self.upload_upscale_image, bg="#3a3a3a", fg="white", bd=0, font=('Segoe UI', 10, 'bold'), cursor="hand2")
        self.up_upload_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5), ipady=5)
        self.up_save_btn = tk.Button(action_frame, text="SAVE AS PNG", command=self.save_upscale_image, bg="#3a3a3a", fg="white", bd=0, font=('Segoe UI', 10, 'bold'), cursor="hand2", state=tk.DISABLED)
        self.up_save_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0), ipady=5)

        # Preview Container (Packed TOP)
        preview_container = tk.Frame(main_frame, bg=self.bg_color)
        preview_container.pack(side=tk.TOP, fill=tk.BOTH, expand=True, pady=(0, 10))
        
        res_frame = tk.Frame(preview_container, bg=self.entry_bg)
        res_frame.pack(fill=tk.BOTH, expand=True)
        tk.Label(res_frame, text="Preview Image", bg=self.entry_bg, fg=self.fg_color, font=('Segoe UI', 10, 'bold')).pack(pady=5)
        
        self.up_res_img_label = tk.Label(res_frame, bg=self.entry_bg, highlightbackground="#444444", highlightthickness=1)
        self.up_res_img_label.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.upscale_input_path = None
        self.upscale_result_image = None
        self.upscale_original_pil_image = None

    # ==========================================
    # BACKGROUND REMOVAL LOGIC
    # ==========================================
    def upload_ai_image(self):
        self.ai_status_var.set("Opening file picker...")
        self.root.update_idletasks()
        file_path = filedialog.askopenfilename(parent=self.root, title="Select an Image", filetypes=[("Image Files", "*.png;*.jpg;*.jpeg;*.webp")])
        if file_path:
            self.ai_input_path = file_path
            self.ai_status_var.set(f"Selected: {os.path.basename(file_path)}")
            self.ai_result_image = None
            self.original_pil_image = None
            self.base_ai_mask = None
            self.current_mask = None
            self.res_img_canvas.delete("all")
            self.enable_ai_controls()
            
            try:
                img = Image.open(file_path).convert("RGB")
                self.original_pil_image = img.copy()
                img.thumbnail((300, 300))
                photo = ImageTk.PhotoImage(img)
                self.orig_img_label.config(image=photo)
                self.orig_img_label.image = photo
            except Exception as e:
                self.ai_status_var.set("Error loading image.")
        else:
            self.ai_status_var.set("Ready.")

    def process_ai_image(self):
        if not self.ai_input_path: return
        self.disable_ai_controls()
        self.ai_status_var.set("Processing image... Downloading AI model (~170MB) if first run.")
        import threading
        threading.Thread(target=self._run_bg_removal, daemon=True).start()

    def _run_bg_removal(self):
        try:
            def update_status(msg):
                self.root.after(0, lambda: self.ai_status_var.set(msg))
                
            from .image_processor import ensure_u2net_model, process_background_removal
            ensure_u2net_model(progress_callback=update_status)
            
            self.root.after(0, lambda: self.ai_status_var.set("Processing image..."))
            result_img = process_background_removal(self.ai_input_path)
            self.root.after(0, self._on_bg_removal_success, result_img)
        except Exception as e:
            self.root.after(0, self._on_bg_removal_error, str(e))

    def _on_bg_removal_success(self, result_img):
        self.ai_result_image = result_img
        if len(result_img.split()) == 4:
            self.base_ai_mask = result_img.split()[3].copy()
        else:
            self.base_ai_mask = Image.new("L", result_img.size, 255)
            
        self.current_mask = self.base_ai_mask.copy()
        self.update_canvas_display()
        
        self.ai_status_var.set("Background removed successfully!")
        self.enable_ai_controls(is_success=True)
        self.flash_status(self.ai_status_label)

    def _on_bg_removal_error(self, err_msg):
        self.ai_status_var.set("Error processing image.")
        self.enable_ai_controls(is_success=False)
        from .gui import CustomAlert # ensure it loads
        CustomAlert(self.root, "Processing Error", f"An error occurred during background removal:\n{err_msg}", self.bg_color, self.fg_color, "#f38ba8")

    def save_ai_image(self):
        if not self.ai_result_image: return
        
        name_no_ext = os.path.splitext(os.path.basename(self.ai_input_path))[0]
        suggested_name = f"{name_no_ext}_nobg.png"
        
        save_path = filedialog.asksaveasfilename(
            parent=self.root,
            title="Save Transparent Image",
            initialdir=self.downloads_dir,
            initialfile=suggested_name,
            defaultextension=".png",
            filetypes=[("PNG Files", "*.png")]
        )
        if save_path:
            try:
                self.ai_result_image.save(save_path, "PNG")
                self.ai_status_var.set(f"Saved to: {save_path}")
                from .gui import CustomAlert
                CustomAlert(self.root, "Saved", "Image saved successfully!", self.bg_color, self.fg_color, self.accent_color)
            except Exception as e:
                self.ai_status_var.set("Error saving image.")
                
    # Canvas Drawing Methods
    def reset_ai_mask(self):
        if self.base_ai_mask:
            self.current_mask = self.base_ai_mask.copy()
            self.update_canvas_display()

    def update_canvas_display(self):
        if not self.original_pil_image or not self.current_mask:
            return
            
        display_full = self.original_pil_image.copy()
        display_full.putalpha(self.current_mask)
        self.ai_result_image = display_full
        
        img_w, img_h = display_full.size
        cw, ch = 300, 300
        self.display_scale = min(cw / img_w, ch / img_h)
        new_w, new_h = int(img_w * self.display_scale), int(img_h * self.display_scale)
        
        self.display_offset = ((cw - new_w) // 2, (ch - new_h) // 2)
        display_scaled = display_full.resize((new_w, new_h), Image.Resampling.LANCZOS)
        
        bg = Image.new("RGB", (cw, ch), (42, 42, 42))
        try:
            bg.paste(display_scaled, self.display_offset, display_scaled)
        except Exception:
            bg.paste(display_scaled, self.display_offset)
            
        self.canvas_image_ref = ImageTk.PhotoImage(bg)
        self.res_img_canvas.delete("img")
        self.res_img_canvas.create_image(0, 0, anchor=tk.NW, image=self.canvas_image_ref, tags="img")
        self.res_img_canvas.tag_lower("img")

    def _get_image_coords(self, cx, cy):
        ox, oy = self.display_offset
        if self.display_scale == 0: return -1, -1
        ix = (cx - ox) / self.display_scale
        iy = (cy - oy) / self.display_scale
        return ix, iy

    def _draw_brush_stroke(self, x, y, connect_to=None):
        if not self.current_mask: return
        
        ix, iy = self._get_image_coords(x, y)
        img_w, img_h = self.current_mask.size
        
        brush_r_canvas = self.brush_size.get() / 2.0
        brush_r_img = brush_r_canvas / self.display_scale
        from PIL import ImageDraw
        draw = ImageDraw.Draw(self.current_mask)
        color = 0 if self.ai_tool_mode.get() == "erase" else 255
        
        if connect_to:
            px, py = connect_to
            pix, piy = self._get_image_coords(px, py)
            draw.line([(pix, piy), (ix, iy)], fill=color, width=int(brush_r_img * 2))
            
        draw.ellipse([ix - brush_r_img, iy - brush_r_img, ix + brush_r_img, iy + brush_r_img], fill=color)

    def on_canvas_click(self, event):
        self._draw_brush_stroke(event.x, event.y)
        self.last_draw_pos = (event.x, event.y)
        self.update_canvas_display()

    def on_canvas_drag(self, event):
        self._draw_brush_stroke(event.x, event.y, connect_to=self.last_draw_pos)
        self.last_draw_pos = (event.x, event.y)
        self.update_canvas_display()
        self.update_cursor(event.x, event.y)

    def on_canvas_motion(self, event):
        self.update_cursor(event.x, event.y)

    def on_canvas_leave(self, event):
        self.res_img_canvas.delete("cursor")

    def update_cursor(self, cx, cy):
        self.res_img_canvas.delete("cursor")
        if not self.current_mask: return
        r = self.brush_size.get() / 2.0
        color = "#ff4444" if self.ai_tool_mode.get() == "erase" else "#44ff44"
        self.res_img_canvas.create_oval(cx-r, cy-r, cx+r, cy+r, outline=color, width=2, tags="cursor")

    # ==========================================
    # UPSCALER LOGIC
    # ==========================================
    def upload_upscale_image(self):
        self.up_status_var.set("Opening file picker...")
        self.root.update_idletasks()
        file_path = filedialog.askopenfilename(parent=self.root, title="Select an Image", filetypes=[("Image Files", "*.png;*.jpg;*.jpeg;*.webp")])
        if file_path:
            self.upscale_input_path = file_path
            self.up_status_var.set(f"Selected: {os.path.basename(file_path)}")
            self.upscale_result_image = None
            self.enable_upscale_controls()
            
            try:
                img = Image.open(file_path).convert("RGBA")
                self.upscale_original_pil_image = img.copy()
                img.thumbnail((300, 300))
                photo = ImageTk.PhotoImage(img)
                self.up_res_img_label.config(image=photo)
                self.up_res_img_label.image = photo
            except Exception as e:
                self.up_status_var.set("Error loading image.")
        else:
            self.up_status_var.set("Ready.")

    def process_upscale(self, scale):
        if not self.upscale_original_pil_image: return
        self.disable_upscale_controls()
        import threading
        threading.Thread(target=self._run_upscale, args=(scale,), daemon=True).start()

    def _run_upscale(self, scale):
        try:
            def update_status(msg):
                self.root.after(0, lambda: self.up_status_var.set(msg))
            
            from .upscaler import upscale_image
            upscaled = upscale_image(self.upscale_original_pil_image, scale, progress_callback=update_status)
            self.root.after(0, self._on_upscale_success, upscaled)
        except Exception as e:
            self.root.after(0, self._on_upscale_error, str(e))

    def _on_upscale_success(self, upscaled):
        self.upscale_result_image = upscaled
        display_img = upscaled.copy()
        display_img.thumbnail((300, 300))
        
        bg = Image.new("RGB", display_img.size, (42, 42, 42))
        try:
            bg.paste(display_img, mask=display_img.split()[3])
        except IndexError:
            bg = display_img
            
        photo = ImageTk.PhotoImage(bg)
        self.up_res_img_label.config(image=photo)
        self.up_res_img_label.image = photo
        
        self.up_status_var.set(f"Upscaling complete! ({upscaled.width}x{upscaled.height})")
        self.enable_upscale_controls(is_success=True)
        self.flash_status(self.up_status_label)

    def _on_upscale_error(self, err_msg):
        self.up_status_var.set("Error upscaling image.")
        self.enable_upscale_controls(is_success=False)
        from .gui import CustomAlert
        CustomAlert(self.root, "Upscale Error", f"An error occurred during upscaling:\n{err_msg}", self.bg_color, self.fg_color, "#f38ba8")

    def save_upscale_image(self):
        if not self.upscale_result_image: return
        
        name_no_ext = os.path.splitext(os.path.basename(self.upscale_input_path))[0]
        suggested_name = f"{name_no_ext}_upscaled.png"
        
        save_path = filedialog.asksaveasfilename(
            parent=self.root,
            title="Save Upscaled Image",
            initialdir=self.downloads_dir,
            initialfile=suggested_name,
            defaultextension=".png",
            filetypes=[("PNG Files", "*.png")]
        )
        if save_path:
            try:
                self.upscale_result_image.save(save_path, "PNG")
                self.up_status_var.set(f"Saved to: {save_path}")
                from .gui import CustomAlert
                CustomAlert(self.root, "Saved", "Image saved successfully!", self.bg_color, self.fg_color, self.accent_color)
            except Exception as e:
                self.up_status_var.set("Error saving image.")

    # ==========================================
    # UTILITY METHODS
    # ==========================================
    def disable_ai_controls(self):
        self.process_btn.config(state=tk.DISABLED)
        self.upload_btn.config(state=tk.DISABLED)
        self.save_btn.config(state=tk.DISABLED)
        if hasattr(self, 'reset_edits_btn'):
            self.reset_edits_btn.config(state=tk.DISABLED)
        if hasattr(self, 'ai_progress_bar'):
            self.ai_progress_bar.pack(side=tk.LEFT, padx=(10, 0))
            self.ai_progress_bar.start(15)

    def enable_ai_controls(self, is_success=False):
        self.upload_btn.config(state=tk.NORMAL)
        if hasattr(self, 'ai_progress_bar'):
            self.ai_progress_bar.stop()
            self.ai_progress_bar.pack_forget()
        
        if is_success or self.ai_result_image:
            self.process_btn.config(state=tk.NORMAL)
            self.save_btn.config(state=tk.NORMAL)
            if hasattr(self, 'reset_edits_btn') and self.base_ai_mask:
                self.reset_edits_btn.config(state=tk.NORMAL)
        elif self.ai_input_path:
            self.process_btn.config(state=tk.NORMAL)

    def disable_upscale_controls(self):
        self.up_upload_btn.config(state=tk.DISABLED)
        self.up_save_btn.config(state=tk.DISABLED)
        self.upscale_2x_btn.config(state=tk.DISABLED)
        self.upscale_4x_btn.config(state=tk.DISABLED)
        if hasattr(self, 'up_progress_bar'):
            self.up_progress_bar.pack(side=tk.LEFT, padx=(10, 0))
            self.up_progress_bar.start(15)

    def enable_upscale_controls(self, is_success=False):
        self.up_upload_btn.config(state=tk.NORMAL)
        if hasattr(self, 'up_progress_bar'):
            self.up_progress_bar.stop()
            self.up_progress_bar.pack_forget()
        
        if is_success or self.upscale_result_image:
            self.up_save_btn.config(state=tk.NORMAL)
            self.upscale_2x_btn.config(state=tk.NORMAL)
            self.upscale_4x_btn.config(state=tk.NORMAL)
        elif self.upscale_input_path:
            self.upscale_2x_btn.config(state=tk.NORMAL)
            self.upscale_4x_btn.config(state=tk.NORMAL)

    def flash_status(self, label_widget, color="#a6e3a1", duration=3000):
        if hasattr(self, 'root') and label_widget and label_widget.winfo_exists():
            label_widget.config(fg=color)
            self.root.after(duration, lambda: label_widget.config(fg=self.fg_color) if label_widget.winfo_exists() else None)

    def on_closing(self):
        try:
            if hasattr(self, 'downloader') and self.downloader:
                self.downloader.cancel()
        except Exception:
            pass
        import os
        os._exit(0)
