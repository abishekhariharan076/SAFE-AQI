"""
ML Prediction Service Integration

Integrates ML prediction service with FastAPI backend.
"""
import sys
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any

# Add ml-service to path
ML_SERVICE_PATH = Path(__file__).parent.parent.parent.parent / "ml-service"
if ML_SERVICE_PATH.exists():
    sys.path.insert(0, str(ML_SERVICE_PATH))

from app.database import db
from app.models.aqi import AQICategory


class PredictionService:
    """
    Service for generating AQI predictions.

    Integrates with the ML service for real-time predictions.
    """

    def __init__(self):
        self.ml_service = None
        self._initialized = False

    def _initialize_ml(self):
        """Initialize ML prediction service."""
        if self._initialized:
            return

        try:
            from ml_service.prediction.api_integration import get_prediction_service
            self.ml_service = get_prediction_service()
            self._initialized = True
            print("ML prediction service initialized")
        except ImportError as e:
            print(f"ML service not available: {e}")
            print("Predictions will use fallback method")
            self._initialized = True  # Still mark as initialized to avoid retry

    async def get_prediction(
        self,
        location_id: str,
        hours_ahead: int = 6,
    ) -> Optional[Dict[str, Any]]:
        """
        Get AQI prediction for a location.

        Args:
            location_id: Location identifier
            hours_ahead: Hours to predict ahead

        Returns:
            Prediction dictionary or None
        """
        self._initialize_ml()

        if self.ml_service:
            result = self.ml_service.get_prediction(location_id, hours_ahead)
            if result:
                return result

        # Fallback to simple prediction
        return await self._fallback_prediction(location_id, hours_ahead)

    async def _fallback_prediction(
        self,
        location_id: str,
        hours_ahead: int,
    ) -> Optional[Dict[str, Any]]:
        """
        Simple fallback prediction using historical trends.

        Used when ML model is not available.
        """
        try:
            # Get recent historical data
            historical = await self._get_historical_data(location_id, hours=24)

            if not historical:
                return None

            current_aqi = historical[-1]["aqi_value"]

            # Calculate simple trend
            if len(historical) >= 6:
                recent_values = [h["aqi_value"] for h in historical[-6:]]
                trend_slope = (recent_values[-1] - recent_values[0]) / 6
                predicted_change = trend_slope * hours_ahead
            else:
                predicted_change = 0

            predicted_aqi = int(max(0, min(500, current_aqi + predicted_change)))

            # Determine trend direction
            if predicted_aqi > current_aqi + 5:
                trend = "Increasing"
            elif predicted_aqi < current_aqi - 5:
                trend = "Decreasing"
            else:
                trend = "Stable"

            return {
                "location_id": location_id,
                "current_aqi": current_aqi,
                "predicted_aqi": predicted_aqi,
                "prediction_hours": hours_ahead,
                "confidence": 0.5,
                "trend": trend,
                "generated_at": datetime.utcnow().isoformat(),
            }

        except Exception as e:
            print(f"Fallback prediction error: {e}")
            return None

    async def _get_historical_data(
        self,
        location_id: str,
        hours: int = 24,
    ) -> list:
        """Get recent historical data from database."""
        try:
            from datetime import timedelta
            start_date = datetime.utcnow() - timedelta(hours=hours)

            conn = db.get_client()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT aqi_value, timestamp FROM aqi_readings
                WHERE location_id = ? AND timestamp >= ?
                ORDER BY timestamp ASC
            ''', (location_id, start_date.isoformat()))
            rows = cursor.fetchall()

            return [dict(r) for r in rows]

        except Exception as e:
            print(f"Error fetching historical data: {e}")
            return []


# Global service instance
prediction_service = PredictionService()


def get_prediction_service() -> PredictionService:
    """Dependency for FastAPI routes."""
    return prediction_service
