"""
API Routes for Air Quality System

RESTful endpoints for accessing real-time and historical AQI data.
"""
import math
from datetime import datetime, timedelta
from typing import Optional, List
from fastapi import APIRouter, HTTPException, Query

from app.schemas.aqi import (
    CurrentAQIResponse,
    HistoricalAQIResponse,
    AQIPredictionResponse,
    AQIStatsResponse,
    HealthRiskResponse,
    APIResponse,
)
from app.models.aqi import AQICategory
from app.services.prediction import get_prediction_service
from app.database import db
from app.services.iqair import iqair_service, IQAirAPIError
from app.services.aqi import AQIProcessingService

router = APIRouter()


def _build_current_aqi_response(reading: dict) -> CurrentAQIResponse:
    return CurrentAQIResponse(
        location_id=reading["location_id"],
        location_name=reading["location_name"],
        aqi_value=reading["aqi_value"],
        aqi_category=reading["aqi_category"],
        pm25=float(reading["pm25"]) if reading.get("pm25") else None,
        pm10=float(reading["pm10"]) if reading.get("pm10") else None,
        timestamp=reading.get("timestamp"),
        last_updated=reading.get("updated_at") or reading.get("timestamp"),
    )


def _parse_coordinate_location_id(location_id: str) -> Optional[tuple[float, float]]:
    try:
        lat_str, lon_str = [part.strip() for part in location_id.split(",", 1)]
        return float(lat_str), float(lon_str)
    except (ValueError, AttributeError):
        return None


def _get_cached_nearest_reading(lat: float, lon: float, max_distance: float = 0.05) -> Optional[dict]:
    conn = db.get_client()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM aqi_readings
        ORDER BY timestamp DESC
    """)
    rows = cursor.fetchall()

    nearest = None
    nearest_distance = None

    for row in rows:
        reading = dict(row)
        coords = _parse_coordinate_location_id(reading.get("location_id", ""))
        if not coords:
            continue

        cached_lat, cached_lon = coords
        distance = math.hypot(cached_lat - lat, cached_lon - lon)
        if distance <= max_distance and (nearest_distance is None or distance < nearest_distance):
            nearest = reading
            nearest_distance = distance

    return nearest


def _get_cached_city_reading(city: str, state: Optional[str], country: str) -> Optional[dict]:
    conn = db.get_client()
    cursor = conn.cursor()
    patterns = [city.strip()]
    if state:
        patterns.append(f"{city.strip()},{state.strip()},{country.strip()}")

    for pattern in patterns:
        cursor.execute(
            """
            SELECT * FROM aqi_readings
            WHERE location_name = ? OR location_id = ?
            ORDER BY timestamp DESC
            LIMIT 1
            """,
            (city.strip(), pattern),
        )
        row = cursor.fetchone()
        if row:
            return dict(row)

    return None

@router.get("/aqi/by-coordinates", response_model=CurrentAQIResponse)
async def get_aqi_by_coordinates(
    lat: float = Query(..., description="Latitude"),
    lon: float = Query(..., description="Longitude")
):
    """Fetch AQI dynamically by user coordinates, save to SQLite, return response."""
    try:
        # Fetch from IQAir
        data = await iqair_service.get_nearest_city_aqi(lat, lon)
        
        # Save to DB
        aqi_service = AQIProcessingService(db)
        saved = await aqi_service.store_aqi_reading(data)

        return _build_current_aqi_response(saved)
    except IQAirAPIError as e:
        cached = _get_cached_nearest_reading(lat, lon)
        if cached:
            return _build_current_aqi_response(cached)
        status_code = 404 if e.status_code == 404 or "not_found" in e.message else 400
        raise HTTPException(status_code=status_code, detail=f"IQAir API Error: {e.message}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/aqi/by-city", response_model=CurrentAQIResponse)
async def get_aqi_by_city(
    city: str = Query(...),
    country: str = Query(...),
    state: Optional[str] = Query(None)
):
    try:
        actual_state = state if state else city
        data = await iqair_service.get_city_aqi(city, actual_state, country)
        aqi_service = AQIProcessingService(db)
        saved = await aqi_service.store_aqi_reading(data)
        return _build_current_aqi_response(saved)
    except IQAirAPIError as e:
        cached = _get_cached_city_reading(city, state, country)
        if cached:
            return _build_current_aqi_response(cached)
        status_code = 404 if e.status_code == 404 or "not_found" in e.message else 400
        raise HTTPException(status_code=status_code, detail=f"IQAir API Error: {e.message}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/aqi/current", response_model=CurrentAQIResponse)
async def get_current_aqi(
    location_id: str = Query(..., description="IQAir location identifier")
):
    """
    Get current real-time AQI data for a specific location.

    Fetches the latest air quality reading from the database or IQAir API.
    """
    raise HTTPException(
        status_code=501,
        detail=f"Current AQI endpoint is not implemented yet for location '{location_id}'",
    )


@router.get("/aqi/historical", response_model=HistoricalAQIResponse)
async def get_historical_aqi(
    location_id: str = Query(..., description="IQAir location identifier"),
    start_date: Optional[datetime] = Query(None, description="Start date (ISO format)"),
    end_date: Optional[datetime] = Query(None, description="End date (ISO format)"),
):
    """
    Get historical AQI data for a specific location and time range.

    Returns all recorded AQI readings within the specified date range.
    """
    raise HTTPException(
        status_code=501,
        detail=f"Historical AQI endpoint is not implemented yet for location '{location_id}'",
    )


@router.get("/aqi/prediction", response_model=AQIPredictionResponse)
async def get_aqi_prediction(
    location_id: str = Query(..., description="IQAir location identifier"),
    hours_ahead: int = Query(default=6, ge=1, le=24, description="Hours to predict ahead"),
):
    """
    Get AI/ML-based AQI prediction for a location.

    Returns predicted AQI values for 6-24 hours ahead based on historical trends.
    Uses trained ML models (Random Forest, LSTM) when available.
    """
    prediction_svc = get_prediction_service()

    result = await prediction_svc.get_prediction(location_id, hours_ahead)

    if not result:
        raise HTTPException(
            status_code=404,
            detail="Could not generate prediction. Ensure sufficient historical data exists."
        )

    return AQIPredictionResponse(
        location_id=result["location_id"],
        current_aqi=result["current_aqi"],
        predicted_aqi=result["predicted_aqi"],
        prediction_hours=result["prediction_hours"],
        confidence=result.get("confidence"),
        trend=result["trend"],
        generated_at=result["generated_at"],
    )


@router.get("/aqi/stats", response_model=AQIStatsResponse)
async def get_aqi_statistics(
    location_id: str = Query(..., description="IQAir location identifier"),
    period: str = Query(default="24h", description="Time period: 24h, 7d, 30d"),
):
    """
    Get AQI statistics for a location over a specified period.

    Returns average, min, max AQI values and unhealthy hour counts.
    """
    # Parse period to hours
    period_hours = {
        "24h": 24,
        "7d": 168,
        "30d": 720,
    }.get(period, 24)

    try:
        conn = db.get_client()
        cursor = conn.cursor()
        start_date = datetime.utcnow() - timedelta(hours=period_hours)

        cursor.execute('''
            SELECT aqi_value, pm25, pm10 FROM aqi_readings
            WHERE location_id = ? AND timestamp >= ?
        ''', (location_id, start_date.isoformat()))
        rows = cursor.fetchall()

        if not rows:
            cursor.execute('''
                SELECT aqi_value, pm25, pm10 FROM aqi_readings
                WHERE location_id = ?
                ORDER BY timestamp ASC
            ''', (location_id,))
            rows = cursor.fetchall()

        if not rows:
            raise HTTPException(status_code=404, detail="No data found for location")

        readings = [dict(r) for r in rows]
        aqi_values = [r["aqi_value"] for r in readings]
        pm25_values = [float(r["pm25"]) for r in readings if r.get("pm25")]
        pm10_values = [float(r["pm10"]) for r in readings if r.get("pm10")]

        # Count unhealthy hours (AQI > 100)
        unhealthy_hours = sum(1 for v in aqi_values if v > 100)

        return AQIStatsResponse(
            location_id=location_id,
            period=period,
            avg_aqi=sum(aqi_values) / len(aqi_values),
            min_aqi=min(aqi_values),
            max_aqi=max(aqi_values),
            avg_pm25=sum(pm25_values) / len(pm25_values) if pm25_values else None,
            avg_pm10=sum(pm10_values) / len(pm10_values) if pm10_values else None,
            unhealthy_hours=unhealthy_hours,
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")


@router.get("/aqi/health-risk", response_model=HealthRiskResponse)
async def get_health_risk_assessment(
    aqi_value: int = Query(..., ge=0, le=500, description="AQI value"),
):
    """
    Get health risk assessment based on AQI value.

    Provides health recommendations for general population and sensitive groups.
    """
    category = AQICategory.from_aqi(aqi_value)

    risk_assessments = {
        AQICategory.GOOD: {
            "risk_level": "Low",
            "general_population": "Air quality is satisfactory.",
            "sensitive_groups": "No specific precautions needed.",
            "recommended_actions": ["Enjoy outdoor activities"],
        },
        AQICategory.MODERATE: {
            "risk_level": "Moderate",
            "general_population": "Air quality is acceptable for most people.",
            "sensitive_groups": "Unusually sensitive individuals may experience symptoms.",
            "recommended_actions": ["Consider reducing prolonged outdoor exertion if sensitive"],
        },
        AQICategory.UNHEALTHY_SENSITIVE: {
            "risk_level": "High for Sensitive Groups",
            "general_population": "Most people are unaffected.",
            "sensitive_groups": "May experience health effects. Reduce outdoor activities.",
            "recommended_actions": [
                "Sensitive groups should limit outdoor exertion",
                "Keep windows closed",
                "Use air filtration if available",
            ],
        },
        AQICategory.UNHEALTHY: {
            "risk_level": "High",
            "general_population": "Everyone may begin to experience health effects.",
            "sensitive_groups": "Significant health effects likely. Avoid outdoor activities.",
            "recommended_actions": [
                "Avoid prolonged outdoor exertion",
                "Use air filtration at maximum setting",
                "Keep all windows and doors closed",
            ],
        },
        AQICategory.VERY_UNHEALTHY: {
            "risk_level": "Very High",
            "general_population": "Health alert: everyone may experience serious effects.",
            "sensitive_groups": "Emergency conditions. Stay indoors at all times.",
            "recommended_actions": [
                "Stay indoors with air filtration running",
                "Avoid all physical exertion",
                "Seek medical attention if experiencing symptoms",
            ],
        },
        AQICategory.HAZARDOUS: {
            "risk_level": "Emergency",
            "general_population": "Emergency conditions. Entire population at risk.",
            "sensitive_groups": "Life-threatening conditions. Seek shelter immediately.",
            "recommended_actions": [
                "EMERGENCY: Stay indoors with maximum filtration",
                "Do not leave shelter unless absolutely necessary",
                "Seek immediate medical attention for any symptoms",
                "Contact emergency services if needed",
            ],
        },
    }

    assessment = risk_assessments.get(category, risk_assessments[AQICategory.MODERATE])

    return HealthRiskResponse(
        aqi_value=aqi_value,
        aqi_category=category,
        **assessment,
    )


@router.get("/aqi/locations", response_model=List[CurrentAQIResponse])
async def get_monitored_locations():
    """
    Get all unique monitored locations from the database with their latest readings.
    """
    try:
        conn = db.get_client()
        cursor = conn.cursor()
        
        # Query to get the latest reading for each unique location_id
        cursor.execute('''
            SELECT * FROM aqi_readings 
            WHERE id IN (
                SELECT MAX(id) 
                FROM aqi_readings 
                GROUP BY location_id
            )
            ORDER BY location_name ASC
        ''')
        rows = cursor.fetchall()

        return [
            CurrentAQIResponse(
                location_id=r["location_id"],
                location_name=r["location_name"],
                aqi_value=r["aqi_value"],
                aqi_category=r["aqi_category"],
                pm25=float(r["pm25"]) if r.get("pm25") else None,
                pm10=float(r["pm10"]) if r.get("pm10") else None,
                timestamp=r["timestamp"],
                last_updated=r.get("updated_at") or r["timestamp"],
            )
            for r in rows
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")


@router.post("/aqi/refresh")
async def refresh_aqi_data(
    location_ids: Optional[list[str]] = Query(None, description="Specific locations to refresh"),
):
    """
    Trigger manual refresh of AQI data from IQAir API.

    Fetches latest data for specified locations or all monitored locations.
    """
    # TODO: Implement IQAir API data refresh
    return APIResponse(
        success=True,
        message="AQI data refresh triggered",
        data={"locations": location_ids or "all monitored locations"},
    )
