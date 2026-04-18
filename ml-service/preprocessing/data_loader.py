"""
Data Loader for AQI Training Data

Loads historical AQI data from Supabase for model training.
"""
import pandas as pd
from datetime import datetime, timedelta
from supabase import create_client
from typing import Optional, List
import os

from config import SUPABASE_URL, SUPABASE_KEY


class AQIDataLoader:
    """
    Load and preprocess AQI data from Supabase for ML training.
    """

    def __init__(self):
        """Initialize Supabase client."""
        if not SUPABASE_URL or not SUPABASE_KEY:
            raise ValueError(
                "Supabase credentials not configured. "
                "Set SUPABASE_URL and SUPABASE_KEY environment variables."
            )

        self.client = create_client(SUPABASE_URL, SUPABASE_KEY)

    def load_historical_aqi(
        self,
        location_id: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        hours: int = 2160,  # 90 days default
    ) -> pd.DataFrame:
        """
        Load historical AQI data for a location.

        Args:
            location_id: IQAir location identifier
            start_date: Start date (optional)
            end_date: End date (optional)
            hours: Number of hours of data to load (if dates not specified)

        Returns:
            DataFrame with historical AQI readings
        """
        # Calculate date range
        if end_date is None:
            end_date = datetime.utcnow()

        if start_date is None:
            start_date = end_date - timedelta(hours=hours)

        # Query Supabase
        result = (
            self.client.table("aqi_readings")
            .select("*")
            .eq("location_id", location_id)
            .gte("timestamp", start_date.isoformat())
            .lte("timestamp", end_date.isoformat())
            .order("timestamp", desc=False)
            .execute()
        )

        if not result.data:
            print(f"No data found for location {location_id}")
            return pd.DataFrame()

        # Convert to DataFrame
        df = pd.DataFrame(result.data)

        # Parse timestamp
        df["timestamp"] = pd.to_datetime(df["timestamp"])

        # Sort by timestamp
        df = df.sort_values("timestamp").reset_index(drop=True)

        # Set timestamp as index
        df = df.set_index("timestamp")

        print(f"Loaded {len(df)} records for {location_id}")

        return df

    def load_multiple_locations(
        self,
        location_ids: List[str],
        hours: int = 2160,
    ) -> dict:
        """
        Load data for multiple locations.

        Args:
            location_ids: List of location identifiers
            hours: Hours of data to load per location

        Returns:
            Dictionary mapping location_id to DataFrame
        """
        data = {}
        for loc_id in location_ids:
            df = self.load_historical_aqi(loc_id, hours=hours)
            if not df.empty:
                data[loc_id] = df

        return data

    def get_all_monitored_locations(self) -> List[str]:
        """
        Get list of all monitored locations from database.

        Returns:
            List of location IDs
        """
        # Get distinct locations from readings (primary method - no separate locations table needed)
        try:
            readings_result = (
                self.client.table("aqi_readings")
                .select("location_id")
                .limit(1000)
                .execute()
            )

            if readings_result.data:
                return list(set(row["location_id"] for row in readings_result.data))
        except Exception as e:
            print(f"Error fetching locations: {e}")

        return []

    def check_data_quality(self, df: pd.DataFrame) -> dict:
        """
        Check data quality for training readiness.

        Args:
            df: AQI DataFrame

        Returns:
            Dictionary with quality metrics
        """
        if df.empty:
            return {"valid": False, "reason": "Empty DataFrame"}

        quality = {
            "valid": True,
            "total_records": len(df),
            "date_range": {
                "start": df.index.min().isoformat(),
                "end": df.index.max().isoformat(),
            },
            "missing_values": {},
            "data_completeness": 0.0,
        }

        # Check missing values
        for col in ["aqi_value", "pm25", "pm10"]:
            if col in df.columns:
                missing = df[col].isna().sum()
                quality["missing_values"][col] = missing
                quality["missing_values"][f"{col}_pct"] = (missing / len(df)) * 100

        # Calculate completeness
        expected_cols = ["aqi_value", "pm25", "pm10"]
        available_cols = [col for col in expected_cols if col in df.columns]
        quality["data_completeness"] = len(available_cols) / len(expected_cols)

        # Check for gaps in data
        if len(df) > 1:
            time_diffs = df.index.to_series().diff()
            median_gap = time_diffs.median()
            quality["median_sampling_interval"] = str(median_gap)

        return quality

    def export_to_csv(
        self,
        df: pd.DataFrame,
        location_id: str,
        output_dir: str = "data",
    ) -> str:
        """
        Export data to CSV for offline analysis.

        Args:
            df: DataFrame to export
            location_id: Location identifier
            output_dir: Output directory

        Returns:
            Path to saved CSV file
        """
        os.makedirs(output_dir, exist_ok=True)

        filename = f"{output_dir}/aqi_{location_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        df.to_csv(filename)

        print(f"Exported data to {filename}")
        return filename
