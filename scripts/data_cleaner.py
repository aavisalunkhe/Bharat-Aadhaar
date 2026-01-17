# UIDAI_1705
import pandas as pd
import numpy as np
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

BASE_DIR = Path(__file__).parent
OUTPUT_DIR = BASE_DIR / "cleaned_data"

STATE_MAPPING = {
    'Andaman & Nicobar Islands': 'Andaman and Nicobar Islands',
    'andhra pradesh': 'Andhra Pradesh',
    'Chhatisgarh': 'Chhattisgarh',
    'Dadra & Nagar Haveli': 'Dadra and Nagar Haveli and Daman and Diu',
    'Dadra and Nagar Haveli': 'Dadra and Nagar Haveli and Daman and Diu',
    'Daman & Diu': 'Dadra and Nagar Haveli and Daman and Diu',
    'Daman and Diu': 'Dadra and Nagar Haveli and Daman and Diu',
    'Jammu & Kashmir': 'Jammu and Kashmir',
    'ODISHA': 'Odisha',
    'odisha': 'Odisha',
    'Orissa': 'Odisha',
    'Pondicherry': 'Puducherry',
    'Uttaranchal': 'Uttarakhand',
    'Tamilnadu': 'Tamil Nadu',
    'TAMIL NADU': 'Tamil Nadu',
    'tamil nadu': 'Tamil Nadu',
    'WEST BENGAL': 'West Bengal',
    'WESTBENGAL': 'West Bengal',
    'West  Bengal': 'West Bengal',
    'West Bangal': 'West Bengal',
    'West bengal': 'West Bengal',
    'west Bengal': 'West Bengal',
    'Westbengal': 'West Bengal',
    'West Bengli': 'West Bengal',
    '100000': None,
    'Darbhanga': None,
    'Puttenahalli': None,
}

# Bhargavi Salunkhe UIDAI_1705
VALID_STATES = {
    'Andaman and Nicobar Islands', 'Andhra Pradesh', 'Arunachal Pradesh',
    'Assam', 'Bihar', 'Chandigarh', 'Chhattisgarh',
    'Dadra and Nagar Haveli and Daman and Diu', 'Delhi', 'Goa', 'Gujarat',
    'Haryana', 'Himachal Pradesh', 'Jammu and Kashmir', 'Jharkhand',
    'Karnataka', 'Kerala', 'Ladakh', 'Lakshadweep', 'Madhya Pradesh',
    'Maharashtra', 'Manipur', 'Meghalaya', 'Mizoram', 'Nagaland', 'Odisha',
    'Puducherry', 'Punjab', 'Rajasthan', 'Sikkim', 'Tamil Nadu', 'Telangana',
    'Tripura', 'Uttar Pradesh', 'Uttarakhand', 'West Bengal'
}

STATE_REGION = {
    'Delhi': 'North', 'Haryana': 'North', 'Himachal Pradesh': 'North',
    'Jammu and Kashmir': 'North', 'Ladakh': 'North', 'Punjab': 'North',
    'Rajasthan': 'North', 'Uttarakhand': 'North', 'Chandigarh': 'North',
    'Andhra Pradesh': 'South', 'Karnataka': 'South', 'Kerala': 'South',
    'Tamil Nadu': 'South', 'Telangana': 'South', 'Puducherry': 'South',
    'Lakshadweep': 'South', 'Andaman and Nicobar Islands': 'South',
    'Bihar': 'East', 'Jharkhand': 'East', 'Odisha': 'East',
    'West Bengal': 'East',
    'Goa': 'West', 'Gujarat': 'West', 'Maharashtra': 'West',
    'Dadra and Nagar Haveli and Daman and Diu': 'West',
    'Chhattisgarh': 'Central', 'Madhya Pradesh': 'Central',
    'Uttar Pradesh': 'Central',
    'Arunachal Pradesh': 'Northeast', 'Assam': 'Northeast',
    'Manipur': 'Northeast', 'Meghalaya': 'Northeast', 'Mizoram': 'Northeast',
    'Nagaland': 'Northeast', 'Sikkim': 'Northeast', 'Tripura': 'Northeast',
}

STATE_CATEGORY = {
    'Delhi': 'UT', 'Chandigarh': 'UT', 'Puducherry': 'UT',
    'Ladakh': 'UT', 'Lakshadweep': 'UT', 'Jammu and Kashmir': 'UT',
    'Andaman and Nicobar Islands': 'UT',
    'Dadra and Nagar Haveli and Daman and Diu': 'UT',
}
for state in VALID_STATES:
    if state not in STATE_CATEGORY:
        STATE_CATEGORY[state] = 'State'


def standardize_state(state: str) -> str:
    if pd.isna(state):
        return None
    
    state = str(state).strip()
    
    if state in STATE_MAPPING:
        return STATE_MAPPING[state]
    
    if state in VALID_STATES:
        return state
    
    return None


def clean_dataset(df: pd.DataFrame, dataset_name: str) -> pd.DataFrame:
    print(f"\n{'='*60}")
    print(f"Cleaning: {dataset_name}")
    print(f"{'='*60}")
    
    original_len = len(df)
    print(f"Original rows: {original_len:,}")
    
    df['state_original'] = df['state']
    df['state'] = df['state'].apply(standardize_state)
    
    invalid_states = df[df['state'].isna()]
    if len(invalid_states) > 0:
        print(f"Removing {len(invalid_states):,} rows with invalid states:")
        invalid_counts = invalid_states['state_original'].value_counts()
        for state, count in invalid_counts.head(10).items():
            print(f"  - '{state}': {count:,} rows")
    
    df = df[df['state'].notna()].copy()
    
    invalid_pincodes = df[(df['pincode'] < 110001) | (df['pincode'] > 855456)]
    if len(invalid_pincodes) > 0:
        print(f"Removing {len(invalid_pincodes):,} rows with invalid pincodes")
        df = df[(df['pincode'] >= 110001) & (df['pincode'] <= 855456)].copy()
    
    df['date'] = pd.to_datetime(df['date'], format='%d-%m-%Y', errors='coerce')
    invalid_dates = df[df['date'].isna()]
    if len(invalid_dates) > 0:
        print(f"Removing {len(invalid_dates):,} rows with invalid dates")
        df = df[df['date'].notna()].copy()
    
    df['region'] = df['state'].map(STATE_REGION)
    df['state_category'] = df['state'].map(STATE_CATEGORY)
    df['year'] = df['date'].dt.year
    df['month'] = df['date'].dt.month
    df['month_name'] = df['date'].dt.month_name()
    df['quarter'] = df['date'].dt.quarter
    df['day_of_week'] = df['date'].dt.dayofweek
    df['day_name'] = df['date'].dt.day_name()
    df['is_weekend'] = df['day_of_week'].isin([5, 6]).astype(int)
    df['week_of_year'] = df['date'].dt.isocalendar().week
    
    df = df.drop(columns=['state_original'])
    
    final_len = len(df)
    print(f"Final rows: {final_len:,} (removed {original_len - final_len:,}, {(original_len - final_len) / original_len * 100:.2f}%)")
    
    return df


def load_and_clean_dataset(folder_name: str) -> pd.DataFrame:
    folder_path = BASE_DIR / folder_name
    all_files = sorted(folder_path.glob("*.csv"))
    
    print(f"\nLoading {len(all_files)} files from {folder_name}...")
    
    dfs = []
    for f in all_files:
        df = pd.read_csv(f)
        dfs.append(df)
        print(f"  - {f.name}: {len(df):,} rows")
    
    combined = pd.concat(dfs, ignore_index=True)
    print(f"Combined: {len(combined):,} rows")
    
    cleaned = clean_dataset(combined, folder_name)
    
    return cleaned


def compute_totals(df: pd.DataFrame, dataset_type: str) -> pd.DataFrame:
    df = df.copy()
    
    if dataset_type == 'biometric':
        df['total'] = df['bio_age_5_17'] + df['bio_age_17_']
    elif dataset_type == 'demographic':
        df['total'] = df['demo_age_5_17'] + df['demo_age_17_']
    elif dataset_type == 'enrolment':
        df['total'] = df['age_0_5'] + df['age_5_17'] + df['age_18_greater']
    
    return df


def main():
    OUTPUT_DIR.mkdir(exist_ok=True)
    
    print("\n" + "="*70)
    print("UIDAI DATA CLEANING PIPELINE")
    print("="*70)
    
    bio_df = load_and_clean_dataset("api_data_aadhar_biometric")
    bio_df = compute_totals(bio_df, 'biometric')
    bio_df.to_csv(OUTPUT_DIR / "biometric_cleaned.csv", index=False)
    
    demo_df = load_and_clean_dataset("api_data_aadhar_demographic")
    demo_df = compute_totals(demo_df, 'demographic')
    demo_df.to_csv(OUTPUT_DIR / "demographic_cleaned.csv", index=False)
    
    enrol_df = load_and_clean_dataset("api_data_aadhar_enrolment")
    enrol_df = compute_totals(enrol_df, 'enrolment')
    enrol_df.to_csv(OUTPUT_DIR / "enrolment_cleaned.csv", index=False)
    
    print("\n" + "="*70)
    print("CLEANING COMPLETE - SUMMARY")
    print("="*70)
    
    for name, df in [('Biometric', bio_df), ('Demographic', demo_df), ('Enrolment', enrol_df)]:
        print(f"\n{name}:")
        print(f"  Rows: {len(df):,}")
        print(f"  Date range: {df['date'].min().date()} to {df['date'].max().date()}")
        print(f"  States: {df['state'].nunique()}")
        print(f"  Districts: {df['district'].nunique()}")
        print(f"  Pincodes: {df['pincode'].nunique()}")
        print(f"  Total transactions: {df['total'].sum():,.0f}")
    
    print(f"\nCleaned data saved to: {OUTPUT_DIR}")
    
    return bio_df, demo_df, enrol_df


if __name__ == "__main__":
    bio_df, demo_df, enrol_df = main()
