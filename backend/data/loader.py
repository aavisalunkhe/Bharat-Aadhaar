import pandas as pd
from pathlib import Path
from typing import Dict
import sys
sys.path.append(str(Path(__file__).parent.parent))
from config import BIOMETRIC_DIR, DEMOGRAPHIC_DIR, ENROLMENT_DIR, CACHE_DIR
# UIDAI_1705

def _load_folder(folder: Path) -> pd.DataFrame:
    dfs = [pd.read_csv(f) for f in sorted(folder.glob("*.csv"))]
    return pd.concat(dfs, ignore_index=True)

def load_all_datasets() -> Dict[str, pd.DataFrame]:
    cache_file = CACHE_DIR / "datasets.pkl"
    if cache_file.exists():
        import joblib
        return joblib.load(cache_file)
    
    datasets = {
        'biometric': _load_folder(BIOMETRIC_DIR),
        'demographic': _load_folder(DEMOGRAPHIC_DIR),
        'enrolment': _load_folder(ENROLMENT_DIR)
    }
    
    for name, df in datasets.items():
        df['date'] = pd.to_datetime(df['date'], format='%d-%m-%Y')
        df['service_type'] = name
    
    import joblib
    joblib.dump(datasets, cache_file)
    return datasets

def get_combined_daily_aggregates(datasets: Dict[str, pd.DataFrame] = None) -> pd.DataFrame:
    import joblib
    cache_file = CACHE_DIR / "daily_agg.pkl"
    if cache_file.exists():
        return joblib.load(cache_file)
    
    if datasets is None:
        datasets = load_all_datasets()
    
    agg_list = []
    
    bio = datasets['biometric']
    bio_agg = bio.groupby(['date', 'state', 'district']).agg(
        demand=('bio_age_5_17', 'sum'),
        demand_17_plus=('bio_age_17_', 'sum')
    ).reset_index()
    bio_agg['demand'] = bio_agg['demand'] + bio_agg['demand_17_plus']
    bio_agg['service_type'] = 'biometric'
    agg_list.append(bio_agg[['date', 'state', 'district', 'service_type', 'demand']])
    
    demo = datasets['demographic']
    demo_agg = demo.groupby(['date', 'state', 'district']).agg(
        demand=('demo_age_5_17', 'sum'),
        demand_17_plus=('demo_age_17_', 'sum')
    ).reset_index()
    demo_agg['demand'] = demo_agg['demand'] + demo_agg['demand_17_plus']
    demo_agg['service_type'] = 'demographic'
    agg_list.append(demo_agg[['date', 'state', 'district', 'service_type', 'demand']])
    
    enrol = datasets['enrolment']
    enrol_agg = enrol.groupby(['date', 'state', 'district']).agg(
        demand_0_5=('age_0_5', 'sum'),
        demand_5_17=('age_5_17', 'sum'),
        demand_18=('age_18_greater', 'sum')
    ).reset_index()
    enrol_agg['demand'] = enrol_agg['demand_0_5'] + enrol_agg['demand_5_17'] + enrol_agg['demand_18']
    enrol_agg['service_type'] = 'enrolment'
    agg_list.append(enrol_agg[['date', 'state', 'district', 'service_type', 'demand']])
    # Bharagvi UIDAI_1705
    combined = pd.concat(agg_list, ignore_index=True)
    combined = combined.sort_values(['district', 'service_type', 'date']).reset_index(drop=True)
    joblib.dump(combined, cache_file)
    return combined
