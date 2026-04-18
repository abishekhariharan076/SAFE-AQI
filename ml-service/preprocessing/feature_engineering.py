"""
Feature Engineering for AQI Prediction

Creates time-based and lag features for ML models.
"""
import pandas as pd
import numpy as np
from typing import List, Tuple
from sklearn.preprocessing import StandardScaler, MinMaxScaler


class AQIFeatureEngineer:
    """
    Feature engineering for AQI time-series prediction.
    """

    def __init__(self, target_col: str = "aqi_value"):
        """
        Initialize feature engineer.

        Args:
            target_col: Name of target column
        """
        self.target_col = target_col
        self.scaler = StandardScaler()
        self.fitted = False

    def create_features(
        self,
        df: pd.DataFrame,
        lag_hours: List[int] = [1, 6, 12, 24],
        rolling_windows: List[int] = [6, 12, 24],
    ) -> pd.DataFrame:
        """
        Create features for ML model.

        Args:
            df: Raw AQI DataFrame with datetime index
            lag_hours: List of lag hours to create
            rolling_windows: List of rolling window sizes

        Returns:
            DataFrame with engineered features
        """
        df = df.copy()

        # Ensure numeric columns
        numeric_cols = ["aqi_value", "pm25", "pm10"]
        for col in numeric_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce")

        # Time-based features
        df = self._add_time_features(df)

        # Lag features
        df = self._add_lag_features(df, lag_hours)

        # Rolling statistics
        df = self._add_rolling_features(df, rolling_windows)

        # Target variable (future AQI)
        df = self._add_target(df)

        # Drop rows with NaN values
        df = df.dropna()

        return df

    def _add_time_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add hour, day of week, and cyclical time features."""
        if df.index is None or not isinstance(df.index, pd.DatetimeIndex):
            df.index = pd.to_datetime(df.index)

        # Hour of day (0-23)
        df["hour"] = df.index.hour

        # Day of week (0-6)
        df["day_of_week"] = df.index.dayofweek

        # Cyclical encoding for hour
        df["hour_sin"] = np.sin(2 * np.pi * df["hour"] / 24)
        df["hour_cos"] = np.cos(2 * np.pi * df["hour"] / 24)

        # Cyclical encoding for day of week
        df["dow_sin"] = np.sin(2 * np.pi * df["day_of_week"] / 7)
        df["dow_cos"] = np.cos(2 * np.pi * df["day_of_week"] / 7)

        # Is weekend
        df["is_weekend"] = (df["day_of_week"] >= 5).astype(int)

        return df

    def _add_lag_features(
        self,
        df: pd.DataFrame,
        lag_hours: List[int],
    ) -> pd.DataFrame:
        """
        Add lag features for AQI and pollutants.

        Args:
            df: DataFrame with AQI data
            lag_hours: List of lag hours
        """
        # AQI lag features
        for lag in lag_hours:
            df[f"aqi_lag_{lag}"] = df["aqi_value"].shift(lag)

        # PM2.5 lag
        if "pm25" in df.columns:
            for lag in [1, 6, 12]:
                df[f"pm25_lag_{lag}"] = df["pm25"].shift(lag)

        # PM10 lag
        if "pm10" in df.columns:
            for lag in [1, 6, 12]:
                df[f"pm10_lag_{lag}"] = df["pm10"].shift(lag)

        return df

    def _add_rolling_features(
        self,
        df: pd.DataFrame,
        windows: List[int],
    ) -> pd.DataFrame:
        """
        Add rolling window statistics.

        Args:
            df: DataFrame with AQI data
            windows: List of window sizes
        """
        for window in windows:
            # Rolling mean
            df[f"aqi_rolling_mean_{window}"] = df["aqi_value"].rolling(window).mean()

            # Rolling std
            df[f"aqi_rolling_std_{window}"] = df["aqi_value"].rolling(window).std()

            # Rolling min/max
            df[f"aqi_rolling_min_{window}"] = df["aqi_value"].rolling(window).min()
            df[f"aqi_rolling_max_{window}"] = df["aqi_value"].rolling(window).max()

        return df

    def _add_target(self, df: pd.DataFrame, horizon: int = 6) -> pd.DataFrame:
        """
        Add target variable (future AQI).

        Args:
            df: DataFrame with AQI data
            horizon: Prediction horizon in hours
        """
        df["target"] = df["aqi_value"].shift(-horizon)
        return df

    def fit_scaler(self, df: pd.DataFrame, columns: List[str] = None):
        """
        Fit scaler on training data.

        Args:
            df: Training DataFrame
            columns: Columns to scale (default: numeric columns)
        """
        if columns is None:
            columns = df.select_dtypes(include=[np.number]).columns.tolist()
            if "target" in columns:
                columns.remove("target")

        self.scaler.fit(df[columns])
        self.fitted = True

    def transform(self, df: pd.DataFrame, columns: List[str] = None) -> pd.DataFrame:
        """
        Transform data using fitted scaler.

        Args:
            df: DataFrame to transform
            columns: Columns to transform

        Returns:
            Transformed DataFrame
        """
        if not self.fitted:
            raise ValueError("Scaler not fitted. Call fit_scaler first.")

        if columns is None:
            columns = df.select_dtypes(include=[np.number]).columns.tolist()
            if "target" in columns:
                columns.remove("target")

        df = df.copy()
        df[columns] = self.scaler.transform(df[columns])
        return df

    def fit_transform(
        self,
        df: pd.DataFrame,
        columns: List[str] = None,
    ) -> pd.DataFrame:
        """Fit scaler and transform data."""
        self.fit_scaler(df, columns)
        return self.transform(df, columns)

    def get_feature_columns(
        self,
        lag_hours: List[int] = [1, 6, 12, 24],
        rolling_windows: List[int] = [6, 12, 24],
    ) -> List[str]:
        """
        Get list of feature column names.

        Returns:
            List of feature column names
        """
        features = []

        # Base features
        features.extend(["aqi_value", "pm25", "pm10"])

        # Time features
        features.extend(["hour", "day_of_week", "hour_sin", "hour_cos", "dow_sin", "dow_cos", "is_weekend"])

        # Lag features
        for lag in lag_hours:
            features.append(f"aqi_lag_{lag}")
        for lag in [1, 6, 12]:
            features.append(f"pm25_lag_{lag}")
            features.append(f"pm10_lag_{lag}")

        # Rolling features
        for window in rolling_windows:
            features.extend([
                f"aqi_rolling_mean_{window}",
                f"aqi_rolling_std_{window}",
                f"aqi_rolling_min_{window}",
                f"aqi_rolling_max_{window}",
            ])

        return features
