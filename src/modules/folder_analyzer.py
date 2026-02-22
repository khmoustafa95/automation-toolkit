"""
Folder Statistics Analyzer
Analyze and display statistics about folder contents
"""

from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.logger import setup_logger
from utils.path_picker import get_path_input

logger = setup_logger()


def analyze_folder(folder_path):
    """
    Analyze and display statistics about folder contents
    
    Args:
        folder_path: Path object to analyze
    """
    folder_path = Path(folder_path)
    
    if not folder_path.exists():
        print(f"❌ Folder not found: {folder_path}\n")
        logger.error(f"Folder analysis failed: path not found {folder_path}")
        return
    
    if not folder_path.is_dir():
        print(f"❌ Path is not a folder: {folder_path}\n")
        logger.error(f"Folder analysis failed: path is not a directory {folder_path}")
        return
    
    try:
        # Get all subfolders
        subfolders = [f for f in folder_path.iterdir() if f.is_dir()]
        
        if not subfolders:
            print("⚠️  No subfolders found\n")
            logger.info(f"Folder analysis: no subfolders in {folder_path}")
            return
        
        # Analyze each subfolder
        print("\n" + "="*60)
        print(f"📊 Folder Statistics: {folder_path.name}")
        print("="*60 + "\n")
        
        total_folders = len(subfolders)
        total_files = 0
        folder_details = []
        
        print(f"📁 Found {total_folders} subfolder(s):\n")
        
        for subfolder in sorted(subfolders):
            try:
                # Count files in this subfolder (non-recursive)
                files = [f for f in subfolder.iterdir() if f.is_file()]
                file_count = len(files)
                
                # Count subfolders within
                sub_subfolders = [f for f in subfolder.iterdir() if f.is_dir()]
                subfolder_count = len(sub_subfolders)
                
                folder_details.append({
                    'name': subfolder.name,
                    'files': file_count,
                    'subfolders': subfolder_count
                })
                
                total_files += file_count
                
                # Display details
                details = f"   {file_count} file(s)"
                if subfolder_count > 0:
                    details += f", {subfolder_count} subfolder(s)"
                
                print(f"  📂 {subfolder.name}")
                print(f"     {details}")
                
            except PermissionError:
                print(f"  ⚠️  {subfolder.name} (permission denied)")
                logger.warning(f"Permission denied reading: {subfolder}")
            except Exception as e:
                print(f"  ⚠️  {subfolder.name} (error: {e})")
                logger.error(f"Error analyzing {subfolder}: {e}")
        
        # Print summary
        print("\n" + "="*60)
        print("📋 Summary:")
        print("="*60)
        print(f"  Total subfolders: {total_folders}")
        print(f"  Total files: {total_files}")
        
        # Additional statistics
        if folder_details:
            files_per_folder = total_files / total_folders if total_folders > 0 else 0
            print(f"  Average files per folder: {files_per_folder:.1f}")
            
            # Find folder with most files
            max_folder = max(folder_details, key=lambda x: x['files'])
            min_folder = min(folder_details, key=lambda x: x['files'])
            
            print(f"\n  Largest folder: {max_folder['name']} ({max_folder['files']} files)")
            print(f"  Smallest folder: {min_folder['name']} ({min_folder['files']} files)")
        
        print("="*60 + "\n")
        
        logger.info(f"Analyzed {total_folders} folders with {total_files} total files in {folder_path}")
        
    except Exception as e:
        print(f"❌ Error analyzing folder: {e}\n")
        logger.error(f"Folder analysis error: {e}")


def run():
    """Main entry point"""
    print("\n" + "="*60)
    print("📊 FOLDER STATISTICS ANALYZER")
    print("="*60 + "\n")
    
    # Get folder path from user
    folder_path = get_path_input(
        "📂 Select folder to analyze",
        allow_picker=True,
        is_folder=True
    )
    
    if not folder_path:
        print("❌ No folder selected.\n")
        return
    
    # Analyze the folder
    analyze_folder(folder_path)


if __name__ == "__main__":
    run()
