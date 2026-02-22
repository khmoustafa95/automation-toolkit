"""
Shared File Operation Utility Functions
Consistent error handling across all modules
"""

from pathlib import Path
import shutil
from utils.logger import setup_logger

logger = setup_logger()


def validate_path_exists(path, is_folder=False):
    """
    Validate that path exists
    
    Args:
        path: Path to validate
        is_folder: If True, check if folder; if False, check if file
        
    Returns:
        tuple: (is_valid: bool, error_message: str)
    """
    path = Path(path)
    
    if not path.exists():
        return False, f"❌ Path not found: {path}"
    
    if is_folder:
        if not path.is_dir():
            return False, f"❌ Not a folder: {path}"
    else:
        if not path.is_file():
            return False, f"❌ Not a file: {path}"
    
    return True, ""


def validate_folder_not_empty(folder_path, file_pattern="*"):
    """
    Check if folder has files matching pattern
    
    Args:
        folder_path: Path to folder
        file_pattern: Glob pattern (e.g., "*.pdf", "*.xlsx")
        
    Returns:
        tuple: (has_files: bool, file_count: int, error_message: str)
    """
    folder_path = Path(folder_path)
    
    if not folder_path.is_dir():
        return False, 0, f"❌ Not a folder: {folder_path}"
    
    files = list(folder_path.glob(file_pattern))
    
    if not files:
        ext = file_pattern.replace("*", "").upper()
        error_msg = f"⚠️  No {ext} files found in this folder"
        logger.warning(error_msg)
        return False, 0, error_msg
    
    return True, len(files), ""


def get_safe_filename(filename):
    """
    Generate safe filename by removing/replacing invalid characters
    
    Args:
        filename: Original filename
        
    Returns:
        Safe filename (Windows/Linux compatible)
    """
    import re
    
    # Remove Windows-invalid characters: \ / * ? : " < > |
    safe = re.sub(r'[\\/*?:"<>|]', '_', filename)
    
    # Remove leading/trailing dots and spaces
    safe = safe.strip('. ')
    
    # Replace multiple spaces with single space
    safe = re.sub(r'\s+', ' ', safe)
    
    return safe


def get_duplicate_filename(target_path, separator="_v"):
    """
    Generate non-conflicting filename if target exists
    
    Args:
        target_path: Desired filename path
        separator: Separator for version number (e.g., "_v", "-copy")
        
    Returns:
        Path: Safe filename (with version number if needed)
        
    Example:
        >>> get_duplicate_filename(Path("file.pdf"))
        Path("file.pdf")  # if doesn't exist
        >>> get_duplicate_filename(Path("file.pdf"))
        Path("file_v1.pdf")  # if file.pdf exists
    """
    target_path = Path(target_path)
    
    if not target_path.exists():
        return target_path
    
    stem = target_path.stem
    suffix = target_path.suffix
    parent = target_path.parent
    
    counter = 1
    while True:
        new_name = f"{stem}{separator}{counter}{suffix}"
        new_path = parent / new_name
        if not new_path.exists():
            logger.info(f"File exists, using: {new_path.name}")
            return new_path
        counter += 1


def get_backup_filename(file_path):
    """
    Generate backup filename with timestamp
    
    Args:
        file_path: Original file path
        
    Returns:
        Path: Backup file path (file_backup.ext)
    """
    from datetime import datetime
    
    file_path = Path(file_path)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    backup_name = f"{file_path.stem}_backup_{timestamp}{file_path.suffix}"
    return file_path.parent / backup_name


def safe_delete_file(file_path, confirm=True):
    """
    Safely delete file with optional confirmation
    
    Args:
        file_path: File to delete
        confirm: Require user confirmation
        
    Returns:
        tuple: (success: bool, message: str)
    """
    file_path = Path(file_path)
    
    if not file_path.exists():
        return False, f"File not found: {file_path}"
    
    if not file_path.is_file():
        return False, f"Not a file: {file_path}"
    
    if confirm:
        response = input(f"⚠️  Delete {file_path.name}? (y/n): ").strip().lower()
        if response != 'y':
            return False, "Deletion cancelled"
    
    try:
        file_path.unlink()
        logger.info(f"Deleted: {file_path}")
        return True, f"✅ Deleted: {file_path.name}"
    except Exception as e:
        error_msg = f"Failed to delete {file_path.name}: {str(e)}"
        logger.error(error_msg)
        return False, error_msg


def safe_delete_folder(folder_path, confirm=True, recursive=False):
    """
    Safely delete folder with optional confirmation
    
    Args:
        folder_path: Folder to delete
        confirm: Require user confirmation
        recursive: Delete folder and contents
        
    Returns:
        tuple: (success: bool, message: str)
    """
    folder_path = Path(folder_path)
    
    if not folder_path.exists():
        return False, f"Folder not found: {folder_path}"
    
    if not folder_path.is_dir():
        return False, f"Not a folder: {folder_path}"
    
    # Check if empty
    contents = list(folder_path.iterdir())
    if contents and not recursive:
        return False, f"Folder not empty. Use recursive=True to delete contents"
    
    if confirm and contents:
        response = input(f"⚠️  Delete {folder_path.name} and {len(contents)} item(s)? (y/n): ").strip().lower()
        if response != 'y':
            return False, "Deletion cancelled"
    
    try:
        if recursive:
            shutil.rmtree(folder_path)
        else:
            folder_path.rmdir()
        
        logger.info(f"Deleted folder: {folder_path}")
        return True, f"✅ Deleted: {folder_path.name}"
    except Exception as e:
        error_msg = f"Failed to delete {folder_path.name}: {str(e)}"
        logger.error(error_msg)
        return False, error_msg


def create_backup(source_path, backup_folder=None):
    """
    Create backup copy of file
    
    Args:
        source_path: File to backup
        backup_folder: Where to store backup (None = same folder)
        
    Returns:
        tuple: (success: bool, backup_path: Path or None, message: str)
    """
    source_path = Path(source_path)
    
    if not source_path.exists():
        return False, None, f"File not found: {source_path}"
    
    if backup_folder is None:
        backup_folder = source_path.parent
    else:
        backup_folder = Path(backup_folder)
        backup_folder.mkdir(parents=True, exist_ok=True)
    
    backup_path = backup_folder / get_backup_filename(source_path).name
    
    try:
        shutil.copy2(source_path, backup_path)
        logger.info(f"Backup created: {backup_path}")
        return True, backup_path, f"✅ Backup created: {backup_path.name}"
    except Exception as e:
        error_msg = f"Backup failed: {str(e)}"
        logger.error(error_msg)
        return False, None, error_msg


def get_file_size_mb(file_path):
    """
    Get file size in megabytes
    
    Args:
        file_path: File path
        
    Returns:
        float: Size in MB
    """
    try:
        file_path = Path(file_path)
        size_bytes = file_path.stat().st_size
        return size_bytes / (1024 * 1024)
    except Exception:
        return 0.0


def get_files_by_extension(folder_path, extension):
    """
    Get all files with specific extension in folder
    
    Args:
        folder_path: Folder to search
        extension: File extension (e.g., ".pdf", ".xlsx")
        
    Returns:
        list: Paths of matching files
    """
    folder_path = Path(folder_path)
    
    if not folder_path.is_dir():
        return []
    
    # Normalize extension
    if not extension.startswith("."):
        extension = "." + extension
    
    return list(folder_path.glob(f"*{extension}"))


def count_files_recursive(folder_path, extension=None):
    """
    Count files in folder and subfolders
    
    Args:
        folder_path: Folder to search
        extension: Optional file extension to filter
        
    Returns:
        int: Number of matching files
    """
    folder_path = Path(folder_path)
    
    if not folder_path.is_dir():
        return 0
    
    if extension:
        if not extension.startswith("."):
            extension = "." + extension
        return len(list(folder_path.rglob(f"*{extension}")))
    else:
        return len(list(folder_path.rglob("*")))


def list_files_tree(folder_path, max_depth=2, current_depth=0, prefix=""):
    """
    Display files in tree format
    
    Args:
        folder_path: Folder to display
        max_depth: Maximum folder depth
        current_depth: Current recursion depth
        prefix: Prefix for tree display
        
    Returns:
        str: Formatted tree string
    """
    folder_path = Path(folder_path)
    
    if current_depth >= max_depth:
        return ""
    
    try:
        items = sorted(folder_path.iterdir())
        tree = ""
        
        for idx, item in enumerate(items):
            is_last = idx == len(items) - 1
            current = "└── " if is_last else "├── "
            tree += f"{prefix}{current}{item.name}\n"
            
            if item.is_dir():
                next_prefix = prefix + ("    " if is_last else "│   ")
                tree += list_files_tree(item, max_depth, current_depth + 1, next_prefix)
        
        return tree
    except Exception as e:
        logger.error(f"Error listing files: {e}")
        return ""
