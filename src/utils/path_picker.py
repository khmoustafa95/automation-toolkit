"""
Path picker utility using tkinter file dialogs
Provides interactive file/folder selection instead of typing paths
"""

from pathlib import Path
from tkinter import Tk, filedialog
import sys


def pick_folder(title="Select Folder"):
    """
    Open folder picker dialog
    Returns Path object or None if cancelled
    """
    try:
        # Hide root window
        root = Tk()
        root.withdraw()
        root.attributes('-topmost', True)
        
        folder_path = filedialog.askdirectory(title=title)
        root.destroy()
        
        if folder_path:
            return Path(folder_path)
        return None
    except Exception as e:
        print(f"⚠️  Dialog error: {e}")
        return None


def pick_file(title="Select File", file_types=[("PDF files", "*.pdf"), ("All files", "*.*")]):
    """
    Open file picker dialog
    Returns Path object or None if cancelled
    """
    try:
        # Hide root window
        root = Tk()
        root.withdraw()
        root.attributes('-topmost', True)
        
        file_path = filedialog.askopenfilename(
            title=title,
            filetypes=file_types
        )
        root.destroy()
        
        if file_path:
            return Path(file_path)
        return None
    except Exception as e:
        print(f"⚠️  Dialog error: {e}")
        return None


def get_path_input(prompt="Enter path", allow_picker=True, is_folder=True):
    """
    Get path from user - offers picker dialog or manual input
    
    Args:
        prompt: Display message
        allow_picker: Show picker option (requires tkinter)
        is_folder: True for folder, False for file
    
    Returns:
        Path object or None if cancelled
    """
    if allow_picker:
        print(f"\n{prompt}")
        print("  [1] 📁 Pick from dialog")
        print("  [2] ⌨️  Type path manually")
        choice = input("Choose (1 or 2): ").strip()
        
        if choice == "1":
            title = "Select Folder" if is_folder else "Select File"
            if is_folder:
                return pick_folder(title)
            else:
                return pick_file(title)
    
    # Fallback to manual input
    path_input = input(f"{prompt}: ").strip().strip('"')
    if path_input:
        return Path(path_input)
    return None
