# Bulk File Renamer from Excel - Optimization Summary

## What's New: Option [10] - Rename Files from Excel

A powerful bulk file renaming tool that supports **any file type** (images, documents, audio, video, archives, etc.), powered by Excel data.

---

## Key Optimizations Applied

### 1. **Multi-Format Support** ⭐

**Original:** Only images (images/jpg, .png, .gif)
```python
# Limited to image types
```

**Optimized:** Supports ALL file types
```python
def get_supported_extensions():
    return {
        'Images': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp'],
        'Documents': ['.pdf', '.doc', '.docx', '.txt', '.xlsx'],
        'Audio': ['.mp3', '.wav', '.flac', '.aac', '.ogg'],
        'Video': ['.mp4', '.avi', '.mkv', '.mov', '.wmv'],
        'Archives': ['.zip', '.rar', '.7z', '.tar', '.gz'],
        'Other': []  # Catch-all
    }
```

✅ Works with any file extension
✅ Clear categorization for users

---

### 2. **Case-Insensitive File Search**

**New Feature:**
```python
def find_file_in_folder(folder, filename):
    # Try exact match first
    exact_path = folder / filename
    if exact_path.exists():
        return exact_path
    
    # Try case-insensitive search
    for file in folder.iterdir():
        if file.name.lower() == filename.lower():
            return file
    
    return None
```

✅ Finds files even if case doesn't match
✅ More robust filename matching

---

### 3. **Project Integration**

✅ Modular `run()` function pattern
✅ Added to main menu as option [10]
✅ Uses project's centralized logging
✅ Uses path_picker utility

---

### 4. **Removed Custom Logging**

**Before:**
```python
logging.basicConfig(
    filename='image_renaming.log'
)
```

**After:**
```python
from utils.logger import setup_logger
logger = setup_logger()
# Uses project's logs/toolkit_YYYYMMDD.log
```

✅ Single audit trail
✅ Consistent with project standards

---

### 5. **Better Path Handling**

**Before:**
```python
old_path = os.path.join(images_folder, original_filename)
file_extension = os.path.splitext(original_filename)[1]
new_path = os.path.join(images_folder, new_filename)
```

**After:**
```python
old_path = find_file_in_folder(files_folder, filename)
file_ext = old_path.suffix
new_path = old_path.parent / new_filename
```

✅ Modern `pathlib.Path` syntax
✅ Cleaner, safer code

---

### 6. **Improved Error Handling**

**Before:**
```python
except Exception as e:
    logger.error(f"Could not rename...")
```

**After:**
```python
try:
    # ... processing ...
except Exception as e:
    print(f"  ❌ Error: {filename} ({e})")
    error_count += 1
    logger.error(f"Failed to rename {filename}: {e}")
```

✅ Specific error messages
✅ Clear error tracking
✅ Users see what went wrong

---

### 7. **Better Column Selection UI**

**Before:**
```python
name_col = int(input("Enter column number: "))
image_cols_str = input("Enter columns (comma-separated): ")
```

**After:**
```python
print("📋 Excel Columns:")
for idx, col in enumerate(df.columns, 1):
    print(f"  [{idx}] {col}")

name_col = int(input("🔢 Column for names: ").strip())
file_cols_str = input("🔢 Columns for filenames: ").strip()
```

✅ Clear column display
✅ Emoji-driven interface
✅ `.strip()` for robust input

---

### 8. **Comprehensive Summary Before Action**

**Added Feature:**
```python
print("📋 Summary:")
print(f"  📊 Excel file: {excel_path.name}")
print(f"  📁 Files folder: {files_folder.name}")
print(f"  📝 Name column: {df.columns[name_col_idx]}")
print(f"  📄 File columns: {len(file_cols_idx)}")
print(f"  📊 Rows to process: {len(df)}")

confirm = input("Proceed with renaming? (y/n): ").strip().lower()
```

✅ Users see exactly what will happen
✅ Confirmation before destructive action

---

### 9. **Progress Tracking**

**Before:**
```python
print(f"SUCCESS: Renamed '{original_filename}' to '{new_filename}'")
# No indication of progress
```

**After:**
```python
print(f"  ✅ {old_path.name} → {new_filename}")
# Plus detailed summary at end
```

✅ Clear status indicators
✅ Final summary with all counts

---

### 10. **Better File Conflict Handling**

**Before:**
```python
counter = 1
while os.path.exists(new_path):
    new_filename = f"{clean_name}_{image_counter}_copy{counter}{file_extension}"
    new_path = os.path.join(images_folder, new_filename)
    counter += 1
```

**After:**
```python
counter = 1
while new_path.exists():
    new_filename = f"{clean_name}_{file_counter}_copy{counter}{file_ext}"
    new_path = old_path.parent / new_filename
    counter += 1
```

✅ Cleaner conflict resolution
✅ Uses pathlib for operations

---

### 11. **Better Filename Sanitization**

**Before:**
```python
return re.sub(r'[\\/*?:"<>|]', '_', name).strip()
```

**After:**
```python
sanitized = re.sub(r'[\\/*?:"<>|]', '_', name).strip()
sanitized = sanitized.strip('. ')  # Remove leading/trailing dots
return sanitized
```

✅ Also removes leading/trailing dots
✅ More defensive against edge cases

---

### 12. **File Type Information Display**

**New Feature:**
```python
print("\n📄 Supported file types:")
ext_dict = get_supported_extensions()
for category, exts in ext_dict.items():
    if exts:
        print(f"  {category}: {', '.join(exts)}")
```

✅ Users see what types are supported
✅ Better transparency

---

## Feature Comparison

| Feature | Original | Optimized |
|---------|----------|-----------|
| **File types** | Images only | ✅ All types |
| **File search** | Exact match only | ✅ Case-insensitive |
| **Logging** | Separate file | ✅ Project logger |
| **Path handling** | os.path | ✅ pathlib.Path |
| **Column display** | List only | ✅ With indicators |
| **Pre-action summary** | ❌ No | ✅ Yes |
| **Progress display** | Minimal | ✅ With emoji |
| **Error details** | Generic | ✅ Specific |
| **Menu integration** | ❌ No | ✅ Yes (option 10) |
| **Filename cleanup** | Basic | ✅ Advanced |
| **Supported formats** | Limited | ✅ Listed for users |

---

## Usage in Your App

**From main menu:**
```
🤖  NGO AUTOMATION TOOLKIT

  [10] 📝 Rename files from Excel  ← NEW
```

### Example Workflow

**Scenario:** Rename 200 beneficiary photos + documents from Excel

**Step 1:** Select Excel file with beneficiary names

**Step 2:** View columns and select:
```
📋 Excel Columns:

  [1] ID
  [2] Name
  [3] Photo_Filename
  [4] ID_Document
  [5] Email

🔢 Column for names: 2
🔢 Columns for filenames (comma-separated): 3,4
```

**Step 3:** Select folder with files (photos + documents mixed)

**Step 4:** Review summary:
```
📋 Summary:
  📊 Excel file: beneficiaries.xlsx
  📁 Files folder: Documents
  📝 Name column: Name
  📄 File columns: 2
  📊 Rows to process: 200
```

**Step 5:** Processing:
```
🔄 Processing files...

  ✅ IMG_001.jpg → Ahmed_1.jpg
  ✅ scan_2024_01.pdf → Ahmed_2.pdf
  ✅ IMG_002.jpg → Fatima_1.jpg
  ⚠️  Not found: photo_hassan.jpg (row 5)
  ✅ ID_004.pdf → Hassan_2.pdf
```

**Step 6:** Summary:
```
🎉 Renaming Complete!
  ✅ Renamed:  198
  ⏭️  Skipped:  0
  ⚠️  Not found: 2
  ❌ Errors:   0
```

---

## Supported File Types

**Images:** jpg, jpeg, png, gif, bmp, webp, tiff, svg
**Documents:** pdf, doc, docx, txt, xlsx, xls, ppt, pptx
**Audio:** mp3, wav, flac, aac, ogg, wma, m4a
**Video:** mp4, avi, mkv, mov, wmv, flv, webm
**Archives:** zip, rar, 7z, tar, gz
**Other:** Any extension works

---

## Use Cases for NGO

✅ **Rename beneficiary photos** - Organize by name from database
✅ **Organize mixed documents** - Photos + IDs + receipts
✅ **Bulk rename surveys** - From KoboToolbox exports
✅ **Media organization** - Any mix of file types
✅ **Archive cleanup** - Rename and organize archives
✅ **Donation receipts** - Rename with donor names

---

## No New Dependencies
✅ Uses pandas (already installed)
✅ Uses openpyxl (already installed)
✅ Standard library only (pathlib, re)
