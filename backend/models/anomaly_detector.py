import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from typing import Dict
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))
from config import ANOMALY_CONTAMINATION

class AnomalyDetector:
    def __init__(self, contamination: float = ANOMALY_CONTAMINATION):
        self.isolation_forest = IsolationForest(
            n_estimators=100,
            contamination=contamination,
            random_state=42,
            n_jobs=-1
        )
        self.scaler = StandardScaler()
        self.feature_cols = ['demand', 'rolling_mean_7', 'rolling_std_7', 
                            'rolling_mean_30', 'dayofweek', 'month']
        self.is_fitted = False
    
    def fit(self, df: pd.DataFrame):
        df = df.dropna(subset=self.feature_cols)
        X = df[self.feature_cols]
        X_scaled = self.scaler.fit_transform(X)
        self.isolation_forest.fit(X_scaled)
        self.is_fitted = True
        return self
    
    def predict(self, df: pd.DataFrame, top_k: int = 100) -> Dict:
        df = df.copy()
        df = df.dropna(subset=self.feature_cols)
        X = df[self.feature_cols]
        X_scaled = self.scaler.transform(X)
        
        scores = -self.isolation_forest.score_samples(X_scaled)
        scores = (scores - scores.min()) / (scores.max() - scores.min() + 1e-10)
        
        df['anomaly_score'] = scores
        df['is_anomaly'] = scores > np.percentile(scores, 95)
        
        df['deviation'] = (df['demand'] - df['rolling_mean_7']) / (df['rolling_std_7'] + 1)
        df['anomaly_type'] = np.where(df['deviation'] > 2, 'volume_spike',
                             np.where(df['deviation'] < -2, 'volume_drop', 'pattern_violation'))
        
        top_anomalies = df.nlargest(top_k, 'anomaly_score')
        
        anomalies = []
        for i, (_, row) in enumerate(top_anomalies.iterrows()):
            anomalies.append({
                'rank': i + 1,
                'date': row['date'].strftime('%Y-%m-%d') if hasattr(row['date'], 'strftime') else str(row['date']),
                'district': row.get('district', 'Unknown'),
                'state': row.get('state', 'Unknown'),
                'service_type': row.get('service_type', 'Unknown'),
                'observed_value': int(row['demand']),
                'expected_value': int(row['rolling_mean_7']),
                'anomaly_score': round(row['anomaly_score'], 3),
                'anomaly_type': row['anomaly_type']
            })
        
        type_counts = df[df['is_anomaly']]['anomaly_type'].value_counts().to_dict()
        state_counts = df[df['is_anomaly']]['state'].value_counts().head(10).to_dict() if 'state' in df.columns else {}
        
        return {
            'anomalies': anomalies,
            'summary': {
                'total_anomalies': int(df['is_anomaly'].sum()),
                'by_type': type_counts,
                'by_state': state_counts
            }
        }
