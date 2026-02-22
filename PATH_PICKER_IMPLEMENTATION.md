# Path Picker Implementation Summary

## What's New

All PDF scripts now support **interactive file/folder selection** using tkinter dialogs instead of requiring users to type paths manually.

## Features

✅ **Dialog-based path selection** - Click and browse folders/files
✅ **Fallback to manual input** - Still supports typing paths if needed
✅ **Consistent across all scripts** - Same UX in all 4 PDF modules
✅ **Error handling** - Gracefully handles dialog cancellation
✅ **Opt-in UI** - Users choose between picker (option 1) or typing (option 2)

## Updated Scripts

1. **pdf_rename.py** - Select folder with PDFs
2. **pdf_combine.py** - Select folder with PDFs  
3. **pdf_extract_pages.py** - Select individual PDF file
4. **pdf_rotate.py** - Select input & output folders (NEW)

## New Utility File

**`src/utils/path_picker.py`** - Provides 3 functions:

```python
pick_folder(title)              # Open folder picker dialog
pick_file(title, file_types)    # Open file picker dialog  
get_path_input(prompt, ...)     # Unified input (dialog or manual)
```

## Usage Example

When you run any script, you'll see:

```
📂 Select folder with PDFs
  [1] 📁 Pick from dialog
  [2] ⌨️  Type path manually
Choose (1 or 2): 1
```

Select option 1 to get a native file browser dialog, or option 2 to type the path.

## No Breaking Changes

- All existing scripts still work
- Old manual input method still available as option 2
- No additional dependencies required (tkinter is built-in with Python)

## Why These Optimizations?

| Issue | Solution |
|-------|----------|
| Users typing long paths manually (error-prone) | Dialog picker reduces typos |
| Remembering exact path syntax | Browse visually instead |
| Quoting paths with spaces | Handled automatically |
| New PDF Rotation module | `pdf_rotate.py` integrated as option [4] in menu |

---

**To use:** Just run `python src/main.py` and try option [1] when prompted for a path!
