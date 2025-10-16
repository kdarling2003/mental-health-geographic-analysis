# Mental Health Geographic Analysis
## Medical School Admissions Project

### Project Overview
This project demonstrates the intersection of data science, public health, and geographic analysis by mapping mental health distress patterns across the United States. The analysis combines social media data, economic burden calculations, and interactive visualization to identify areas of greatest need for mental health resources.

### Key Features
- **Comprehensive Data Analysis**: 46,939 mental health posts analyzed
- **Geographic Mapping**: 110 locations mapped with distress patterns
- **Economic Impact**: $18.3 billion annual burden calculation
- **Interactive Visualization**: Real-time map with resource density and distress indicators
- **Public Health Focus**: Identifies critical areas for resource allocation

### Technical Implementation

#### Data Collection & Processing
- **Data Sources**: Multiple social media platforms focusing on mental health discussions
- **Time Range**: 2012-2025 (comprehensive historical analysis)
- **Location Data**: Geographic coordinates for 110 unique locations
- **Deduplication**: Advanced algorithms to ensure data quality

#### Analysis Methodology
1. **Natural Language Processing**
   - Weighted distress scoring algorithm
   - Sentiment analysis integration
   - Keyword-based classification system

2. **Distress Scoring System**
   - High distress indicators (weight: 3): suicide, self-harm, crisis
   - Medium distress indicators (weight: 2): depression, anxiety, trauma
   - Low distress indicators (weight: 1): therapy, recovery, support
   - Normalized by text length for accuracy

3. **Economic Burden Analysis**
   - State-level economic impact calculations
   - Integration with population data
   - Annual cost projections for untreated conditions

#### Visualization Technology
- **Mapping Framework**: Folium with Leaflet.js
- **State Boundaries**: GeoJSON integration for accurate geographic representation
- **Interactive Elements**: Clickable markers with detailed statistics
- **Color Coding**: Resource density (green=high, red=low) and distress severity (blue=low, red=high)

### Key Findings

#### Critical Areas Identified
- **Carolina, PR**: Highest distress level (3.10/5.0)
- **Brandon, FL**: Severe distress (2.88/5.0)
- **Denver, CO**: High distress (2.78/5.0)
- **Charlotte, NC**: Elevated distress (2.39/5.0)

#### Economic Impact
- **California**: $1.28 billion annual burden
- **Texas**: $1.19 billion annual burden
- **New Jersey**: $1.04 billion annual burden
- **Virginia**: $949 million annual burden

#### Data Coverage
- **Reading, PA**: 409 posts analyzed (highest volume)
- **Maine**: 228 posts analyzed
- **Connecticut**: 198 posts analyzed
- **Oklahoma**: 138 posts analyzed

### Technical Stack
- **Python**: Data processing and analysis
- **Pandas**: Data manipulation and aggregation
- **Folium**: Interactive mapping
- **Bootstrap**: Website framework
- **HTML/CSS/JavaScript**: Frontend presentation

### Files Structure
```
├── index.html                          # Main website
├── enhanced_state_shapes_resource_map_20251016_132928.html  # Interactive map
├── comprehensive_mental_health_data_20251016_131740.csv     # Combined dataset
├── economic_burden_analysis_20251016_132928.csv            # Economic calculations
├── add_new_data_to_existing_map.py                         # Data processing script
├── comprehensive_state_shapes_heatmap.py                   # Map generation script
├── economic_burden_calculator.py                           # Economic analysis
├── us_cities_dict.py                                       # Geographic coordinates
└── README.md                                              # Project documentation
```

### Usage Instructions
1. Open `index.html` in a web browser to view the complete project
2. Navigate to the "Interactive Map" section to explore the data visualization
3. Click on state boundaries to see resource density information
4. Click on pins to view detailed distress statistics and economic burden

### Medical School Application Relevance
This project demonstrates:
- **Research Skills**: Comprehensive data analysis and statistical interpretation
- **Public Health Awareness**: Understanding of mental health as a public health issue
- **Technical Proficiency**: Advanced programming and data visualization skills
- **Problem-Solving**: Creative approach to identifying resource allocation needs
- **Communication**: Clear presentation of complex data for diverse audiences

### Future Enhancements
- Real-time data integration
- Predictive modeling for resource allocation
- Integration with healthcare provider databases
- Mobile-responsive design improvements
- Additional demographic analysis layers

### Contact
Created for medical school admissions application demonstrating the intersection of data science and public health.
