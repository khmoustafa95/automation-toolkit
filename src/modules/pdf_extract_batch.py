"""
Batch PDF Page Extraction
Extract the same pages from multiple PDFs in a folder
"""

from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.logger import setup_logger
from utils.path_picker import get_path_input
from utils.pdf_utils import parse_page_selection, is_valid_pdf, get_pdf_page_count
from utils.file_utils import validate_folder_not_empty
from PyPDF2 import PdfReader, PdfWriter

logger = setup_logger()


def run():
    """Extract same pages from multiple PDFs in a folder"""
    print("\n" + "="*50)
    print("📋 BATCH PAGE EXTRACTION TOOL")
    print("="*50 + "\n")
    
    # Get input folder
    input_path = get_path_input("📂 Select input folder (PDFs)", allow_picker=True, is_folder=True)
    
    if not input_path:
        print("❌ No folder selected!\n")
        return
    
    # Validate folder has PDFs
    has_files, file_count, error_msg = validate_folder_not_empty(input_path, "*.pdf")
    if not has_files:
        print(error_msg + "\n")
        return
    
    # Get output folder
    output_path = get_path_input("💾 Select output folder", allow_picker=True, is_folder=True)
    
    if not output_path:
        print("❌ No output folder selected!\n")
        return
    
    try:
        output_path.mkdir(parents=True, exist_ok=True)
    except Exception as e:
        print(f"❌ Cannot create output folder: {e}\n")
        return
    
    # Find PDFs
    pdf_files = sorted(input_path.glob("*.pdf"))
    
    print(f"\n📄 Found {len(pdf_files)} PDF file(s)")
    
    # Sample file to get page count
    try:
        max_pages = get_pdf_page_count(pdf_files[0])
        print(f"📖 PDFs have up to {max_pages} page(s)")
    except Exception as e:
        print(f"❌ Error reading sample PDF: {e}\n")
        logger.error(f"Failed to read sample PDF: {e}")
        return
    
    # Get page selection
    print("\n" + "-"*50)
    print("💡 Enter page numbers to extract from ALL PDFs:")
    print("   Format: '1,3,5' or '1-5' or '1,3-5,8'")
    
    pages_input = input("✏️  Pages: ").strip()
    
    # Use shared utility for page parsing
    selected_pages = parse_page_selection(pages_input, max_pages)
    
    if not selected_pages:
        print("❌ No valid pages specified!\n")
        return
    
    print(f"\n📝 Will extract {len(selected_pages)} page(s): {sorted(selected_pages)}")
    
    # Confirm before processing
    try:
        confirm = input("Proceed? (y/n): ").strip().lower()
        if confirm != 'y':
            print("❌ Operation cancelled.\n")
            return
    except KeyboardInterrupt:
        print("\n⚠️  Operation cancelled by user.\n")
        return
    
    # Process all PDFs
    print("\n🔄 Processing PDFs...\n")
    processed_count = 0
    skipped_count = 0
    failed_count = 0
    
    for idx, pdf_file in enumerate(pdf_files, 1):
        try:
            reader = PdfReader(str(pdf_file))
            total_pages = len(reader.pages)
            
            writer = PdfWriter()
            pages_added = 0
            
            # Add selected pages
            for page_num in sorted(selected_pages):
                if page_num <= total_pages:
                    writer.add_page(reader.pages[page_num - 1])  # Convert to 0-indexed
                    pages_added += 1
            
            # Write output only if pages were added
            if pages_added > 0:
                output_file = output_path / pdf_file.name
                with open(output_file, 'wb') as f:
                    writer.write(f)
                
                print(f"  ✅ {idx}/{len(pdf_files)}: {pdf_file.name} ({pages_added} pages)")
                processed_count += 1
                logger.info(f"Extracted {pages_added}/{len(selected_pages)} pages from {pdf_file.name}")
            else:
                print(f"  ⏭️  {idx}/{len(pdf_files)}: {pdf_file.name} (no valid pages)")
                skipped_count += 1
                logger.info(f"Skipped {pdf_file.name} (no valid pages)")
        
        except Exception as e:
            print(f"  ❌ {idx}/{len(pdf_files)}: {pdf_file.name} ({e})")
            failed_count += 1
            logger.error(f"Failed to extract from {pdf_file.name}: {e}")
    
    # Summary
    print(f"\n{'='*50}")
    print(f"🎉 Summary:")
    print(f"  ✅ Processed: {processed_count}")
    print(f"  ⏭️  Skipped:   {skipped_count}")
    print(f"  ❌ Failed:    {failed_count}")
    print(f"{'='*50}\n")
    
    logger.info(f"Batch extract: {processed_count} processed, {skipped_count} skipped, {failed_count} failed")


if __name__ == "__main__":
    run()
