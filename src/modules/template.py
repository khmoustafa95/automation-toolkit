"""
Template for new automation scripts
Copy this file and modify for each new script
"""

from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.logger import setup_logger

logger = setup_logger()


def run():
    """
    Main execution function
    This function will be called from main menu
    """
    print("\n" + "="*50)
    print("🔧 [SCRIPT NAME] - Starting...")
    print("="*50 + "\n")
    
    try:
        # Your automation logic here
        # Example:
        # input_path = input("📂 Enter input file/folder path: ").strip()
        # process_files(input_path)
        
        print("\n✅ Operation completed successfully!\n")
        logger.info("[Script Name] executed successfully")
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Operation cancelled by user.\n")
        logger.info("[Script Name] cancelled by user")
    except Exception as e:
        print(f"\n❌ Error: {e}\n")
        logger.error(f"[Script Name] failed: {e}")
        raise


def process_files(input_path):
    """Helper function - your actual logic"""
    # Implementation here
    pass


if __name__ == "__main__":
    # For standalone testing
    run()