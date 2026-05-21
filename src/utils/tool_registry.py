"""Tool metadata for CLI menu and GUI forms."""

TOOL_REGISTRY = {
    "pdf_rename": {
        "id": "1",
        "title": "Rename PDFs",
        "title_ar": "إعادة تسمية PDF",
        "category": "PDF",
        "module": "modules.pdf_rename",
        "description": "Rename all PDFs in a folder with sequential numbering.",
        "destructive": True,
        "supports_dry_run": True,
        "fields": [
            {"name": "folder", "type": "folder", "label": "PDF folder", "required": True},
            {"name": "prefix", "type": "text", "label": "Filename prefix", "default": "renamed"},
        ],
    },
    "pdf_combine": {
        "id": "2",
        "title": "Combine PDFs",
        "title_ar": "دمج PDF",
        "category": "PDF",
        "module": "modules.pdf_combine",
        "description": "Merge all PDFs in a folder into one file.",
        "destructive": False,
        "fields": [
            {"name": "folder", "type": "folder", "label": "PDF folder", "required": True},
            {"name": "output_name", "type": "text", "label": "Output name (no .pdf)", "default": "combined"},
        ],
    },
    "pdf_extract_pages": {
        "id": "3",
        "title": "Extract Pages",
        "title_ar": "استخراج صفحات",
        "category": "PDF",
        "module": "modules.pdf_extract_pages",
        "description": "Extract specific pages from one PDF.",
        "fields": [
            {"name": "pdf_file", "type": "file", "label": "PDF file", "required": True, "filetypes": [("PDF", "*.pdf")]},
            {"name": "pages", "type": "text", "label": "Pages (e.g. 1-5,10)", "required": True},
            {"name": "output_name", "type": "text", "label": "Output name", "default": ""},
        ],
    },
    "pdf_extract_batch": {
        "id": "4",
        "title": "Batch Extract",
        "title_ar": "استخراج دفعي",
        "category": "PDF",
        "module": "modules.pdf_extract_batch",
        "description": "Extract the same pages from every PDF in a folder.",
        "fields": [
            {"name": "input_folder", "type": "folder", "label": "Input folder", "required": True},
            {"name": "output_folder", "type": "folder", "label": "Output folder", "required": True},
            {"name": "pages", "type": "text", "label": "Pages", "required": True},
        ],
    },
    "pdf_rotate": {
        "id": "5",
        "title": "Rotate Pages",
        "title_ar": "تدوير PDF",
        "category": "PDF",
        "module": "modules.pdf_rotate",
        "description": "Rotate PDF pages by 90, 180, or 270 degrees.",
        "fields": [
            {"name": "input_folder", "type": "folder", "label": "Input folder", "required": True},
            {"name": "output_folder", "type": "folder", "label": "Output folder", "required": True},
            {"name": "rotation", "type": "choice", "label": "Degrees", "choices": ["90", "180", "270"], "default": "90"},
            {"name": "min_pages", "type": "number", "label": "Min pages", "default": "8"},
        ],
    },
    "pdf_split": {
        "id": "6",
        "title": "Split PDFs",
        "title_ar": "تقسيم PDF",
        "category": "PDF",
        "module": "modules.pdf_split",
        "description": "Split PDFs into smaller files by page count.",
        "fields": [
            {"name": "input_folder", "type": "folder", "label": "Input folder", "required": True},
            {"name": "output_folder", "type": "folder", "label": "Output folder", "required": True},
            {"name": "pages_per_file", "type": "number", "label": "Pages per file", "required": True},
            {"name": "naming_pattern", "type": "text", "label": "Pattern", "default": "split_{number}_{part}"},
        ],
    },
    "file_organizer": {
        "id": "7",
        "title": "Smart Organizer",
        "title_ar": "منظم الملفات",
        "category": "Files",
        "module": "modules.file_organizer",
        "description": "Match files to folders using fuzzy name matching.",
        "destructive": True,
        "supports_dry_run": True,
        "cli_only": True,
        "fields": [],
    },
    "folder_analyzer": {
        "id": "8",
        "title": "Folder Analysis",
        "title_ar": "تحليل المجلدات",
        "category": "Files",
        "module": "modules.folder_analyzer",
        "description": "Show file counts per subfolder.",
        "fields": [
            {"name": "folder", "type": "folder", "label": "Folder to analyze", "required": True},
        ],
    },
    "folder_creator": {
        "id": "9",
        "title": "Folder Creator",
        "title_ar": "إنشاء مجلدات",
        "category": "Files",
        "module": "modules.folder_creator",
        "description": "Create folders from unique Excel column values.",
        "fields": [
            {"name": "excel_file", "type": "file", "label": "Excel file", "required": True},
            {"name": "column_index", "type": "number", "label": "Column number (1-based)", "required": True},
            {"name": "output_folder", "type": "folder", "label": "Output folder", "required": True},
        ],
    },
    "file_renamer": {
        "id": "10",
        "title": "File Renamer",
        "title_ar": "إعادة تسمية الملفات",
        "category": "Files",
        "module": "modules.file_renamer",
        "description": "Rename files using Excel mapping.",
        "destructive": True,
        "supports_dry_run": True,
        "cli_only": True,
        "fields": [],
    },
    "arabic_name_matcher": {
        "id": "11",
        "title": "Arabic Name Similarity",
        "title_ar": "تشابه الأسماء العربية",
        "category": "Data",
        "module": "modules.arabic_name_matcher",
        "description": "Find similar Arabic names in Excel.",
        "fields": [
            {"name": "excel_file", "type": "file", "label": "Excel file", "required": True},
            {"name": "column_index", "type": "number", "label": "Name column (1-based)", "required": True},
            {"name": "start_row", "type": "number", "label": "Start row (0-based)", "default": "0"},
            {"name": "batch_size", "type": "number", "label": "Batch size (0=all)", "default": "0"},
            {"name": "threshold", "type": "number", "label": "Similarity %", "default": "90"},
        ],
    },
}


def get_tool(tool_id: str) -> dict | None:
    for meta in TOOL_REGISTRY.values():
        if meta["id"] == tool_id or meta.get("module", "").endswith(tool_id):
            return meta
    if tool_id in TOOL_REGISTRY:
        return TOOL_REGISTRY[tool_id]
    return None


def list_by_category() -> dict[str, list]:
    cats: dict[str, list] = {}
    for key, meta in TOOL_REGISTRY.items():
        cat = meta["category"]
        cats.setdefault(cat, []).append((key, meta))
    for cat in cats:
        cats[cat].sort(key=lambda x: x[1]["id"])
    return cats
