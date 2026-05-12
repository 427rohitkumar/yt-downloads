import re

with open('app/gui.py', 'r', encoding='utf-8') as f:
    code = f.read()

# 1. Replace the tools_frame and upscale_frame creation with a unified toolbar
old_tools_ui = """        # AI Tool Controls Frame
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
        
        # Add Upscale Frame
        upscale_frame = tk.Frame(main_frame, bg=self.bg_color)
        upscale_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(upscale_frame, text="AI Upscaler:", bg=self.bg_color, fg=self.fg_color, font=('Segoe UI', 10, 'bold')).pack(side=tk.LEFT, padx=(0, 10))
        
        self.upscale_2x_btn = tk.Button(upscale_frame, text="2x (HD)", command=lambda: self.process_upscale(2), bg="#3a3a3a", fg="white", bd=0, font=('Segoe UI', 9, 'bold'), cursor="hand2", state=tk.DISABLED)
        self.upscale_2x_btn.pack(side=tk.LEFT, ipadx=10, ipady=3, padx=(0, 5))
        self.upscale_2x_btn.bind("<Enter>", lambda e: self.upscale_2x_btn.config(bg="#555555") if str(self.upscale_2x_btn['state']) == tk.NORMAL else None)
        self.upscale_2x_btn.bind("<Leave>", lambda e: self.upscale_2x_btn.config(bg="#3a3a3a"))
        
        self.upscale_4x_btn = tk.Button(upscale_frame, text="4x (Ultra HD)", command=lambda: self.process_upscale(4), bg="#3a3a3a", fg="white", bd=0, font=('Segoe UI', 9, 'bold'), cursor="hand2", state=tk.DISABLED)
        self.upscale_4x_btn.pack(side=tk.LEFT, ipadx=10, ipady=3)
        self.upscale_4x_btn.bind("<Enter>", lambda e: self.upscale_4x_btn.config(bg="#555555") if str(self.upscale_4x_btn['state']) == tk.NORMAL else None)
        self.upscale_4x_btn.bind("<Leave>", lambda e: self.upscale_4x_btn.config(bg="#3a3a3a"))"""

new_tools_ui = """        # Unified Toolbar Frame (Modern SaaS Look)
        toolbar_container = tk.Frame(main_frame, bg=self.entry_bg, highlightbackground="#444444", highlightthickness=1)
        toolbar_container.pack(fill=tk.X, pady=(0, 15), ipadx=10, ipady=5)
        
        self.ai_tool_mode = tk.StringVar(value="erase")
        
        # Left Side: Brush Tools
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
        
        # Right Side: Upscale & Reset
        upscale_frame = tk.Frame(toolbar_container, bg=self.entry_bg)
        upscale_frame.pack(side=tk.RIGHT, fill=tk.Y)
        
        tk.Label(upscale_frame, text="AI Upscale:", bg=self.entry_bg, fg=self.fg_color, font=('Segoe UI', 10, 'bold')).pack(side=tk.LEFT, padx=(15, 10))
        
        self.upscale_2x_btn = tk.Button(upscale_frame, text="2x", command=lambda: self.process_upscale(2), bg="#3a3a3a", fg="white", bd=0, font=('Segoe UI', 9, 'bold'), cursor="hand2", state=tk.DISABLED, width=5)
        self.upscale_2x_btn.pack(side=tk.LEFT, ipady=2, padx=(0, 5))
        self.upscale_2x_btn.bind("<Enter>", lambda e: self.upscale_2x_btn.config(bg="#555555") if str(self.upscale_2x_btn['state']) == tk.NORMAL else None)
        self.upscale_2x_btn.bind("<Leave>", lambda e: self.upscale_2x_btn.config(bg="#3a3a3a"))
        
        self.upscale_4x_btn = tk.Button(upscale_frame, text="4x", command=lambda: self.process_upscale(4), bg="#3a3a3a", fg="white", bd=0, font=('Segoe UI', 9, 'bold'), cursor="hand2", state=tk.DISABLED, width=5)
        self.upscale_4x_btn.pack(side=tk.LEFT, ipady=2, padx=(0, 15))
        self.upscale_4x_btn.bind("<Enter>", lambda e: self.upscale_4x_btn.config(bg="#555555") if str(self.upscale_4x_btn['state']) == tk.NORMAL else None)
        self.upscale_4x_btn.bind("<Leave>", lambda e: self.upscale_4x_btn.config(bg="#3a3a3a"))
        
        self.reset_edits_btn = tk.Button(upscale_frame, text="RESET", command=self.reset_ai_mask, bg="#553a3a", fg="white", bd=0, font=('Segoe UI', 9, 'bold'), cursor="hand2", state=tk.DISABLED, width=8)
        self.reset_edits_btn.pack(side=tk.LEFT, ipady=2)
        self.reset_edits_btn.bind("<Enter>", lambda e: self.reset_edits_btn.config(bg="#774a4a") if str(self.reset_edits_btn['state']) == tk.NORMAL else None)
        self.reset_edits_btn.bind("<Leave>", lambda e: self.reset_edits_btn.config(bg="#553a3a"))"""

code = code.replace(old_tools_ui, new_tools_ui)

# 2. Add border to orig_img_label and res_img_canvas
orig_label_old = """        self.orig_img_label = tk.Label(orig_frame, bg=self.entry_bg)
        self.orig_img_label.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)"""
orig_label_new = """        self.orig_img_label = tk.Label(orig_frame, bg=self.entry_bg, highlightbackground="#444444", highlightthickness=1)
        self.orig_img_label.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)"""
code = code.replace(orig_label_old, orig_label_new)

res_canvas_old = """        self.res_img_canvas = tk.Canvas(res_frame, bg=self.entry_bg, bd=0, highlightthickness=0, width=300, height=300, cursor="crosshair")
        self.res_img_canvas.pack(padx=10, pady=10, expand=True)"""
res_canvas_new = """        self.res_img_canvas = tk.Canvas(res_frame, bg=self.entry_bg, bd=0, highlightbackground="#444444", highlightthickness=1, width=300, height=300, cursor="crosshair")
        self.res_img_canvas.pack(padx=10, pady=10, expand=True)"""
code = code.replace(res_canvas_old, res_canvas_new)

# 3. Add Progress bar to status area
status_old = """        self.ai_status_label = tk.Label(status_frame, textvariable=self.ai_status_var, bg=self.entry_bg, fg=self.fg_color, font=('Segoe UI', 9, 'italic'))
        self.ai_status_label.pack(side=tk.LEFT)"""
status_new = """        self.ai_status_label = tk.Label(status_frame, textvariable=self.ai_status_var, bg=self.entry_bg, fg=self.fg_color, font=('Segoe UI', 9, 'italic'))
        self.ai_status_label.pack(side=tk.LEFT)
        
        self.ai_progress_bar = ttk.Progressbar(status_frame, mode='indeterminate', length=150)"""
code = code.replace(status_old, status_new)

# 4. Add central enable/disable methods and replace inline calls
methods_to_add = """
    def disable_ai_controls(self):
        self.process_btn.config(state=tk.DISABLED)
        self.upload_btn.config(state=tk.DISABLED)
        self.save_btn.config(state=tk.DISABLED)
        if hasattr(self, 'upscale_2x_btn'):
            self.upscale_2x_btn.config(state=tk.DISABLED)
            self.upscale_4x_btn.config(state=tk.DISABLED)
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
            if hasattr(self, 'upscale_2x_btn'):
                self.upscale_2x_btn.config(state=tk.NORMAL)
                self.upscale_4x_btn.config(state=tk.NORMAL)
            if hasattr(self, 'reset_edits_btn') and self.base_ai_mask:
                self.reset_edits_btn.config(state=tk.NORMAL)
        elif self.ai_input_path:
            self.process_btn.config(state=tk.NORMAL)
"""
code = code.replace("    def _on_bg_removal_success(self, result_img):", methods_to_add + "\n    def _on_bg_removal_success(self, result_img):")

# Refactor process_ai_image
process_old = """        self.process_btn.config(state=tk.DISABLED)
        self.upload_btn.config(state=tk.DISABLED)
        self.save_btn.config(state=tk.DISABLED)"""
code = code.replace(process_old, "        self.disable_ai_controls()", 1)

# Refactor process_upscale
process_up_old = """        self.process_btn.config(state=tk.DISABLED)
        self.upload_btn.config(state=tk.DISABLED)
        self.save_btn.config(state=tk.DISABLED)
        self.upscale_2x_btn.config(state=tk.DISABLED)
        self.upscale_4x_btn.config(state=tk.DISABLED)"""
code = code.replace(process_up_old, "        self.disable_ai_controls()")

# Refactor success/error handlers
err_old = """    def _on_bg_removal_error(self, err_msg):
        self.ai_status_var.set("Error processing image.")
        CustomAlert(self.root, "Processing Error", f"An error occurred during background removal:\\n{err_msg}", self.bg_color, self.fg_color, "#f38ba8")
        self.process_btn.config(state=tk.NORMAL)
        self.upload_btn.config(state=tk.NORMAL)"""
err_new = """    def _on_bg_removal_error(self, err_msg):
        self.ai_status_var.set("Error processing image.")
        self.enable_ai_controls(is_success=False)
        CustomAlert(self.root, "Processing Error", f"An error occurred during background removal:\\n{err_msg}", self.bg_color, self.fg_color, "#f38ba8")"""
code = code.replace(err_old, err_new)

suc_old = """        self.ai_status_var.set("Background removed successfully!")
        self.process_btn.config(state=tk.NORMAL)
        self.upload_btn.config(state=tk.NORMAL)
        self.save_btn.config(state=tk.NORMAL)
        if hasattr(self, 'upscale_2x_btn'):
            self.upscale_2x_btn.config(state=tk.NORMAL)
            self.upscale_4x_btn.config(state=tk.NORMAL)
        if hasattr(self, 'reset_edits_btn'):
            self.reset_edits_btn.config(state=tk.NORMAL)
        self.flash_status()"""
suc_new = """        self.ai_status_var.set("Background removed successfully!")
        self.enable_ai_controls(is_success=True)
        self.flash_status()"""
code = code.replace(suc_old, suc_new)

up_suc_old = """        self.ai_status_var.set(f"Upscaling complete! Resolution is now {upscaled_orig.width}x{upscaled_orig.height}.")
        self.process_btn.config(state=tk.NORMAL)
        self.upload_btn.config(state=tk.NORMAL)
        self.save_btn.config(state=tk.NORMAL)
        self.upscale_2x_btn.config(state=tk.NORMAL)
        self.upscale_4x_btn.config(state=tk.NORMAL)
        self.flash_status()"""
up_suc_new = """        self.ai_status_var.set(f"Upscaling complete! Resolution is now {upscaled_orig.width}x{upscaled_orig.height}.")
        self.enable_ai_controls(is_success=True)
        self.flash_status()"""
code = code.replace(up_suc_old, up_suc_new)

with open('app/gui.py', 'w', encoding='utf-8') as f:
    f.write(code)
