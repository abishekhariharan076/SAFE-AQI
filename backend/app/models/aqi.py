"""
AQI Data Models

Defines the structure for Air Quality Index data stored in the database.
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class AQIReading(BaseModel):
    """
    Model representing a single AQI reading from IQAir API.
    """
    id: Optional[int] = None
    location_id: str = Field(..., description="IQAir location identifier")
    location_name: str = Field(..., description="Human-readable location name")

    # AQI values
    aqi_value: int = Field(..., ge=0, le=500, description="Air Quality Index value")
    aqi_category: str = Field(..., description="AQI category (Good, Moderate, etc.)")

    # Pollutant concentrations
    pm25: Optional[float] = Field(None, description="PM2.5 concentration (μg/m³)")
    pm10: Optional[float] = Field(None, description="PM10 concentration (μg/m³)")
    o3: Optional[float] = Field(None, description="Ozone concentration (ppb)")
    no2: Optional[float] = Field(None, description="Nitrogen Dioxide (ppb)")
    so2: Optional[float] = Field(None, description="Sulfur Dioxide (ppb)")
    co: Optional[float] = Field(None, description="Carbon Monoxide (ppm)")

    # Metadata
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        json_schema_extra = {
            "example": {
                "location_id": "loc_12345",
                "location_name": "Rural District A",
                "aqi_value": 85,
                "aqi_category": "Moderate",
                "pm25": 35.2,
                "pm10": 68.5,
                "timestamp": "2026-04-12T10:30:00Z"
            }
        }


class AQICategory:
    """AQI category constants with health implications."""

    GOOD = "Good"
    MODERATE = "Moderate"
    UNHEALTHY_SENSITIVE = "Unhealthy for Sensitive Groups"
    UNHEALTHY = "Unhealthy"
    VERY_UNHEALTHY = "Very Unhealthy"
    HAZARDOUS = "Hazardous"

    @staticmethod
    def from_aqi(aqi_value: int) -> str:
        """
        Determine AQI category from numeric value.

        Args:
            aqi_value: AQI number (0-500)

        Returns:
            str: AQI category name
        """
        if aqi_value <= 50:
            return AQICategory.GOOD
        elif aqi_value <= 100:
            return AQICategory.MODERATE
        elif aqi_value <= 150:
            return AQICategory.UNHEALTHY_SENSITIVE
        elif aqi_value <= 200:
            return AQICategory.UNHEALTHY
        elif aqi_value <= 300:
            return AQICategory.VERY_UNHEALTHY
        else:
            return AQICategory.HAZARDOUS


class FiltrationLevel:
    """Filtration intensity levels based on AQI."""

    OFF = "off"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    MAXIMUM = "maximum"
