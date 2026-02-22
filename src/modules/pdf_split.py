"""
PDF Splitting Automation
Split PDFs into multiple files by page count
"""

from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.logger import setup_logger
from utils.path_picker import get_path_input

logger = setup_logger()

try:
    from PyPDF2 import PdfReader, PdfWriter
    PYPDF_AVAILABLE = True
except ImportError:
    PYPDF_AVAILABLE = False


def run():
    """Split PDFs into multiple files by page count"""
    print("\n" + "="*50)
    print("✂️  PDF SPLITTING TOOL")
    print("="*50 + "\n")
    
    if not PYPDF_AVAILABLE:
        print("❌ PyPDF2 is not installed!")
        print("💡 Install it with: pip install pypdf2\n")
        return
    
    # Get input folder
    input_path = get_path_input("📂 Select input folder (PDFs)", allow_picker=True, is_folder=True)
    
    if not input_path:
        print("❌ No folder selected!\n")
        return
    
    if not input_path.is_dir():
        print("❌ Invalid folder!\n")
        return
    
    # Get output folder
    output_path = get_path_input("💾 Select output folder", allow_picker=True, is_folder=True)
    
    if not output_path:
        print("❌ No output folder selected!\n")
        return
    
    if not output_path.is_dir():
        print("❌ Invalid output folder!\n")
        return
    
    # Find PDFs
    pdf_files = sorted(input_path.glob("*.pdf"))
    
    if not pdf_files:
        print("⚠️  No PDF files found!\n")
        return
    
    print(f"\n📄 Found {len(pdf_files)} PDF file(s)")
    
    # Get pages per file
    try:
        pages_per_file = int(input("\n🔢 Enter pages per file: ").strip())
        if pages_per_file <= 0:
            print("❌ Pages per file must be > 0!\n")
            return
    except ValueError:
        print("❌ Invalid input! Please enter a number.\n")
        return
    
    # Get output naming pattern
    print("\n" + "-"*50)
    print("📝 Output naming pattern (optional):")
    print("   Placeholder: {number} = file counter, {part} = part number")
    print("   Example: 'MoU {number} part {part}' → MoU 1 part 1.pdf")
    
    naming_pattern = input("Pattern (default 'split_{number}_{part}'): ").strip()
    if not naming_pattern:
        naming_pattern = "split_{number}_{part}"
    
    # Validate pattern
    if "{number}" not in naming_pattern and "{part}" not in naming_pattern:
        print("⚠️  Pattern should contain {number} or {part}, using default\n")
        naming_pattern = "split_{number}_{part}"
    
    # Display summary
    print(f"\n📝 Configuration:")
    print(f"  📂 Input:    {input_path.name}")
    print(f"  💾 Output:   {output_path.name}")
    print(f"  📄 Files:    {len(pdf_files)}")
    print(f"  📋 Pages/file: {pages_per_file}")
    print(f"  📌 Pattern:  {naming_pattern}")
    
    confirm = input("\nProceed? (y/n): ").strip().lower()
    if confirm != 'y':
        print("❌ Operation cancelled.\n")
        return
    
    # Process PDFs
    print("\n🔄 Processing PDFs...\n")
    total_splits = 0
    failed_count = 0
    
    for file_idx, pdf_file in enumerate(pdf_files, 1):
        try:
            with open(pdf_file, 'rb') as file:
                reader = PdfReader(file)
                total_pages = len(reader.pages)
                
                # Calculate number of split files needed
                num_parts = (total_pages + pages_per_file - 1) // pages_per_file
                
                print(f"  📄 {file_idx}/{len(pdf_files)}: {pdf_file.name} ({total_pages} pages)")
                
                # Split into parts
                for part_num in range(num_parts):
                    start_page = part_num * pages_per_file
                    end_page = min((part_num + 1) * pages_per_file, total_pages)
                    
                    # Build output filename
                    output_name = naming_pattern.format(
                        number=file_idx,
                        part=part_num + 1
                    )
                    output_file = output_path / f"{output_name}.pdf"
                    
                    # Write split PDF
                    writer = PdfWriter()
                    for page_num in range(start_page, end_page):
                        writer.add_page(reader.pages[page_num])
                    
                    with open(output_file, 'wb') as out:
                        writer.write(out)
                    
                    pages_in_part = end_page - start_page
                    print(f"      ✅ Part {part_num + 1}: {output_name}.pdf ({pages_in_part} pages)")
                    total_splits += 1
                
                logger.info(f"Split {pdf_file.name} into {num_parts} parts ({pages_per_file} pages each)")
        
        except Exception as e:
            print(f"  ❌ Failed: {pdf_file.name} ({e})")
            failed_count += 1
            logger.error(f"Failed to split {pdf_file.name}: {e}")
    
    # Summary
    print(f"\n{'='*50}")
    print(f"🎉 Summary:")
    print(f"  ✅ Total splits:  {total_splits}")
    print(f"  ❌ Failed files:  {failed_count}")
    print(f"{'='*50}\n")
    
    logger.info(f"PDF Split complete: {total_splits} parts created, {failed_count} failed")


if __name__ == "__main__":
    run()
