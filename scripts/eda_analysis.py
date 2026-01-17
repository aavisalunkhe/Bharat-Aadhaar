# UIDAI_1705

import pandas as pd
import numpy as np
import os
from pathlib import Path

pd.set_option('display.max_columns', None)
pd.set_option('display.width', None)

BASE_DIR = Path(r"c:\Users\bharg\OneDrive\Desktop\uidai_hackathon")
OUTPUT_FILE = BASE_DIR / "eda_report.md"

def load_dataset(folder_name):
    folder_path = BASE_DIR / folder_name
    all_files = list(folder_path.glob("*.csv"))
    
    dfs = []
    file_info = []
    for f in sorted(all_files):
        df = pd.read_csv(f)
        dfs.append(df)
        file_info.append(f"  - `{f.name}` ({f.stat().st_size / 1024 / 1024:.2f} MB, {len(df):,} rows)")
    
    combined = pd.concat(dfs, ignore_index=True)
    return combined, file_info

def analyze_dataset(df, name, f):
    f.write(f"\n## {name}\n\n")
    
    f.write(f"### Basic Information\n\n")
    f.write(f"- **Total Rows:** {df.shape[0]:,}\n")
    f.write(f"- **Total Columns:** {df.shape[1]}\n")
    memory_mb = df.memory_usage(deep=True).sum() / 1024 / 1024
    f.write(f"- **Memory Usage:** {memory_mb:.2f} MB\n\n")
    
    f.write(f"### Columns and Data Types\n\n")
    f.write("| Column | Data Type |\n")
    f.write("|--------|----------|\n")
    for col in df.columns:
        f.write(f"| {col} | {df[col].dtype} |\n")
    f.write("\n")
    
    f.write(f"### Sample Data (First 5 Rows)\n\n")
    f.write(df.head().to_markdown(index=False))
    f.write("\n\n")
    
    f.write(f"### Missing Values\n\n")
    missing = df.isnull().sum()
    missing_pct = (missing / len(df) * 100).round(2)
    if missing.sum() > 0:
        f.write("| Column | Missing Count | Missing % |\n")
        f.write("|--------|--------------|----------|\n")
        for col in df.columns:
            if missing[col] > 0:
                f.write(f"| {col} | {missing[col]:,} | {missing_pct[col]:.2f}% |\n")
    else:
        f.write("**No missing values found!**\n")
    f.write("\n")
    
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    if numeric_cols:
        f.write(f"### Numeric Columns Statistics\n\n")
        stats = df[numeric_cols].describe()
        f.write(stats.to_markdown())
        f.write("\n\n")
    
    f.write(f"### Categorical Columns Analysis\n\n")
    cat_cols = df.select_dtypes(include=['object']).columns
    for col in cat_cols:
        unique_count = df[col].nunique()
        f.write(f"#### {col}\n\n")
        f.write(f"- **Unique Values:** {unique_count:,}\n\n")
        
        if unique_count <= 100:
            vc = df[col].value_counts().head(20)
            f.write("| Value | Count | Percentage |\n")
            f.write("|-------|-------|------------|\n")
            for val, cnt in vc.items():
                pct = cnt / len(df) * 100
                f.write(f"| {val} | {cnt:,} | {pct:.2f}% |\n")
        else:
            vc = df[col].value_counts().head(15)
            f.write(f"**Top 15 Values:**\n\n")
            f.write("| Value | Count | Percentage |\n")
            f.write("|-------|-------|------------|\n")
            for val, cnt in vc.items():
                pct = cnt / len(df) * 100
                f.write(f"| {val} | {cnt:,} | {pct:.2f}% |\n")
        f.write("\n")
    
    if 'date' in df.columns:
        f.write(f"### Date Distribution\n\n")
        try:
            df['date_parsed'] = pd.to_datetime(df['date'], format='%d-%m-%Y', errors='coerce')
            f.write(f"- **Date Range:** {df['date_parsed'].min().strftime('%Y-%m-%d')} to {df['date_parsed'].max().strftime('%Y-%m-%d')}\n")
            f.write(f"- **Unique Dates:** {df['date_parsed'].nunique()}\n\n")
            
            df['month'] = df['date_parsed'].dt.to_period('M')
            monthly = df['month'].value_counts().sort_index()
            f.write("**Monthly Distribution:**\n\n")
            f.write("| Month | Count | Percentage |\n")
            f.write("|-------|-------|------------|\n")
            for month, cnt in monthly.items():
                pct = cnt / len(df) * 100
                f.write(f"| {month} | {cnt:,} | {pct:.2f}% |\n")
            f.write("\n")
        except Exception as e:
            f.write(f"Date parsing error: {e}\n\n")
    
    if 'pincode' in df.columns:
        f.write(f"### Pincode Analysis\n\n")
        f.write(f"- **Unique Pincodes:** {df['pincode'].nunique():,}\n")
        f.write(f"- **Pincode Range:** {df['pincode'].min()} to {df['pincode'].max()}\n\n")
    
    return df

if __name__ == "__main__":
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.write("# Aadhar Datasets - Exploratory Data Analysis Report\n\n")
        f.write("---\n\n")
        
        f.write("## Dataset Overview\n\n")
        
        f.write("### 1. Biometric Dataset\n\n")
        biometric_df, bio_files = load_dataset("api_data_aadhar_biometric")
        f.write(f"**Source Files:**\n\n")
        for fi in bio_files:
            f.write(f"{fi}\n")
        f.write(f"\n**Total Combined Rows:** {len(biometric_df):,}\n\n")
        
        f.write("### 2. Demographic Dataset\n\n")
        demographic_df, demo_files = load_dataset("api_data_aadhar_demographic")
        f.write(f"**Source Files:**\n\n")
        for fi in demo_files:
            f.write(f"{fi}\n")
        f.write(f"\n**Total Combined Rows:** {len(demographic_df):,}\n\n")
        
        f.write("### 3. Enrolment Dataset\n\n")
        enrolment_df, enrol_files = load_dataset("api_data_aadhar_enrolment")
        f.write(f"**Source Files:**\n\n")
        for fi in enrol_files:
            f.write(f"{fi}\n")
        f.write(f"\n**Total Combined Rows:** {len(enrolment_df):,}\n\n")
        
        f.write("---\n")
        
        f.write("\n# Detailed Analysis\n\n")
        
        analyze_dataset(biometric_df, "1. Biometric Data Analysis", f)
        f.write("\n---\n")
        
        analyze_dataset(demographic_df, "2. Demographic Data Analysis", f)
        f.write("\n---\n")
        
        analyze_dataset(enrolment_df, "3. Enrolment Data Analysis", f)
        f.write("\n---\n")
        
        f.write("\n# Cross-Dataset Comparison\n\n")
        
        f.write("## Size Comparison\n\n")
        f.write("| Dataset | Rows | Columns |\n")
        f.write("|---------|------|--------|\n")
        f.write(f"| Biometric | {len(biometric_df):,} | {len(biometric_df.columns)} |\n")
        f.write(f"| Demographic | {len(demographic_df):,} | {len(demographic_df.columns)} |\n")
        f.write(f"| Enrolment | {len(enrolment_df):,} | {len(enrolment_df.columns)} |\n\n")
        
        f.write("## Column Comparison\n\n")
        bio_cols = set(biometric_df.columns)
        demo_cols = set(demographic_df.columns)
        enrol_cols = set(enrolment_df.columns)
        
        common_cols = bio_cols & demo_cols & enrol_cols
        f.write(f"**Common Columns across all datasets:** {list(common_cols)}\n\n")
        
        f.write("### Biometric-specific columns\n")
        f.write(f"{list(bio_cols - common_cols)}\n\n")
        
        f.write("### Demographic-specific columns\n")
        f.write(f"{list(demo_cols - common_cols)}\n\n")
        
        f.write("### Enrolment-specific columns\n")
        f.write(f"{list(enrol_cols - common_cols)}\n\n")
        
        # Bhargavi Salunkhe UIDAI_1705
        f.write("## State Coverage Comparison\n\n")
        if 'state' in biometric_df.columns and 'state' in demographic_df.columns and 'state' in enrolment_df.columns:
            bio_states = set(biometric_df['state'].dropna().unique())
            demo_states = set(demographic_df['state'].dropna().unique())
            enrol_states = set(enrolment_df['state'].dropna().unique())
            
            f.write(f"- **States in Biometric:** {len(bio_states)}\n")
            f.write(f"- **States in Demographic:** {len(demo_states)}\n")
            f.write(f"- **States in Enrolment:** {len(enrol_states)}\n")
            
            all_states = bio_states | demo_states | enrol_states
            common_states = bio_states & demo_states & enrol_states
            f.write(f"- **Total Unique States (Union):** {len(all_states)}\n")
            f.write(f"- **States in All Datasets:** {len(common_states)}\n\n")
        
        f.write("\n---\n")
        f.write("\n*Report generated successfully.*\n")
    
    print(f"EDA Report saved to: {OUTPUT_FILE}")
