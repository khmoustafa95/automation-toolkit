"""
Smart File Organizer
Intelligently organize files into folders using fuzzy name matching
"""

import re
import shutil
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.logger import setup_logger
from utils.path_picker import get_path_input

logger = setup_logger()

# Fuzzy matching threshold (0-100)
SIMILARITY_THRESHOLD = 80

try:
    from rapidfuzz import fuzz, process
    FUZZ_AVAILABLE = True
except ImportError:
    FUZZ_AVAILABLE = False


def get_base_name(filename):
    """
    Extract base name from filename by removing numbers and symbols from end
    
    Examples:
        'khaled_1.pdf' → 'khaled'
        'fatima 12.png' → 'fatima'
        'john_doc_3.txt' → 'john_doc'
    """
    name_without_extension = Path(filename).stem
    # Remove trailing spaces, underscores, commas, hyphens, and numbers
    base_name = re.sub(r'[\s_,-]*\d*$', '', name_without_extension).strip()
    return base_name


def handle_name_conflict(destination_path):
    """
    Handle file name conflicts by appending a counter
    
    Example:
        report.pdf → report_1.pdf → report_2.pdf
    """
    dest_path = Path(destination_path)
    base = dest_path.stem
    ext = dest_path.suffix
    parent = dest_path.parent
    
    counter = 1
    while True:
        new_path = parent / f"{base}_{counter}{ext}"
        if not new_path.exists():
            return new_path
        counter += 1


def get_multiple_folders(prompt_title):
    """
    Allow user to select multiple folders (with cancel to finish)
    
    Returns:
        List of Path objects
    """
    folders = []
    counter = 1
    
    while True:
        print(f"\n  Step {counter}: Select a folder ({counter - 1} selected so far)")
        print("  (Press Cancel when done)")
        
        folder_path = get_path_input(prompt_title, allow_picker=True, is_folder=True)
        
        if not folder_path:
            break
        
        if folder_path not in folders:
            folders.append(folder_path)
            print(f"  ✅ Added: {folder_path.name}")
        else:
            print(f"  ⚠️  Already added: {folder_path.name}")
        
        counter += 1
    
    return folders


def print_statistics(destination_root):
    """
    Print statistics about destination folder contents
    """
    print("\n" + "="*50)
    print("📊 Destination Folder Statistics")
    print("="*50)
    
    try:
        dest_path = Path(destination_root)
        subfolders = [f for f in dest_path.iterdir() if f.is_dir()]
        
        if not subfolders:
            print("⚠️  No subfolders found\n")
            return
        
        total_folders = len(subfolders)
        total_files = 0
        
        print(f"📁 Found {total_folders} folder(s) in '{dest_path.name}':\n")
        
        for folder in sorted(subfolders):
            try:
                files_in_folder = list(folder.glob('*'))
                file_count = len([f for f in files_in_folder if f.is_file()])
                print(f"  📂 {folder.name}: {file_count} file(s)")
                total_files += file_count
            except Exception as e:
                print(f"  ⚠️  Could not read '{folder.name}': {e}")
                logger.error(f"Error reading folder {folder}: {e}")
        
        print(f"\n{'='*50}")
        print(f"📊 Overall Summary:")
        print(f"  Total folders: {total_folders}")
        print(f"  Total files: {total_files}")
        print("="*50 + "\n")
        
        logger.info(f"Statistics: {total_folders} folders, {total_files} files")
        
    except Exception as e:
        print(f"❌ Error calculating statistics: {e}\n")
        logger.error(f"Statistics calculation failed: {e}")


def organize_files(source_folders, destination_root):
    """
    Main file organization function using fuzzy name matching
    """
    print("\n" + "="*50)
    print("🔄 Starting file organization...")
    print("="*50 + "\n")
    
    destination_root = Path(destination_root)
    
    # Get existing destination folders
    try:
        existing_dest_folders = [f.name for f in destination_root.iterdir() if f.is_dir()]
    except FileNotFoundError:
        print(f"❌ Destination folder not found: {destination_root}\n")
        logger.error(f"Destination folder not found: {destination_root}")
        return
    
    moved_count = 0
    skipped_count = 0
    error_count = 0
    
    # Process each source folder
    for source_idx, source_folder in enumerate(source_folders, 1):
        source_path = Path(source_folder)
        print(f"\n📁 [{source_idx}/{len(source_folders)}] Processing: {source_path.name}")
        
        try:
            files = [f for f in source_path.iterdir() if f.is_file()]
        except Exception as e:
            print(f"  ❌ Cannot access folder: {e}")
            logger.error(f"Cannot access source folder {source_path}: {e}")
            error_count += 1
            continue
        
        for file_idx, source_file in enumerate(files, 1):
            base_name = get_base_name(source_file.name)
            
            if not base_name:
                print(f"  ⏭️  [{file_idx}/{len(files)}] Skipped: {source_file.name} (no valid base name)")
                logger.warning(f"Could not extract base name from: {source_file.name}")
                skipped_count += 1
                continue
            
            exact_match_path = destination_root / base_name
            target_folder = None
            
            # 1. Check for exact match
            if exact_match_path.is_dir():
                target_folder = exact_match_path
                print(f"  ✅ [{file_idx}/{len(files)}] {source_file.name}")
                print(f"     └─ Exact match: '{base_name}'")
            
            # 2. Fuzzy match if no exact match
            else:
                if not FUZZ_AVAILABLE:
                    print(f"  ⏭️  [{file_idx}/{len(files)}] Skipped: {source_file.name} (rapidfuzz not available)")
                    skipped_count += 1
                    continue
                
                best_match = process.extractOne(base_name, existing_dest_folders, scorer=fuzz.WRatio)
                
                if best_match and best_match[1] >= SIMILARITY_THRESHOLD:
                    suggestion = best_match[0]
                    score = best_match[1]
                    
                    print(f"\n  📄 {source_file.name}")
                    print(f"     Base name: '{base_name}'")
                    print(f"     Similar folder found: '{suggestion}' ({score}% match)")
                    
                    while True:
                        choice = input("     Move here? (y/n/c=create new): ").lower().strip()
                        if choice == 'y':
                            target_folder = destination_root / suggestion
                            break
                        elif choice == 'n':
                            target_folder = None
                            break
                        elif choice == 'c':
                            target_folder = exact_match_path
                            break
                        else:
                            print("     ⚠️  Invalid choice. Try: y, n, or c")
                else:
                    print(f"  ⏭️  [{file_idx}/{len(files)}] Skipped: {source_file.name}")
                    print(f"     └─ No similar folder for '{base_name}'")
                    logger.info(f"No matching folder for: {base_name}")
                    skipped_count += 1
                    continue
            
            # 3. Execute move
            if target_folder:
                try:
                    # Create folder if needed
                    if not target_folder.exists():
                        target_folder.mkdir(parents=True, exist_ok=True)
                        logger.info(f"Created new folder: {target_folder}")
                        if target_folder.name not in existing_dest_folders:
                            existing_dest_folders.append(target_folder.name)
                    
                    destination_file = target_folder / source_file.name
                    
                    # Handle name conflicts
                    if destination_file.exists():
                        destination_file = handle_name_conflict(destination_file)
                    
                    shutil.move(str(source_file), str(destination_file))
                    print(f"     └─ Moved to: {target_folder.name}")
                    logger.info(f"Moved: {source_file} → {destination_file}")
                    moved_count += 1
                
                except Exception as e:
                    print(f"     ❌ Error: {e}")
                    logger.error(f"Failed to move {source_file}: {e}")
                    error_count += 1
            else:
                skipped_count += 1
    
    # Summary
    print("\n" + "="*50)
    print("🎉 Organization Complete!")
    print("="*50)
    print(f"  ✅ Moved:   {moved_count}")
    print(f"  ⏭️  Skipped: {skipped_count}")
    print(f"  ❌ Errors:  {error_count}")
    print("="*50 + "\n")
    
    logger.info(f"Organization complete: {moved_count} moved, {skipped_count} skipped, {error_count} errors")


def get_options(interactive=True):
    if interactive:
        run()
    return None


def execute(options, dry_run=False):
    return {"error": "Smart Organizer requires interactive CLI (menu option 7)"}


def run():
    """Main entry point for the organizer"""
    print("\n" + "="*50)
    print("🗂️  SMART FILE ORGANIZER")
    print("="*50 + "\n")
    
    if not FUZZ_AVAILABLE:
        print("⚠️  rapidfuzz library not installed!")
        print("💡 Install it with: pip install rapidfuzz\n")
        return
    
    # Get source folders
    print("📂 Step 1: Select source folder(s)")
    print("(You can select multiple folders - press Cancel when done)\n")
    
    source_folders = get_multiple_folders("📂 Select source folder")
    
    if not source_folders:
        print("❌ No source folders selected.\n")
        return
    
    # Get destination root folder
    print(f"\n✅ Selected {len(source_folders)} source folder(s)")
    print("\n📂 Step 2: Select destination root folder")
    print("(Where beneficiary/category subfolders are located)\n")
    
    destination_root = get_path_input(
        "📂 Select destination folder",
        allow_picker=True,
        is_folder=True
    )
    
    if not destination_root:
        print("❌ No destination folder selected.\n")
        return
    
    # Display summary
    print("\n" + "="*50)
    print("📋 Summary:")
    print("="*50)
    print(f"  📁 Source folders: {len(source_folders)}")
    for idx, folder in enumerate(source_folders, 1):
        print(f"     {idx}. {folder}")
    print(f"\n  📂 Destination root: {destination_root}")
    print("="*50 + "\n")
    
    # Confirm before proceeding
    confirm = input("Proceed with file organization? (y/n): ").lower().strip()
    if confirm != 'y':
        print("❌ Operation cancelled.\n")
        return
    
    # Organize files
    organize_files(source_folders, destination_root)
    
    # Show statistics
    if input("\nShow statistics of destination folder? (y/n): ").strip().lower() == 'y':
        print_statistics(destination_root)
    
    print("✅ Done!\n")


if __name__ == "__main__":
    run()
