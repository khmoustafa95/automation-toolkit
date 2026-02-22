#!/usr/bin/env python3
"""
NGO Automation Toolkit
Main entry point - Interactive menu system
"""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from utils.logger import setup_logger

# Import modules
try:
    from modules import pdf_rename, pdf_combine, pdf_extract_pages, pdf_extract_batch, pdf_rotate, pdf_split, file_organizer, folder_analyzer, folder_creator, file_renamer
except ImportError as e:
    print(f"❌ Error importing modules: {e}")
    print("Make sure you're running from the project root!")
    sys.exit(1)

logger = setup_logger()


def clear_screen():
    """Clear terminal screen"""
    os.system('cls' if os.name == 'nt' else 'clear')


def display_menu():
    """Display main menu and return script options"""
    print("\n" + "="*60)
    print("🤖  NGO AUTOMATION TOOLKIT")
    print("="*60)
    print("\n📂 PDF Operations:")
    
    # Define available scripts (easy to expand!)
    scripts = {
        "1": ("📝 Rename PDFs in batch", pdf_rename.run),
        "2": ("📚 Combine multiple PDFs", pdf_combine.run),
        "3": ("✂️  Extract pages from PDF", pdf_extract_pages.run),
        "4": ("📋 Extract same pages from batch", pdf_extract_batch.run),
        "5": ("🔄 Rotate pages in PDFs", pdf_rotate.run),
        "6": ("📌 Split PDF into multiple files", pdf_split.run),
        "": ("", None),  # Separator
        "7": ("📄 Smart file organizer", file_organizer.run),
        "8": ("📋 Analyze folder statistics", folder_analyzer.run),
        "9": ("📁 Create folders from Excel", folder_creator.run),
        "10": ("📝 Rename files from Excel", file_renamer.run),
        "": ("", None),  # Separator
        "0": ("🚪 Exit", None)
    }
    
    for key, (name, _) in scripts.items():
        if key == "":
            print()  # Empty line
        else:
            print(f"  [{key}] {name}")
    
    print("\n" + "="*60)
    return scripts


def main():
    """Main execution loop"""
    logger.info("🚀 Application started")
    
    print("\n👋 Welcome to NGO Automation Toolkit!")
    input("Press Enter to continue...")
    
    while True:
        clear_screen()
        scripts = display_menu()
        
        choice = input("\n👉 Select option: ").strip()
        
        if choice == "0":
            clear_screen()
            print("\n" + "="*60)
            print("✅ Thank you for using NGO Automation Toolkit!")
            print("💼 Have a productive day!")
            print("="*60 + "\n")
            logger.info("Application closed normally")
            break
        
        if choice in scripts and scripts[choice][1]:
            try:
                clear_screen()
                scripts[choice][1]()  # Execute the script
                logger.info(f"✅ Executed: {scripts[choice][0]}")
            except KeyboardInterrupt:
                print("\n\n⚠️  Operation cancelled.\n")
                logger.info(f"Cancelled: {scripts[choice][0]}")
            except Exception as e:
                logger.error(f"❌ Error in {scripts[choice][0]}: {e}")
                print(f"\n❌ Unexpected error: {e}\n")
            
            input("\nPress Enter to return to menu...")
        else:
            print("\n⚠️  Invalid option!")
            input("Press Enter to continue...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!\n")
        logger.info("Application interrupted by user")