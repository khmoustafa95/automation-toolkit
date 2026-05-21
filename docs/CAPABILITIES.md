# NGO Automation Toolkit — Capabilities

**Version:** 2.0  
**Last updated:** 2026-05-18  
**Entry points:** `python src/gui/app.py` (GUI) · `python src/main.py` (CLI)

> When adding or changing a tool, update this file, `src/utils/tool_registry.py`, `src/main.py` MENU_OPTIONS, and README.

---

## Tool index

| ID | Name | Category | Destructive | Module |
|----|------|----------|-------------|--------|
| 1 | Rename PDFs | PDF | Yes (renames in place) | `pdf_rename` |
| 2 | Combine PDFs | PDF | Yes (writes new file) | `pdf_combine` |
| 3 | Extract Pages | PDF | No | `pdf_extract_pages` |
| 4 | Batch Extract | PDF | No | `pdf_extract_batch` |
| 5 | Rotate Pages | PDF | No | `pdf_rotate` |
| 6 | Split PDFs | PDF | No | `pdf_split` |
| 7 | Smart Organizer | Files | Yes (moves files) | `file_organizer` |
| 8 | Folder Analysis | Files | No | `folder_analyzer` |
| 9 | Folder Creator | Files | No | `folder_creator` |
| 10 | File Renamer | Files | Yes (renames in place) | `file_renamer` |
| 11 | Arabic Name Similarity | Data | No | `arabic_name_matcher` |

---

## Per-tool details

### 1. Rename PDFs
- **Purpose:** Sequential rename to `prefix_001.pdf`, `prefix_002.pdf`, …
- **Inputs:** Folder with PDFs, prefix (default `renamed`)
- **Outputs:** Renamed files in same folder
- **Dry-run:** Supported

### 2. Combine PDFs
- **Purpose:** Merge all PDFs in a folder (alphabetically) into one file
- **Inputs:** Folder, output basename (default `combined`)
- **Outputs:** `{basename}.pdf` in same folder
- **Notes:** Skips corrupt PDFs; confirms overwrite

### 3. Extract Pages
- **Purpose:** Extract page ranges from a single PDF
- **Inputs:** PDF file, pages (e.g. `1-5,10`), output name
- **Outputs:** New PDF beside source
- **Library:** pypdf via `pdf_utils`

### 4. Batch Extract
- **Purpose:** Same page selection applied to every PDF in a folder
- **Inputs:** Input folder, output folder, page selection
- **Outputs:** One PDF per source file in output folder
- **Library:** pypdf via `pdf_utils`

### 5. Rotate Pages
- **Purpose:** Rotate all pages by 90°, 180°, or 270°
- **Inputs:** Input folder, output folder, degrees, min pages (default 8)
- **Outputs:** `rotated_{original}.pdf` in output folder
- **Library:** pypdf via `pdf_utils`

### 6. Split PDFs
- **Purpose:** Split each PDF into fixed-size page chunks
- **Inputs:** Input/output folders, pages per file, naming pattern (`{number}`, `{part}`)
- **Outputs:** Multiple PDFs per source file
- **Library:** pypdf via `pdf_utils`

### 7. Smart Organizer
- **Purpose:** Fuzzy-match file base names to destination subfolders; move with confirmation
- **Inputs:** One or more source folders, destination root
- **Outputs:** Files moved into matched subfolders
- **Library:** rapidfuzz (WRatio, threshold 80)
- **Dry-run:** Supported

### 8. Folder Analysis
- **Purpose:** Per-subfolder file counts and summary statistics
- **Inputs:** Root folder to analyze
- **Outputs:** Console report only

### 9. Folder Creator
- **Purpose:** Create folders from unique values in an Excel column
- **Inputs:** Excel file, column (1-based picker), output folder
- **Outputs:** New subfolders under output path

### 10. File Renamer
- **Purpose:** Rename files on disk using Excel mapping
- **Inputs:** Excel, files folder, new-name column, old-filename column(s)
- **Outputs:** Renamed files (case-insensitive lookup)
- **Dry-run:** Supported

### 11. Arabic Name Similarity
- **Purpose:** Find similar Arabic names in Excel; batched reports
- **Inputs:** Excel, name column (1-based), start row, batch size, threshold
- **Outputs:** `تقرير_تشابه_من_{start}_الى_{end}.xlsx` next to source
- **Library:** rapidfuzz (`token_sort_ratio`), Arabic normalization in `clean_arabic`

---

## Shared utilities

| Module | Functions |
|--------|-----------|
| `path_picker` | `get_path_input`, `pick_folder`, `pick_file` |
| `pdf_utils` | `parse_page_selection`, `is_valid_pdf`, `get_pdf_page_count`, `extract_pages_from_pdf`, `rotate_pdf_pages`, `split_pdfs_in_folder`, `get_duplicate_filename` |
| `excel_utils` | `validate_excel_file`, `read_excel_safe`, `get_column_selection_ui`, `safe_get_value` |
| `file_utils` | `validate_path_exists`, `validate_folder_not_empty`, `get_safe_filename`, `get_duplicate_filename` |
| `logger` | Daily logs in `logs/toolkit_YYYYMMDD.log` |
| `ui_helpers` | Bilingual strings, `confirm`, `print_banner`, `print_summary` |
| `tool_registry` | Tool metadata for CLI/GUI |
| `config_loader` | `config/config.yaml` load/save |
| `job_runner` | Validate options → dry-run → execute |
| `workflow_runner` | Multi-step presets from `config/workflows/` |

---

## Dependencies

| Package | Used by |
|---------|---------|
| pypdf | All PDF tools |
| pandas, openpyxl, xlrd | Excel tools |
| rapidfuzz | file_organizer, arabic_name_matcher |
| customtkinter | GUI |
| PyYAML | config, workflows, profiles |

---

## Changelog

| Date | Change |
|------|--------|
| 2026-05-18 | v2.0: CAPABILITIES doc, CustomTkinter GUI, unified pypdf/rapidfuzz, config/profiles/workflows, get_options/execute pattern |
