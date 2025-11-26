import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# 1. Configuration
START_DATE = datetime(2025, 10, 26)
DAYS_TO_SIMULATE = 30
CELL_IDS = ['CELL_A01', 'CELL_B02', 'CELL_C03', 'CELL_D04']
OUTPUT_FILENAME = 'raw_network_data.csv'

# 2. Generate Timestamps

hourly_data_points = []
for day in range(DAYS_TO_SIMULATE):
    current_date = START_DATE + timedelta(days=day)
    for hour in range(24):
        timestamp = current_date + timedelta(hours=hour)
        for cell_id in CELL_IDS:
            hourly_data_points.append({'Timestamp': timestamp, 'Cell_ID': cell_id})

df = pd.DataFrame(hourly_data_points)

# 3. Generate Simulated Raw Metrics

np.random.seed(42)


# Total Call Attempts (high volume)
df['Total_Call_Attempts'] = np.random.randint(low=10000, high=25000, size=len(df))

# Successful Call Setups (CSSR base rate is ~0.99)
# Use the call attempts and slightly vary the success rate
base_success_rate = np.random.uniform(0.985, 0.995, size=len(df))
df['Successful_Call_Setups'] = np.round(df['Total_Call_Attempts'] * base_success_rate).astype(int)

# Dropped Calls (DCR base rate is ~0.005)
# Use a low base rate, relative to successful setups
base_drop_rate = np.random.uniform(0.003, 0.007, size=len(df))
df['Dropped_Calls'] = np.round(df['Successful_Call_Setups'] * base_drop_rate).astype(int)

# Total Data Volume (MB)
df['Total_Data_Volume_MB'] = np.random.randint(low=5000, high=15000, size=len(df))

# Total Connection Time (Seconds) - used for Throughput calculation
df['Total_Time_S'] = np.random.randint(low=1800, high=3600, size=len(df))

# 4. Inject a "Bad Performance" Period (Crucial for Analysis)
# We'll make CELL_A01 look bad on a specific day (e.g., Nov 10th)
bad_date = datetime(2025, 11, 10)
bad_period_mask = (df['Timestamp'].dt.date == bad_date.date()) & (df['Cell_ID'] == 'CELL_A01')
bad_period_indices = df[bad_period_mask].index

if len(bad_period_indices) > 0:

    for idx in bad_period_indices:
        successful_setups = max(1, int(df.loc[idx, 'Total_Call_Attempts'] * 0.90))
        dropped_calls = min(successful_setups - 1, int(successful_setups * 0.05))

        df.loc[idx, 'Successful_Call_Setups'] = successful_setups
        df.loc[idx, 'Dropped_Calls'] = dropped_calls

    print(f"Injected performance issue for CELL_A01 on {bad_date.date()}")

#  5. Add calculated KPIs for verification
df['CSSR'] = df['Successful_Call_Setups'] / df['Total_Call_Attempts']
df['DCR'] = df['Dropped_Calls'] / df['Successful_Call_Setups']
df['Throughput_Mbps'] = (df['Total_Data_Volume_MB'] * 8) / df['Total_Time_S']  # Convert MB to Mb

#  6. Save the Data
df.to_csv(OUTPUT_FILENAME, index=False)
print(f"\nSuccessfully generated {len(df)} rows of raw network data in '{OUTPUT_FILENAME}'")
print("\nFirst 5 rows of the generated data:")
print(df.head())

# 7. Display summary statistics
print("\nSummary statistics by Cell ID:")
summary = df.groupby('Cell_ID').agg({
    'CSSR': ['mean', 'min', 'max'],
    'DCR': ['mean', 'min', 'max'],
    'Throughput_Mbps': ['mean', 'min', 'max']
}).round(4)
print(summary)
