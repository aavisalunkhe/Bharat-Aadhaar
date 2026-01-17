from flask import Blueprint, jsonify, request
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))
from data.loader import get_combined_daily_aggregates
from data.feature_engineer import prepare_forecast_data
from models.forecaster import HybridForecaster
import joblib
# UIDAI_1705

forecast_bp = Blueprint('forecast', __name__)

_forecaster_cache = {}

def _get_forecaster(district: str, service_type: str):
    key = f"{district}_{service_type}"
    if key in _forecaster_cache:
        return _forecaster_cache[key]
    
    cache_path = Path(__file__).parent.parent / ".cache" / f"forecaster_{key}.pkl"
    if cache_path.exists():
        _forecaster_cache[key] = joblib.load(cache_path)
        return _forecaster_cache[key]
    
    return None

@forecast_bp.route('/forecast', methods=['POST'])
def forecast():
    data = request.json or {}
    district = data.get('district')
    service_type = data.get('service_type', 'all')
    horizon = data.get('horizon_days', 30)
    
    if not district:
        return jsonify({'error': 'district is required'}), 400
    
    df = get_combined_daily_aggregates()
    df_filtered = prepare_forecast_data(df, district, service_type)
    
    if df_filtered.empty:
        return jsonify({'error': 'No data found for given filters'}), 404
    
    forecaster = HybridForecaster()
    forecaster.fit(df_filtered)
    
    result = forecaster.predict(horizon, df_filtered)
    
    return jsonify({
        'status': 'success',
        'district': district,
        'service_type': service_type,
        'forecast': result
    })

@forecast_bp.route('/forecast/districts', methods=['GET'])
def get_districts():
    df = get_combined_daily_aggregates()
    districts = sorted(df['district'].unique().tolist())
    return jsonify({'districts': districts})

@forecast_bp.route('/forecast/services', methods=['GET'])
def get_services():
    return jsonify({'services': ['biometric', 'demographic', 'enrolment', 'all']})

@forecast_bp.route('/forecast/train', methods=['POST'])
def train_forecaster():
    data = request.json or {}
    district = data.get('district')
    service_type = data.get('service_type', 'biometric')
    
    if not district:
        return jsonify({'error': 'district is required'}), 400
    
    df = get_combined_daily_aggregates()
    df_filtered = prepare_forecast_data(df, district, service_type)
    
    if df_filtered.empty:
        return jsonify({'error': 'No data found'}), 404
    # Bhargavi Salunkhe
    forecaster = HybridForecaster()
    forecaster.fit(df_filtered)
    
    cache_path = Path(__file__).parent.parent / ".cache" / f"forecaster_{district}_{service_type}.pkl"
    joblib.dump(forecaster, cache_path)
    
    importance = forecaster.get_feature_importance()
    
    return jsonify({
        'status': 'success',
        'message': f'Forecaster trained for {district} - {service_type}',
        'feature_importance': importance
    })
