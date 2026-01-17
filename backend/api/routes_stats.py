from flask import Blueprint, jsonify
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

stats_bp = Blueprint('stats', __name__)

_cached_stats = None

@stats_bp.route('/stats', methods=['GET'])
def get_stats():
    global _cached_stats
    if _cached_stats:
        return jsonify(_cached_stats)
    # UIDAI_1705
    from data.loader import get_combined_daily_aggregates
    df = get_combined_daily_aggregates()
    
    districts = df['district'].nunique()
    total_demand = int(df['demand'].sum())
    
    _cached_stats = {
        'status': 'success',
        'districts': districts,
        'total_records': len(df),
        'total_demand': total_demand,
        'date_range': {
            'start': str(df['date'].min().date()),
            'end': str(df['date'].max().date())
        }
    }
    return jsonify(_cached_stats)
# Bhargavi UIDAI_1705
@stats_bp.route('/stats/districts', methods=['GET'])
def get_districts_fast():
    from data.loader import get_combined_daily_aggregates
    df = get_combined_daily_aggregates()
    districts = sorted(df['district'].unique().tolist())
    return jsonify({'districts': districts[:100]})
