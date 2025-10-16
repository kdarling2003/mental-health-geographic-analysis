import pandas as pd
import numpy as np
from datetime import datetime

def calculate_economic_burden(data_file):
    """
    Calculate estimated annual economic burden of anxiety and depression by U.S. state
    """
    
    # Load the mental health data
    print("Loading mental health data...")
    df = pd.read_csv(data_file)
    
    # Calculate distress scores if not already present
    if 'distress_score' not in df.columns:
        from create_heatmap import weighted_distress_score
        df['distress_score'] = df['text'].apply(weighted_distress_score)
    
    # Filter to only posts with location data
    df = df[df['location'].notna()]
    
    # Group by location and calculate average distress score
    location_distress = df.groupby('location')['distress_score'].mean()
    location_counts = df['location'].value_counts()
    
    # Cost estimates (placeholders - can be updated with real data)
    COST_ESTIMATES = {
        'lost_productivity_per_person': 5000,  # Annual cost per person with moderate distress
        'emergency_care_per_visit': 2500,      # Average cost per mental health ER visit
        'suicide_related_cost': 15000,         # Economic cost per suicide attempt
        'treatment_cost_per_person': 3000,     # Annual treatment cost per person
        'workplace_absenteeism': 2000,         # Annual cost of missed work days
    }
    
    # Population estimates by state (simplified - can be updated with real census data)
    STATE_POPULATIONS = {
        'Alabama': 5024279, 'Alaska': 733391, 'Arizona': 7151502, 'Arkansas': 3011524,
        'California': 39538223, 'Colorado': 5773714, 'Connecticut': 3605944, 'Delaware': 989948,
        'Florida': 21538187, 'Georgia': 10711908, 'Hawaii': 1455271, 'Idaho': 1839106,
        'Illinois': 12812508, 'Indiana': 6785528, 'Iowa': 3190369, 'Kansas': 2937880,
        'Kentucky': 4505836, 'Louisiana': 4657757, 'Maine': 1362359, 'Maryland': 6177224,
        'Massachusetts': 7029917, 'Michigan': 10077331, 'Minnesota': 5706494, 'Mississippi': 2961279,
        'Missouri': 6154913, 'Montana': 1084225, 'Nebraska': 1961504, 'Nevada': 3104614,
        'New Hampshire': 1377529, 'New Jersey': 9288994, 'New Mexico': 2117522, 'New York': 20201249,
        'North Carolina': 10439388, 'North Dakota': 779094, 'Ohio': 11799448, 'Oklahoma': 3959353,
        'Oregon': 4237256, 'Pennsylvania': 13002700, 'Rhode Island': 1097379, 'South Carolina': 5148714,
        'South Dakota': 886667, 'Tennessee': 6910840, 'Texas': 29145505, 'Utah': 3271616,
        'Vermont': 643077, 'Virginia': 8631393, 'Washington': 7705281, 'West Virginia': 1793716,
        'Wisconsin': 5893718, 'Wyoming': 576851
    }
    
    # Calculate economic burden for each location
    economic_burden_data = []
    
    for location, avg_distress in location_distress.items():
        # Get population for this location (use state population if city not found)
        population = STATE_POPULATIONS.get(location, 1000000)  # Default to 1M if unknown
        
        # Calculate costs based on distress level
        # Higher distress = higher economic burden
        distress_multiplier = max(0.1, avg_distress / 5.0)  # Normalize to 0-1 scale
        
        # Lost productivity (more people affected = higher cost)
        affected_population = population * distress_multiplier * 0.1  # Assume 10% of population affected
        lost_productivity_cost = affected_population * COST_ESTIMATES['lost_productivity_per_person'] * distress_multiplier
        
        # Emergency care (higher distress = more ER visits)
        emergency_visits = affected_population * distress_multiplier * 0.05  # 5% of affected population
        emergency_care_cost = emergency_visits * COST_ESTIMATES['emergency_care_per_visit']
        
        # Suicide-related costs (higher distress = higher risk)
        suicide_attempts = affected_population * distress_multiplier * 0.01  # 1% of affected population
        suicide_cost = suicide_attempts * COST_ESTIMATES['suicide_related_cost']
        
        # Treatment costs
        treatment_cost = affected_population * COST_ESTIMATES['treatment_cost_per_person'] * distress_multiplier
        
        # Workplace absenteeism
        absenteeism_cost = affected_population * COST_ESTIMATES['workplace_absenteeism'] * distress_multiplier
        
        # Total economic burden
        total_burden = lost_productivity_cost + emergency_care_cost + suicide_cost + treatment_cost + absenteeism_cost
        
        economic_burden_data.append({
            'State': location,
            'Avg_Distress_Score': round(avg_distress, 2),
            'Population': population,
            'Affected_Population': round(affected_population, 0),
            'Lost_Productivity_Cost': round(lost_productivity_cost, 0),
            'Emergency_Care_Cost': round(emergency_care_cost, 0),
            'Suicide_Related_Cost': round(suicide_cost, 0),
            'Treatment_Cost': round(treatment_cost, 0),
            'Workplace_Absenteeism_Cost': round(absenteeism_cost, 0),
            'Total_Annual_Burden': round(total_burden, 0)
        })
    
    # Create DataFrame
    burden_df = pd.DataFrame(economic_burden_data)
    
    # Sort by total burden (highest first)
    burden_df = burden_df.sort_values('Total_Annual_Burden', ascending=False)
    
    # Save results
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f'economic_burden_analysis_{timestamp}.csv'
    burden_df.to_csv(output_file, index=False)
    
    # Print summary
    print(f"\nEconomic Burden Analysis Results:")
    print(f"Total states analyzed: {len(burden_df)}")
    print(f"Total annual economic burden: ${burden_df['Total_Annual_Burden'].sum():,}")
    print(f"Average burden per state: ${burden_df['Total_Annual_Burden'].mean():,}")
    
    print(f"\nTop 10 States by Economic Burden:")
    print(burden_df[['State', 'Avg_Distress_Score', 'Total_Annual_Burden']].head(10))
    
    print(f"\nResults saved to: {output_file}")
    
    return burden_df

if __name__ == "__main__":
    # Find the most recent data file
    import glob
    data_files = glob.glob('mental_health_posts_*.csv')
    if data_files:
        latest_file = max(data_files, key=lambda x: x.split('_')[-1].split('.')[0])
        print(f"Using data file: {latest_file}")
        results = calculate_economic_burden(latest_file)
    else:
        print("No mental health data files found. Please run reddit_mental_health.py first.") 