# Mental Health Map Update Guide

## 🚀 Quick Start - Updating Your Map

### Option 1: Automatic Update (Recommended)
```bash
python3 update_system.py
```
This will:
- ✅ Scan for new data files
- ✅ Combine all data
- ✅ Generate new map
- ✅ Update website
- ✅ Create backup

### Option 2: Add New Data File
```bash
python3 update_system.py add new_data.csv
```
This will:
- ✅ Validate new data
- ✅ Add to system
- ✅ Regenerate map
- ✅ Update website

## 📊 Adding New Data

### Data Format Requirements
Your CSV file must have these columns:
- `title` - Post title
- `text` - Post content
- `location` - Geographic location
- `sentiment_polarity` - Sentiment score
- `score` - Post score/upvotes
- `created_utc` - Timestamp
- `subreddit` - Source subreddit

### Example Data Structure
```csv
title,text,score,created_utc,location,sentiment_polarity,subreddit,num_comments
"My mental health journey","I've been struggling with anxiety...",150,2025-01-16 10:30:00,California,0.2,mentalhealth,25
```

## 🔄 Regular Updates

### Manual Updates
1. Add new CSV files to your project folder
2. Run: `python3 update_system.py`
3. Commit changes to GitHub
4. Website automatically updates

### Automated Updates
Set up a cron job to run daily/weekly:
```bash
# Edit crontab
crontab -e

# Add this line for daily updates at 2 AM
0 2 * * * cd /path/to/your/project && python3 update_system.py
```

## 🌐 Website Deployment

### GitHub Pages (Recommended)
1. Push updates to GitHub repository
2. Website automatically updates within minutes
3. No additional hosting costs

### Local Testing
```bash
# Test locally
python3 -m http.server 8000
# Visit: http://localhost:8000
```

## 📈 Monitoring Updates

### Check Update Status
```bash
python3 -c "
import glob
import os
from datetime import datetime

files = glob.glob('enhanced_state_shapes_resource_map_*.html')
if files:
    latest = max(files, key=os.path.getmtime)
    mod_time = datetime.fromtimestamp(os.path.getmtime(latest))
    print(f'Latest map: {latest}')
    print(f'Last updated: {mod_time}')
else:
    print('No map files found')
"
```

### Data Statistics
```bash
python3 -c "
import pandas as pd
import glob

files = glob.glob('comprehensive_mental_health_data_*.csv')
if files:
    latest = max(files, key=lambda x: x.split('_')[-1].split('.')[0])
    df = pd.read_csv(latest)
    print(f'Total posts: {len(df):,}')
    print(f'Posts with location: {df[\"location\"].notna().sum():,}')
    print(f'Unique locations: {df[\"location\"].nunique()}')
"
```

## 🔧 Troubleshooting

### Common Issues
1. **Map not updating**: Check if new data files exist
2. **Website not showing changes**: Clear browser cache
3. **Missing locations**: Verify coordinates in `us_cities_dict.py`

### Reset System
```bash
# Remove old files and start fresh
rm enhanced_state_shapes_resource_map_*.html
rm comprehensive_mental_health_data_*.csv
python3 update_system.py
```

## 📱 Mobile Responsiveness

The website is fully responsive and works on:
- ✅ Desktop computers
- ✅ Tablets
- ✅ Mobile phones
- ✅ All modern browsers

## 🎯 Future Enhancements

### Planned Features
- Real-time data integration
- Automated daily data collection
- Predictive modeling
- Mobile app version
- API endpoints for data access

### Customization Options
- Change color schemes
- Add new map layers
- Include demographic data
- Export data in different formats
