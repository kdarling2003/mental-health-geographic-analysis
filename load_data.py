#!/usr/bin/env python3
"""
Data Loader for Split CSV Files
Automatically combines split CSV files back into one dataset
"""

import pandas as pd
import glob
import os

def load_combined_data():
    """
    Load all split CSV files and combine them
    """
    # Find all split data files
    data_files = glob.glob('comprehensive_mental_health_data_*_part_*.csv')
    
    # Handle the special case where part_04 was split into 04a and 04b
    if 'comprehensive_mental_health_data_20251016_131740_part_04.csv' in data_files:
        data_files.remove('comprehensive_mental_health_data_20251016_131740_part_04.csv')
    
    if not data_files:
        # Try to find the original file
        original_files = glob.glob('comprehensive_mental_health_data_*.csv')
        if original_files:
            latest_file = max(original_files, key=os.path.getmtime)
            print(f"Loading original file: {latest_file}")
            return pd.read_csv(latest_file)
        else:
            raise FileNotFoundError("No data files found!")
    
    # Sort files to ensure correct order
    data_files.sort()
    
    print(f"Found {len(data_files)} data files to combine")
    
    # Load and combine all files
    dfs = []
    total_rows = 0
    
    for file in data_files:
        print(f"Loading {file}...")
        df = pd.read_csv(file)
        dfs.append(df)
        total_rows += len(df)
        print(f"  {len(df):,} rows loaded")
    
    # Combine all dataframes
    print("Combining all data...")
    combined_df = pd.concat(dfs, ignore_index=True)
    
    print(f"Combined dataset: {len(combined_df):,} rows, {len(combined_df.columns)} columns")
    
    return combined_df

if __name__ == "__main__":
    df = load_combined_data()
    print("Data loaded successfully!")
    print(f"Sample data:")
    print(df.head())
