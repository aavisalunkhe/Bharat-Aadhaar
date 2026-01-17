# UIDAI_1705
from flask import Flask
from flask_cors import CORS
from api import forecast_bp, anomaly_bp, optimize_bp, health_bp, insights_bp
from api.routes_stats import stats_bp

def create_app():
    app = Flask(__name__)
    CORS(app, origins="*", supports_credentials=True, methods=["GET", "POST", "OPTIONS"])
    
    app.register_blueprint(forecast_bp, url_prefix='/api')
    app.register_blueprint(anomaly_bp, url_prefix='/api')
    app.register_blueprint(optimize_bp, url_prefix='/api')
    app.register_blueprint(health_bp, url_prefix='/api')
    app.register_blueprint(stats_bp, url_prefix='/api')
    app.register_blueprint(insights_bp, url_prefix='/api')
    
    return app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True, port=5000, host='0.0.0.0')

