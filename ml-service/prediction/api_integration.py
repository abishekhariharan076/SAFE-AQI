"""
FastAPI Integration for ML Prediction Service

Provides the prediction endpoint integration with the FastAPI backend.
"""
import os
import sys
from datetime import datetime
from typing import Optional, Dict, Any
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from prediction.predictor import AQIPredictor
from config import MODELS_DIR


class FastAPIPredictionService:
    """
    Prediction service for FastAPI backend integration.

    This class is imported by the FastAPI backend to provide
    real-time AQI predictions.
    """

    def __init__(self):
        """Initialize prediction service."""
        self.predictors = {}
        self._cache = {}
        self._cache_expiry = {}

        # Load best available model
        self._load_best_model()

    def _load_best_model(self):
        """Load the best available model based on training results."""
        # Try to load model configs and find best by MAE
        models = {}

        for config_file in MODELS_DIR.glob("*_config.json"):
            try:
                import json
                with open(config_file) as f:
                    config = json.load(f)

                model_type = config.get("model_type")
                metrics = config.get("metrics", {})
                mae = metrics.get("mae", float("inf"))

                models[model_type] = {
                    "mae": mae,
                    "config": config,
                }
            except Exception as e:
                print(f"Error loading config {config_file}: {e}")

        if not models:
            print("No trained models found. Predictions will be unavailable.")
            return

        # Select best model by MAE
        best_model = min(models.keys(), key=lambda k: models[k]["mae"])
        print(f"Best model: {best_model} (MAE: {models[best_model]['mae']:.2f})")

        # Initialize predictor
        self.predictors[best_model] = AQIPredictor(model_type=best_model)
        self.current_model_type = best_model

    def get_prediction(
        self,
        location_id: str,
        hours_ahead: int = 6,
        use_cache: bool = True,
    ) -> Optional[Dict[str, Any]]:
        """
        Get AQI prediction for a location.

        Args:
            location_id: Location identifier
            hours_ahead: Hours to predict ahead
            use_cache: Whether to use cached predictions

        Returns:
            Prediction dictionary or None
        """
        # Check cache
        cache_key = f"{location_id}_{hours_ahead}"
        if use_cache and cache_key in self._cache:
            from datetime import datetime, timedelta
            if datetime.utcnow() < self._cache_expiry.get(cache_key, datetime.min):
                return self._cache[cache_key]

        # Get prediction
        if not self.predictors:
            return self._get_fallback_prediction(location_id, hours_ahead)

        predictor = self.predictors.get(self.current_model_type)
        if predictor is None:
            return None

        result = predictor.predict(location_id, hours_ahead)

        # Cache result
        if result:
            self._cache[cache_key] = result
            self._cache_expiry[cache_key] = datetime.utcnow() + timedelta(minutes=5)

        return result

    def _get_fallback_prediction(
        self,
        location_id: str,
        hours_ahead: int,
    ) -> Dict[str, Any]:
        """
        Fallback prediction using simple heuristic.

        Used when no trained model is available.
        """
        from preprocessing.data_loader import AQIDataLoader

        loader = AQIDataLoader()
        historical = loader.load_historical_aqi(location_id, hours=24)

        if historical.empty:
            return None

        current_aqi = historical["aqi_value"].iloc[-1]

        # Simple trend-based prediction
        if len(historical) >= 6:
            recent_trend = historical["aqi_value"].iloc[-1] - historical["aqi_value"].iloc[-6]
            trend_factor = recent_trend * (hours_ahead / 6)
        else:
            trend_factor = 0

        predicted_aqi = int(max(0, min(500, current_aqi + trend_factor)))

        # Determine trend
        if predicted_aqi > current_aqi + 5:
            trend = "Increasing"
        elif predicted_aqi < current_aqi - 5:
            trend = "Decreasing"
        else:
            trend = "Stable"

        return {
            "location_id": location_id,
            "current_aqi": int(current_aqi),
            "predicted_aqi": predicted_aqi,
            "prediction_hours": hours_ahead,
            "confidence": 0.5,  # Low confidence for fallback
            "trend": trend,
            "generated_at": datetime.utcnow().isoformat(),
            "note": "Fallback prediction - model not trained",
        }

    def refresh_models(self):
        """Reload models from disk."""
        self.predictors.clear()
        self._cache.clear()
        self._cache_expiry.clear()
        self._load_best_model()


# Global service instance
prediction_service = FastAPIPredictionService()


def get_prediction_service() -> FastAPIPredictionService:
    """Dependency for FastAPI routes."""
    return prediction_service
