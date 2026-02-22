"""
PDF Rotation Automation
Rotate pages in PDF files (with minimum page requirement)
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
    """Rotate pages in PDFs from a folder"""
    print("\n" + "="*50)
    print("🔄 PDF ROTATION TOOL")
    print("="*50 + "\n")
    
    if not PYPDF_AVAILABLE:
        print("❌ PyPDF2 is not installed!")
        print("💡 Install it with: pip install pypdf2\n")
        return
    
    # Get input folder path
    input_path = get_path_input("📂 Select input folder (PDFs)", allow_picker=True, is_folder=True)
    
    if not input_path:
        print("❌ No input folder selected!\n")
        return
    
    if not input_path.is_dir():
        print("❌ Invalid input folder!\n")
        logger.warning(f"Invalid input path: {input_path}")
        return
    
    # Get output folder path
    output_path = get_path_input("📂 Select output folder", allow_picker=True, is_folder=True)
    
    if not output_path:
        print("❌ No output folder selected!\n")
        return
    
    if not output_path.is_dir():
        print("❌ Invalid output folder!\n")
        logger.warning(f"Invalid output path: {output_path}")
        return
    
    # Get rotation degree
    try:
        rotate_degree = int(input("\n🔢 Enter rotation degree (90, 180, 270): ").strip())
        if rotate_degree not in [90, 180, 270]:
            print("❌ Rotation degree must be 90, 180, or 270!\n")
            return
    except ValueError:
        print("❌ Invalid input! Please enter a number.\n")
        return
    
    # Get minimum page threshold
    min_pages = 8
    try:
        custom_min = input(f"\n📖 Minimum pages required (default {min_pages}): ").strip()
        if custom_min:
            min_pages = int(custom_min)
    except ValueError:
        print(f"⚠️  Invalid input, using default: {min_pages}")
    
    # Find PDF files
    pdf_files = list(input_path.glob("*.pdf"))
    
    if not pdf_files:
        print("⚠️  No PDF files found in this folder!\n")
        return
    
    # Display files
    print(f"\n📄 Found {len(pdf_files)} PDF file(s):")
    for idx, pdf in enumerate(pdf_files[:5], 1):
        print(f"   {idx}. {pdf.name}")
    if len(pdf_files) > 5:
        print(f"   ... and {len(pdf_files) - 5} more")
    
    # Confirm
    print(f"\n📝 Will rotate {len(pdf_files)} PDF(s) by {rotate_degree}°")
    print(f"⚠️  Files with < {min_pages} pages will be skipped")
    confirm = input("Proceed? (y/n): ").strip().lower()
    
    if confirm != 'y':
        print("❌ Operation cancelled.\n")
        return
    
    # Process PDFs
    print("\n🔄 Processing PDFs...\n")
    processed_count = 0
    skipped_count = 0
    failed_count = 0
    
    for idx, pdf_file in enumerate(pdf_files, 1):
        try:
            with open(pdf_file, 'rb') as file:
                pdf_reader = PdfReader(file)
                num_pages = len(pdf_reader.pages)
                
                # Check minimum page requirement
                if num_pages < min_pages:
                    print(f"  ⏭️  Skipped: {pdf_file.name} ({num_pages} pages < {min_pages})")
                    skipped_count += 1
                    logger.info(f"Skipped {pdf_file.name}: {num_pages} pages (< {min_pages} min)")
                    continue
                
                # Rotate all pages
                pdf_writer = PdfWriter()
                for page in pdf_reader.pages:
                    page.rotate(rotate_degree)
                    pdf_writer.add_page(page)
                
                # Write output
                output_file = output_path / f"rotated_{pdf_file.name}"
                with open(output_file, 'wb') as out:
                    pdf_writer.write(out)
                
                print(f"  ✅ {idx}/{len(pdf_files)}: {pdf_file.name}")
                processed_count += 1
                logger.info(f"Rotated {pdf_file.name}: {num_pages} pages by {rotate_degree}°")
        
        except Exception as e:
            print(f"  ❌ Failed: {pdf_file.name} ({e})")
            failed_count += 1
            logger.error(f"Rotation failed for {pdf_file.name}: {e}")
    
    # Summary
    print(f"\n{'='*50}")
    print(f"🎉 Summary:")
    print(f"  ✅ Processed: {processed_count}")
    print(f"  ⏭️  Skipped:   {skipped_count}")
    print(f"  ❌ Failed:    {failed_count}")
    print(f"{'='*50}\n")
    
    logger.info(f"PDF Rotate complete: {processed_count} processed, {skipped_count} skipped, {failed_count} failed")


if __name__ == "__main__":
    run()
