# UIDAI_1705
from flask import Blueprint, jsonify, request
import pandas as pd
import numpy as np
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))
from data.loader import get_combined_daily_aggregates
from models.anomaly_detector import AnomalyDetector

anomaly_bp = Blueprint('anomaly', __name__)

_detector = None
_cached_anomalies = None

def _get_detector():
    global _detector
    if _detector is None:
        _detector = AnomalyDetector()
    return _detector

def _add_features_vectorized(df):
    df = df.copy()
    df = df.sort_values(['district', 'service_type', 'date'])
    
    df['dayofweek'] = df['date'].dt.dayofweek
    df['month'] = df['date'].dt.month
    
    df['rolling_mean_7'] = df.groupby(['district', 'service_type'])['demand'].transform(
        lambda x: x.shift(1).rolling(7, min_periods=1).mean()
    )
    df['rolling_std_7'] = df.groupby(['district', 'service_type'])['demand'].transform(
        lambda x: x.shift(1).rolling(7, min_periods=1).std()
    )
    df['rolling_mean_30'] = df.groupby(['district', 'service_type'])['demand'].transform(
        lambda x: x.shift(1).rolling(30, min_periods=1).mean()
    )
    
    df = df.fillna(0)
    return df

@anomaly_bp.route('/anomalies', methods=['POST'])
def detect_anomalies():
    global _cached_anomalies
    
    data = request.json or {}
    service_type = data.get('service_type', 'all')
    top_k = data.get('top_k', 100)
    
    if _cached_anomalies is not None and service_type == 'all':
        return jsonify({
            'status': 'success',
            'anomalies': _cached_anomalies['anomalies'][:top_k],
            'summary': _cached_anomalies['summary']
        })
    
    df = get_combined_daily_aggregates()
    
    if service_type != 'all':
        df = df[df['service_type'] == service_type]
    
    if df.empty:
        return jsonify({'error': 'No data found'}), 404
    
    df = _add_features_vectorized(df)
    
    detector = _get_detector()
    detector.fit(df)
    result = detector.predict(df, top_k)
    
    if service_type == 'all':
        _cached_anomalies = result
    
    return jsonify({
        'status': 'success',
        **result
    })

@anomaly_bp.route('/anomalies/recent', methods=['GET'])
def get_recent_anomalies():
    df = get_combined_daily_aggregates()
    # Bhargavi Salunkhe UIDAI_1705
    latest_date = df['date'].max()
    df = df[df['date'] >= latest_date - pd.Timedelta(days=30)]
    
    df = _add_features_vectorized(df)
    
    detector = _get_detector()
    detector.fit(df)
    result = detector.predict(df, 50)
    
    return jsonify({
        'status': 'success',
        **result
    })
