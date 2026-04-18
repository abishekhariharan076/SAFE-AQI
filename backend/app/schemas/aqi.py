"""
Pydantic Schemas for AQI API Request/Response Validation
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


# ============== Request Schemas ==============

class LocationQuery(BaseModel):
    """Schema for location-based AQI queries."""
    location_id: str = Field(..., description="IQAir location identifier")
    start_date: Optional[datetime] = Field(None, description="Start of date range")
    end_date: Optional[datetime] = Field(None, description="End of date range")


class AQIPredictionRequest(BaseModel):
    """Schema for requesting AQI predictions."""
    location_id: str
    hours_ahead: int = Field(default=6, ge=1, le=24, description="Hours to predict ahead")


# ============== Response Schemas ==============

class CurrentAQIResponse(BaseModel):
    """Schema for current AQI data response."""
    location_id: str
    location_name: str
    aqi_value: int
    aqi_category: str
    primary_pollutant: Optional[str] = None
    pm25: Optional[float] = None
    pm10: Optional[float] = None
    timestamp: datetime
    last_updated: datetime

    class Config:
        from_attributes = True


class HistoricalAQIResponse(BaseModel):
    """Schema for historical AQI data response."""
    location_id: str
    readings: List[CurrentAQIResponse]
    start_date: datetime
    end_date: datetime
    count: int


class AQIPredictionResponse(BaseModel):
    """Schema for AQI prediction response."""
    location_id: str
    current_aqi: int
    predicted_aqi: int
    prediction_hours: int
    confidence: Optional[float] = Field(None, ge=0, le=1)
    trend: str = Field(..., description="Increasing, Decreasing, or Stable")
    generated_at: datetime


class AQIStatsResponse(BaseModel):
    """Schema for AQI statistics response."""
    location_id: str
    period: str
    avg_aqi: float
    min_aqi: int
    max_aqi: int
    avg_pm25: Optional[float] = None
    avg_pm10: Optional[float] = None
    unhealthy_hours: int


class HealthRiskResponse(BaseModel):
    """Schema for health risk assessment response."""
    aqi_value: int
    aqi_category: str
    risk_level: str
    general_population: str
    sensitive_groups: str
    recommended_actions: List[str]


# ============== Unified API Response ==============

class APIResponse(BaseModel):
    """Generic API response wrapper."""
    success: bool
    message: str
    data: Optional[dict] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
