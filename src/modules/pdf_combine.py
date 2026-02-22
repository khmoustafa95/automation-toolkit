"""
PDF Combining Automation
Merges multiple PDFs into one
"""

from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.logger import setup_logger
from utils.path_picker import get_path_input

logger = setup_logger()

# Check if PyPDF2 is available
try:
    from PyPDF2 import PdfMerger
    PYPDF_AVAILABLE = True
except ImportError:
    PYPDF_AVAILABLE = False


def run():
    """Combine multiple PDFs into one"""
    print("\n" + "="*50)
    print("📚 PDF COMBINING TOOL")
    print("="*50 + "\n")
    
    if not PYPDF_AVAILABLE:
        print("❌ PyPDF2 is not installed!")
        print("💡 Install it with: pip install pypdf2\n")
        return
    
    # Get folder path
    folder_path = get_path_input("📂 Select folder with PDFs", allow_picker=True, is_folder=True)
    
    if not folder_path:
        print("❌ No folder selected!\n")
        return
    
    if not folder_path.is_dir():
        print("❌ Invalid folder path!\n")
        return
    
    # Find PDF files
    pdf_files = sorted(folder_path.glob("*.pdf"))
    
    if len(pdf_files) < 2:
        print("⚠️  Need at least 2 PDF files to combine!\n")
        return
    
    # Display files
    print(f"\n📄 Found {len(pdf_files)} PDF file(s):")
    for idx, pdf in enumerate(pdf_files, 1):
        print(f"   {idx}. {pdf.name}")
    
    # Get output name
    print("\n" + "-"*50)
    output_name = input("💾 Enter output filename (without .pdf): ").strip()
    
    if not output_name:
        output_name = "combined"
    
    output_path = folder_path / f"{output_name}.pdf"
    
    # Check if output exists
    if output_path.exists():
        overwrite = input(f"⚠️  '{output_name}.pdf' exists. Overwrite? (y/n): ").strip().lower()
        if overwrite != 'y':
            print("❌ Operation cancelled.\n")
            return
    
    # Combine PDFs
    print("\n🔄 Combining PDFs...\n")
    
    try:
        merger = PdfMerger()
        
        for pdf in pdf_files:
            print(f"  📄 Adding: {pdf.name}")
            merger.append(str(pdf))
        
        merger.write(str(output_path))
        merger.close()
        
        print(f"\n✅ Successfully combined {len(pdf_files)} PDFs!")
        print(f"📁 Output: {output_path}\n")
        logger.info(f"Combined {len(pdf_files)} PDFs into {output_path}")
        
    except Exception as e:
        print(f"\n❌ Error: {e}\n")
        logger.error(f"PDF combine failed: {e}")


if __name__ == "__main__":
    run()