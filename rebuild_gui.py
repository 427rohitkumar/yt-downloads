import os

with open("app/gui.py", "r", encoding="utf-8") as file:
    lines = file.readlines()

start_idx = next(i for i, l in enumerate(lines) if "def build_ai_ui(self, parent):" in l)
end_idx = next(i for i, l in enumerate(lines) if "def on_closing(self):" in l)

new_code = r"""    def build_ai_ui(self, parent):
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
        from tkinter import ttk
        self.brush_slider = ttk.Scale(brush_frame, from_=5, to=100, variable=self.brush_size, orient=tk.HORIZONTAL, length=80)
        self.brush_slider.pack(side=tk.LEFT)
        
        # Reset Button
        self.reset_edits_btn = tk.Button(toolbar_container, text="RESET EDITS", command=self.reset_ai_mask, bg="#553a3a", fg="white", bd=0, font=('Segoe UI', 9, 'bold'), cursor="hand2", state=tk.DISABLED, width=12)
        self.reset_edits_btn.pack(side=tk.RIGHT, ipady=2)
        
        # Image Preview Area
        preview_container = tk.Frame(main_frame, bg=self.bg_color)
        preview_container.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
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
        
        # Actions Area
        action_frame = tk.Frame(main_frame, bg=self.bg_color)
        action_frame.pack(fill=tk.X)
        
        self.upload_btn = tk.Button(action_frame, text="UPLOAD IMAGE", command=self.upload_ai_image, bg="#3a3a3a", fg="white", bd=0, font=('Segoe UI', 10, 'bold'), cursor="hand2")
        self.upload_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5), ipady=5)
        
        self.process_btn = tk.Button(action_frame, text="REMOVE BACKGROUND", command=self.process_ai_image, bg=self.accent_color, fg="white", bd=0, font=('Segoe UI', 10, 'bold'), cursor="hand2", state=tk.DISABLED)
        self.process_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5, ipady=5)
        
        self.save_btn = tk.Button(action_frame, text="SAVE AS PNG", command=self.save_ai_image, bg="#3a3a3a", fg="white", bd=0, font=('Segoe UI', 10, 'bold'), cursor="hand2", state=tk.DISABLED)
        self.save_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0), ipady=5)
        
        # Status
        status_frame = tk.Frame(main_frame, bg=self.entry_bg)
        status_frame.pack(fill=tk.X, pady=(20, 0), ipadx=10, ipady=5)
        self.ai_status_var = tk.StringVar(value="Ready.")
        self.ai_status_label = tk.Label(status_frame, textvariable=self.ai_status_var, bg=self.entry_bg, fg=self.fg_color, font=('Segoe UI', 9, 'italic'))
        self.ai_status_label.pack(side=tk.LEFT)
        
        self.ai_progress_bar = ttk.Progressbar(status_frame, mode='indeterminate', length=150)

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
        
        # Preview Container
        preview_container = tk.Frame(main_frame, bg=self.bg_color)
        preview_container.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        res_frame = tk.Frame(preview_container, bg=self.entry_bg)
        res_frame.pack(fill=tk.BOTH, expand=True)
        tk.Label(res_frame, text="Preview Image", bg=self.entry_bg, fg=self.fg_color, font=('Segoe UI', 10, 'bold')).pack(pady=5)
        
        self.up_res_img_label = tk.Label(res_frame, bg=self.entry_bg, highlightbackground="#444444", highlightthickness=1)
        self.up_res_img_label.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.upscale_input_path = None
        self.upscale_result_image = None
        self.upscale_original_pil_image = None
        
        # Actions Area
        action_frame = tk.Frame(main_frame, bg=self.bg_color)
        action_frame.pack(fill=tk.X)
        
        self.up_upload_btn = tk.Button(action_frame, text="UPLOAD IMAGE", command=self.upload_upscale_image, bg="#3a3a3a", fg="white", bd=0, font=('Segoe UI', 10, 'bold'), cursor="hand2")
        self.up_upload_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5), ipady=5)
        
        self.up_save_btn = tk.Button(action_frame, text="SAVE AS PNG", command=self.save_upscale_image, bg="#3a3a3a", fg="white", bd=0, font=('Segoe UI', 10, 'bold'), cursor="hand2", state=tk.DISABLED)
        self.up_save_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0), ipady=5)
        
        # Status
        status_frame = tk.Frame(main_frame, bg=self.entry_bg)
        status_frame.pack(fill=tk.X, pady=(20, 0), ipadx=10, ipady=5)
        self.up_status_var = tk.StringVar(value="Ready.")
        self.up_status_label = tk.Label(status_frame, textvariable=self.up_status_var, bg=self.entry_bg, fg=self.fg_color, font=('Segoe UI', 9, 'italic'))
        self.up_status_label.pack(side=tk.LEFT)
        
        self.up_progress_bar = ttk.Progressbar(status_frame, mode='indeterminate', length=150)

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
            from .image_processor import process_background_removal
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
"""

final_code = "".join(lines[:start_idx]) + new_code + "\n" + "".join(lines[end_idx:])

with open("app/gui.py", "w", encoding="utf-8") as file:
    file.write(final_code)
