#!/usr/bin/env python3
"""
NGO Automation Toolkit - Excel Utility Functions
Provides robust Excel reading, column selection, and data cleaning.
"""

from pathlib import Path
import pandas as pd
import numpy as np
from utils.logger import setup_logger

# إعداد المسجل الخاص بالوحدات المساعدة
logger = setup_logger()

def validate_excel_file(file_path):
    """
    التحقق من أن الملف موجود وأنه ملف إكسل مدعوم.
    """
    file_path = Path(file_path)
    
    if not file_path.exists():
        return False, f"File not found: {file_path}"
    
    valid_extensions = ['.xlsx', '.xls', '.xlsm']
    if file_path.suffix.lower() not in valid_extensions:
        return False, f"Not an Excel file. Supported: {', '.join(valid_extensions)}"
    
    try:
        # قراءة ترويسة الملف فقط للتأكد من صلاحيته دون استهلاك الذاكرة
        pd.read_excel(file_path, nrows=0, engine='openpyxl' if file_path.suffix == '.xlsx' else None)
        return True, ""
    except Exception as e:
        return False, f"Cannot read Excel file: {str(e)}"

def get_excel_sheets(file_path):
    """
    استخراج أسماء أوراق العمل المتاحة في الملف.
    """
    try:
        xl = pd.ExcelFile(file_path)
        return xl.sheet_names
    except Exception as e:
        logger.error(f"Could not list sheets in {file_path}: {e}")
        return []

def read_excel_safe(file_path, sheet_name=0):
    """
    قراءة ملف الإكسل بأمان مع تنظيف تلقائي لأسماء الأعمدة.
    """
    try:
        file_path = Path(file_path)
        # استخدام openpyxl للملفات الحديثة لضمان استقرار الأداء
        df = pd.read_excel(file_path, sheet_name=sheet_name, engine='openpyxl' if file_path.suffix == '.xlsx' else None)
        
        # تنظيف أسماء الأعمدة من أي مسافات زائدة (مهم جداً لتجنب KeyError)
        df.columns = [str(col).strip() for col in df.columns]
        
        logger.info(f"✅ Loaded Excel: {file_path.name} | Sheet: {sheet_name} | Rows: {len(df)}")
        return df, ""
    except Exception as e:
        error_msg = f"Error reading Excel: {str(e)}"
        logger.error(error_msg)
        return None, error_msg

def get_column_selection_ui(df_columns, allow_multiple=True):
    """
    واجهة تفاعلية تتيح للمستخدم اختيار الأعمدة بالأرقام لتجنب الأخطاء الإملائية.
    """
    print("\n" + "="*50)
    print("📋 Available Columns (Select by number):")
    print("="*50)
    
    for idx, col in enumerate(df_columns, 1):
        print(f"  [{idx}] {col}")
    
    print("="*50)
    
    while True:
        try:
            msg = "\n🔢 Select columns (e.g. 1,2,3): " if allow_multiple else "\n🔢 Select one column number: "
            user_input = input(msg).strip()
            
            if not user_input:
                print("⚠️  Selection cannot be empty.")
                continue
            
            if allow_multiple:
                indices = []
                for part in user_input.split(','):
                    num = int(part.strip())
                    if 1 <= num <= len(df_columns):
                        indices.append(num - 1)
                
                if not indices:
                    print("⚠️  No valid numbers selected.")
                    continue
                
                selected_names = [df_columns[i] for i in indices]
                return indices, selected_names
            else:
                num = int(user_input)
                if 1 <= num <= len(df_columns):
                    idx = num - 1
                    return [idx], [df_columns[idx]]
                print(f"⚠️  Please enter a number between 1 and {len(df_columns)}.")
                
        except ValueError:
            print("❌ Invalid input! Please use numbers only.")

def safe_get_value(value, default="", convert_type=str):
    """
    استخراج القيم من الخلايا بأمان مع معالجة قيم NaN والتحويل الصحيح للأنواع.
    """
    # معالجة الخلايا الفارغة (Pandas NaNs)
    if pd.isna(value) or value == "":
        return default
    
    try:
        if convert_type == int:
            return int(float(value))
        elif convert_type == float:
            return float(value)
        else:
            # تنظيف النصوص من المسافات البيضاء في البداية والنهاية
            return str(value).strip()
    except (ValueError, TypeError):
        return default

def validate_dataframe_columns(df, required_columns):
    """
    التأكد من وجود كافة الأعمدة المطلوبة لتنفيذ العملية.
    """
    if df is None or df.empty:
        return False, [], "DataFrame is empty"
    
    missing = [col for col in required_columns if col not in df.columns]
    
    if missing:
        return False, missing, f"Missing required columns: {', '.join(missing)}"
    
    return True, [], ""