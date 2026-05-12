import re

with open('app/gui.py', 'r', encoding='utf-8') as f:
    code = f.read()

# 1. Imports
code = code.replace("from .utils import format_speed, format_time, ensure_directories_exist",
                    "from .utils import format_speed, format_time, ensure_directories_exist\nfrom .image_processor import process_background_removal")

# 2. Window title and geometry
code = code.replace('self.root.title("Universal Media Downloader")', 'self.root.title("Universal Media Downloader & Creator Suite")')
code = code.replace('self.root.geometry("600x600")', 'self.root.geometry("800x650")')

# 3. Setup styles - add notebook styles
styles_replacement = """        # TProgressbar
        style.configure('Red.Horizontal.TProgressbar', thickness=15, troughcolor=self.entry_bg, background=self.accent_color, bordercolor=self.bg_color, lightcolor=self.accent_color, darkcolor=self.accent_color)
        
        # TNotebook
        style.configure('TNotebook', background=self.bg_color, borderwidth=0)
        style.configure('TNotebook.Tab', background=self.entry_bg, foreground=self.fg_color, padding=[15, 8], font=('Segoe UI', 10, 'bold'))
        style.map('TNotebook.Tab', background=[('selected', self.accent_color)], foreground=[('selected', 'white')])
"""
code = code.replace("        # TProgressbar\n        style.configure('Red.Horizontal.TProgressbar', thickness=15, troughcolor=self.entry_bg, background=self.accent_color, bordercolor=self.bg_color, lightcolor=self.accent_color, darkcolor=self.accent_color)", styles_replacement)

# 4. Build UI - Rename to build_downloader_ui and create new build_ui
build_ui_original = """    def build_ui(self):
        # Main Frame with padding
        main_frame = ttk.Frame(self.root, padding="30 20 30 20")
        main_frame.pack(fill=tk.BOTH, expand=True)"""

build_ui_new = """    def build_ui(self):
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
        main_frame.pack(fill=tk.BOTH, expand=True)"""

code = code.replace(build_ui_original, build_ui_new)

# 5. Add AI Methods at the end of the class
ai_methods = """
    # --- AI Tools Section ---
    def build_ai_ui(self, parent):
        main_frame = ttk.Frame(parent, padding="30 20 30 20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        title_label = ttk.Label(main_frame, text="AI Background Removal", style='Title.TLabel')
        title_label.pack(pady=(0, 5))
        
        desc_label = ttk.Label(main_frame, text="Remove background from images locally using AI.", style='Status.TLabel')
        desc_label.pack(pady=(0, 20))
        
        # Image Preview Area
        preview_container = tk.Frame(main_frame, bg=self.bg_color)
        preview_container.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        # Original Image
        orig_frame = tk.Frame(preview_container, bg=self.entry_bg)
        orig_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        tk.Label(orig_frame, text="Original Image", bg=self.entry_bg, fg=self.fg_color, font=('Segoe UI', 10, 'bold')).pack(pady=5)
        
        self.orig_img_label = tk.Label(orig_frame, bg=self.entry_bg)
        self.orig_img_label.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Result Image
        res_frame = tk.Frame(preview_container, bg=self.entry_bg)
        res_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0))
        tk.Label(res_frame, text="Result Image", bg=self.entry_bg, fg=self.fg_color, font=('Segoe UI', 10, 'bold')).pack(pady=5)
        
        self.res_img_label = tk.Label(res_frame, bg=self.entry_bg)
        self.res_img_label.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Buttons Area
        btn_frame = tk.Frame(main_frame, bg=self.bg_color)
        btn_frame.pack(fill=tk.X)
        
        self.upload_btn = tk.Button(btn_frame, text="UPLOAD IMAGE", command=self.upload_ai_image, bg="#3a3a3a", fg="white", bd=0, font=('Segoe UI', 10, 'bold'), cursor="hand2")
        self.upload_btn.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 5), ipady=8)
        self.upload_btn.bind("<Enter>", lambda e: self.upload_btn.config(bg="#555555"))
        self.upload_btn.bind("<Leave>", lambda e: self.upload_btn.config(bg="#3a3a3a"))
        
        self.process_btn = tk.Button(btn_frame, text="REMOVE BACKGROUND", command=self.process_ai_image, bg=self.accent_color, fg="white", bd=0, font=('Segoe UI', 10, 'bold'), cursor="hand2", state=tk.DISABLED)
        self.process_btn.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5, ipady=8)
        
        self.save_btn = tk.Button(btn_frame, text="SAVE AS PNG", command=self.save_ai_image, bg="#3a3a3a", fg="white", bd=0, font=('Segoe UI', 10, 'bold'), cursor="hand2", state=tk.DISABLED)
        self.save_btn.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(5, 0), ipady=8)
        
        # AI Status Label
        self.ai_status_var = tk.StringVar(value="Ready. Select an image to begin.")
        self.ai_status_label = ttk.Label(main_frame, textvariable=self.ai_status_var, style='Status.TLabel', justify=tk.CENTER)
        self.ai_status_label.pack(pady=(15, 0))
        
        self.ai_input_path = None
        self.ai_result_image = None
        
    def upload_ai_image(self):
        file_path = filedialog.askopenfilename(title="Select an Image", filetypes=[("Image Files", "*.png;*.jpg;*.jpeg;*.webp")])
        if file_path:
            self.ai_input_path = file_path
            self.ai_status_var.set(f"Selected: {os.path.basename(file_path)}")
            self.process_btn.config(state=tk.NORMAL)
            self.save_btn.config(state=tk.DISABLED)
            self.ai_result_image = None
            self.res_img_label.config(image='')
            
            # Display original
            try:
                img = Image.open(file_path)
                img.thumbnail((300, 300))
                photo = ImageTk.PhotoImage(img)
                self.orig_img_label.config(image=photo)
                self.orig_img_label.image = photo
            except Exception as e:
                self.ai_status_var.set("Error loading image.")
                
    def process_ai_image(self):
        if not self.ai_input_path: return
        self.process_btn.config(state=tk.DISABLED)
        self.upload_btn.config(state=tk.DISABLED)
        self.save_btn.config(state=tk.DISABLED)
        self.ai_status_var.set("Processing image... If this is the first time, downloading AI model (~170MB). Please wait.")
        threading.Thread(target=self._run_bg_removal, daemon=True).start()
        
    def _run_bg_removal(self):
        try:
            result_img = process_background_removal(self.ai_input_path)
            self.root.after(0, self._on_bg_removal_success, result_img)
        except Exception as e:
            self.root.after(0, self._on_bg_removal_error, str(e))
            
    def _on_bg_removal_success(self, result_img):
        self.ai_result_image = result_img
        
        # Display result
        display_img = result_img.copy()
        display_img.thumbnail((300, 300))
        
        # Add a checkerboard or light background for transparent PNG preview?
        # A simple approach: composite over a dark background for preview visibility
        bg = Image.new("RGB", display_img.size, (42, 42, 42))
        try:
            bg.paste(display_img, mask=display_img.split()[3]) # Use alpha channel as mask
        except IndexError:
            bg = display_img # In case there's no alpha
            
        photo = ImageTk.PhotoImage(bg)
        self.res_img_label.config(image=photo)
        self.res_img_label.image = photo
        
        self.ai_status_var.set("Background removed successfully!")
        self.process_btn.config(state=tk.NORMAL)
        self.upload_btn.config(state=tk.NORMAL)
        self.save_btn.config(state=tk.NORMAL)
        
    def _on_bg_removal_error(self, err_msg):
        self.ai_status_var.set("Error processing image.")
        CustomAlert(self.root, "Processing Error", f"An error occurred during background removal:\\n{err_msg}", self.bg_color, self.fg_color, "#f38ba8")
        self.process_btn.config(state=tk.NORMAL)
        self.upload_btn.config(state=tk.NORMAL)

    def save_ai_image(self):
        if not self.ai_result_image: return
        
        # Suggest filename
        base_name = os.path.basename(self.ai_input_path)
        name_no_ext = os.path.splitext(base_name)[0]
        suggested_name = f"{name_no_ext}_nobg.png"
        
        save_path = filedialog.asksaveasfilename(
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
                CustomAlert(self.root, "Saved", "Image saved successfully!", self.bg_color, self.fg_color, self.accent_color)
            except Exception as e:
                self.ai_status_var.set("Error saving image.")
                CustomAlert(self.root, "Save Error", f"Could not save image:\\n{str(e)}", self.bg_color, self.fg_color, "#f38ba8")

"""

# Insert ai_methods before on_closing
code = code.replace("    def on_closing(self):", ai_methods + "\n    def on_closing(self):")

with open('app/gui.py', 'w', encoding='utf-8') as f:
    f.write(code)
