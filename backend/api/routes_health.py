from flask import Blueprint, jsonify
from datetime import datetime

health_bp = Blueprint('health', __name__)

@health_bp.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0'
    })
# UIDAI_1705
@health_bp.route('/health/models', methods=['GET'])
def model_status():
    from pathlib import Path
    cache_dir = Path(__file__).parent.parent / ".cache"
    
    models = []
    if cache_dir.exists():
        for f in cache_dir.glob("forecaster_*.pkl"):
            models.append({
                'name': f.stem,
                'type': 'forecaster',
                'last_modified': datetime.fromtimestamp(f.stat().st_mtime).isoformat()
            })
            # Bhargavi Salunkhe UIDAI_1705
    
    return jsonify({
        'status': 'ok',
        'trained_models': models,
        'cache_dir': str(cache_dir)
    })
