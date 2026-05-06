import os
import sys
import tkinter as tk
from app.gui import AppUI

def main():
    # Setup base directory (where main.py is located or extracted)
    if getattr(sys, 'frozen', False):
        base_dir = sys._MEIPASS
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Initialize Tkinter
    root = tk.Tk()
    
    # Application UI
    app = AppUI(root, base_dir)
    
    # Start main loop
    root.mainloop()

if __name__ == "__main__":
    main()
