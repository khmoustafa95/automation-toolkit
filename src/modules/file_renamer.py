"""
Bulk File Renamer from Excel
Rename files in bulk based on Excel data (supports any file type)
"""

import re
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.logger import setup_logger
from utils.path_picker import get_path_input

logger = setup_logger()

try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False


def sanitize_filename(name):
    """
    Remove invalid characters from filename (Windows/Linux compatible)
    
    Args:
        name: Filename string
        
    Returns:
        Sanitized filename
    """
    if not isinstance(name, str):
        name = str(name)
    
    # Remove Windows-invalid characters: \ / * ? : " < > |
    sanitized = re.sub(r'[\\/*?:"<>|]', '_', name).strip()
    
    # Remove leading/trailing dots and spaces
    sanitized = sanitized.strip('. ')
    
    return sanitized


def get_column_selection(df_columns):
    """
    Get column indices from user for name and file columns
    
    Args:
        df_columns: Pandas column list
        
    Returns:
        Tuple: (name_col_index, [file_col_indices])
    """
    print("\n" + "="*50)
    print("📋 Excel Columns:")
    print("="*50 + "\n")
    
    for idx, col in enumerate(df_columns, 1):
        print(f"  [{idx}] {col}")
    
    print("\n" + "="*50)
    
    # Get name column
    while True:
        try:
            name_col = int(input("\n🔢 Column for names: ").strip())
            if not 1 <= name_col <= len(df_columns):
                print(f"❌ Must be between 1 and {len(df_columns)}")
                continue
            break
        except ValueError:
            print("❌ Invalid input! Enter a number.")
    
    # Get file columns
    while True:
        try:
            file_cols_str = input("🔢 Columns for filenames (comma-separated): ").strip()
            file_cols = [int(i.strip()) for i in file_cols_str.split(',')]
            
            if not all(1 <= col <= len(df_columns) for col in file_cols):
                print(f"❌ All columns must be between 1 and {len(df_columns)}")
                continue
            
            if not file_cols:
                print("❌ Enter at least one column number")
                continue
            
            break
        except ValueError:
            print("❌ Invalid input! Enter numbers separated by commas.")
    
    # Convert to 0-based indices
    return name_col - 1, [col - 1 for col in file_cols]


def get_supported_extensions():
    """
    Get list of common file extensions across categories
    
    Returns:
        Dict of categories and their extensions
    """
    return {
        'Images': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.tiff', '.svg'],
        'Documents': ['.pdf', '.doc', '.docx', '.txt', '.xlsx', '.xls', '.ppt', '.pptx'],
        'Audio': ['.mp3', '.wav', '.flac', '.aac', '.ogg', '.wma', '.m4a'],
        'Video': ['.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv', '.webm'],
        'Archives': ['.zip', '.rar', '.7z', '.tar', '.gz'],
        'Other': []  # Catch-all for any other type
    }


def find_file_in_folder(folder, filename):
    """
    Find file in folder (case-insensitive)
    
    Args:
        folder: Path to search
        filename: Name to search for
        
    Returns:
        Path object if found, None otherwise
    """
    folder = Path(folder)
    
    # Try exact match first
    exact_path = folder / filename
    if exact_path.exists():
        return exact_path
    
    # Try case-insensitive search
    try:
        for file in folder.iterdir():
            if file.name.lower() == filename.lower():
                return file
    except Exception:
        pass
    
    return None


def rename_files(excel_path, files_folder, name_col_idx, file_cols_idx):
    """
    Main function to rename files based on Excel data
    
    Args:
        excel_path: Path to Excel file
        files_folder: Path to folder with files
        name_col_idx: Column index for names (0-based)
        file_cols_idx: List of column indices for filenames (0-based)
    """
    excel_path = Path(excel_path)
    files_folder = Path(files_folder)
    
    print(f"\n📖 Reading Excel file: {excel_path.name}...")
    
    try:
        df = pd.read_excel(excel_path)
        logger.info(f"Read Excel file: {excel_path}")
    except Exception as e:
        print(f"❌ Cannot read Excel file: {e}\n")
        logger.error(f"Failed to read Excel: {e}")
        return
    
    if df.empty:
        print("⚠️  Excel file is empty\n")
        return
    
    # Display summary
    print("\n" + "="*50)
    print("📋 Summary:")
    print("="*50)
    print(f"  📊 Excel file: {excel_path.name}")
    print(f"  📁 Files folder: {files_folder.name}")
    print(f"  📝 Name column: {df.columns[name_col_idx]}")
    print(f"  📄 File columns: {len(file_cols_idx)}")
    print(f"  📊 Rows to process: {len(df)}")
    print("="*50 + "\n")
    
    # Confirm before proceeding
    confirm = input("Proceed with renaming? (y/n): ").strip().lower()
    if confirm != 'y':
        print("❌ Operation cancelled.\n")
        return
    
    # Process renaming
    print("\n🔄 Processing files...\n")
    
    success_count = 0
    skipped_count = 0
    not_found_count = 0
    error_count = 0
    
    for row_idx, row in df.iterrows():
        # Get beneficiary name
        name = row.iloc[name_col_idx]
        
        if pd.isna(name) or not str(name).strip():
            skipped_count += 1
            continue
        
        clean_name = sanitize_filename(str(name))
        file_counter = 1
        
        # Process each file column
        for col_idx in file_cols_idx:
            filename = row.iloc[col_idx]
            
            if pd.isna(filename):
                continue
            
            filename = str(filename).strip()
            
            # Find the file (case-insensitive)
            old_path = find_file_in_folder(files_folder, filename)
            
            if not old_path:
                print(f"  ⚠️  Not found: {filename} (row {row_idx + 2})")
                not_found_count += 1
                logger.warning(f"File not found: {filename} for '{clean_name}'")
                continue
            
            try:
                # Build new filename
                file_ext = old_path.suffix
                new_filename = f"{clean_name}_{file_counter}{file_ext}"
                new_path = old_path.parent / new_filename
                
                # Handle conflicts
                counter = 1
                while new_path.exists():
                    new_filename = f"{clean_name}_{file_counter}_copy{counter}{file_ext}"
                    new_path = old_path.parent / new_filename
                    counter += 1
                
                # Rename file
                old_path.rename(new_path)
                
                print(f"  ✅ {old_path.name} → {new_filename}")
                success_count += 1
                logger.info(f"Renamed: {old_path.name} → {new_filename}")
                file_counter += 1
            
            except Exception as e:
                print(f"  ❌ Error: {filename} ({e})")
                error_count += 1
                logger.error(f"Failed to rename {filename}: {e}")
    
    # Summary
    print("\n" + "="*50)
    print("🎉 Renaming Complete!")
    print("="*50)
    print(f"  ✅ Renamed:  {success_count}")
    print(f"  ⏭️  Skipped:  {skipped_count}")
    print(f"  ⚠️  Not found: {not_found_count}")
    print(f"  ❌ Errors:   {error_count}")
    print("="*50 + "\n")
    
    logger.info(f"Bulk rename: {success_count} renamed, {skipped_count} skipped, {not_found_count} not found, {error_count} errors")


def run():
    """Main entry point"""
    print("\n" + "="*50)
    print("📝 BULK FILE RENAMER FROM EXCEL")
    print("="*50 + "\n")
    
    if not PANDAS_AVAILABLE:
        print("❌ Pandas library not installed!")
        print("💡 Install it with: pip install pandas openpyxl\n")
        return
    
    # Step 1: Select Excel file
    print("📂 Step 1: Select Excel file\n")
    excel_file = get_path_input(
        "📊 Select Excel file",
        allow_picker=True,
        is_folder=False
    )
    
    if not excel_file or excel_file.suffix.lower() not in ['.xlsx', '.xls']:
        print("❌ Invalid Excel file\n")
        return
    
    # Step 2: Read and get column selection
    try:
        df = pd.read_excel(excel_file, nrows=5)
        
        if df.empty:
            print("⚠️  Excel file is empty\n")
            return
        
        name_col, file_cols = get_column_selection(df.columns)
    
    except Exception as e:
        print(f"❌ Cannot read Excel file: {e}\n")
        logger.error(f"Failed to read Excel: {e}")
        return
    
    # Step 3: Select files folder
    print("\n📂 Step 2: Select folder containing files to rename\n")
    files_folder = get_path_input(
        "📂 Select files folder",
        allow_picker=True,
        is_folder=True
    )
    
    if not files_folder:
        print("❌ No folder selected\n")
        return
    
    # Show supported file types
    print("\n📄 Supported file types:")
    ext_dict = get_supported_extensions()
    for category, exts in ext_dict.items():
        if exts:
            print(f"  {category}: {', '.join(exts)}")
        else:
            print(f"  {category}: Any type")
    print()
    
    # Step 4: Rename files
    rename_files(excel_file, files_folder, name_col, file_cols)


if __name__ == "__main__":
    run()
