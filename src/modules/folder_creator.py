"""
Folder Creator from Excel
Batch create folders based on Excel file data
"""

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


def select_excel_file():
    """
    Allow user to select Excel file (.xlsx or .xls)
    
    Returns:
        Path object or None if cancelled
    """
    excel_file = get_path_input(
        "📊 Select Excel file",
        allow_picker=True,
        is_folder=False
    )
    
    if excel_file and excel_file.suffix.lower() in ['.xlsx', '.xls']:
        return excel_file
    
    if excel_file:
        print(f"❌ Invalid file type: {excel_file.suffix}")
        print("   Please select .xlsx or .xls file\n")
    
    return None


def get_column_selection(df):
    """
    Display columns and get user's selection
    
    Args:
        df: pandas DataFrame
        
    Returns:
        Column index (0-based) or None if cancelled
    """
    print("\n" + "="*50)
    print("📋 Excel Columns:")
    print("="*50 + "\n")
    
    for idx, col in enumerate(df.columns, 1):
        print(f"  [{idx}] {col}")
    
    print("\n" + "="*50)
    
    while True:
        try:
            col_num = int(input("\n🔢 Enter column number containing folder names: ").strip())
            
            if not 1 <= col_num <= len(df.columns):
                print(f"❌ Column number must be between 1 and {len(df.columns)}")
                continue
            
            return col_num - 1  # Convert to 0-based index
        
        except ValueError:
            print("❌ Invalid input! Please enter a valid number.")


def validate_folder_names(names):
    """
    Validate and clean folder names
    
    Args:
        names: Pandas Series or list of names
        
    Returns:
        List of valid folder names
    """
    valid_names = []
    invalid_count = 0
    
    for name in names:
        try:
            # Convert to string and strip whitespace
            name_str = str(name).strip()
            
            # Skip empty names
            if not name_str or name_str.lower() == 'nan':
                invalid_count += 1
                continue
            
            # Remove invalid characters for folder names
            # Windows restrictions: < > : " / \ | ? *
            invalid_chars = '<>:"|?*'
            for char in invalid_chars:
                name_str = name_str.replace(char, '_')
            
            valid_names.append(name_str)
        
        except Exception as e:
            logger.warning(f"Invalid folder name: {name} ({e})")
            invalid_count += 1
    
    return valid_names, invalid_count


def create_folders(excel_path, output_folder, column_index):
    """
    Create folders based on Excel data
    
    Args:
        excel_path: Path to Excel file
        output_folder: Path where folders will be created
        column_index: Column index (0-based)
    """
    excel_path = Path(excel_path)
    output_folder = Path(output_folder)
    
    try:
        # Read Excel file
        print(f"\n📖 Reading Excel file: {excel_path.name}...")
        df = pd.read_excel(excel_path)
        
        # Get folder names from selected column
        folder_names = df.iloc[:, column_index].dropna().unique()
        
        if len(folder_names) == 0:
            print("⚠️  No valid folder names found in selected column\n")
            logger.warning(f"No folder names found in column {column_index}")
            return
        
        # Validate folder names
        valid_names, invalid_count = validate_folder_names(folder_names)
        
        if invalid_count > 0:
            print(f"⚠️  Skipped {invalid_count} invalid name(s)")
        
        if len(valid_names) == 0:
            print("❌ No valid folder names to create\n")
            return
        
        # Display summary
        print("\n" + "="*50)
        print("📋 Summary:")
        print("="*50)
        print(f"  📊 Excel file: {excel_path.name}")
        print(f"  📁 Output folder: {output_folder.name}")
        print(f"  📂 Folders to create: {len(valid_names)}")
        print("="*50 + "\n")
        
        # Confirm before creating
        confirm = input("Proceed with creating folders? (y/n): ").strip().lower()
        if confirm != 'y':
            print("❌ Operation cancelled.\n")
            return
        
        # Create folders
        print("\n🔄 Creating folders...\n")
        
        success_count = 0
        duplicate_count = 0
        error_count = 0
        
        for idx, folder_name in enumerate(valid_names, 1):
            try:
                folder_path = output_folder / folder_name
                
                if folder_path.exists():
                    print(f"  ⏭️  [{idx}/{len(valid_names)}] {folder_name} (already exists)")
                    duplicate_count += 1
                    logger.info(f"Folder already exists: {folder_path}")
                else:
                    folder_path.mkdir(parents=True, exist_ok=True)
                    print(f"  ✅ [{idx}/{len(valid_names)}] {folder_name}")
                    success_count += 1
                    logger.info(f"Created folder: {folder_path}")
            
            except Exception as e:
                print(f"  ❌ [{idx}/{len(valid_names)}] {folder_name} ({e})")
                error_count += 1
                logger.error(f"Failed to create {folder_path}: {e}")
        
        # Summary
        print("\n" + "="*50)
        print("🎉 Folder Creation Complete!")
        print("="*50)
        print(f"  ✅ Created:  {success_count}")
        print(f"  ⏭️  Skipped:  {duplicate_count}")
        print(f"  ❌ Errors:   {error_count}")
        print("="*50 + "\n")
        
        logger.info(f"Folder creation: {success_count} created, {duplicate_count} skipped, {error_count} errors")
    
    except FileNotFoundError:
        print(f"❌ Excel file not found: {excel_path}\n")
        logger.error(f"Excel file not found: {excel_path}")
    
    except PermissionError:
        print(f"❌ Permission denied: Cannot write to {output_folder}\n")
        logger.error(f"Permission denied: {output_folder}")
    
    except Exception as e:
        print(f"❌ Error: {e}\n")
        logger.error(f"Folder creation error: {e}")


def run():
    """Main entry point"""
    print("\n" + "="*50)
    print("📁 FOLDER CREATOR FROM EXCEL")
    print("="*50 + "\n")
    
    if not PANDAS_AVAILABLE:
        print("❌ Pandas library not installed!")
        print("💡 Install it with: pip install pandas openpyxl\n")
        return
    
    # Step 1: Select Excel file
    print("📂 Step 1: Select Excel file\n")
    excel_file = select_excel_file()
    
    if not excel_file:
        print("❌ No Excel file selected.\n")
        return
    
    # Step 2: Read Excel and get column selection
    try:
        df = pd.read_excel(excel_file, nrows=10)  # Read first 10 rows for preview
        
        if df.empty:
            print(f"⚠️  Excel file is empty\n")
            return
        
        column_index = get_column_selection(df)
        
        if column_index is None:
            print("❌ No column selected.\n")
            return
    
    except Exception as e:
        print(f"❌ Cannot read Excel file: {e}\n")
        logger.error(f"Failed to read Excel file {excel_file}: {e}")
        return
    
    # Step 3: Select output folder
    print("\n📂 Step 2: Select output folder\n")
    output_folder = get_path_input(
        "📂 Select output folder",
        allow_picker=True,
        is_folder=True
    )
    
    if not output_folder:
        print("❌ No output folder selected.\n")
        return
    
    if not output_folder.is_dir():
        print(f"❌ Invalid output folder\n")
        return
    
    # Step 4: Create folders
    print()
    create_folders(excel_file, output_folder, column_index)


if __name__ == "__main__":
    run()
