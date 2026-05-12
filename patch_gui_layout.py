import re

with open('app/gui.py', 'r', encoding='utf-8') as f:
    code = f.read()

# Fix layout for BG Removal UI
bg_ui_old = """        # Image Preview Area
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
        
        self.ai_progress_bar = ttk.Progressbar(status_frame, mode='indeterminate', length=150)"""

bg_ui_new = """        # Status Area (Packed at bottom first to ensure visibility)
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
        self.ai_result_image = None"""

code = code.replace(bg_ui_old, bg_ui_new)

# Fix layout for Upscale UI
up_ui_old = """        # Preview Container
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
        
        self.up_progress_bar = ttk.Progressbar(status_frame, mode='indeterminate', length=150)"""

up_ui_new = """        # Status Area (Packed BOTTOM first)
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
        self.upscale_original_pil_image = None"""

code = code.replace(up_ui_old, up_ui_new)

with open('app/gui.py', 'w', encoding='utf-8') as f:
    f.write(code)
