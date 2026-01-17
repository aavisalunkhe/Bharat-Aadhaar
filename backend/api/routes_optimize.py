from flask import Blueprint, jsonify, request
import pandas as pd
import numpy as np
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))
from data.loader import get_combined_daily_aggregates
from models.optimizer import ResourceAllocator

optimize_bp = Blueprint('optimize', __name__)

_cached_forecast = None

@optimize_bp.route('/optimize', methods=['POST'])
def optimize_allocation():
    global _cached_forecast
    
    data = request.json or {}
    horizon = data.get('forecast_horizon', 30)
    districts = data.get('districts')
    budget = data.get('budget')
    capacity = data.get('capacity_per_staff', 50)
    sla = data.get('service_level_target', 0.95)
    
    df = get_combined_daily_aggregates()
    
    if districts:
        df = df[df['district'].isin(districts)]
    
    df_agg = df.groupby(['date', 'district']).agg(demand=('demand', 'sum')).reset_index()
    
    latest_date = df_agg['date'].max()
    
    historical = df_agg.groupby('district')['demand'].agg(['mean', 'std']).reset_index()
    historical.columns = ['district', 'avg_demand', 'std_demand']
    historical['std_demand'] = historical['std_demand'].fillna(0)
    # UIDAI_1705
    future_dates = pd.date_range(start=latest_date + pd.Timedelta(days=1), periods=horizon, freq='D')
    
    forecast_data = []
    for _, row in historical.iterrows():
        for date in future_dates:
            dow_factor = 1.1 if date.dayofweek < 5 else 0.8
            forecast_data.append({
                'district': row['district'],
                'date': date.strftime('%Y-%m-%d'),
                'expected_demand': int(row['avg_demand'] * dow_factor)
            })
    
    forecast_df = pd.DataFrame(forecast_data)
    
    if districts:
        forecast_df = forecast_df[forecast_df['district'].isin(districts)]
    # Bhargavi Salunkhe UIDAI_1705
    allocator = ResourceAllocator(capacity, 2000.0, sla)
    result = allocator.optimize(forecast_df, budget)
    
    return jsonify({
        'status': result['status'],
        'allocations': result['allocations'][:100],
        'summary': result['summary']
    })

@optimize_bp.route('/optimize/scenarios', methods=['POST'])
def scenario_analysis():
    data = request.json or {}
    districts = data.get('districts', ['Pune', 'Mumbai'])
    n_scenarios = min(data.get('n_scenarios', 50), 50)
    
    df = get_combined_daily_aggregates()
    df = df[df['district'].isin(districts)]
    
    historical = df.groupby('district')['demand'].mean().reset_index()
    historical.columns = ['district', 'avg_demand']
    
    future_dates = pd.date_range(start='2026-01-01', periods=7, freq='D')
    
    forecast_data = []
    for _, row in historical.iterrows():
        for date in future_dates:
            forecast_data.append({
                'district': row['district'],
                'date': date.strftime('%Y-%m-%d'),
                'expected_demand': int(row['avg_demand'])
            })
    
    forecast_df = pd.DataFrame(forecast_data)
    
    allocator = ResourceAllocator()
    result = allocator.simulate_scenarios(forecast_df, n_scenarios)
    
    return jsonify({
        'status': 'success',
        **result
    })
