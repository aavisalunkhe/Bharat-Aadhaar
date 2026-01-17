import pandas as pd
import numpy as np

def create_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df = df.sort_values('date').reset_index(drop=True)
    # UIDAI_1705
    df['dayofweek'] = df['date'].dt.dayofweek
    df['month'] = df['date'].dt.month
    df['quarter'] = df['date'].dt.quarter
    df['day'] = df['date'].dt.day
    df['is_weekend'] = df['dayofweek'].isin([5, 6]).astype(int)
    df['is_month_end'] = df['date'].dt.is_month_end.astype(int)
    df['is_month_start'] = df['date'].dt.is_month_start.astype(int)
    
    df['lag_1'] = df['demand'].shift(1)
    df['lag_7'] = df['demand'].shift(7)
    df['lag_30'] = df['demand'].shift(30)
    
    df['rolling_mean_7'] = df['demand'].shift(1).rolling(7, min_periods=1).mean()
    df['rolling_std_7'] = df['demand'].shift(1).rolling(7, min_periods=1).std()
    df['rolling_mean_30'] = df['demand'].shift(1).rolling(30, min_periods=1).mean()
    
    df['trend'] = np.arange(len(df))
    
    df = df.fillna(0)
    return df

def prepare_forecast_data(df: pd.DataFrame, district: str = None, service_type: str = None) -> pd.DataFrame:
    filtered = df.copy()
    if district:
        filtered = filtered[filtered['district'] == district]
    if service_type and service_type != 'all':
        filtered = filtered[filtered['service_type'] == service_type]
    
    if district and service_type and service_type != 'all':
        return create_features(filtered)
    # Bhargavi Salunkhe
    result = []
    for (d, s), group in filtered.groupby(['district', 'service_type']):
        result.append(create_features(group))
    return pd.concat(result, ignore_index=True)
