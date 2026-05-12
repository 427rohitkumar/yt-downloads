import re

with open('app/gui.py', 'r', encoding='utf-8') as f:
    code = f.read()

# 1. Imports
code = code.replace("from PIL import Image, ImageTk", "from PIL import Image, ImageTk, ImageDraw")

# 2. Add tools_frame before preview_container
tools_ui = """        # AI Tool Controls Frame
        tools_frame = tk.Frame(main_frame, bg=self.bg_color)
        tools_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.ai_tool_mode = tk.StringVar(value="erase")
        
        tk.Label(tools_frame, text="Brush Tool:", bg=self.bg_color, fg=self.fg_color, font=('Segoe UI', 10, 'bold')).pack(side=tk.LEFT, padx=(0, 10))
        
        tk.Radiobutton(tools_frame, text="Erase", variable=self.ai_tool_mode, value="erase", bg=self.bg_color, fg=self.fg_color, selectcolor=self.entry_bg, activebackground=self.bg_color, activeforeground=self.accent_color).pack(side=tk.LEFT)
        tk.Radiobutton(tools_frame, text="Restore", variable=self.ai_tool_mode, value="restore", bg=self.bg_color, fg=self.fg_color, selectcolor=self.entry_bg, activebackground=self.bg_color, activeforeground=self.accent_color).pack(side=tk.LEFT, padx=(0, 15))
        
        tk.Label(tools_frame, text="Size:", bg=self.bg_color, fg=self.fg_color, font=('Segoe UI', 10, 'bold')).pack(side=tk.LEFT, padx=(0, 5))
        self.brush_size = tk.IntVar(value=20)
        
        from tkinter import ttk
        self.brush_slider = ttk.Scale(tools_frame, from_=5, to=100, variable=self.brush_size, orient=tk.HORIZONTAL, length=100)
        self.brush_slider.pack(side=tk.LEFT)
        
        self.reset_edits_btn = tk.Button(tools_frame, text="RESET EDITS", command=self.reset_ai_mask, bg="#3a3a3a", fg="white", bd=0, font=('Segoe UI', 9, 'bold'), cursor="hand2", state=tk.DISABLED)
        self.reset_edits_btn.pack(side=tk.RIGHT, ipadx=10, ipady=3)
        self.reset_edits_btn.bind("<Enter>", lambda e: self.reset_edits_btn.config(bg="#555555") if str(self.reset_edits_btn['state']) == tk.NORMAL else None)
        self.reset_edits_btn.bind("<Leave>", lambda e: self.reset_edits_btn.config(bg="#3a3a3a"))
        
        # Image Preview Area"""

code = code.replace("# Image Preview Area", tools_ui)

# 3. Replace res_img_label with res_img_canvas
res_frame_orig = """        # Result Image
        res_frame = tk.Frame(preview_container, bg=self.entry_bg)
        res_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0))
        tk.Label(res_frame, text="Result Image", bg=self.entry_bg, fg=self.fg_color, font=('Segoe UI', 10, 'bold')).pack(pady=5)
        
        self.res_img_label = tk.Label(res_frame, bg=self.entry_bg)
        self.res_img_label.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)"""

res_frame_new = """        # Result Image
        res_frame = tk.Frame(preview_container, bg=self.entry_bg)
        res_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0))
        tk.Label(res_frame, text="Result Image (Draw to Edit)", bg=self.entry_bg, fg=self.fg_color, font=('Segoe UI', 10, 'bold')).pack(pady=5)
        
        self.res_img_canvas = tk.Canvas(res_frame, bg=self.entry_bg, bd=0, highlightthickness=0, width=300, height=300, cursor="crosshair")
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
        self.last_draw_pos = None"""

code = code.replace(res_frame_orig, res_frame_new)

# 4. Update upload_ai_image reset logic
upload_orig = """            self.ai_result_image = None
            self.res_img_label.config(image='')
            
            # Display original
            try:
                img = Image.open(file_path)
                img.thumbnail((300, 300))"""

upload_new = """            self.ai_result_image = None
            self.original_pil_image = None
            self.base_ai_mask = None
            self.current_mask = None
            self.res_img_canvas.delete("all")
            if hasattr(self, 'reset_edits_btn'):
                self.reset_edits_btn.config(state=tk.DISABLED)
            
            # Display original
            try:
                img = Image.open(file_path).convert("RGB")
                self.original_pil_image = img.copy()
                img.thumbnail((300, 300))"""

code = code.replace(upload_orig, upload_new)

# 5. Update _on_bg_removal_success
success_orig = """    def _on_bg_removal_success(self, result_img):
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
        self.save_btn.config(state=tk.NORMAL)"""

success_new = """    def _on_bg_removal_success(self, result_img):
        self.ai_result_image = result_img
        if len(result_img.split()) == 4:
            self.base_ai_mask = result_img.split()[3].copy()
        else:
            self.base_ai_mask = Image.new("L", result_img.size, 255)
            
        self.current_mask = self.base_ai_mask.copy()
        
        self.update_canvas_display()
        
        self.ai_status_var.set("Background removed successfully!")
        self.process_btn.config(state=tk.NORMAL)
        self.upload_btn.config(state=tk.NORMAL)
        self.save_btn.config(state=tk.NORMAL)
        if hasattr(self, 'reset_edits_btn'):
            self.reset_edits_btn.config(state=tk.NORMAL)"""

code = code.replace(success_orig, success_new)

# 6. Add drawing methods
drawing_methods = """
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
"""

# Insert before save_ai_image
code = code.replace("    def save_ai_image(self):", drawing_methods + "\n    def save_ai_image(self):")

with open('app/gui.py', 'w', encoding='utf-8') as f:
    f.write(code)
