#!/usr/bin/env python3
import sys
import os
import importlib  # مضاف للتحميل الديناميكي
from pathlib import Path
from utils.logger import setup_logger

# إضافة مسار src لضمان عمل الاستيرادات بشكل صحيح
BASE_DIR = Path(__file__).parent
sys.path.insert(0, str(BASE_DIR))

logger = setup_logger()

# تعريف القائمة في مكان منفصل لتسهيل التعديل مستقبلاً
MENU_OPTIONS = {
    "1": ("📝 Rename PDFs", "modules.pdf_rename"),
    "2": ("📚 Combine PDFs", "modules.pdf_combine"),
    "3": ("✂️  Extract Pages", "modules.pdf_extract_pages"),
    "4": ("📋 Batch Extract", "modules.pdf_extract_batch"),
    "5": ("🔄 Rotate Pages", "modules.pdf_rotate"),
    "6": ("📌 Split PDFs", "modules.pdf_split"),
    "SEP1": (None, None),
    "7": ("📄 Smart Organizer", "modules.file_organizer"),
    "8": ("📊 Folder Analysis", "modules.folder_analyzer"),
    "9": ("📁 Folder Creator", "modules.folder_creator"),
    "10": ("📝 File Renamer", "modules.file_renamer"),
    "11": ("🧠 Arabic Name Similarity", "modules.arabic_name_matcher"),
    "SEP2": (None, None),
    "0": ("🚪 Exit", None)
}

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def display_menu():
    print(f"\n{'='*60}\n🤖  NGO AUTOMATION TOOLKIT\n{'='*60}")
    for key, (name, _) in MENU_OPTIONS.items():
        if key.startswith("SEP"):
            print()
        else:
            print(f"  [{key}] {name}")
    print("="*60)

def run_module(module_path):
    """تحميل السكربت وتشغيله ديناميكياً عند الطلب"""
    try:
        # تحميل الموديول فقط عند اختياره
        module = importlib.import_module(module_path)
        if hasattr(module, 'run'):
            module.run()
        else:
            logger.error(f"❌ Module {module_path} has no run() function")
    except ImportError as e:
        logger.error(f"❌ Failed to load {module_path}: {e}")
        print(f"❌ Error: Could not load the tool. {e}")

def main():
    logger.info("🚀 Application started")
    print("\n👋 Welcome to NGO Automation Toolkit!")
    print("  [G] Launch graphical UI  |  [Enter] Console menu")
    choice = input("Choice: ").strip().lower()
    if choice == "g":
        from gui.app import main as gui_main
        gui_main()
        return
    print()
    
    while True:
        clear_screen()
        display_menu()
        choice = input("\n👉 Select option: ").strip()
        
        if choice == "0":
            print("\n✅ Goodbye! Have a productive day!")
            logger.info("Application closed")
            break
            
        if choice in MENU_OPTIONS and MENU_OPTIONS[choice][1]:
            name, mod_path = MENU_OPTIONS[choice]
            try:
                clear_screen()
                run_module(mod_path)
                logger.info(f"✅ Executed: {name}")
            except KeyboardInterrupt:
                print("\n⚠️  Operation cancelled.")
            except Exception as e:
                logger.exception(f"💥 Critical error in {name}") # تسجيل الخطأ كاملاً للـ Debugging
                print(f"\n❌ Unexpected error: {e}")
            
            input("\nPress Enter to return to menu...")
        else:
            if choice != "0":
                print("\n⚠️  Invalid option!")
                input("Press Enter to continue...")

if __name__ == "__main__":
    main()