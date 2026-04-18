"""
AQI Prediction Service

Real-time prediction service for integration with FastAPI backend.
"""
import os
import sys
import json
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, Dict, Any, Tuple
import joblib

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import ModelConfig, MODELS_DIR, PredictionConfig
from preprocessing.data_loader import AQIDataLoader
from preprocessing.feature_engineering import AQIFeatureEngineer

# TensorFlow import for LSTM model loading
try:
    from tensorflow import keras
except ImportError:
    keras = None


class AQIPredictor:
    """
    Real-time AQI prediction service.

    Loads trained models and generates predictions for new data.
    """

    def __init__(
        self,
        model_type: str = "random_forest",
        model_path: Optional[str] = None,
    ):
        """
        Initialize predictor.

        Args:
            model_type: Type of model to use ('random_forest', 'lstm', 'linear')
            model_path: Path to model file (optional, uses default if not specified)
        """
        self.model_type = model_type
        self.model = None
        self.feature_cols = None
        self.scaler = None
        self.last_training = None

        # Load model
        self._load_model(model_path)

    def _load_model(self, model_path: Optional[str] = None):
        """Load trained model from disk."""
        if model_path is None:
            # Use default paths based on model type
            if self.model_type == "random_forest":
                model_path = MODELS_DIR / "random_forest.pkl"
                config_path = MODELS_DIR / "random_forest_config.json"
            elif self.model_type == "lstm":
                model_path = MODELS_DIR / "lstm_best.h5"
                config_path = MODELS_DIR / "lstm_config.json"
                self.scaler_path = MODELS_DIR / "lstm_scaler.pkl"
            else:
                model_path = MODELS_DIR / "linear_regression.pkl"
                config_path = MODELS_DIR / "linear_regression_config.json"

        # Load model config
        config_path = Path(str(config_path))
        if config_path.exists():
            with open(config_path) as f:
                config = json.load(f)
                self.feature_cols = config.get("feature_cols", [])
                self.last_training = config.get("trained_at")
                print(f"Loaded config from {config_path}")

        # Load model file
        model_path = Path(str(model_path))
        if model_path.exists():
            if model_path.suffix == ".h5":
                if keras is None:
                    raise ImportError("TensorFlow is required for LSTM models. Install with: pip install tensorflow")
                self.model = keras.models.load_model(str(model_path))
                # Load scaler for LSTM
                if hasattr(self, "scaler_path") and Path(self.scaler_path).exists():
                    self.scaler = joblib.load(self.scaler_path)
            else:
                self.model = joblib.load(model_path)

            print(f"Loaded {self.model_type} model from {model_path}")
        else:
            print(f"Warning: Model file not found at {model_path}")
            print("Run training first: python training/train.py")

    def _prepare_features(
        self,
        historical_data: pd.DataFrame,
        hours_ahead: int = 6,
    ) -> Tuple[np.ndarray, bool]:
        """
        Prepare features from historical data.

        Args:
            historical_data: Historical AQI DataFrame
            hours_ahead: Prediction horizon

        Returns:
            Tuple of (features_array, is_valid)
        """
        if historical_data.empty:
            return np.array([]), False

        # Create features
        engineer = AQIFeatureEngineer()
        features_df = engineer.create_features(
            historical_data,
            lag_hours=[1, 6, 12, 24],
            rolling_windows=[6, 12, 24],
        )

        # Remove target column if present
        if "target" in features_df.columns:
            features_df = features_df.drop(columns=["target"])

        # Ensure we have the right columns
        available_cols = [col for col in self.feature_cols if col in features_df.columns]
        missing_cols = set(self.feature_cols) - set(features_df.columns)

        if missing_cols:
            print(f"Warning: Missing features: {missing_cols}")
            # Add missing columns with zeros
            for col in missing_cols:
                features_df[col] = 0

        # Select and order columns
        features_df = features_df[self.feature_cols]

        # Get last row for prediction
        X = features_df.iloc[[-1]].values

        # Scale features if needed
        if self.scaler is not None:
            X = self.scaler.transform(X)

        return X, True

    def _prepare_lstm_features(
        self,
        historical_data: pd.DataFrame,
        hours_ahead: int = 6,
    ) -> Tuple[np.ndarray, bool]:
        """
        Prepare sequence features for LSTM.

        Args:
            historical_data: Historical AQI DataFrame
            hours_ahead: Prediction horizon

        Returns:
            Tuple of (sequence_array, is_valid)
        """
        if len(historical_data) < ModelConfig.LSTM.SEQUENCE_LENGTH:
            print(f"Need at least {ModelConfig.LSTM.SEQUENCE_LENGTH} hours of data")
            return np.array([]), False

        # Create features
        engineer = AQIFeatureEngineer()
        features_df = engineer.create_features(
            historical_data,
            lag_hours=[1, 6, 12, 24],
            rolling_windows=[6, 12, 24],
        )

        # Remove target column
        if "target" in features_df.columns:
            features_df = features_df.drop(columns=["target"])

        # Ensure columns match
        for col in self.feature_cols:
            if col not in features_df.columns:
                features_df[col] = 0

        features_df = features_df[self.feature_cols]

        # Scale features
        if self.scaler is None:
            print("Warning: Scaler not loaded")
            return np.array([]), False

        scaled = self.scaler.transform(features_df.values)

        # Create sequence
        sequence = scaled[-ModelConfig.LSTM.SEQUENCE_LENGTH:]
        sequence = sequence.reshape(1, ModelConfig.LSTM.SEQUENCE_LENGTH, len(self.feature_cols))

        return sequence, True

    def predict(
        self,
        location_id: str,
        hours_ahead: int = 6,
        historical_data: Optional[pd.DataFrame] = None,
    ) -> Optional[Dict[str, Any]]:
        """
        Make AQI prediction.

        Args:
            location_id: Location identifier
            hours_ahead: Hours to predict ahead
            historical_data: Optional pre-loaded historical data

        Returns:
            Prediction result dictionary or None
        """
        if self.model is None:
            print("Error: Model not loaded")
            return None

        # Load historical data if not provided
        if historical_data is None:
            loader = AQIDataLoader()
            historical_data = loader.load_historical_aqi(
                location_id,
                hours=ModelConfig.LSTM.SEQUENCE_LENGTH + hours_ahead,
            )

        if historical_data.empty:
            print(f"No historical data available for {location_id}")
            return None

        # Prepare features based on model type
        if self.model_type == "lstm":
            X, valid = self._prepare_lstm_features(historical_data, hours_ahead)
        else:
            X, valid = self._prepare_features(historical_data, hours_ahead)

        if not valid or len(X) == 0:
            return None

        # Make prediction
        try:
            predicted_aqi = self.model.predict(X)[0]

            # Ensure prediction is in valid range
            predicted_aqi = max(0, min(500, predicted_aqi))

            # Get current AQI
            current_aqi = historical_data["aqi_value"].iloc[-1]

            # Determine trend
            recent_values = historical_data["aqi_value"].iloc[-6:].values
            trend = self._calculate_trend(recent_values)

            # Calculate confidence (based on prediction stability)
            confidence = self._estimate_confidence(predicted_aqi, current_aqi)

            return {
                "location_id": location_id,
                "current_aqi": int(current_aqi),
                "predicted_aqi": int(round(predicted_aqi)),
                "prediction_hours": hours_ahead,
                "confidence": confidence,
                "trend": trend,
                "generated_at": datetime.utcnow().isoformat(),
            }

        except Exception as e:
            print(f"Prediction error: {e}")
            return None

    def _calculate_trend(self, values: np.ndarray) -> str:
        """Calculate trend direction from recent values."""
        if len(values) < 2:
            return "Stable"

        slope = values[-1] - values[0]

        if slope > ModelConfig.TREND_INCREASING_THRESHOLD:
            return "Increasing"
        elif slope < ModelConfig.TREND_DECREASING_THRESHOLD:
            return "Decreasing"
        else:
            return "Stable"

    def _estimate_confidence(
        self,
        predicted: float,
        current: float,
    ) -> float:
        """
        Estimate prediction confidence.

        Simple heuristic based on change magnitude.
        """
        change_pct = abs(predicted - current) / current if current > 0 else 0

        # Higher confidence for smaller changes
        if change_pct < 0.1:
            return 0.9
        elif change_pct < 0.2:
            return 0.75
        elif change_pct < 0.3:
            return 0.6
        else:
            return 0.5

    def predict_multiple_locations(
        self,
        location_ids: list,
        hours_ahead: int = 6,
    ) -> Dict[str, Dict[str, Any]]:
        """
        Make predictions for multiple locations.

        Args:
            location_ids: List of location IDs
            hours_ahead: Hours to predict ahead

        Returns:
            Dictionary mapping location_id to prediction result
        """
        results = {}

        for loc_id in location_ids:
            prediction = self.predict(loc_id, hours_ahead)
            if prediction:
                results[loc_id] = prediction

        return results


def main():
    """Test prediction service."""
    print("Testing AQI Prediction Service")
    print("="*50)

    # Test with sample location
    location_id = os.getenv("TEST_LOCATION_ID", "loc_001")
    hours_ahead = 6

    print(f"\nLocation: {location_id}")
    print(f"Prediction horizon: {hours_ahead} hours")

    # Initialize predictor
    predictor = AQIPredictor(model_type="random_forest")

    # Make prediction
    result = predictor.predict(location_id, hours_ahead)

    if result:
        print(f"\nPrediction Result:")
        print(f"  Current AQI: {result['current_aqi']}")
        print(f"  Predicted AQI: {result['predicted_aqi']}")
        print(f"  Trend: {result['trend']}")
        print(f"  Confidence: {result['confidence']:.2f}")
        print(f"  Generated: {result['generated_at']}")
    else:
        print("\nNo prediction generated.")
        print("Ensure models are trained and data is available.")


if __name__ == "__main__":
    main()
