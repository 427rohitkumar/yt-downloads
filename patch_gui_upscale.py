import re

with open('app/gui.py', 'r', encoding='utf-8') as f:
    code = f.read()

# 1. Add upscale buttons
upscale_ui = """        self.reset_edits_btn.bind("<Leave>", lambda e: self.reset_edits_btn.config(bg="#3a3a3a"))
        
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
        self.upscale_4x_btn.bind("<Leave>", lambda e: self.upscale_4x_btn.config(bg="#3a3a3a"))
"""
code = code.replace("""        self.reset_edits_btn.bind("<Leave>", lambda e: self.reset_edits_btn.config(bg="#3a3a3a"))""", upscale_ui)

# 2. Enable upscale buttons on upload
upload_btn_enable = """            if hasattr(self, 'reset_edits_btn'):
                self.reset_edits_btn.config(state=tk.DISABLED)
            if hasattr(self, 'upscale_2x_btn'):
                self.upscale_2x_btn.config(state=tk.NORMAL)
                self.upscale_4x_btn.config(state=tk.NORMAL)"""
code = code.replace("""            if hasattr(self, 'reset_edits_btn'):
                self.reset_edits_btn.config(state=tk.DISABLED)""", upload_btn_enable)

# 3. Disable during processing background
process_disable = """        self.process_btn.config(state=tk.DISABLED)
        self.upload_btn.config(state=tk.DISABLED)
        self.save_btn.config(state=tk.DISABLED)
        if hasattr(self, 'upscale_2x_btn'):
            self.upscale_2x_btn.config(state=tk.DISABLED)
            self.upscale_4x_btn.config(state=tk.DISABLED)"""
code = code.replace("""        self.process_btn.config(state=tk.DISABLED)
        self.upload_btn.config(state=tk.DISABLED)
        self.save_btn.config(state=tk.DISABLED)""", process_disable, 1)

# 4. Enable during success background
process_enable = """        self.process_btn.config(state=tk.NORMAL)
        self.upload_btn.config(state=tk.NORMAL)
        self.save_btn.config(state=tk.NORMAL)
        if hasattr(self, 'upscale_2x_btn'):
            self.upscale_2x_btn.config(state=tk.NORMAL)
            self.upscale_4x_btn.config(state=tk.NORMAL)"""
code = code.replace("""        self.process_btn.config(state=tk.NORMAL)
        self.upload_btn.config(state=tk.NORMAL)
        self.save_btn.config(state=tk.NORMAL)""", process_enable)

# 5. Add Upscale Logic
upscale_logic = """
    def process_upscale(self, scale):
        if not self.original_pil_image: return
        
        self.process_btn.config(state=tk.DISABLED)
        self.upload_btn.config(state=tk.DISABLED)
        self.save_btn.config(state=tk.DISABLED)
        self.upscale_2x_btn.config(state=tk.DISABLED)
        self.upscale_4x_btn.config(state=tk.DISABLED)
        
        import threading
        threading.Thread(target=self._run_upscale, args=(scale,), daemon=True).start()

    def _run_upscale(self, scale):
        try:
            def update_status(msg):
                self.root.after(0, lambda: self.ai_status_var.set(msg))
            
            from .upscaler import upscale_image
            upscaled_orig = upscale_image(self.original_pil_image, scale, progress_callback=update_status)
            
            upscaled_current_mask = None
            upscaled_base_mask = None
            if self.current_mask:
                from PIL import Image
                new_size = upscaled_orig.size
                upscaled_current_mask = self.current_mask.resize(new_size, Image.Resampling.LANCZOS)
                upscaled_base_mask = self.base_ai_mask.resize(new_size, Image.Resampling.LANCZOS)
                
            self.root.after(0, self._on_upscale_success, upscaled_orig, upscaled_current_mask, upscaled_base_mask)
        except Exception as e:
            self.root.after(0, self._on_bg_removal_error, str(e))
            
    def _on_upscale_success(self, upscaled_orig, upscaled_current_mask, upscaled_base_mask):
        self.original_pil_image = upscaled_orig
        
        if upscaled_current_mask:
            self.current_mask = upscaled_current_mask
            self.base_ai_mask = upscaled_base_mask
        
        self.update_canvas_display()
        
        self.ai_status_var.set(f"Upscaling complete! Resolution is now {upscaled_orig.width}x{upscaled_orig.height}.")
        self.process_btn.config(state=tk.NORMAL)
        self.upload_btn.config(state=tk.NORMAL)
        self.save_btn.config(state=tk.NORMAL)
        self.upscale_2x_btn.config(state=tk.NORMAL)
        self.upscale_4x_btn.config(state=tk.NORMAL)
"""
code = code.replace("    def _on_bg_removal_error(self, err_msg):", upscale_logic + "\n    def _on_bg_removal_error(self, err_msg):")

with open('app/gui.py', 'w', encoding='utf-8') as f:
    f.write(code)
