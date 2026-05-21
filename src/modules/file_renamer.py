#!/usr/bin/env python3
"""
NGO Automation Toolkit - Bulk File Renamer
Refactored Version 1.1 | Professional Edition
"""

import re
import sys
from pathlib import Path

# إضافة مسار المشروع الرئيسي لضمان عمل الاستيرادات
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from utils.logger import setup_logger
from utils.path_picker import get_path_input
from utils.excel_utils import (
    validate_excel_file, 
    read_excel_safe, 
    get_column_selection_ui, 
    safe_get_value
)

logger = setup_logger()

def sanitize_filename(name):
    """تنظيف اسم الملف من الرموز غير المسموح بها في الويندوز واللينكس"""
    if not name: return "unnamed"
    # استبدال الرموز الممنوعة بشرطة سفلية _
    sanitized = re.sub(r'[\\/*?:"<>|]', '_', str(name)).strip()
    return sanitized.strip('. ')

def find_file_case_insensitive(folder_path, filename):
    """البحث عن الملف داخل المجلد مع تجاهل حالة الأحرف (A vs a)"""
    folder = Path(folder_path)
    # محاولة المطابقة المباشرة أولاً (للأداء)
    exact = folder / filename
    if exact.exists(): return exact
    
    # البحث اليدوي في حال اختلاف حالة الأحرف
    search_name = filename.lower()
    for file in folder.iterdir():
        if file.is_file() and file.name.lower() == search_name:
            return file
    return None

def process_bulk_rename(df, files_folder, name_col_idx, file_cols_indices):
    """المحرك الرئيسي لعملية إعادة التسمية"""
    stats = {"success": 0, "not_found": 0, "errors": 0, "skipped": 0}
    
    print("\n🚀 Starting transformation...")
    
    # استخدام itertuples لسرعة المعالجة
    for row in df.itertuples(index=True):
        # 1. الحصول على الاسم الجديد وتطهيره
        raw_name = row[name_col_idx + 1] # +1 لأن itertuples يبدأ بـ Index
        new_base_name = sanitize_filename(safe_get_value(raw_name))
        
        if not new_base_name or new_base_name == "unnamed":
            stats["skipped"] += 1
            continue

        file_counter = 1
        # 2. المرور على كل عمود يحتوي على اسم ملف قديم
        for col_idx in file_cols_indices:
            old_name = safe_get_value(row[col_idx + 1])
            if not old_name: continue
            
            old_file_path = find_file_case_insensitive(files_folder, old_name)
            
            if not old_file_path:
                print(f"  ⚠️ Not Found: {old_name}")
                stats["not_found"] += 1
                continue
                
            try:
                # 3. تكوين الاسم الجديد مع الحفاظ على الامتداد
                extension = old_file_path.suffix
                final_name = f"{new_base_name}_{file_counter}{extension}"
                target_path = old_file_path.parent / final_name
                
                # منع التضارب إذا كان الاسم موجوداً مسبقاً
                version = 1
                while target_path.exists():
                    final_name = f"{new_base_name}_{file_counter}_v{version}{extension}"
                    target_path = old_file_path.parent / final_name
                    version += 1
                
                # التنفيذ الفعلي
                old_file_path.rename(target_path)
                print(f"  ✅ {old_name} ➔ {final_name}")
                stats["success"] += 1
                file_counter += 1
                
            except Exception as e:
                logger.error(f"Failed to rename {old_name}: {e}")
                stats["errors"] += 1
    
    return stats

def get_options(interactive=True):
    if not interactive:
        return {}
    run()
    return None


def execute(options, dry_run=False):
    df = options.get("_df")
    if df is None:
        df, err = read_excel_safe(options["excel_file"])
        if df is None:
            return {"error": err}
    name_idx = options["name_col_index"]
    file_indices = options["file_col_indices"]
    folder = Path(options["files_folder"])
    if dry_run:
        return {"dry_run": True, "rows": len(df)}
    stats = process_bulk_rename(df, folder, name_idx, file_indices)
    print(f"\n✅ Renamed: {stats['success']} | Not found: {stats['not_found']} | Errors: {stats['errors']}")
    return stats


def run():
    """نقطة انطلاق السكربت"""
    print(f"\n{'='*50}\n📝 BULK FILE RENAMER (EXCEL-BASED)\n{'='*50}")

    # الخطوة 1: اختيار ملف الإكسل
    excel_path = get_path_input("📊 Select Excel file", is_folder=False)
    if not excel_path: return
    
    is_valid, err = validate_excel_file(excel_path)
    if not is_valid:
        print(f"❌ {err}"); return

    # الخطوة 2: قراءة البيانات واختيار الأعمدة
    df, err = read_excel_safe(excel_path)
    if df is None:
        print(err); return

    print("\nStep 1: Choose column that contains the NEW NAMES")
    name_idx, _ = get_column_selection_ui(df.columns, allow_multiple=False)
    
    print("\nStep 2: Choose column(s) that contain OLD FILENAMES")
    file_indices, _ = get_column_selection_ui(df.columns, allow_multiple=True)

    # الخطوة 3: اختيار مجلد الملفات
    files_dir = get_path_input("📂 Select folder containing the files", is_folder=True)
    if not files_dir: return

    # الخطوة 4: التأكيد النهائي
    print(f"\nReady to rename files based on {len(df)} rows.")
    if input("❓ Proceed? (y/n): ").lower() != 'y':
        print("🛑 Operation cancelled."); return

    # التنفيذ
    results = process_bulk_rename(df, files_dir, name_idx[0], file_indices)

    # ملخص النتائج
    print(f"\n{'='*50}\n✨ FINISHED!")
    print(f"✅ Renamed: {results['success']}")
    print(f"⚠️ Not Found: {results['not_found']}")
    print(f"⏭️ Skipped: {results['skipped']}")
    print(f"❌ Errors: {results['errors']}")
    print(f"{'='*50}\nDetailed logs available in /logs folder.")

if __name__ == "__main__":
    try:
        run()
    except KeyboardInterrupt:
        print("\n👋 Exiting...")