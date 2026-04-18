"""
Utility Helper Functions

Common utility functions used throughout the application.
"""
from datetime import datetime
from typing import Optional


def parse_iso_datetime(date_string: str) -> Optional[datetime]:
    """
    Parse ISO format datetime string.

    Args:
        date_string: ISO format datetime string

    Returns:
        datetime or None: Parsed datetime object
    """
    if not date_string:
        return None

    try:
        # Handle various ISO formats
        if date_string.endswith('Z'):
            date_string = date_string[:-1] + '+00:00'
        return datetime.fromisoformat(date_string)
    except ValueError:
        return None


def format_aqi_display(aqi_value: int) -> dict:
    """
    Format AQI value for display with color and icon.

    Args:
        aqi_value: AQI numeric value

    Returns:
        dict: Display properties including color and label
    """
    if aqi_value <= 50:
        return {
            "color": "#00E400",
            "label": "Good",
            "icon": "😊",
        }
    elif aqi_value <= 100:
        return {
            "color": "#FFFF00",
            "label": "Moderate",
            "icon": "😐",
        }
    elif aqi_value <= 150:
        return {
            "color": "#FF7E00",
            "label": "Unhealthy for Sensitive Groups",
            "icon": "😷",
        }
    elif aqi_value <= 200:
        return {
            "color": "#FF0000",
            "label": "Unhealthy",
            "icon": "😰",
        }
    elif aqi_value <= 300:
        return {
            "color": "#8F3F97",
            "label": "Very Unhealthy",
            "icon": "😱",
        }
    else:
        return {
            "color": "#7E0023",
            "label": "Hazardous",
            "icon": "🚨",
        }


def sanitize_location_name(name: str) -> str:
    """
    Sanitize location name for display and storage.

    Args:
        name: Raw location name

    Returns:
        str: Sanitized location name
    """
    # Remove special characters, trim whitespace
    sanitized = ''.join(c for c in name if c.isalnum() or c in ' -_.,')
    return sanitized.strip()[:100]  # Limit length


def calculate_trend(values: list[int | float]) -> str:
    """
    Calculate trend direction from a list of values.

    Args:
        values: List of numeric values in chronological order

    Returns:
        str: "Increasing", "Decreasing", or "Stable"
    """
    if len(values) < 2:
        return "Stable"

    # Simple linear trend calculation
    n = len(values)
    slope = (values[-1] - values[0]) / n if n > 0 else 0

    threshold = 5  # Minimum change to be considered a trend

    if slope > threshold:
        return "Increasing"
    elif slope < -threshold:
        return "Decreasing"
    else:
        return "Stable"
