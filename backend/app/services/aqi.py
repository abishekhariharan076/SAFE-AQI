"""
AQI Processing Service

Business logic for processing, storing, and analyzing AQI data.
"""
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any

from app.database import Database
from app.models.aqi import AQIReading, AQICategory, FiltrationLevel


class AQIProcessingService:
    """
    Service for processing and storing AQI data.

    Handles data validation, transformation, and persistence to Supabase.
    """

    def __init__(self, database: Database):
        self.db = database

    async def store_aqi_reading(self, reading: Dict[str, Any]) -> Dict[str, Any]:
        """
        Store an AQI reading in the database.

        Args:
            reading: AQI data dictionary

        Returns:
            dict: Stored reading with database ID
        """
        data_to_store = {
            "location_id": reading["location_id"],
            "location_name": reading["location_name"],
            "aqi_value": reading["aqi_value"],
            "aqi_category": reading["aqi_category"],
            "pm25": reading.get("pm25"),
            "pm10": reading.get("pm10"),
            "timestamp": reading.get("timestamp", datetime.utcnow()),
        }

        conn = self.db.get_client()
        cursor = conn.cursor()
        
        timestamp_str = data_to_store.get("timestamp", datetime.utcnow())
        if isinstance(timestamp_str, datetime):
            timestamp_str = timestamp_str.isoformat()

        cursor.execute('''
            INSERT INTO aqi_readings (location_id, location_name, aqi_value, aqi_category, pm25, pm10, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            data_to_store["location_id"],
            data_to_store["location_name"],
            data_to_store["aqi_value"],
            data_to_store["aqi_category"],
            data_to_store.get("pm25"),
            data_to_store.get("pm10"),
            timestamp_str
        ))
        conn.commit()
        data_to_store["id"] = cursor.lastrowid

        return data_to_store

    async def get_latest_reading(self, location_id: str) -> Optional[Dict[str, Any]]:
        """
        Get the most recent AQI reading for a location.

        Args:
            location_id: Location identifier

        Returns:
            dict or None: Latest AQI reading
        """
        conn = self.db.get_client()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM aqi_readings 
            WHERE location_id = ? 
            ORDER BY timestamp DESC 
            LIMIT 1
        ''', (location_id,))
        row = cursor.fetchone()

        return dict(row) if row else None

    async def get_historical_readings(
        self,
        location_id: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> List[Dict[str, Any]]:
        """
        Get historical AQI readings for a location.

        Args:
            location_id: Location identifier
            start_date: Start of date range
            end_date: End of date range

        Returns:
            list: Historical AQI readings
        """
        conn = self.db.get_client()
        cursor = conn.cursor()

        query = "SELECT * FROM aqi_readings WHERE location_id = ?"
        params = [location_id]

        if start_date:
            query += " AND timestamp >= ?"
            params.append(start_date.isoformat())
        if end_date:
            query += " AND timestamp <= ?"
            params.append(end_date.isoformat())

        query += " ORDER BY timestamp ASC"
        cursor.execute(query, params)
        rows = cursor.fetchall()

        return [dict(row) for row in rows]

    async def get_readings_for_prediction(
        self,
        location_id: str,
        hours: int = 168,  # 7 days of data for ML training
    ) -> List[Dict[str, Any]]:
        """
        Get AQI readings formatted for ML prediction input.

        Args:
            location_id: Location identifier
            hours: Number of hours of historical data

        Returns:
            list: Readings sorted by timestamp
        """
        start_date = datetime.utcnow() - timedelta(hours=hours)
        return await self.get_historical_readings(location_id, start_date=start_date)

    @staticmethod
    def determine_filtration_level(aqi_value: int) -> str:
        """
        Determine appropriate filtration level based on AQI.

        Args:
            aqi_value: Current AQI value

        Returns:
            str: Recommended filtration level
        """
        if aqi_value <= 50:
            return FiltrationLevel.OFF
        elif aqi_value <= 100:
            return FiltrationLevel.LOW
        elif aqi_value <= 150:
            return FiltrationLevel.MEDIUM
        elif aqi_value <= 200:
            return FiltrationLevel.HIGH
        else:
            return FiltrationLevel.MAXIMUM


class AQIAnalyticsService:
    """
    Service for AQI data analytics and statistics.
    """

    def __init__(self, database: Database):
        self.db = database

    async def calculate_statistics(
        self,
        location_id: str,
        period_hours: int = 24,
    ) -> Dict[str, Any]:
        """
        Calculate AQI statistics for a location over a time period.

        Args:
            location_id: Location identifier
            period_hours: Time period in hours

        Returns:
            dict: Statistical summary
        """
        readings = await self._get_readings_for_period(location_id, period_hours)

        if not readings:
            return {"error": "No data available"}

        aqi_values = [r["aqi_value"] for r in readings]
        pm25_values = [r["pm25"] for r in readings if r.get("pm25")]
        pm10_values = [r["pm10"] for r in readings if r.get("pm10")]

        # Count unhealthy hours (AQI > 100)
        unhealthy_hours = sum(1 for v in aqi_values if v > 100)

        return {
            "location_id": location_id,
            "period": f"{period_hours}h",
            "avg_aqi": sum(aqi_values) / len(aqi_values),
            "min_aqi": min(aqi_values),
            "max_aqi": max(aqi_values),
            "avg_pm25": sum(pm25_values) / len(pm25_values) if pm25_values else None,
            "avg_pm10": sum(pm10_values) / len(pm10_values) if pm10_values else None,
            "unhealthy_hours": unhealthy_hours,
            "total_readings": len(readings),
        }

    async def _get_readings_for_period(
        self,
        location_id: str,
        hours: int,
    ) -> List[Dict[str, Any]]:
        """Get readings for a specific time period."""
        start_date = datetime.utcnow() - timedelta(hours=hours)
        conn = self.db.get_client()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT * FROM aqi_readings
            WHERE location_id = ? AND timestamp >= ?
            ORDER BY timestamp ASC
        ''', (location_id, start_date.isoformat()))
        
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
