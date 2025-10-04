#demand_predictor
"""
Demand and price prediction using machine learning.
Implements time series forecasting with linear regression and random forest models.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional, Tuple
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score
import os


class DemandPredictor:
    """ML-based demand and price forecasting for rural products."""
    
    def __init__(self, data_file: str = "data/price_timeseries_sample.csv"):
        """Initialize predictor with historical data."""
        self.data_file = data_file
        self.df = None
        self.models = {}
        self.feature_columns = []
        
    def load_data(self) -> bool:
        """Load and preprocess time series data."""
        try:
            self.df = pd.read_csv(self.data_file)
            self.df['date'] = pd.to_datetime(self.df['date'])
            
            # Create additional features
            self.df['month'] = self.df['date'].dt.month
            self.df['week_of_year'] = self.df['date'].dt.isocalendar().week
            
            # Encode categorical variables
            self.df['season_encoded'] = self.df['season'].map({
                'Winter': 0, 'Spring': 1, 'Summer': 2, 'Monsoon': 3
            })
            
            self.df['weather_encoded'] = self.df['weather_condition'].map({
                'Clear': 0, 'Cloudy': 1, 'Rain': 2, 'Hot': 3,
                'Cold': 4, 'Warm': 5, 'Very Hot': 6, 'Extreme Heat': 7,
                'Heavy Rain': 8, 'Monsoon': 9, 'Moderate': 10
            })
            
            # Fill any missing encoded values
            self.df['season_encoded'].fillna(0, inplace=True)
            self.df['weather_encoded'].fillna(0, inplace=True)
            
            print(f"✓ Loaded {len(self.df)} records from {self.data_file}")
            return True
            
        except Exception as e:
            print(f"✗ Error loading data: {str(e)}")
            return False
    
    def train_model(self, product: str, target: str = 'price_per_kg') -> Dict[str, Any]:
        """
        Train prediction model for specific product.
        
        Args:
            product: Product name (e.g., "Tomato", "Milk")
            target: Target variable ('price_per_kg' or 'demand_units')
        
        Returns:
            Dictionary with model performance metrics
        """
        if self.df is None:
            return {"error": "Data not loaded. Call load_data() first."}
        
        # Filter data for specific product
        product_df = self.df[self.df['product'] == product].copy()
        
        if len(product_df) == 0:
            return {"error": f"No data found for product: {product}"}
        
        # Select features
        self.feature_columns = ['month', 'week_of_year', 'season_encoded', 'weather_encoded']
        
        X = product_df[self.feature_columns]
        y = product_df[target]
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Train Linear Regression
        lr_model = LinearRegression()
        lr_model.fit(X_train, y_train)
        lr_pred = lr_model.predict(X_test)
        lr_mae = mean_absolute_error(y_test, lr_pred)
        lr_r2 = r2_score(y_test, lr_pred)
        
        # Train Random Forest
        rf_model = RandomForestRegressor(n_estimators=50, random_state=42, max_depth=5)
        rf_model.fit(X_train, y_train)
        rf_pred = rf_model.predict(X_test)
        rf_mae = mean_absolute_error(y_test, rf_pred)
        rf_r2 = r2_score(y_test, rf_pred)
        
        # Select best model
        best_model = rf_model if rf_mae < lr_mae else lr_model
        best_model_name = "Random Forest" if rf_mae < lr_mae else "Linear Regression"
        
        # Store model
        model_key = f"{product}_{target}"
        self.models[model_key] = {
            'model': best_model,
            'features': self.feature_columns,
            'target': target
        }
        
        return {
            "product": product,
            "target": target,
            "best_model": best_model_name,
            "metrics": {
                "linear_regression": {"mae": round(lr_mae, 2), "r2": round(lr_r2, 3)},
                "random_forest": {"mae": round(rf_mae, 2), "r2": round(rf_r2, 3)}
            },
            "training_samples": len(X_train),
            "test_samples": len(X_test),
            "feature_importance": dict(zip(self.feature_columns, 
                                          best_model.feature_importances_ if hasattr(best_model, 'feature_importances_') else [0]*len(self.feature_columns)))
        }
    
    def predict(self, product: str, month: int, season: str, 
                weather: str, target: str = 'price_per_kg') -> Dict[str, Any]:
        """
        Predict price or demand for given conditions.
        
        Args:
            product: Product name
            month: Month number (1-12)
            season: Season name
            weather: Weather condition
            target: Target variable to predict
        
        Returns:
            Dictionary with prediction and confidence
        """
        model_key = f"{product}_{target}"
        
        if model_key not in self.models:
            return {"error": f"Model not trained for {product} - {target}. Train first."}
        
        # Encode inputs
        season_map = {'Winter': 0, 'Spring': 1, 'Summer': 2, 'Monsoon': 3}
        weather_map = {
            'Clear': 0, 'Cloudy': 1, 'Rain': 2, 'Hot': 3, 'Cold': 4,
            'Warm': 5, 'Very Hot': 6, 'Extreme Heat': 7, 'Heavy Rain': 8,
            'Monsoon': 9, 'Moderate': 10
        }
        
        season_encoded = season_map.get(season, 0)
        weather_encoded = weather_map.get(weather, 0)
        week_of_year = (month - 1) * 4 + 2  # Approximate week
        
        # Create feature array
        features = np.array([[month, week_of_year, season_encoded, weather_encoded]])
        
        # Predict
        model_info = self.models[model_key]
        prediction = model_info['model'].predict(features)[0]
        
        return {
            "product": product,
            "target": target,
            "predicted_value": round(prediction, 2),
            "unit": "₹/kg" if target == 'price_per_kg' else "units",
            "conditions": {
                "month": month,
                "season": season,
                "weather": weather
            },
            "confidence": "moderate"  # Could be enhanced with prediction intervals
        }
    
    def forecast_next_months(self, product: str, months_ahead: int = 3,
                            target: str = 'price_per_kg') -> Dict[str, Any]:
        """
        Forecast next N months based on seasonal patterns.
        
        Args:
            product: Product name
            months_ahead: Number of months to forecast
            target: Target variable
        
        Returns:
            Dictionary with monthly forecasts
        """
        if self.df is None or product not in self.df['product'].values:
            return {"error": "Data not available or product not found"}
        
        # Get latest date
        product_df = self.df[self.df['product'] == product]
        latest_date = product_df['date'].max()
        
        forecasts = []
        seasonal_pattern = ['Winter', 'Spring', 'Summer', 'Monsoon']
        
        for i in range(1, months_ahead + 1):
            future_date = latest_date + pd.DateOffset(months=i)
            month = future_date.month
            season = seasonal_pattern[(month - 1) // 3]
            
            # Use average weather for season
            weather_by_season = {
                'Winter': 'Clear', 'Spring': 'Warm',
                'Summer': 'Hot', 'Monsoon': 'Rain'
            }
            weather = weather_by_season.get(season, 'Clear')
            
            pred_result = self.predict(product, month, season, weather, target)
            
            if 'error' not in pred_result:
                forecasts.append({
                    "month": i,
                    "date": future_date.strftime('%Y-%m'),
                    "predicted_value": pred_result['predicted_value'],
                    "season": season
                })
        
        return {
            "product": product,
            "target": target,
            "forecast_period": f"{months_ahead} months",
            "forecasts": forecasts,
            "recommendation": self._generate_recommendation(forecasts, target)
        }
    
    def _generate_recommendation(self, forecasts: List[Dict], target: str) -> str:
        """Generate actionable recommendation from forecasts."""
        if not forecasts:
            return "Insufficient data for recommendation"
        
        values = [f['predicted_value'] for f in forecasts]
        trend = "increasing" if values[-1] > values[0] else "decreasing" if values[-1] < values[0] else "stable"
        
        if target == 'price_per_kg':
            if trend == "increasing":
                return f"Prices expected to rise from ₹{values[0]:.0f} to ₹{values[-1]:.0f}. Good time to sell in later months."
            elif trend == "decreasing":
                return f"Prices expected to fall from ₹{values[0]:.0f} to ₹{values[-1]:.0f}. Consider selling sooner or storing for off-season."
            else:
                return f"Prices stable around ₹{np.mean(values):.0f}. Consistent market conditions expected."
        else:
            if trend == "increasing":
                return f"Demand rising from {values[0]:.0f} to {values[-1]:.0f} units. Increase production capacity."
            elif trend == "decreasing":
                return f"Demand falling from {values[0]:.0f} to {values[-1]:.0f} units. Focus on value addition or diversification."
            else:
                return f"Stable demand around {np.mean(values):.0f} units. Maintain current production levels."


if __name__ == "__main__":
    print("Testing Demand Predictor...\n")
    
    predictor = DemandPredictor()
    
    # Load data
    if predictor.load_data():
        # Train model for Tomato prices
        print("\n" + "=" * 60)
        print("Training model for Tomato price prediction")
        print("=" * 60)
        result = predictor.train_model('Tomato', 'price_per_kg')
        print(f"Best model: {result['best_model']}")
        print(f"MAE: {result['metrics'][result['best_model'].lower().replace(' ', '_')]['mae']}")
        
        # Make prediction
        print("\n" + "=" * 60)
        print("Predicting Tomato price for June (Monsoon)")
        print("=" * 60)
        pred = predictor.predict('Tomato', 6, 'Monsoon', 'Heavy Rain', 'price_per_kg')
        print(f"Predicted price: {pred.get('predicted_value')} {pred.get('unit')}")
        
        # Forecast next 3 months
        print("\n" + "=" * 60)
        print("Forecasting next 3 months")
        print("=" * 60)
        forecast = predictor.forecast_next_months('Tomato', 3, 'price_per_kg')
        print(f"Recommendation: {forecast.get('recommendation')}")