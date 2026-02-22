# PROJECT MEMORY BANK

## 📊 PROJECT OVERVIEW

**Name:** NGO Automation Toolkit  
**Purpose:** Automate repetitive PDF and data operations for NGO work  
**Developer:** Data Officer at NGO  
**Primary Users:** Self (may expand to colleagues)  
**OS:** Windows  
**IDE:** VS Code with Continue extension  

---

## 🏗️ ARCHITECTURE

### Project Structure
src/ ├── main.py # Menu system entry point ├── modules/ # Individual automation scripts │ ├── init.py │ ├── template.py # Base template for new scripts │ ├── pdf_rename.py │ ├── pdf_combine.py │ └── pdf_extract_pages.py └── utils/ ├── logger.py # Logging utility └── file_handler.py # (planned) File picker utility


### Key Patterns
- Each script has a `run()` function
- Centralized menu in `main.py`
- Logging to `logs/` directory
- Virtual environment: `venv/`

---

## 🔧 CURRENT IMPLEMENTATION

### Completed Features
- ✅ Batch PDF renaming
- ✅ PDF combining/merging
- ✅ PDF page extraction
- ✅ Logging system
- ✅ Menu-based interface

### In Progress
- 🔄 GUI file picker integration
- 🔄 Configuration file system

### Planned Features
- 📋 Excel/CSV operations
- 📋 Email automation
- 📋 File organization tools
- 📋 Data validation scripts

---

## 🐛 KNOWN ISSUES

1. Users must type file paths manually (tedious and error-prone)
   - **Solution:** Add tkinter file dialog
   
2. No input validation for page numbers in extract_pages.py
   - **TODO:** Add range validation

3. No config file for user preferences
   - **TODO:** Create YAML config system

---

## 💡 DESIGN DECISIONS

### Why These Choices?

**Q: Why separate modules instead of one big file?**  
A: Easier to maintain, test, and expand. Each script is independent.

**Q: Why PyPDF2 instead of PyMuPDF?**  
A: Lighter weight, simpler API, sufficient for our needs.

**Q: Why YAML for configs?**  
A: Human-readable, easy to edit, standard in Python projects.

**Q: Why not use GUI (tkinter/PyQt)?**  
A: CLI is faster for power users; GUI may be added later as option.

---

## 🎯 USER WORKFLOW

1. User runs `python src/main.py`
2. Menu displays numbered options
3. User selects number
4. Script prompts for inputs (files/folders/settings)
5. Script executes with progress feedback
6. Results displayed + logged
7. Return to menu or exit

---

## 📝 CODING CONVENTIONS

- **Imports:** Standard lib → Third-party → Local
- **Naming:** snake_case for functions/variables
- **Docstrings:** Google style
- **Max line length:** 88 characters (Black formatter)
- **Quotes:** Single quotes for strings (unless containing single quote)

---

## 🔐 SECURITY CONSIDERATIONS

- No external API calls (offline tool)
- File operations limited to user-selected directories
- No credential storage (yet - may add email feature later)
- Input sanitization for file names

---

## 📊 DEPENDENCIES

### Current (requirements.txt)
PyPDF2==3.0.1 PyYAML==6.0.1 Pillow==10.1.0


### Considering
- `tkinter` (standard library - for file dialogs)
- `openpyxl` (for Excel operations)
- `pandas` (if heavy data work needed)

---

## 🎓 DEVELOPER NOTES

### Common Tasks

**Add new automation script:**
1. Copy `src/modules/template.py`
2. Rename and implement `run()` function
3. Import in `src/main.py`
4. Add to menu dict

**Test script standalone:**
```bash
python -m src.modules.pdf_rename

Check logs:

    Location: logs/toolkit_YYYYMMDD.log
    Format: Timestamp | Level | Message


 FUTURE VISION
Phase 2 Goals

    Config file for user preferences (default paths, naming patterns)
    GUI file picker
    Progress bars for long operations
    Undo functionality

Phase 3 Goals

    Package as executable (.exe)
    Share with colleagues
    Add authentication/user profiles
    Cloud backup integration (?)

📞 EXTERNAL RESOURCES

    Documentation: (will add README with examples)
    Issue Tracking: (mental notes for now, may use GitHub Issues)
    Version Control: (not set up yet - should add Git)

Last Updated: [Date]
Next Review: When adding major features


---

### **📄 File 3: `.ai/conventions.md`**

```markdown
# CODING CONVENTIONS

## 📋 Python Style Guide

Follow PEP 8 with these modifications:

### Formatting
- Line length: 88 characters (Black default)
- Indentation: 4 spaces
- Quotes: Single quotes (unless double needed)
- Trailing commas: Yes (in multi-line structures)

### Imports
```python
# Standard library
import sys
import os
from pathlib import Path

# Third-party
from PyPDF2 import PdfReader, PdfWriter

# Local
from utils.logger import setup_logger

Function Structure

def function_name(param: str) -> bool:
    """
    Brief description.
    
    Args:
        param: Description
        
    Returns:
        Description
        
    Raises:
        ValueError: When...
    """
    try:
        # Implementation
        return True
    except Exception as e:
        logger.error(f"Error in function_name: {e}")
        raise


Error Messages

# ✅ Good
print("❌ File not found. Please check the path and try again.")

# ❌ Bad
print("Error: FileNotFoundError at line 42")

Logging
# ✅ Always log important events
logger.info("User renamed 15 PDFs")
logger.error(f"Failed to process {file_name}: {error}")

# ❌ Don't log everything
# logger.debug("Entered function")  # Too verbose

🎯 Module Template

Every new script should follow this pattern:
"""
[Script Name]
[Brief description of what it does]
"""

from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.logger import setup_logger

logger = setup_logger()


def run():
    """Main entry point called from menu"""
    print("\n" + "="*50)
    print("🔧 [SCRIPT NAME]")
    print("="*50 + "\n")
    
    try:
        # Get user input
        # Process files
        # Show results
        
        logger.info("[Script Name] completed successfully")
        
    except KeyboardInterrupt:
        print("\n⚠️  Cancelled by user\n")
    except Exception as e:
        print(f"\n❌ Error: {e}\n")
        logger.error(f"[Script Name] failed: {e}")


def helper_function():
    """Helper functions go here"""
    pass


if __name__ == "__main__":
    run()

🚫 Anti-Patterns to Avoid

# ❌ BAD: Silent error handling
try:
    dangerous_operation()
except:
    pass

# ✅ GOOD: Explicit error handling
try:
    dangerous_operation()
except FileNotFoundError as e:
    logger.error(f"File not found: {e}")
    print("❌ Could not find the file")
    return


# ❌ BAD: String path manipulation
path = "C:\\Users\\Documents\\" + filename

# ✅ GOOD: pathlib
path = Path("C:/Users/Documents") / filename


# ❌ BAD: Manual file handling
f = open('file.txt')
data = f.read()
f.close()

# ✅ GOOD: Context manager
with open('file.txt', 'r', encoding='utf-8') as f:
    data = f.read()


---

## 🔧 **STEP 2: Configure Continue to Read These Files**

### **Option A: Add to Continue Settings**

1. In VS Code, open Continue
2. Click settings icon (⚙️)
3. Edit `config.json`:

```json
{
  "models": [
    {
      "title": "Groq Llama",
      "provider": "groq",
      "model": "llama-3.1-70b-versatile",
      "apiKey": "your-api-key"
    }
  ],
  "systemMessage": "You are an expert Python developer helping with an NGO automation project. Read and strictly follow the rules in .ai/rules.md and remember context from .ai/memorybank.md. Never invent information - if unsure, ask for clarification.",
  "contextProviders": [
    {
      "name": "code",
      "params": {}
    },
    {
      "name": "docs",
      "params": {}
    },
    {
      "name": "folder",
      "params": {
        "folders": [".ai"]
      }
    }
  ],
  "slashCommands": [
    {
      "name": "rules",
      "description": "Review project rules",
      "run": "Read .ai/rules.md and summarize the key points"
    },
    {
      "name": "memory",
      "description": "Check project memory",
      "run": "Read .ai/memorybank.md and tell me the current project status"
    }
  ]
}