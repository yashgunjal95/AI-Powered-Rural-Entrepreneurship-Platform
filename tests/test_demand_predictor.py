#test_demand_predictor
"""
Unit tests for demand predictor module.
Tests ML model training, prediction, and forecasting functionality.
"""

import pytest
import pandas as pd
import numpy as np
from demand_predictor import DemandPredictor
import os


@pytest.fixture
def predictor():
    """Create predictor instance for testing."""
    return DemandPredictor("data/price_timeseries_sample.csv")


@pytest.fixture
def sample_data():
    """Create sample time series data for testing."""
    dates = pd.date_range('2024-01-01', periods=30, freq='W')
    data = {
        'date': dates,
        'product': ['Tomato'] * 30,
        'category': ['Vegetable'] * 30,
        'price_per_kg': np.random.uniform(20, 50, 30),
        'demand_units': np.random.uniform(300, 600, 30),
        'season': ['Winter'] * 10 + ['Spring'] * 10 + ['Summer'] * 10,
        'location': ['Rural Maharashtra'] * 30,
        'weather_condition': ['Clear'] * 15 + ['Rain'] * 15
    }
    return pd.DataFrame(data)


class TestDemandPredictor:
    """Test cases for DemandPredictor class."""
    
    def test_initialization(self, predictor):
        """Test predictor initialization."""
        assert predictor.data_file == "data/price_timeseries_sample.csv"
        assert predictor.df is None
        assert predictor.models == {}
    
    def test_load_data_success(self, predictor):
        """Test successful data loading."""
        if os.path.exists("data/price_timeseries_sample.csv"):
            result = predictor.load_data()
            assert result is True
            assert predictor.df is not None
            assert len(predictor.df) > 0
            assert 'month' in predictor.df.columns
            assert 'season_encoded' in predictor.df.columns
    
    def test_load_data_missing_file(self):
        """Test data loading with missing file."""
        predictor = DemandPredictor("nonexistent.csv")
        result = predictor.load_data()
        assert result is False
    
    def test_train_model_no_data(self, predictor):
        """Test model training without loaded data."""
        result = predictor.train_model('Tomato', 'price_per_kg')
        assert 'error' in result
    
    def test_train_model_success(self, predictor):
        """Test successful model training."""
        if os.path.exists("data/price_timeseries_sample.csv"):
            predictor.load_data()
            result = predictor.train_model('Tomato', 'price_per_kg')
            
            assert 'error' not in result
            assert result['product'] == 'Tomato'
            assert result['target'] == 'price_per_kg'
            assert 'best_model' in result
            assert 'metrics' in result
            assert result['best_model'] in ['Linear Regression', 'Random Forest']
    
    def test_train_model_invalid_product(self, predictor):
        """Test model training with invalid product."""
        if os.path.exists("data/price_timeseries_sample.csv"):
            predictor.load_data()
            result = predictor.train_model('InvalidProduct', 'price_per_kg')
            assert 'error' in result
    
    def test_predict_without_training(self, predictor):
        """Test prediction without training model."""
        result = predictor.predict('Tomato', 6, 'Summer', 'Hot', 'price_per_kg')
        assert 'error' in result
    
    def test_predict_success(self, predictor):
        """Test successful prediction."""
        if os.path.exists("data/price_timeseries_sample.csv"):
            predictor.load_data()
            predictor.train_model('Tomato', 'price_per_kg')
            
            result = predictor.predict('Tomato', 6, 'Monsoon', 'Heavy Rain', 'price_per_kg')
            
            assert 'error' not in result
            assert 'predicted_value' in result
            assert result['product'] == 'Tomato'
            assert result['target'] == 'price_per_kg'
            assert isinstance(result['predicted_value'], float)
    
    def test_forecast_next_months(self, predictor):
        """Test multi-month forecasting."""
        if os.path.exists("data/price_timeseries_sample.csv"):
            predictor.load_data()
            predictor.train_model('Tomato', 'price_per_kg')
            
            result = predictor.forecast_next_months('Tomato', 3, 'price_per_kg')
            
            assert 'error' not in result
            assert 'forecasts' in result
            assert len(result['forecasts']) == 3
            
            for forecast in result['forecasts']:
                assert 'month' in forecast
                assert 'predicted_value' in forecast
                assert 'season' in forecast
    
    def test_forecast_without_data(self, predictor):
        """Test forecasting without data."""
        result = predictor.forecast_next_months('Tomato', 3, 'price_per_kg')
        assert 'error' in result
    
    def test_feature_encoding(self, predictor):
        """Test categorical feature encoding."""
        if os.path.exists("data/price_timeseries_sample.csv"):
            predictor.load_data()
            
            assert 'season_encoded' in predictor.df.columns
            assert 'weather_encoded' in predictor.df.columns
            assert predictor.df['season_encoded'].dtype in [int, float]
    
    def test_recommendation_generation(self, predictor):
        """Test recommendation generation."""
        # Test increasing trend
        forecasts = [
            {'predicted_value': 25},
            {'predicted_value': 30},
            {'predicted_value': 35}
        ]
        rec = predictor._generate_recommendation(forecasts, 'price_per_kg')
        assert 'rising' in rec.lower() or 'increase' in rec.lower()
        
        # Test decreasing trend
        forecasts = [
            {'predicted_value': 35},
            {'predicted_value': 30},
            {'predicted_value': 25}
        ]
        rec = predictor._generate_recommendation(forecasts, 'price_per_kg')
        assert 'fall' in rec.lower() or 'decreas' in rec.lower()


class TestPredictionAccuracy:
    """Test prediction accuracy and model quality."""
    
    def test_prediction_range(self, predictor):
        """Test that predictions are within reasonable range."""
        if os.path.exists("data/price_timeseries_sample.csv"):
            predictor.load_data()
            predictor.train_model('Tomato', 'price_per_kg')
            
            result = predictor.predict('Tomato', 6, 'Monsoon', 'Rain', 'price_per_kg')
            
            # Tomato prices should be between 10 and 100 rupees typically
            assert 10 <= result['predicted_value'] <= 100
    
    def test_model_performance_metrics(self, predictor):
        """Test that model performance is acceptable."""
        if os.path.exists("data/price_timeseries_sample.csv"):
            predictor.load_data()
            result = predictor.train_model('Tomato', 'price_per_kg')
            
            if 'error' not in result:
                # Check R2 score is reasonable (> 0)
                best_model = result['best_model'].lower().replace(' ', '_')
                r2 = result['metrics'][best_model]['r2']
                assert r2 > 0, "Model should have positive R2 score"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])