"""
Shared PDF Utility Functions
Reduces code duplication across PDF modules
"""

from pathlib import Path
from PyPDF2 import PdfReader, PdfWriter
from utils.logger import setup_logger

logger = setup_logger()


def parse_page_selection(input_str, max_pages):
    """
    Parse user input like '1,3,5-8' into set of page numbers
    Supports both individual pages and ranges
    
    Args:
        input_str: User input string (e.g., '1,3-5,8')
        max_pages: Maximum page number available
        
    Returns:
        set: Valid 1-based page numbers
        
    Example:
        >>> parse_page_selection('1,3-5', 10)
        {1, 3, 4, 5}
    """
    pages = set()
    parts = input_str.replace(' ', '').split(',')
    
    for part in parts:
        if not part:
            continue
            
        if '-' in part:
            # Range: e.g., "5-8"
            try:
                range_parts = part.split('-')
                if len(range_parts) != 2:
                    continue
                start, end = int(range_parts[0]), int(range_parts[1])
                
                if start > end:
                    start, end = end, start
                    
                for p in range(start, end + 1):
                    if 1 <= p <= max_pages:
                        pages.add(p)
            except (ValueError, AttributeError):
                logger.warning(f"Invalid page range: {part}")
                continue
        else:
            # Single page
            try:
                p = int(part)
                if 1 <= p <= max_pages:
                    pages.add(p)
                else:
                    logger.warning(f"Page {p} out of range (1-{max_pages})")
            except ValueError:
                logger.warning(f"Invalid page number: {part}")
                continue
    
    return pages


def is_valid_pdf(file_path):
    """
    Validate if file is a readable PDF
    
    Args:
        file_path: Path to check
        
    Returns:
        tuple: (is_valid: bool, error_message: str)
    """
    file_path = Path(file_path)
    
    if not file_path.exists():
        return False, f"File not found: {file_path}"
    
    if file_path.suffix.lower() != '.pdf':
        return False, f"Not a PDF file: {file_path.name}"
    
    try:
        with open(file_path, 'rb') as f:
            reader = PdfReader(f)
            num_pages = len(reader.pages)
            
        if num_pages == 0:
            return False, "PDF has no pages"
            
        return True, ""
    except Exception as e:
        return False, f"Cannot read PDF: {str(e)}"


def get_pdf_page_count(file_path):
    """
    Get number of pages in PDF
    
    Args:
        file_path: Path to PDF
        
    Returns:
        int: Number of pages or 0 if invalid
    """
    try:
        file_path = Path(file_path)
        if not file_path.exists():
            return 0
            
        reader = PdfReader(str(file_path))
        return len(reader.pages)
    except Exception as e:
        logger.error(f"Error reading PDF: {file_path}: {e}")
        return 0


def extract_pages_from_pdf(input_pdf, output_pdf, page_numbers):
    """
    Extract specific pages from PDF and write to new file
    
    Args:
        input_pdf: Path to source PDF
        output_pdf: Path to output PDF
        page_numbers: List/set of 1-based page numbers to extract
        
    Returns:
        tuple: (success: bool, message: str, pages_extracted: int)
    """
    try:
        input_pdf = Path(input_pdf)
        output_pdf = Path(output_pdf)
        
        # Validate input
        is_valid, error_msg = is_valid_pdf(input_pdf)
        if not is_valid:
            return False, error_msg, 0
        
        if not page_numbers:
            return False, "No pages specified", 0
        
        # Extract pages
        reader = PdfReader(str(input_pdf))
        writer = PdfWriter()
        
        for page_num in sorted(page_numbers):
            try:
                writer.add_page(reader.pages[page_num - 1])  # 0-indexed
            except IndexError:
                logger.warning(f"Page {page_num} not found in {input_pdf.name}")
                continue
        
        # Write output
        output_pdf.parent.mkdir(parents=True, exist_ok=True)
        with open(output_pdf, 'wb') as f:
            writer.write(f)
        
        pages_count = len(writer.pages)
        logger.info(f"Extracted {pages_count} pages to {output_pdf}")
        return True, "Success", pages_count
        
    except Exception as e:
        error_msg = f"Error extracting pages: {str(e)}"
        logger.error(error_msg)
        return False, error_msg, 0


def rotate_pdf_pages(input_pdf, output_pdf, rotation_degrees, page_numbers=None):
    """
    Rotate pages in PDF
    
    Args:
        input_pdf: Path to source PDF
        output_pdf: Path to output PDF
        rotation_degrees: Degrees to rotate (90, 180, 270)
        page_numbers: Optional list of pages to rotate (all if None)
        
    Returns:
        tuple: (success: bool, message: str, pages_rotated: int)
    """
    try:
        input_pdf = Path(input_pdf)
        output_pdf = Path(output_pdf)
        
        # Validate rotation
        if rotation_degrees not in [90, 180, 270]:
            return False, f"Invalid rotation: {rotation_degrees}° (use 90, 180, or 270)", 0
        
        # Validate input PDF
        is_valid, error_msg = is_valid_pdf(input_pdf)
        if not is_valid:
            return False, error_msg, 0
        
        reader = PdfReader(str(input_pdf))
        writer = PdfWriter()
        
        # Determine pages to rotate
        if page_numbers is None:
            page_numbers = set(range(1, len(reader.pages) + 1))
        else:
            page_numbers = set(page_numbers)
        
        # Rotate pages
        for idx, page in enumerate(reader.pages, start=1):
            if idx in page_numbers:
                page.rotate(rotation_degrees)
            writer.add_page(page)
        
        # Write output
        output_pdf.parent.mkdir(parents=True, exist_ok=True)
        with open(output_pdf, 'wb') as f:
            writer.write(f)
        
        logger.info(f"Rotated {len(page_numbers)} pages ({rotation_degrees}°) to {output_pdf}")
        return True, "Success", len(page_numbers)
        
    except Exception as e:
        error_msg = f"Error rotating PDF: {str(e)}"
        logger.error(error_msg)
        return False, error_msg, 0


def get_duplicate_filename(target_path):
    """
    Generate non-conflicting filename if target exists
    
    Args:
        target_path: Desired filename path
        
    Returns:
        Path: Safe filename (with _v1, _v2 etc if needed)
    """
    target_path = Path(target_path)
    
    if not target_path.exists():
        return target_path
    
    stem = target_path.stem
    suffix = target_path.suffix
    parent = target_path.parent
    
    counter = 1
    while True:
        new_name = f"{stem}_v{counter}{suffix}"
        new_path = parent / new_name
        if not new_path.exists():
            return new_path
        counter += 1
