# UIDAI_1705

import pandas as pd
import numpy as np
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "cleaned_data"
OUTPUT_DIR = BASE_DIR / "insights"

def load_data():
    print("Loading cleaned data...")
    bio = pd.read_csv(DATA_DIR / "biometric_cleaned.csv", parse_dates=['date'])
    demo = pd.read_csv(DATA_DIR / "demographic_cleaned.csv", parse_dates=['date'])
    enrol = pd.read_csv(DATA_DIR / "enrolment_cleaned.csv", parse_dates=['date'])
    
    print(f"  Biometric: {len(bio):,} rows")
    print(f"  Demographic: {len(demo):,} rows")
    print(f"  Enrolment: {len(enrol):,} rows")
    
    return bio, demo, enrol


def univariate_analysis(bio, demo, enrol, f):
    f.write("# PART 1: UNIVARIATE ANALYSIS\n\n")
    f.write("Analysis of individual variables after data cleaning.\n\n")
    
    f.write("## 1.1 Regional Distribution of Aadhaar Activities\n\n")
    
    for name, df in [('Biometric Updates', bio), ('Demographic Updates', demo), ('New Enrolments', enrol)]:
        f.write(f"### {name}\n\n")
        region_totals = df.groupby('region')['total'].sum().sort_values(ascending=False)
        total = region_totals.sum()
        
        f.write("| Region | Total Volume | % Share |\n")
        f.write("|--------|-------------|--------|\n")
        for region, vol in region_totals.items():
            f.write(f"| {region} | {vol:,.0f} | {vol/total*100:.1f}% |\n")
        f.write("\n")
    
    f.write("## 1.2 State-wise Activity Distribution\n\n")
    f.write("Top 10 states by Aadhaar activity volume:\n\n")
    
    bio_states = bio.groupby('state')['total'].sum().sort_values(ascending=False).head(10)
    f.write("| State | Biometric Updates | Rank |\n")
    f.write("|-------|-------------------|------|\n")
    for i, (state, vol) in enumerate(bio_states.items(), 1):
        f.write(f"| {state} | {vol:,.0f} | {i} |\n")
    f.write("\n")
    
    f.write("## 1.3 Age Group Distribution\n\n")
    
    f.write("### New Enrolments by Age Group\n\n")
    age_totals = {
        'Children (0-5)': enrol['age_0_5'].sum(),
        'Youth (5-17)': enrol['age_5_17'].sum(),
        'Adults (18+)': enrol['age_18_greater'].sum()
    }
    total_enrol = sum(age_totals.values())
    
    f.write("| Age Group | Total | % Share |\n")
    f.write("|-----------|-------|--------|\n")
    for group, vol in age_totals.items():
        f.write(f"| {group} | {vol:,.0f} | {vol/total_enrol*100:.1f}% |\n")
    f.write("\n")
    
    f.write("> **Key Insight:** ")
    child_pct = age_totals['Children (0-5)'] / total_enrol * 100
    if child_pct > 50:
        f.write(f"Children (0-5) represent {child_pct:.1f}% of new enrolments, indicating strong birth registration coverage.\n\n")
    else:
        f.write(f"Youth (5-17) and Adults together represent {100-child_pct:.1f}% of new enrolments, suggesting late-stage Aadhaar adoption.\n\n")
    
    return region_totals


def bivariate_analysis(bio, demo, enrol, f):
    f.write("# PART 2: BIVARIATE ANALYSIS\n\n")
    f.write("Analysis of relationships between pairs of variables.\n\n")
    
    f.write("## 2.1 Regional Seasonal Patterns (Region × Month)\n\n")
    f.write("Monthly distribution of biometric updates by region:\n\n")
    
    bio_region_month = bio.groupby(['region', 'month'])['total'].sum().unstack(fill_value=0)
    
    bio_region_month_pct = bio_region_month.div(bio_region_month.sum(axis=1), axis=0) * 100
    
    f.write("| Region | Sep | Oct | Nov | Dec | Peak Month |\n")
    f.write("|--------|-----|-----|-----|-----|------------|\n")
    for region in bio_region_month_pct.index:
        row = bio_region_month_pct.loc[region]
        sep = row.get(9, 0)
        oct_ = row.get(10, 0)
        nov = row.get(11, 0)
        dec = row.get(12, 0)
        peak = row.idxmax()
        f.write(f"| {region} | {sep:.1f}% | {oct_:.1f}% | {nov:.1f}% | {dec:.1f}% | {pd.Timestamp(2025, peak, 1).strftime('%B')} |\n")
    f.write("\n")
    
    f.write("## 2.2 Age Demographics by State (State × Age Group)\n\n")
    f.write("Child (0-5) enrolment percentage by top 10 states:\n\n")
    # Bhargavi Salunkhe UIDAI_1705
    state_age = enrol.groupby('state').agg({
        'age_0_5': 'sum',
        'age_5_17': 'sum',
        'age_18_greater': 'sum',
        'total': 'sum'
    })
    state_age['child_pct'] = state_age['age_0_5'] / state_age['total'] * 100
    state_age = state_age.sort_values('total', ascending=False).head(10)
    
    f.write("| State | Total Enrolments | Child (0-5) % | Insight |\n")
    f.write("|-------|-----------------|--------------|--------|\n")
    for state, row in state_age.iterrows():
        child_pct = row['child_pct']
        if child_pct > 70:
            insight = "🟢 High birth coverage"
        elif child_pct < 50:
            insight = "🟡 Late adoption pattern"
        else:
            insight = "⚪ Balanced"
        f.write(f"| {state} | {row['total']:,.0f} | {child_pct:.1f}% | {insight} |\n")
    f.write("\n")
    
    f.write("## 2.3 Service Type Distribution by Region\n\n")
    
    bio_by_region = bio.groupby('region')['total'].sum()
    demo_by_region = demo.groupby('region')['total'].sum()
    enrol_by_region = enrol.groupby('region')['total'].sum()
    
    combined = pd.DataFrame({
        'Biometric': bio_by_region,
        'Demographic': demo_by_region,
        'Enrolment': enrol_by_region
    }).fillna(0)
    
    combined['Dominant Service'] = combined.idxmax(axis=1)
    combined['Total'] = combined[['Biometric', 'Demographic', 'Enrolment']].sum(axis=1)
    
    f.write("| Region | Biometric | Demographic | Enrolment | Dominant Service |\n")
    f.write("|--------|-----------|-------------|-----------|------------------|\n")
    for region in combined.index:
        row = combined.loc[region]
        f.write(f"| {region} | {row['Biometric']:,.0f} | {row['Demographic']:,.0f} | {row['Enrolment']:,.0f} | {row['Dominant Service']} |\n")
    f.write("\n")
    
    f.write("> **Key Insight:** Demographic updates dominate across most regions, suggesting a mature Aadhaar ecosystem where address/name changes are the primary activity.\n\n")
    
    f.write("## 2.4 Weekday vs Weekend Activity Patterns\n\n")
    
    bio_weekend = bio.groupby('is_weekend')['total'].mean()
    demo_weekend = demo.groupby('is_weekend')['total'].mean()
    
    f.write("| Service Type | Weekday Avg | Weekend Avg | Weekend Drop |\n")
    f.write("|--------------|-------------|-------------|-------------|\n")
    if 0 in bio_weekend.index and 1 in bio_weekend.index:
        bio_drop = (bio_weekend[0] - bio_weekend[1]) / bio_weekend[0] * 100
        f.write(f"| Biometric | {bio_weekend[0]:.0f} | {bio_weekend[1]:.0f} | {bio_drop:.1f}% |\n")
    if 0 in demo_weekend.index and 1 in demo_weekend.index:
        demo_drop = (demo_weekend[0] - demo_weekend[1]) / demo_weekend[0] * 100
        f.write(f"| Demographic | {demo_weekend[0]:.0f} | {demo_weekend[1]:.0f} | {demo_drop:.1f}% |\n")
    f.write("\n")
    
    return combined


def trivariate_analysis(bio, demo, enrol, f):
    f.write("# PART 3: TRIVARIATE ANALYSIS\n\n")
    f.write("Analysis of relationships between three variables simultaneously.\n\n")
    
    f.write("## 3.1 Top States by Month and Service Type\n\n")
    f.write("Identifying which states drove peak activity each month:\n\n")
    
    bio['service'] = 'Biometric'
    demo['service'] = 'Demographic'
    enrol['service'] = 'Enrolment'
    
    f.write("| Month | Biometric Leader | Demographic Leader | Enrolment Leader |\n")
    f.write("|-------|-----------------|--------------------|-----------------|\n")
    
    for month in [9, 10, 11, 12]:
        month_name = pd.Timestamp(2025, month, 1).strftime('%B')
        
        bio_top = bio[bio['month']==month].groupby('state')['total'].sum().idxmax()
        demo_top = demo[demo['month']==month].groupby('state')['total'].sum().idxmax()
        enrol_top = enrol[enrol['month']==month].groupby('state')['total'].sum().idxmax()
        
        f.write(f"| {month_name} | {bio_top} | {demo_top} | {enrol_top} |\n")
    f.write("\n")
    
    f.write("## 3.2 Age Group Distribution by Region Over Time\n\n")
    f.write("Child enrolment proportion by region and quarter:\n\n")
    
    region_qtr = enrol.groupby(['region', 'quarter']).agg({
        'age_0_5': 'sum',
        'total': 'sum'
    })
    region_qtr['child_pct'] = region_qtr['age_0_5'] / region_qtr['total'] * 100
    region_qtr = region_qtr.reset_index()
    
    pivot = region_qtr.pivot(index='region', columns='quarter', values='child_pct').fillna(0)
    
    f.write("| Region | Q3 (Jul-Sep) | Q4 (Oct-Dec) | Trend |\n")
    f.write("|--------|-------------|--------------|-------|\n")
    for region in pivot.index:
        q3 = pivot.loc[region].get(3, 0)
        q4 = pivot.loc[region].get(4, 0)
        if q4 > q3 + 2:
            trend = "↑ Increasing"
        elif q4 < q3 - 2:
            trend = "↓ Decreasing"
        else:
            trend = "→ Stable"
        f.write(f"| {region} | {q3:.1f}% | {q4:.1f}% | {trend} |\n")
    f.write("\n")
    
    f.write("## 3.3 District Concentration Analysis\n\n")
    f.write("Districts accounting for 50% of state volume (high concentration indicates urban dominance):\n\n")
    
    state_district = bio.groupby(['state', 'district'])['total'].sum().reset_index()
    
    high_concentration_states = []
    for state in bio['state'].unique():
        state_data = state_district[state_district['state']==state].sort_values('total', ascending=False)
        total = state_data['total'].sum()
        cumsum = state_data['total'].cumsum()
        districts_50pct = (cumsum <= total * 0.5).sum() + 1
        total_districts = len(state_data)
        if total_districts >= 10 and districts_50pct <= 3:
            high_concentration_states.append((state, districts_50pct, total_districts))
    
    if high_concentration_states:
        f.write("| State | Districts for 50% | Total Districts | Concentration |\n")
        f.write("|-------|-------------------|-----------------|---------------|\n")
        for state, d50, d_total in sorted(high_concentration_states, key=lambda x: x[1])[:10]:
            conc = "🔴 Very High" if d50 <= 2 else "🟡 High"
            f.write(f"| {state} | {d50} | {d_total} | {conc} |\n")
        f.write("\n")
        f.write("> **Key Insight:** States with high district concentration indicate urban-centric Aadhaar activity, potentially signaling rural coverage gaps.\n\n")
    
    return pivot


def generate_insights(bio, demo, enrol, f):
    f.write("# PART 4: SOCIETAL INSIGHTS & POLICY IMPLICATIONS\n\n")
    
    f.write("## 4.1 Birth Registration and Early Childhood Coverage\n\n")
    
    child_enrol = enrol['age_0_5'].sum()
    total_enrol = enrol['total'].sum()
    child_pct = child_enrol / total_enrol * 100
    
    f.write(f"**Finding:** {child_pct:.1f}% of new Aadhaar enrolments are children aged 0-5.\n\n")
    
    if child_pct > 60:
        f.write("**Interpretation:** This high proportion suggests strong integration between birth registration systems and Aadhaar enrolment. ")
        f.write("Most newborns are being enrolled in Aadhaar near birth.\n\n")
        f.write("**Policy Implication:** Continue hospital-based enrolment programs and explore mandatory birth-Aadhaar linking.\n\n")
    else:
        f.write("**Interpretation:** A significant portion of new enrolments are older individuals, suggesting ongoing ")
        f.write("first-time Aadhaar adoption among the population.\n\n")
        f.write("**Policy Implication:** Focus outreach on identifying unenrolled populations, particularly in remote areas.\n\n")
    
    f.write("## 4.2 Regional Service Disparities\n\n")
    
    bio_region = bio.groupby('region')['total'].sum()
    demo_region = demo.groupby('region')['total'].sum()
    
    south_share_bio = bio_region.get('South', 0) / bio_region.sum() * 100
    south_share_demo = demo_region.get('South', 0) / demo_region.sum() * 100
    
    f.write(f"**Finding:** South India accounts for {south_share_bio:.1f}% of biometric updates and {south_share_demo:.1f}% of demographic updates.\n\n")
    f.write("**Interpretation:** Southern states show higher Aadhaar UPDATE activity relative to their population share (~21% of India).\n\n")
    f.write("Possible reasons:\n")
    f.write("1. Higher digital literacy and awareness\n")
    f.write("2. More developed enrolment center infrastructure\n")
    f.write("3. Greater integration of Aadhaar in state services requiring regular updates\n\n")
    
    f.write("**Policy Implication:** Study southern state models for best practices in Aadhaar service delivery.\n\n")
    
    f.write("## 4.3 Aadhaar Ecosystem Maturity Index\n\n")
    
    total_updates = bio['total'].sum() + demo['total'].sum()
    total_new = enrol['total'].sum()
    ratio = total_updates / total_new
    
    f.write(f"**Finding:** Update-to-Enrolment Ratio = {ratio:.2f}\n\n")
    f.write(f"For every new Aadhaar enrolment, there are {ratio:.1f} updates (biometric + demographic).\n\n")
    
    if ratio > 3:
        f.write("**Interpretation:** The Aadhaar ecosystem is MATURE. The primary activity is maintaining/updating ")
        f.write("existing Aadhaar numbers rather than creating new ones. This suggests:\n")
        f.write("- Near-universal Aadhaar coverage achieved\n")
        f.write("- Active use of Aadhaar-linked services requiring updates\n")
        f.write("- Population mobility driving address changes\n\n")
    
    f.write("## 4.4 Service Accessibility Patterns\n\n")
    
    bio_dow = bio.groupby('day_name')['total'].mean()
    
    f.write("Average daily biometric update volume by day:\n\n")
    days_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    
    f.write("| Day | Avg Volume | Relative Activity |\n")
    f.write("|-----|------------|-------------------|\n")
    max_vol = bio_dow.max()
    for day in days_order:
        vol = bio_dow.get(day, 0)
        bar = "█" * int(vol / max_vol * 10)
        f.write(f"| {day} | {vol:,.0f} | {bar} |\n")
    f.write("\n")
    
    weekend_vol = bio_dow.get('Saturday', 0) + bio_dow.get('Sunday', 0)
    weekday_vol = sum(bio_dow.get(d, 0) for d in ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'])
    weekend_ratio = weekend_vol / (weekday_vol / 5 * 2) if weekday_vol > 0 else 0
    
    f.write(f"**Finding:** Weekend activity is {weekend_ratio:.0%} of weekday average.\n\n")
    if weekend_ratio < 0.5:
        f.write("**Policy Implication:** Low weekend availability may create accessibility barriers for working populations. ")
        f.write("Consider extended weekend hours at enrolment centers.\n\n")
    
    return {
        'child_enrollment_pct': child_pct,
        'south_share_bio': south_share_bio,
        'update_to_enrol_ratio': ratio,
        'weekend_activity_ratio': weekend_ratio
    }


def main():
    OUTPUT_DIR.mkdir(exist_ok=True)
    
    bio, demo, enrol = load_data()
    
    report_path = OUTPUT_DIR / "societal_insights_report.md"
    
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write("# UIDAI Hackathon 2026: Societal Insights Report\n\n")
        f.write("## Unlocking Societal Trends in Aadhaar Enrolment and Updates\n\n")
        f.write("---\n\n")
        
        f.write("## Executive Summary\n\n")
        f.write("This report presents a comprehensive analysis of Aadhaar enrolment and update data ")
        f.write("to identify meaningful societal patterns, trends, and insights that can inform ")
        f.write("policy decisions and system improvements.\n\n")
        f.write("---\n\n")
        
        print("\nPerforming univariate analysis...")
        univariate_analysis(bio, demo, enrol, f)
        
        f.write("---\n\n")
        
        print("Performing bivariate analysis...")
        bivariate_analysis(bio, demo, enrol, f)
        
        f.write("---\n\n")
        
        print("Performing trivariate analysis...")
        trivariate_analysis(bio, demo, enrol, f)
        
        f.write("---\n\n")
        
        print("Generating societal insights...")
        insights = generate_insights(bio, demo, enrol, f)
        
        f.write("---\n\n")
        f.write("*Report generated using cleaned Aadhaar datasets.*\n")
    
    print(f"\n✓ Report saved to: {report_path}")
    print("\n=== KEY FINDINGS ===")
    print(f"  Child Enrolment: {insights['child_enrollment_pct']:.1f}% of new enrolments")
    print(f"  South India Share: {insights['south_share_bio']:.1f}% of biometric updates")
    print(f"  Update:Enrol Ratio: {insights['update_to_enrol_ratio']:.2f}")
    print(f"  Weekend Activity: {insights['weekend_activity_ratio']:.0%} of weekday")
    
    return bio, demo, enrol, insights


if __name__ == "__main__":
    bio, demo, enrol, insights = main()
