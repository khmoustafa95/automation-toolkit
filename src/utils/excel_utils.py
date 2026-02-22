"""
Shared Excel Utility Functions
Reduces code duplication across Excel-based modules
"""

from pathlib import Path
import pandas as pd
import numpy as np
from utils.logger import setup_logger

logger = setup_logger()


def validate_excel_file(file_path):
    """
    Validate if file is a readable Excel file
    
    Args:
        file_path: Path to check
        
    Returns:
        tuple: (is_valid: bool, error_message: str)
    """
    file_path = Path(file_path)
    
    if not file_path.exists():
        return False, f"File not found: {file_path}"
    
    valid_extensions = ['.xlsx', '.xls', '.xlsm']
    if file_path.suffix.lower() not in valid_extensions:
        return False, f"Not an Excel file. Supported: {', '.join(valid_extensions)}"
    
    try:
        pd.read_excel(file_path, nrows=0)
        return True, ""
    except Exception as e:
        return False, f"Cannot read Excel file: {str(e)}"


def read_excel_safe(file_path, sheet_index=0):
    """
    Safely read Excel file with error handling
    
    Args:
        file_path: Path to Excel file
        sheet_index: Sheet index (0-based)
        
    Returns:
        tuple: (df: DataFrame or None, error_message: str)
    """
    try:
        file_path = Path(file_path)
        df = pd.read_excel(file_path, sheet_name=sheet_index)
        logger.info(f"Read Excel file: {file_path.name} ({len(df)} rows)")
        return df, ""
    except Exception as e:
        error_msg = f"Error reading Excel: {str(e)}"
        logger.error(error_msg)
        return None, error_msg


def get_column_selection_ui(df_columns, allow_multiple=True):
    """
    Interactive UI for user to select Excel columns
    
    Args:
        df_columns: List of column names from DataFrame
        allow_multiple: Allow selecting multiple columns
        
    Returns:
        tuple: (column_indices: list, column_names: list) or None if cancelled
        
    Example:
        >>> columns = ['Name', 'Phone', 'Email']
        >>> indices, names = get_column_selection_ui(columns, allow_multiple=True)
        >>> # User selects columns via numbered menu
    """
    print("\n" + "="*50)
    print("📋 Available Columns:")
    print("="*50 + "\n")
    
    for idx, col in enumerate(df_columns, 1):
        print(f"  [{idx}] {col}")
    
    print("\n" + "="*50)
    
    if allow_multiple:
        while True:
            try:
                user_input = input("\n🔢 Select columns (comma-separated): ").strip()
                
                if not user_input:
                    print("❌ Please select at least one column")
                    continue
                
                indices = []
                for col_str in user_input.split(','):
                    col_num = int(col_str.strip())
                    if not 1 <= col_num <= len(df_columns):
                        print(f"❌ Invalid column number: {col_num}")
                        continue
                    indices.append(col_num - 1)  # Convert to 0-based
                
                if not indices:
                    print("❌ No valid columns selected")
                    continue
                
                selected_names = [df_columns[i] for i in indices]
                logger.info(f"User selected columns: {selected_names}")
                return indices, selected_names
                
            except ValueError:
                print("❌ Invalid input! Use numbers separated by commas (e.g., 1,2,3)")
                continue
    else:
        while True:
            try:
                col_num = int(input("\n🔢 Select column: ").strip())
                if not 1 <= col_num <= len(df_columns):
                    print(f"❌ Must be between 1 and {len(df_columns)}")
                    continue
                
                col_idx = col_num - 1
                col_name = df_columns[col_idx]
                logger.info(f"User selected column: {col_name}")
                return [col_idx], [col_name]
                
            except ValueError:
                print("❌ Invalid input! Enter a column number")
                continue


def safe_get_value(value, default="", convert_type=str):
    """
    Safely get value from DataFrame, handling NaN and None
    
    Args:
        value: Value to process
        default: Default if value is NaN/None
        convert_type: Type to convert to (str, int, float)
        
    Returns:
        Converted value or default
        
    Example:
        >>> safe_get_value(np.nan, default="Unknown")
        'Unknown'
        >>> safe_get_value("123", convert_type=int)
        123
    """
    # Handle NaN, None, empty string
    if value is None or (isinstance(value, float) and np.isnan(value)) or value == "":
        return default
    
    try:
        if convert_type == int:
            return int(float(value))
        elif convert_type == float:
            return float(value)
        else:
            return str(value).strip()
    except (ValueError, TypeError):
        return default


def get_numeric_value(value, default=0, allow_negative=True):
    """
    Safely convert value to number
    
    Args:
        value: Value to convert
        default: Default if conversion fails
        allow_negative: Allow negative numbers
        
    Returns:
        int or float or default
    """
    try:
        num = float(value)
        
        if not allow_negative and num < 0:
            return default
            
        # Return as int if whole number
        if num == int(num):
            return int(num)
        return num
        
    except (ValueError, TypeError):
        return default


def get_excel_cell_value(df, row_idx, col_idx):
    """
    Get value from specific DataFrame cell with safety checks
    
    Args:
        df: Pandas DataFrame
        row_idx: Row index (0-based)
        col_idx: Column index (0-based)
        
    Returns:
        Cell value or None
    """
    try:
        if not 0 <= row_idx < len(df):
            return None
        
        col_name = df.columns[col_idx]
        return df.iloc[row_idx][col_name]
    except (IndexError, KeyError, AttributeError):
        return None


def find_row_by_column_value(df, column_idx, search_value, case_sensitive=False):
    """
    Find row(s) where column matches value
    
    Args:
        df: Pandas DataFrame
        column_idx: Column index to search (0-based)
        search_value: Value to find
        case_sensitive: Case-sensitive search for strings
        
    Returns:
        list: Matching row indices
    """
    try:
        col_name = df.columns[column_idx]
        
        if isinstance(search_value, str) and not case_sensitive:
            search_value = search_value.lower()
            matches = df[df[col_name].astype(str).str.lower() == search_value]
        else:
            matches = df[df[col_name] == search_value]
        
        return matches.index.tolist()
    except Exception as e:
        logger.warning(f"Error searching DataFrame: {e}")
        return []


def remove_duplicate_rows(df, subset_cols=None, keep_first=True):
    """
    Remove duplicate rows from DataFrame
    
    Args:
        df: Pandas DataFrame
        subset_cols: Columns to consider for duplicates (None = all)
        keep_first: Keep first occurrence
        
    Returns:
        DataFrame with duplicates removed
    """
    try:
        keep = 'first' if keep_first else 'last'
        if subset_cols is None:
            result = df.drop_duplicates(keep=keep)
        else:
            result = df.drop_duplicates(subset=subset_cols, keep=keep)
        
        removed = len(df) - len(result)
        if removed > 0:
            logger.info(f"Removed {removed} duplicate rows")
        
        return result
    except Exception as e:
        logger.error(f"Error removing duplicates: {e}")
        return df


def validate_dataframe_columns(df, required_columns):
    """
    Validate that DataFrame has all required columns
    
    Args:
        df: Pandas DataFrame
        required_columns: List of required column names/indices
        
    Returns:
        tuple: (is_valid: bool, missing: list, error_message: str)
    """
    if df is None or len(df) == 0:
        return False, [], "DataFrame is empty"
    
    missing = []
    for col in required_columns:
        if isinstance(col, int):
            if col >= len(df.columns):
                missing.append(f"Column {col + 1}")
        else:
            if col not in df.columns:
                missing.append(col)
    
    if missing:
        error_msg = f"Missing columns: {', '.join(missing)}"
        return False, missing, error_msg
    
    return True, [], ""
