"""
PDF Renaming Automation
Renames PDFs in a folder based on pattern
"""

from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.logger import setup_logger
from utils.path_picker import get_path_input

logger = setup_logger()


def run():
    """Rename PDFs in a folder"""
    print("\n" + "="*50)
    print("📝 PDF BATCH RENAMING TOOL")
    print("="*50 + "\n")
    
    # Get folder path
    folder_path = get_path_input("📂 Select folder with PDFs", allow_picker=True, is_folder=True)
    
    if not folder_path:
        print("❌ No folder selected!\n")
        return
    
    if not folder_path.exists():
        print("❌ Folder not found!")
        logger.warning(f"Folder not found: {folder_path}")
        return
    
    if not folder_path.is_dir():
        print("❌ Path is not a folder!")
        return
    
    # Find PDF files
    pdf_files = list(folder_path.glob("*.pdf"))
    
    if not pdf_files:
        print("⚠️  No PDF files found in this folder!\n")
        return
    
    # Display found files
    print(f"\n📄 Found {len(pdf_files)} PDF file(s):")
    for idx, pdf in enumerate(pdf_files[:5], 1):  # Show first 5
        print(f"   {idx}. {pdf.name}")
    if len(pdf_files) > 5:
        print(f"   ... and {len(pdf_files) - 5} more")
    
    # Get naming pattern
    print("\n" + "-"*50)
    prefix = input("✏️  Enter prefix for files (e.g., 'Report'): ").strip()
    
    if not prefix:
        prefix = "renamed"
    
    # Confirm
    print(f"\n📝 Files will be renamed as: {prefix}_001.pdf, {prefix}_002.pdf, ...")
    confirm = input("Proceed? (y/n): ").strip().lower()
    
    if confirm != 'y':
        print("❌ Operation cancelled.\n")
        return
    
    # Rename files
    print("\n🔄 Renaming files...\n")
    renamed_count = 0
    
    for idx, pdf in enumerate(pdf_files, 1):
        new_name = f"{prefix}_{idx:03d}.pdf"
        new_path = pdf.parent / new_name
        
        # Handle duplicates
        counter = 1
        while new_path.exists():
            new_name = f"{prefix}_{idx:03d}_v{counter}.pdf"
            new_path = pdf.parent / new_name
            counter += 1
        
        try:
            pdf.rename(new_path)
            print(f"  ✅ {pdf.name} → {new_name}")
            renamed_count += 1
        except Exception as e:
            print(f"  ❌ Failed: {pdf.name} ({e})")
            logger.error(f"Rename failed for {pdf.name}: {e}")
    
    print(f"\n🎉 Successfully renamed {renamed_count}/{len(pdf_files)} files!\n")
    logger.info(f"PDF Rename: {renamed_count}/{len(pdf_files)} files processed in {folder}")


if __name__ == "__main__":
    run()