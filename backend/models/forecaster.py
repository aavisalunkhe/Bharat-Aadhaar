import pandas as pd
import numpy as np
from prophet import Prophet
import lightgbm as lgb
from typing import Dict, List
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))
from config import LGB_PARAMS

class HybridForecaster:
    def __init__(self):
        self.prophet_model = None
        self.lgb_model = None
        self.feature_cols = ['dayofweek', 'month', 'quarter', 'day', 'is_weekend', 
                            'is_month_end', 'is_month_start', 'lag_1', 'lag_7', 'lag_30',
                            'rolling_mean_7', 'rolling_std_7', 'rolling_mean_30', 'trend']
        self.is_fitted = False
    
    def fit(self, df: pd.DataFrame):
        prophet_df = df[['date', 'demand']].rename(columns={'date': 'ds', 'demand': 'y'})
        
        self.prophet_model = Prophet(
            yearly_seasonality=True,
            weekly_seasonality=True,
            daily_seasonality=False,
            seasonality_mode='multiplicative'
        )
        self.prophet_model.fit(prophet_df)
        
        prophet_pred = self.prophet_model.predict(prophet_df[['ds']])
        df = df.copy()
        df['prophet_pred'] = prophet_pred['yhat'].values
        df['residual'] = df['demand'] - df['prophet_pred']
        
        train_df = df.dropna(subset=self.feature_cols)
        X = train_df[self.feature_cols]
        y = train_df['residual']
        
        dtrain = lgb.Dataset(X, label=y)
        self.lgb_model = lgb.train(LGB_PARAMS, dtrain, num_boost_round=200)
        self.is_fitted = True
        return self
    
    def predict(self, periods: int, last_data: pd.DataFrame) -> Dict:
        future_dates = pd.date_range(
            start=last_data['date'].max() + pd.Timedelta(days=1),
            periods=periods,
            freq='D'
        )
        
        future_df = pd.DataFrame({'ds': future_dates})
        prophet_forecast = self.prophet_model.predict(future_df)
        
        predictions = []
        last_values = last_data['demand'].values[-30:].tolist()
        rolling_values = last_values.copy()
        
        for i, date in enumerate(future_dates):
            features = {
                'dayofweek': date.dayofweek,
                'month': date.month,
                'quarter': date.quarter,
                'day': date.day,
                'is_weekend': 1 if date.dayofweek in [5, 6] else 0,
                'is_month_end': 1 if date.is_month_end else 0,
                'is_month_start': 1 if date.is_month_start else 0,
                'lag_1': rolling_values[-1] if rolling_values else 0,
                'lag_7': rolling_values[-7] if len(rolling_values) >= 7 else rolling_values[0],
                'lag_30': rolling_values[-30] if len(rolling_values) >= 30 else rolling_values[0],
                'rolling_mean_7': np.mean(rolling_values[-7:]),
                'rolling_std_7': np.std(rolling_values[-7:]) if len(rolling_values) >= 2 else 0,
                'rolling_mean_30': np.mean(rolling_values[-30:]),
                'trend': len(last_data) + i
            }
            
            X_pred = pd.DataFrame([features])
            residual_pred = self.lgb_model.predict(X_pred)[0]
            prophet_pred = prophet_forecast.iloc[i]['yhat']
            
            final_pred = max(0, prophet_pred + residual_pred)
            rolling_values.append(final_pred)
            if len(rolling_values) > 60:
                rolling_values.pop(0)
            
            predictions.append({
                'date': date.strftime('%Y-%m-%d'),
                'forecast': round(final_pred),
                'lower_bound': round(max(0, prophet_forecast.iloc[i]['yhat_lower'] + residual_pred * 0.8)),
                'upper_bound': round(prophet_forecast.iloc[i]['yhat_upper'] + residual_pred * 1.2)
            })
        
        return {
            'predictions': predictions,
            'components': {
                'trend': prophet_forecast['trend'].tolist(),
                'weekly': prophet_forecast['weekly'].tolist() if 'weekly' in prophet_forecast.columns else []
            }
        }
    
    def get_feature_importance(self) -> Dict:
        importance = self.lgb_model.feature_importance(importance_type='gain')
        return dict(zip(self.feature_cols, importance.tolist()))
