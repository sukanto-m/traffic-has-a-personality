#!/usr/bin/env python3
"""
Smart TomTom Traffic Data Extractor - Auto-detects Column Structure
Works with ANY TomTom dataset by dynamically adapting to column names

Usage:
    python smart_extract.py <input_file> <city_name> [output_file]
    
Examples:
    python smart_extract.py traffic_data.csv kolkata
    python smart_extract.py tomtom.csv mumbai mumbai_output.csv
"""

import duckdb
import pandas as pd
from pathlib import Path
import sys

# Parse command-line arguments
if len(sys.argv) < 3:
    print("❌ ERROR: Missing required arguments!")
    print("\n📖 Usage:")
    print("   python smart_extract.py <input_file> <city_name> [output_file]")
    print("\n💡 Examples:")
    print("   python smart_extract.py traffic_data.csv kolkata")
    print("   python smart_extract.py tomtom.csv mumbai mumbai_traffic.csv")
    print("   python smart_extract.py data.csv \"new delhi\"")
    sys.exit(1)

INPUT_FILE = sys.argv[1]
CITY_NAME = sys.argv[2]
OUTPUT_FILE = sys.argv[3] if len(sys.argv) > 3 else f"{CITY_NAME.lower().replace(' ', '_')}_traffic_extracted.csv"

# Verify input file exists
if not Path(INPUT_FILE).exists():
    print(f"❌ ERROR: File '{INPUT_FILE}' not found!")
    print(f"\n💡 Current directory: {Path.cwd()}")
    print(f"💡 Files in current directory:")
    for f in Path.cwd().glob("*.csv"):
        print(f"   - {f.name}")
    sys.exit(1)

print("🚙 Smart TomTom Traffic Data Extractor")
print("=" * 70)
print(f"📂 Input: {INPUT_FILE}")
print(f"🎯 Looking for: {CITY_NAME}")
print("=" * 70)

con = duckdb.connect()

# Step 1: Auto-detect column structure
print("\n🔍 STEP 1: Auto-detecting column structure...")
columns_df = con.execute(f"DESCRIBE SELECT * FROM '{INPUT_FILE}'").df()
all_columns = columns_df['column_name'].tolist()

print(f"✅ Found {len(all_columns)} columns")
print("\nColumn mapping:")

# Define possible column name variations
column_map = {
    'timestamp': None,
    'city': None,
    'country': None,
    'traffic_index': None,
    'jams_delay': None,
    'jams_length': None,
    'jams_count': None,
    'traffic_index_historical': None,
    'travel_time_live': None,
    'travel_time_historical': None
}

# Auto-detect timestamp column
timestamp_variants = ['UpdateTimeUTC', 'LocalDateTime', 'DateTime', 'Timestamp', 'Time']
for variant in timestamp_variants:
    if variant in all_columns:
        column_map['timestamp'] = variant
        break

# Auto-detect city column
city_variants = ['City', 'city', 'CityName', 'city_name']
for variant in city_variants:
    if variant in all_columns:
        column_map['city'] = variant
        break

# Auto-detect country column
country_variants = ['Country', 'country', 'CountryName', 'country_name']
for variant in country_variants:
    if variant in all_columns:
        column_map['country'] = variant
        break

# Auto-detect traffic index
traffic_variants = ['TrafficIndexLive', 'trafficIndexLive', 'congestionLevel', 'traffic_index']
for variant in traffic_variants:
    if variant in all_columns:
        column_map['traffic_index'] = variant
        break

# Auto-detect jams delay
delay_variants = ['JamsDelay', 'jamsDelay', 'delay', 'avgTravelTimeMinutes']
for variant in delay_variants:
    if variant in all_columns:
        column_map['jams_delay'] = variant
        break

# Auto-detect jams length
length_variants = ['JamsLengthInKms', 'jamsLengthInKms', 'jamLength', 'jam_length']
for variant in length_variants:
    if variant in all_columns:
        column_map['jams_length'] = variant
        break

# Auto-detect jams count
count_variants = ['JamsCount', 'jamsCount', 'jam_count']
for variant in count_variants:
    if variant in all_columns:
        column_map['jams_count'] = variant
        break

# Auto-detect historical traffic index
hist_traffic_variants = ['TrafficIndexWeekAgo', 'trafficIndexWeekAgo', 'historicalTrafficIndex']
for variant in hist_traffic_variants:
    if variant in all_columns:
        column_map['traffic_index_historical'] = variant
        break

# Auto-detect travel times
travel_live_variants = ['TravelTimeLivePer10KmsMins', 'travelTimeLive', 'avgSpeedKmh']
for variant in travel_live_variants:
    if variant in all_columns:
        column_map['travel_time_live'] = variant
        break

travel_hist_variants = ['TravelTimeHistoricPer10KmsMins', 'travelTimeHistoric']
for variant in travel_hist_variants:
    if variant in all_columns:
        column_map['travel_time_historical'] = variant
        break

# Print detected mappings
for key, value in column_map.items():
    status = f"✅ {value}" if value else "❌ Not found"
    print(f"  {key:25s}: {status}")

# Verify we have minimum required columns
required = ['timestamp', 'city', 'traffic_index']
missing = [col for col in required if not column_map[col]]
if missing:
    print(f"\n❌ ERROR: Missing required columns: {missing}")
    print(f"\n💡 Available columns in file:")
    print(all_columns)
    con.close()
    exit(1)

# Step 2: Dataset overview
print("\n\n📊 STEP 2: Dataset Overview")
print("-" * 70)
total_records = con.execute(f"SELECT COUNT(*) FROM '{INPUT_FILE}'").fetchone()[0]
print(f"Total records: {total_records:,}")

# Date range
ts_col = column_map['timestamp']
date_range = con.execute(f"""
    SELECT 
        MIN("{ts_col}") as earliest,
        MAX("{ts_col}") as latest
    FROM '{INPUT_FILE}'
""").fetchone()
print(f"Date range: {date_range[0]} to {date_range[1]}")

# Step 3: Find cities
print("\n\n🌍 STEP 3: Finding Cities")
print("-" * 70)

city_col = column_map['city']
country_col = column_map['country']

if country_col:
    # Try to find Indian cities
    indian_cities = con.execute(f"""
        SELECT DISTINCT "{city_col}", COUNT(*) as records
        FROM '{INPUT_FILE}'
        WHERE "{country_col}" = 'IND' OR "{country_col}" = 'India'
        GROUP BY "{city_col}"
        ORDER BY "{city_col}"
    """).df()
    
    if len(indian_cities) > 0:
        print("🇮🇳 Indian cities found:")
        print(indian_cities.to_string())
else:
    # No country column, show all cities
    print("⚠️ No country column - showing all cities:")
    all_cities = con.execute(f"""
        SELECT DISTINCT "{city_col}", COUNT(*) as records
        FROM '{INPUT_FILE}'
        GROUP BY "{city_col}"
        ORDER BY records DESC
        LIMIT 20
    """).df()
    print(all_cities.to_string())

# Step 4: Extract target city
print(f"\n\n🔍 STEP 4: Extracting '{CITY_NAME}' data")
print("-" * 70)

# Check if city exists (case-insensitive)
city_check = con.execute(f"""
    SELECT COUNT(*) as records
    FROM '{INPUT_FILE}'
    WHERE LOWER("{city_col}") LIKE '%{CITY_NAME.lower()}%'
""").fetchone()

if city_check[0] == 0:
    print(f"❌ '{CITY_NAME}' not found in dataset")
    print("\n💡 Available cities:")
    cities_list = con.execute(f"""
        SELECT DISTINCT "{city_col}"
        FROM '{INPUT_FILE}'
        ORDER BY "{city_col}"
    """).df()
    print(cities_list.to_string())
    con.close()
    exit(1)

print(f"✅ Found {city_check[0]:,} records for '{CITY_NAME}'")

# Extract the data
city_data = con.execute(f"""
    SELECT *
    FROM '{INPUT_FILE}'
    WHERE LOWER("{city_col}") LIKE '%{CITY_NAME.lower()}%'
    ORDER BY "{ts_col}" DESC
""").df()

print(f"Extracted: {len(city_data):,} records")

# Step 5: Generate insights
print("\n\n📈 STEP 5: Data Analysis")
print("-" * 70)

traffic_col = column_map['traffic_index']

# Basic statistics
print("\n📊 Traffic Statistics:")
stats_query = f"""
    SELECT 
        COUNT(*) as total_snapshots,
        MIN("{ts_col}") as first_snapshot,
        MAX("{ts_col}") as latest_snapshot,
        AVG("{traffic_col}") as avg_traffic_index,
        MIN("{traffic_col}") as min_traffic_index,
        MAX("{traffic_col}") as max_traffic_index
"""

# Add optional columns if they exist
if column_map['jams_delay']:
    stats_query += f""",
        AVG("{column_map['jams_delay']}") as avg_delay,
        MAX("{column_map['jams_delay']}") as max_delay
"""

if column_map['jams_length']:
    stats_query += f""",
        AVG("{column_map['jams_length']}") as avg_jam_length,
        MAX("{column_map['jams_length']}") as max_jam_length
"""

if column_map['jams_count']:
    stats_query += f""",
        AVG("{column_map['jams_count']}") as avg_jam_count,
        MAX("{column_map['jams_count']}") as max_jam_count
"""

stats_query += f"""
    FROM '{INPUT_FILE}'
    WHERE LOWER("{city_col}") LIKE '%{CITY_NAME.lower()}%'
"""

stats = con.execute(stats_query).df()
print(stats.to_string())

# Peak hours analysis
print("\n\n⏰ Peak Traffic Hours:")
peak_query = f"""
    SELECT 
        EXTRACT(HOUR FROM "{ts_col}") as hour,
        AVG("{traffic_col}") as avg_traffic_index,
        COUNT(*) as observations
"""

if column_map['jams_delay']:
    peak_query += f""",
        AVG("{column_map['jams_delay']}") as avg_delay
"""

peak_query += f"""
    FROM '{INPUT_FILE}'
    WHERE LOWER("{city_col}") LIKE '%{CITY_NAME.lower()}%'
    GROUP BY hour
    ORDER BY avg_traffic_index DESC
"""

peak_hours = con.execute(peak_query).df()
print(peak_hours.head(10).to_string())

# Day of week patterns
print("\n\n📅 Traffic by Day of Week:")
dow_query = f"""
    SELECT 
        DAYNAME("{ts_col}") as day_of_week,
        AVG("{traffic_col}") as avg_traffic_index,
        COUNT(*) as observations
"""

if column_map['jams_delay']:
    dow_query += f""",
        AVG("{column_map['jams_delay']}") as avg_delay
"""

dow_query += f"""
    FROM '{INPUT_FILE}'
    WHERE LOWER("{city_col}") LIKE '%{CITY_NAME.lower()}%'
    GROUP BY day_of_week
    ORDER BY avg_traffic_index DESC
"""

day_patterns = con.execute(dow_query).df()
print(day_patterns.to_string())

# Step 6: Save extracted data
print(f"\n\n💾 STEP 6: Saving Data")
print("-" * 70)
city_data.to_csv(OUTPUT_FILE, index=False)
print(f"✅ Saved to: {OUTPUT_FILE}")
print(f"📏 File size: {len(city_data):,} rows × {len(city_data.columns)} columns")

# Step 7: Sample output
print("\n\n📖 Sample Data (First 3 rows):")
print(city_data.head(3).to_string())

# Step 8: Key insights
print("\n\n💡 KEY INSIGHTS:")
if len(city_data) > 0:
    worst_idx = city_data[traffic_col].idxmax()
    best_idx = city_data[traffic_col].idxmin()
    
    print(f"\n🔴 Worst traffic:")
    print(f"   Time: {city_data.loc[worst_idx, ts_col]}")
    print(f"   Traffic Index: {city_data.loc[worst_idx, traffic_col]}")
    
    if column_map['jams_delay']:
        print(f"   Delay: {city_data.loc[worst_idx, column_map['jams_delay']]:.1f} minutes")
    
    print(f"\n🟢 Best traffic:")
    print(f"   Time: {city_data.loc[best_idx, ts_col]}")
    print(f"   Traffic Index: {city_data.loc[best_idx, traffic_col]}")

con.close()

# Step 9: Recommendations
print("\n\n🎨 VISUALIZATION RECOMMENDATIONS:")
print("-" * 70)
print("Based on detected columns, you can create:")

if column_map['jams_length']:
    print("  ✅ Heraclitus 'Rivers of Traffic' - jam length over time")
if column_map['jams_count']:
    print("  ✅ Congestion count evolution")
if column_map['traffic_index_historical']:
    print("  ✅ Live vs Historical comparison")
print("  ✅ 24-hour heatmap of traffic patterns")
print("  ✅ Peak hour variance visualization")
print("  ✅ Day of week patterns")

print("\n" + "=" * 70)
print("🎉 EXTRACTION COMPLETE!")
print(f"📁 Output: {OUTPUT_FILE}")
print(f"🚀 Ready for visualization!")
print("=" * 70)

print("\n💡 NEXT STEPS:")
print("   1. Review the extracted data")
print("   2. Run visualization script (will auto-adapt to this structure)")
print("   3. Post to r/dataisbeautiful with philosophical flair!")
