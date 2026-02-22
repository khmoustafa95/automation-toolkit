# Copilot Instructions for NGO Automation Toolkit

## 🎯 Project Overview

**NGO Automation Toolkit** is a modular Python CLI application for automating repetitive PDF and data operations. Users interact through a numbered menu system, each script is independent with a `run()` function entry point.

### Core Architecture
- **Entry point:** `src/main.py` - menu system that imports and calls module `run()` functions
- **Modules:** `src/modules/` - 10 independent automation scripts with consistent patterns
- **Utilities:** `src/utils/` - 5 shared modules (logger, path_picker, pdf_utils, excel_utils, file_utils)
- **Logging:** Centralized to `logs/` directory with daily date-stamped files
- **Dependencies:** pypdf (PDF operations), pandas (Excel), Pillow (images), thefuzz (matching), PyYAML (config)

## 📋 Essential Patterns & Conventions

### Module Structure
All automation scripts follow this pattern from `src/modules/template.py`:
```python
def run():
    """Main execution function called from menu"""
    # Input handling → Validation → Processing → Logging
    # Always include: try-except, user feedback (emoji status), logger.info/error
    
if __name__ == "__main__":
    run()  # Enables standalone testing
```

### Path Handling
- **Use `pathlib.Path`** exclusively (not string paths)
- Always add sys.path insert at module top: `sys.path.insert(0, str(Path(__file__).parent.parent))`
- Use file_utils for path validation: `from utils.file_utils import validate_path_exists`
- Strip quotes from user input: `.strip('"')`

### Shared Utilities (Use These!)

#### PDF Operations
```python
from utils.pdf_utils import (
    parse_page_selection,      # Parse "1,3-5" into set
    is_valid_pdf,             # Validate PDF files
    get_pdf_page_count,       # Get total pages
    extract_pages_from_pdf,   # Extract with error handling
    rotate_pdf_pages,         # Rotate pages in PDF
    get_duplicate_filename    # Generate safe filenames
)
```

#### Excel Operations
```python
from utils.excel_utils import (
    validate_excel_file,       # Check if Excel file
    read_excel_safe,          # Read with error handling
    get_column_selection_ui,  # Interactive column picker
    safe_get_value,           # Handle NaN/None values
    get_numeric_value,        # Convert to number safely
    find_row_by_column_value, # Search in DataFrame
    remove_duplicate_rows     # Clean duplicates
)
```

#### File Operations
```python
from utils.file_utils import (
    validate_path_exists,         # Check path exists
    validate_folder_not_empty,    # Check folder has files
    get_safe_filename,            # Sanitize filename
    get_duplicate_filename,       # Generate conflict-free name
    safe_delete_file,            # Delete with confirmation
    create_backup,               # Create backups
    list_files_tree              # Display folder tree
)
```

### Logging
```python
from utils.logger import setup_logger
logger = setup_logger()
logger.info("Operation completed")
logger.error(f"Error message: {e}")
```
Logs go to `logs/toolkit_YYYYMMDD.log` (auto-created). File handler logs everything, console logs only warnings+.

### User Interface Patterns
- Use emoji for status: `✅ ❌ ⚠️ 🔄 📝 📚 ✂️ 📂 💾`
- Clear headers: `print("\n" + "="*50 + "\nTOPIC")`
- Confirmation before destructive ops: `input("⚠️  Overwrite? (y/n): ")`
- Show found items before processing: `print(f"Found {len(files)} file(s):")`
- Error messages go to console + logger, show friendly message not traceback

## 🔧 When Adding New Features

### Adding a New Automation Script
1. **Copy `src/modules/template.py`** to `src/modules/new_script.py`
2. **Implement `run()` function** following the template pattern
3. **Import in `src/main.py`**: `from modules import new_script`
4. **Add menu entry** in `display_menu()` - maps key to (name, new_script.run)
5. **Test standalone**: `python src/modules/new_script.py`

### Error Handling Requirements
- **Every function** needs try-except around user inputs and file operations
- **Catch specific exceptions** (not bare `except:`)
- **Show user-friendly messages** - technical details go to logger only
- **KeyboardInterrupt** should be caught separately with graceful exit message

### Configuration System (Planned)
- Intended: YAML files in `config/` directory
- Future scripts should accept config override parameters
- Avoid hardcoding paths or preferences

## ⚠️ Critical Constraints

### Forbidden Patterns
- ❌ Don't use `os.system()` for operations (subprocess if needed with proper security)
- ❌ Don't hardcode absolute paths
- ❌ Don't use `import *` or wildcard imports
- ❌ Don't ignore errors silently (`except: pass`)

### File Operations
- ✅ Always use context managers (`with` statements)
- ✅ Validate file permissions before operations
- ✅ Use UTF-8 encoding explicitly when reading/writing text

### User Input
- Current: Users type file paths manually (tedious limitation)
- **Future improvement:** Add tkinter.filedialog for file/folder selection instead of typing
- Always strip whitespace and handle quoted paths

## 🚀 Running & Testing

```bash
# Activate venv
.venv\Scripts\activate  # Windows

# Run main menu
python src/main.py

# Test single script
python src/modules/pdf_rename.py

# Install deps
pip install -r requirements.txt
```

**Last successful run:** Exit code 0 (scripts execute without errors when dependencies installed)

## 📚 Key Files Reference

| File | Purpose | Key Patterns |
|------|---------|--------------|
| `src/main.py` | Menu entry point | sys.path setup, script dict, menu display |
| `src/modules/template.py` | New script template | run() function structure, exception handling |
| `src/utils/logger.py` | Logging setup | Dual handlers (file + console), daily rotation |
| `src/modules/pdf_*.py` | Implementation examples | Path validation, user confirmation, PyPDF2/Pillow usage |

## 💡 Design Rationale

- **Modular structure** = easier testing, maintenance, and team collaboration if NGO scales usage
- **CLI with menu** = faster for power users vs GUI (GUI may be added as option later)
- **PyPDF2 over PyMuPDF** = lighter, simpler API, sufficient for NGO needs
- **Separate logs** = audit trail of operations without cluttering code
- **Template pattern** = onboarding new automation scripts is straightforward
