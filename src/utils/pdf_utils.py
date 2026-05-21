"""
Shared PDF Utility Functions
Reduces code duplication across PDF modules
"""

from pathlib import Path
from pypdf import PdfReader, PdfWriter
from utils.logger import setup_logger
logger = setup_logger()


def parse_page_selection(input_str, max_pages):
    """تحويل المدخلات النصية إلى أرقام صفحات صالحة"""
    pages = set()
    # تنظيف النص وتقسيمه
    parts = [p.strip() for p in input_str.split(',') if p.strip()]
    
    for part in parts:
        try:
            if '-' in part:
                start_str, end_str = part.split('-')
                start, end = int(start_str), int(end_str)
                # ترتيب النطاق إذا كان عكسياً
                start, end = min(start, end), max(start, end)
                # إضافة الصفحات ضمن النطاق المتاح فقط
                for p in range(max(1, start), min(end, max_pages) + 1):
                    pages.add(p)
            else:
                p = int(part)
                if 1 <= p <= max_pages:
                    pages.add(p)
                else:
                    logger.warning(f"⚠️ Page {p} ignored (Out of range 1-{max_pages})")
        except ValueError:
            logger.warning(f"❌ Skipping invalid input: {part}")
            continue
            
    return sorted(list(pages)) # إعادة قائمة مرتبة أسهل للمعالجة

def is_valid_pdf(file_path):
    """التحقق من صحة ملف الـ PDF قبل فتحه"""
    path = Path(file_path)
    if not path.exists(): return False, "File not found"
    if path.suffix.lower() != '.pdf': return False, "Not a PDF extension"
    
    try:
        # استخدام context manager لضمان إغلاق الملف فوراً
        with path.open('rb') as f:
            reader = PdfReader(f)
            # محاولة الوصول لأول صفحة للتأكد أن الملف غير مشفر أو تالف
            if len(reader.pages) > 0:
                _ = reader.pages[0] 
                return True, ""
            return False, "Empty PDF"
    except Exception as e:
        return False, f"Corrupted or Encrypted: {str(e)}"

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


def split_pdfs_in_folder(input_folder, output_folder, pages_per_file, naming_pattern="split_{number}_{part}"):
    """
    Split each PDF in input_folder into chunks of pages_per_file pages.

    Returns:
        dict: processed, splits, failed counts
    """
    input_folder = Path(input_folder)
    output_folder = Path(output_folder)
    output_folder.mkdir(parents=True, exist_ok=True)

    stats = {"processed": 0, "splits": 0, "failed": 0}
    pdf_files = sorted(input_folder.glob("*.pdf"))

    for file_idx, pdf_file in enumerate(pdf_files, 1):
        try:
            reader = PdfReader(str(pdf_file))
            total_pages = len(reader.pages)
            num_parts = (total_pages + pages_per_file - 1) // pages_per_file

            for part_num in range(num_parts):
                start_page = part_num * pages_per_file
                end_page = min((part_num + 1) * pages_per_file, total_pages)

                output_name = naming_pattern.format(
                    number=file_idx,
                    part=part_num + 1,
                )
                output_file = output_folder / f"{output_name}.pdf"

                writer = PdfWriter()
                for page_num in range(start_page, end_page):
                    writer.add_page(reader.pages[page_num])

                with open(output_file, "wb") as out:
                    writer.write(out)
                stats["splits"] += 1

            stats["processed"] += 1
            logger.info(f"Split {pdf_file.name} into {num_parts} parts")
        except Exception as e:
            stats["failed"] += 1
            logger.error(f"Failed to split {pdf_file.name}: {e}")

    return stats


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
