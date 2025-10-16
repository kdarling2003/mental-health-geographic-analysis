#!/usr/bin/env python3
"""
Mental Health Map Update System
Automated system for updating the map with new data
"""

import pandas as pd
import glob
import os
from datetime import datetime
import shutil

def update_mental_health_map():
    """
    Update the mental health map with new data
    """
    print("="*60)
    print("MENTAL HEALTH MAP UPDATE SYSTEM")
    print("="*60)
    
    # Step 1: Find all data files
    print("1. Scanning for new data files...")
    post_files = glob.glob('mental_health_posts_*.csv')
    combined_files = glob.glob('combined_mental_health_data_*.csv')
    reddit_files = glob.glob('reddit_mental_health_*.csv')
    
    all_files = post_files + combined_files + reddit_files
    print(f"   Found {len(all_files)} data files")
    
    # Step 2: Check if we need to update
    latest_comprehensive = glob.glob('comprehensive_mental_health_data_*.csv')
    latest_map = glob.glob('enhanced_state_shapes_resource_map_*.html')
    
    if latest_comprehensive:
        latest_data_time = max([os.path.getmtime(f) for f in latest_comprehensive])
        latest_map_time = max([os.path.getmtime(f) for f in latest_map]) if latest_map else 0
        
        if latest_data_time <= latest_map_time:
            print("   Map is up to date!")
            return False
    
    # Step 3: Run the update process
    print("2. Updating comprehensive dataset...")
    try:
        # Import and run the data combination script
        from add_new_data_to_existing_map import add_new_data_to_existing_map
        result = add_new_data_to_existing_map()
        
        if result:
            print("3. Map updated successfully!")
            
            # Step 4: Update website files
            print("4. Updating website files...")
            update_website_files()
            
            print("✅ Update complete!")
            return True
        else:
            print("❌ Update failed!")
            return False
            
    except Exception as e:
        print(f"❌ Error during update: {e}")
        return False

def update_website_files():
    """
    Update website files with latest data
    """
    # Find the latest map file
    map_files = glob.glob('enhanced_state_shapes_resource_map_*.html')
    if map_files:
        latest_map = max(map_files, key=os.path.getmtime)
        
        # Update the index.html to point to the latest map
        with open('index.html', 'r') as f:
            content = f.read()
        
        # Replace the iframe src with the latest map
        import re
        pattern = r'<iframe src="enhanced_state_shapes_resource_map_\d{8}_\d{6}\.html"'
        replacement = f'<iframe src="{latest_map}"'
        updated_content = re.sub(pattern, replacement, content)
        
        with open('index.html', 'w') as f:
            f.write(updated_content)
        
        print(f"   Website updated to use: {latest_map}")
    
    # Create a backup of the current data
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = f"backup_{timestamp}"
    os.makedirs(backup_dir, exist_ok=True)
    
    # Copy important files to backup
    important_files = [
        'comprehensive_mental_health_data_*.csv',
        'enhanced_state_shapes_resource_map_*.html',
        'economic_burden_analysis_*.csv',
        'index.html'
    ]
    
    for pattern in important_files:
        files = glob.glob(pattern)
        for file in files:
            if os.path.exists(file):
                shutil.copy2(file, backup_dir)
    
    print(f"   Backup created: {backup_dir}")

def add_new_data_file(new_csv_file):
    """
    Add a new data file to the system
    """
    print(f"Adding new data file: {new_csv_file}")
    
    if not os.path.exists(new_csv_file):
        print(f"❌ File not found: {new_csv_file}")
        return False
    
    # Validate the CSV structure
    try:
        df = pd.read_csv(new_csv_file)
        required_columns = ['title', 'text', 'location', 'sentiment_polarity']
        
        if not all(col in df.columns for col in required_columns):
            print(f"❌ Missing required columns: {required_columns}")
            return False
        
        print(f"✅ File validated: {len(df)} rows, {len(df.columns)} columns")
        
        # Move to proper location with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        new_filename = f"mental_health_posts_{timestamp}.csv"
        
        shutil.move(new_csv_file, new_filename)
        print(f"✅ File renamed to: {new_filename}")
        
        # Trigger update
        return update_mental_health_map()
        
    except Exception as e:
        print(f"❌ Error processing file: {e}")
        return False

def schedule_update():
    """
    Schedule regular updates (for automated systems)
    """
    print("Scheduling regular updates...")
    
    # Create a simple cron job instruction file
    cron_instructions = """
# To schedule automatic updates, add this to your crontab:
# Run daily at 2 AM
0 2 * * * cd /path/to/your/project && python3 update_system.py

# Or run weekly on Sundays at 2 AM
0 2 * * 0 cd /path/to/your/project && python3 update_system.py

# To edit crontab: crontab -e
"""
    
    with open('cron_instructions.txt', 'w') as f:
        f.write(cron_instructions)
    
    print("✅ Cron instructions saved to cron_instructions.txt")

def main():
    """
    Main function for the update system
    """
    import sys
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "add" and len(sys.argv) > 2:
            # Add new data file
            add_new_data_file(sys.argv[2])
        elif sys.argv[1] == "schedule":
            # Setup scheduling
            schedule_update()
        else:
            print("Usage: python3 update_system.py [add <filename.csv>|schedule]")
    else:
        # Regular update
        update_mental_health_map()

if __name__ == "__main__":
    main()
