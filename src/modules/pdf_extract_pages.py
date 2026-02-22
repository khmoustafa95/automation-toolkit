"""
PDF Page Extraction
Extract specific pages from a PDF
"""

from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.logger import setup_logger
from utils.path_picker import get_path_input
from utils.pdf_utils import parse_page_selection, is_valid_pdf, extract_pages_from_pdf, get_pdf_page_count

logger = setup_logger()


def run():
    """Extract specific pages from PDF"""
    print("\n" + "="*50)
    print("✂️  PDF PAGE EXTRACTION TOOL")
    print("="*50 + "\n")
    
    # Get PDF file
    pdf_file = get_path_input("📄 Select PDF file", allow_picker=True, is_folder=False)
    
    if not pdf_file:
        print("❌ No file selected!\n")
        return
    
    # Validate PDF
    is_valid, error_msg = is_valid_pdf(pdf_file)
    if not is_valid:
        print(f"{error_msg}\n")
        logger.warning(f"Invalid PDF: {pdf_file}")
        return
    
    try:
        total_pages = get_pdf_page_count(pdf_file)
        
        print(f"\n📖 PDF has {total_pages} page(s)")
        print("\n💡 Enter page numbers/ranges:")
        print("   Examples: '1,3,5' or '1-5' or '1,3-5,8'")
        
        pages_input = input("\n✏️  Pages to extract: ").strip()
        
        # Parse page numbers using shared utility
        pages_to_extract = parse_page_selection(pages_input, total_pages)
        
        if not pages_to_extract:
            print("❌ No valid pages specified!\n")
            return
        
        print(f"\n📝 Will extract {len(pages_to_extract)} page(s): {sorted(pages_to_extract)}")
        
        # Get output name
        output_name = input("\n💾 Output filename (without .pdf): ").strip()
        if not output_name:
            output_name = f"{pdf_file.stem}_extracted"
        
        output_path = pdf_file.parent / f"{output_name}.pdf"
        
        # Extract pages using shared utility
        print("\n🔄 Extracting pages...\n")
        success, message, pages_count = extract_pages_from_pdf(pdf_file, output_path, pages_to_extract)
        
        if success:
            print(f"🎉 Successfully extracted {pages_count} page(s)!")
            print(f"📁 Output: {output_path}\n")
        else:
            print(f"❌ {message}\n")
        
    except KeyboardInterrupt:
        print("\n⚠️  Operation cancelled by user.\n")
        logger.info("PDF extraction cancelled by user")
    except Exception as e:
        print(f"\n❌ Error: {e}\n")
        logger.error(f"PDF extraction failed: {e}")



if __name__ == "__main__":
    run()
