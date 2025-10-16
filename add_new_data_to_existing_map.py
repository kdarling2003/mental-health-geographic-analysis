import pandas as pd
import folium
from folium.plugins import HeatMap
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut
import time
import re
import json
import os
from datetime import datetime
from us_cities_dict import US_CITIES
import numpy as np
import requests

# Import the economic burden calculation
from economic_burden_calculator import calculate_economic_burden

# Common US state patterns (move to global scope)
states = {
    'AL': 'Alabama', 'AK': 'Alaska', 'AZ': 'Arizona', 'AR': 'Arkansas',
    'CA': 'California', 'CO': 'Colorado', 'CT': 'Connecticut', 'DE': 'Delaware',
    'FL': 'Florida', 'GA': 'Georgia', 'HI': 'Hawaii', 'ID': 'Idaho',
    'IL': 'Illinois', 'IN': 'Indiana', 'IA': 'Iowa', 'KS': 'Kansas',
    'KY': 'Kentucky', 'LA': 'Louisiana', 'ME': 'Maine', 'MD': 'Maryland',
    'MA': 'Massachusetts', 'MI': 'Michigan', 'MN': 'Minnesota', 'MS': 'Mississippi',
    'MO': 'Missouri', 'MT': 'Montana', 'NE': 'Nebraska', 'NV': 'Nevada',
    'NH': 'New Hampshire', 'NJ': 'New Jersey', 'NM': 'New Mexico', 'NY': 'New York',
    'NC': 'North Carolina', 'ND': 'North Dakota', 'OH': 'Ohio', 'OK': 'Oklahoma',
    'OR': 'Oregon', 'PA': 'Pennsylvania', 'RI': 'Rhode Island', 'SC': 'South Carolina',
    'SD': 'South Dakota', 'TN': 'Tennessee', 'TX': 'Texas', 'UT': 'Utah',
    'VT': 'Vermont', 'VA': 'Virginia', 'WA': 'Washington', 'WV': 'West Virginia',
    'WI': 'Wisconsin', 'WY': 'Wyoming'
}

def weighted_distress_score(text):
    """
    Calculate a weighted distress score based on mental health keywords
    """
    if pd.isna(text) or text == '':
        return 0
    
    text = str(text).lower()
    
    # High distress indicators (weight: 3)
    high_distress = ['suicide', 'kill myself', 'end it all', 'not worth living', 
                    'want to die', 'self harm', 'cutting', 'overdose', 'crisis',
                    'emergency', 'urgent help', 'cant take it', 'breakdown',
                    'psychotic', 'hallucinations', 'delusions']
    
    # Medium distress indicators (weight: 2)
    medium_distress = ['depression', 'anxiety', 'panic', 'trauma', 'ptsd',
                      'hopeless', 'worthless', 'failure', 'lonely', 'isolated',
                      'overwhelmed', 'stressed', 'burnout', 'exhausted']
    
    # Low distress indicators (weight: 1)
    low_distress = ['therapy', 'medication', 'treatment', 'counseling', 'support',
                   'recovery', 'better', 'improving', 'progress', 'hope']
    
    # Calculate weighted score
    score = 0
    for word in high_distress:
        if word in text:
            score += 3
    for word in medium_distress:
        if word in text:
            score += 2
    for word in low_distress:
        if word in text:
            score += 1
    
    # Normalize by text length (words)
    word_count = len(text.split())
    if word_count > 0:
        score = score / (word_count / 100)  # Normalize per 100 words
    
    return min(score, 5)  # Cap at 5

def get_state_color(resource_density):
    """
    Get color for state based on resource density (preserving original function)
    """
    if resource_density == 0:
        return '#808080'  # Gray for no data
    
    # Color gradient from red (low resources) to green (high resources) - lighter shades
    if resource_density >= 0.8:
        return '#90EE90'  # Light green - very high resources
    elif resource_density >= 0.6:
        return '#98FB98'  # Pale green - high resources
    elif resource_density >= 0.4:
        return '#ADFF2F'  # Green yellow - moderate resources
    elif resource_density >= 0.2:
        return '#F0E68C'  # Khaki - low resources
    else:
        return '#FFB6C1'  # Light pink - very low resources

def get_distress_pin_color(distress_score):
    """
    Get color for distress pin based on severity (preserving original function)
    """
    if distress_score <= 1:
        return 'blue'  # Blue - low distress
    elif distress_score <= 2:
        return 'lightgreen'  # Light green - mild distress
    elif distress_score <= 3:
        return 'orange'  # Orange - moderate distress
    elif distress_score <= 4:
        return 'red'  # Red - high distress
    else:
        return 'darkred'  # Dark red - very high distress

def add_new_data_to_existing_map():
    """
    Add all new data from comprehensive dataset to the existing map structure
    """
    print("="*60)
    print("ADDING NEW DATA TO EXISTING MAP")
    print("="*60)
    
    # Load the comprehensive dataset
    import glob
    data_files = glob.glob('comprehensive_mental_health_data_*.csv')
    if not data_files:
        print("No comprehensive data files found!")
        return
    
    latest_file = max(data_files, key=lambda x: x.split('_')[-1].split('.')[0])
    print(f"Using comprehensive data file: {latest_file}")
    
    # Read the comprehensive data
    df = pd.read_csv(latest_file)
    print(f"Total posts in comprehensive dataset: {len(df)}")
    
    # Calculate distress scores
    print("Calculating distress scores...")
    df['distress_score'] = df['text'].apply(weighted_distress_score)
    
    # Filter for posts with location data
    df_with_location = df[df['location'].notna() & (df['location'] != '')]
    print(f"Posts with location data: {len(df_with_location)}")
    
    # Aggregate average distress by location
    distress_by_loc = df_with_location.groupby('location')['distress_score'].mean()
    count_by_loc = df_with_location['location'].value_counts()
    
    # Load resource data
    print("Loading resource data...")
    resources = pd.read_csv('NSUMHSS_2023_PUF_CSV.csv', dtype=str)
    resources['LOCATIONSTATE'] = resources['LOCATIONSTATE'].str.strip()
    resource_counts = resources['LOCATIONSTATE'].value_counts()
    
    # Normalize resource density (per state)
    max_resources = resource_counts.max()
    resource_density = resource_counts / max_resources
    
    # Calculate economic burden
    print("Calculating economic burden...")
    burden_df = calculate_economic_burden(latest_file)
    
    # Create the map (using same structure as original)
    print("Creating enhanced map with new data...")
    m = folium.Map(location=[39.8283, -98.5795], zoom_start=4)  # Center on US

    # Try to load US states GeoJSON from a public source
    try:
        # Use a public GeoJSON source for US states
        geojson_url = "https://raw.githubusercontent.com/python-visualization/folium/master/examples/data/us-states.json"
        response = requests.get(geojson_url)
        if response.status_code == 200:
            states_geojson = response.json()
            print("Loaded state boundaries from GeoJSON")
        else:
            raise Exception("Could not load GeoJSON")
    except:
        print("Could not load state boundaries, using simplified shapes")
        states_geojson = None

    if states_geojson:
        # Add state polygons with actual boundaries (preserving original styling)
        for feature in states_geojson['features']:
            state_name = feature['properties']['name']
            
            # Get resource density for this state
            state_abbr = [abbr for abbr, state in states.items() if state == state_name]
            density = 0
            if state_abbr:
                density = float(resource_density.get(state_abbr[0], 0))
            
            # Get color based on resource density (preserving original function)
            color = get_state_color(density)
            
            # Create state polygon with actual boundaries (preserving original styling)
            folium.GeoJson(
                feature,
                style_function=lambda x, color=color: {
                    'fillColor': color,
                    'color': 'black',
                    'weight': 1,
                    'fillOpacity': 0.6
                },
                popup=folium.Popup(f"<b>{state_name}</b><br>Resource Density: {density:.3f}")
            ).add_to(m)
    else:
        # Fallback to simplified state representations (preserving original logic)
        state_centers = {
            'Alabama': [32.806671, -86.791130], 'Alaska': [61.370716, -152.404419],
            'Arizona': [33.729759, -111.431221], 'Arkansas': [34.969704, -92.373123],
            'California': [36.116203, -119.681564], 'Colorado': [39.059811, -105.311104],
            'Connecticut': [41.597782, -72.755371], 'Delaware': [39.318523, -75.507141],
            'Florida': [27.766279, -81.686783], 'Georgia': [33.040619, -83.643074],
            'Hawaii': [21.094318, -157.498337], 'Idaho': [44.240459, -114.478828],
            'Illinois': [40.349457, -88.986137], 'Indiana': [39.849426, -86.258278],
            'Iowa': [42.011539, -93.210526], 'Kansas': [38.526600, -96.726486],
            'Kentucky': [37.668140, -84.670067], 'Louisiana': [31.169546, -91.867805],
            'Maine': [44.693947, -69.381927], 'Maryland': [39.063946, -76.802101],
            'Massachusetts': [42.230171, -71.530106], 'Michigan': [43.326618, -84.536095],
            'Minnesota': [45.694454, -93.900192], 'Mississippi': [32.741646, -89.678696],
            'Missouri': [38.456085, -92.288368], 'Montana': [46.921925, -110.454353],
            'Nebraska': [41.125370, -98.268082], 'Nevada': [38.313515, -117.055374],
            'New Hampshire': [43.452492, -71.563896], 'New Jersey': [40.298904, -74.521011],
            'New Mexico': [34.840515, -106.248482], 'New York': [42.165726, -74.948051],
            'North Carolina': [35.630066, -79.806419], 'North Dakota': [47.528912, -99.784012],
            'Ohio': [40.388783, -82.764915], 'Oklahoma': [35.565342, -96.928917],
            'Oregon': [44.572021, -122.070938], 'Pennsylvania': [40.590752, -77.209755],
            'Rhode Island': [41.680893, -71.511780], 'South Carolina': [33.856892, -80.945007],
            'South Dakota': [44.299782, -99.438828], 'Tennessee': [35.747845, -86.692345],
            'Texas': [31.054487, -97.563461], 'Utah': [40.150032, -111.862434],
            'Vermont': [44.045876, -72.710686], 'Virginia': [37.769337, -78.169968],
            'Washington': [47.400902, -121.490494], 'West Virginia': [38.491226, -80.954570],
            'Wisconsin': [44.268543, -89.616508], 'Wyoming': [42.755966, -107.302490]
        }
        
        # Add simplified state representations
        for state_name, coords in state_centers.items():
            # Get resource density for this state
            state_abbr = [abbr for abbr, state in states.items() if state == state_name]
            density = 0
            if state_abbr:
                density = float(resource_density.get(state_abbr[0], 0))
            
            # Get color based on resource density
            color = get_state_color(density)
            
            # Create state polygon (simplified as a rectangle for now)
            state_bounds = [
                [coords[0] - 2, coords[1] - 2],
                [coords[0] + 2, coords[1] + 2]
            ]
            
            folium.Rectangle(
                bounds=state_bounds,
                color=color,
                fill=True,
                fill_color=color,
                fill_opacity=0.6,
                weight=2,
                popup=f"<b>{state_name}</b><br>Resource Density: {density:.3f}"
            ).add_to(m)
    
    # Now add pins for ALL locations with distress data (preserving original logic)
    print(f"Processing {len(distress_by_loc)} locations for pins...")
    pins_added = 0
    
    # Define state centers for state-level locations (preserving original logic)
    state_centers = {
        'Alabama': [32.806671, -86.791130], 'Alaska': [61.370716, -152.404419],
        'Arizona': [33.729759, -111.431221], 'Arkansas': [34.969704, -92.373123],
        'California': [36.116203, -119.681564], 'Colorado': [39.059811, -105.311104],
        'Connecticut': [41.597782, -72.755371], 'Delaware': [39.318523, -75.507141],
        'Florida': [27.766279, -81.686783], 'Georgia': [33.040619, -83.643074],
        'Hawaii': [21.094318, -157.498337], 'Idaho': [44.240459, -114.478828],
        'Illinois': [40.349457, -88.986137], 'Indiana': [39.849426, -86.258278],
        'Iowa': [42.011539, -93.210526], 'Kansas': [38.526600, -96.726486],
        'Kentucky': [37.668140, -84.670067], 'Louisiana': [31.169546, -91.867805],
        'Maine': [44.693947, -69.381927], 'Maryland': [39.063946, -76.802101],
        'Massachusetts': [42.230171, -71.530106], 'Michigan': [43.326618, -84.536095],
        'Minnesota': [45.694454, -93.900192], 'Mississippi': [32.741646, -89.678696],
        'Missouri': [38.456085, -92.288368], 'Montana': [46.921925, -110.454353],
        'Nebraska': [41.125370, -98.268082], 'Nevada': [38.313515, -117.055374],
        'New Hampshire': [43.452492, -71.563896], 'New Jersey': [40.298904, -74.521011],
        'New Mexico': [34.840515, -106.248482], 'New York': [42.165726, -74.948051],
        'North Carolina': [35.630066, -79.806419], 'North Dakota': [47.528912, -99.784012],
        'Ohio': [40.388783, -82.764915], 'Oklahoma': [35.565342, -96.928917],
        'Oregon': [44.572021, -122.070938], 'Pennsylvania': [40.590752, -77.209755],
        'Rhode Island': [41.680893, -71.511780], 'South Carolina': [33.856892, -80.945007],
        'South Dakota': [44.299782, -99.438828], 'Tennessee': [35.747845, -86.692345],
        'Texas': [31.054487, -97.563461], 'Utah': [40.150032, -111.862434],
        'Vermont': [44.045876, -72.710686], 'Virginia': [37.769337, -78.169968],
        'Washington': [47.400902, -121.490494], 'West Virginia': [38.491226, -80.954570],
        'Wisconsin': [44.268543, -89.616508], 'Wyoming': [42.755966, -107.302490]
    }
    
    for location, avg_distress in distress_by_loc.items():
        # Determine coordinates
        coords = None
        if location in US_CITIES:
            coords = US_CITIES[location]
        elif location in state_centers:
            coords = state_centers[location]
        else:
            # Try to find coordinates for this location
            print(f"Warning: No coordinates found for {location}")
            continue  # Skip if no coordinates found
            
        count = int(count_by_loc[location])  # Ensure Python int
        avg_distress = float(avg_distress)   # Ensure Python float
        
        # Get economic burden data for this location
        burden_data = burden_df[burden_df['State'] == location]
        economic_burden = burden_data['Total_Annual_Burden'].iloc[0] if not burden_data.empty else 0
        
        # Get pin color based on distress score (preserving original function)
        pin_color = get_distress_pin_color(avg_distress)
        
        # Enhanced popup with detailed information (preserving original format)
        popup_text = f"""
        <b>{location}</b><br>
        <b>Distress Score:</b> {avg_distress:.2f}<br>
        <b>Posts:</b> {count}<br>
        <b>Economic Burden:</b> ${economic_burden:,.0f}<br>
        <b>Pin Color:</b> Distress severity
        """
        
        # Create pin marker (preserving original styling)
        folium.Marker(
            location=coords,
            popup=folium.Popup(popup_text, max_width=300),
            icon=folium.Icon(color=pin_color, icon='info-sign')
        ).add_to(m)
        pins_added += 1
    
    print(f"Successfully added {pins_added} pins to the map")
    
    # Enhanced legend explaining both layers (preserving original legend format)
    legend_html = '''
     <div style="position: fixed; 
                 bottom: 50px; right: 50px; z-index:9999; 
                 background-color: white; border:2px solid grey; padding: 10px; font-size:14px;">
     <b>Enhanced State Resource & Distress Map</b><br>
     <br>
     <b>State Colors (Resource Density):</b><br>
     <i style="color:#006400;">&#9632;</i> Dark Green: Very High Resources<br>
     <i style="color:#228B22;">&#9632;</i> Forest Green: High Resources<br>
     <i style="color:#32CD32;">&#9632;</i> Lime Green: Moderate Resources<br>
     <i style="color:#FFD700;">&#9632;</i> Gold: Low Resources<br>
     <i style="color:#FF4500;">&#9632;</i> Orange Red: Very Low Resources<br>
     <i style="color:#808080;">&#9632;</i> Gray: No Resource Data<br>
     <br>
     <b>Pin Colors (Distress Severity):</b><br>
     <i style="color:#0000FF;">&#9632;</i> Blue: Low Distress<br>
     <i style="color:#00FF00;">&#9632;</i> Light Green: Mild Distress<br>
     <i style="color:#FFA500;">&#9632;</i> Orange: Moderate Distress<br>
     <i style="color:#FF0000;">&#9632;</i> Red: High Distress<br>
     <i style="color:#800000;">&#9632;</i> Dark Red: Very High Distress<br>
     <br>
     <b>Enhanced with comprehensive data:</b> ''' + str(len(df)) + ''' posts<br>
     <b>Click pins for detailed info</b>
     </div>
    '''
    m.get_root().html.add_child(folium.Element(legend_html))
    
    # Add layer control
    folium.LayerControl().add_to(m)
    
    # Save the map
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f'enhanced_state_shapes_resource_map_{timestamp}.html'
    m.save(output_file)
    print(f"Enhanced state shapes resource map saved to {output_file}")
    
    # Print analysis
    print("\nEnhanced State Resource & Distress Analysis:")
    print(f"Total posts with location data: {len(df_with_location)}")
    resource_series = pd.Series(resource_density)
    states_with_data = len(resource_series[resource_series > 0])
    print(f"States with resource data: {states_with_data}")
    print(f"Locations with distress data: {len(distress_by_loc)}")
    print(f"Total pins added: {pins_added}")
    
    # Show resource density statistics
    print(f"Average resource density: {resource_series.mean():.3f}")
    print(f"Highest resource density: {resource_series.max():.3f}")
    print(f"Lowest resource density: {resource_series.min():.3f}")
    
    print(f"\nTop 10 locations by post count:")
    top_locations = count_by_loc.head(10)
    for location, count in top_locations.items():
        distress = distress_by_loc[location]
        print(f"  {location}: {count} posts, avg distress: {distress:.2f}")
    
    return m

if __name__ == "__main__":
    add_new_data_to_existing_map()
