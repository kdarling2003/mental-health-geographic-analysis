# Data Files Information

## 📊 **Split Data Files**
Due to GitHub's 25MB file size limit, the comprehensive mental health dataset has been split into smaller files:

### **Main Dataset Files:**
- `comprehensive_mental_health_data_20251016_131740_part_01.csv` (16MB)
- `comprehensive_mental_health_data_20251016_131740_part_02.csv` (16MB)  
- `comprehensive_mental_health_data_20251016_131740_part_03.csv` (21MB)
- `comprehensive_mental_health_data_20251016_131740_part_04a.csv` (16MB)
- `comprehensive_mental_health_data_20251016_131740_part_04b.csv` (8.7MB)
- `comprehensive_mental_health_data_20251016_131740_part_05.csv` (21MB)
- `comprehensive_mental_health_data_20251016_131740_part_06.csv` (1KB - remainder)

### **Analysis Files:**
- `economic_burden_analysis_20251016_132928.csv` (10KB)

## 🔧 **How to Use the Data**

### **Option 1: Use the Data Loader (Recommended)**
```python
from load_data import load_combined_data
df = load_combined_data()
```

### **Option 2: Manual Combination**
```python
import pandas as pd
import glob

# Find all data files
data_files = glob.glob('comprehensive_mental_health_data_*_part_*.csv')
data_files.sort()

# Combine all files
dfs = [pd.read_csv(file) for file in data_files]
combined_df = pd.concat(dfs, ignore_index=True)
```

## 📈 **Dataset Statistics**
- **Total Rows**: 46,939 mental health posts
- **Total Columns**: 17 data fields
- **Date Range**: 2012-2025
- **Geographic Coverage**: 110 unique locations
- **File Format**: CSV with UTF-8 encoding

## 🔍 **Data Columns**
- `title` - Post title
- `text` - Post content  
- `score` - Reddit score/upvotes
- `created_utc` - Timestamp
- `location` - Geographic location
- `sentiment_polarity` - Sentiment analysis score
- `subreddit` - Source subreddit
- `num_comments` - Number of comments
- `data_source` - Original data file
- `post_id` - Unique post identifier
- `distress_score` - Calculated distress level (0-5)

## ⚠️ **Important Notes**
- All files must be present for complete dataset
- Files are automatically combined by the loader script
- Original data integrity is maintained across splits
- No data loss occurred during the splitting process

## 🚀 **Quick Start**
1. Download all part_*.csv files
2. Run `python3 load_data.py` to test
3. Use `load_combined_data()` in your analysis scripts
