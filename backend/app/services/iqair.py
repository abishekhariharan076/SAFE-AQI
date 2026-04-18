"""
IQAir API Integration Service

Handles communication with IQAir API for real-time air quality data.
"""
import httpx
from typing import Optional, Dict, Any
from datetime import datetime

from app.config import settings


class IQAirAPIError(Exception):
    """Custom exception for IQAir API errors."""

    def __init__(self, message: str, status_code: Optional[int] = None):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class IQAirService:
    """
    Service for interacting with IQAir API.

    Provides methods to fetch real-time AQI data for monitored locations.
    """

    def __init__(self):
        self.api_key = settings.IQAIR_API_KEY
        self.base_url = settings.IQAIR_BASE_URL
        self._client: Optional[httpx.AsyncClient] = None

    async def get_client(self) -> httpx.AsyncClient:
        """Get or create HTTP client with proper headers."""
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                base_url=self.base_url,
                headers={
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                },
                timeout=30.0,
                verify=False,  # Workaround for SSL: CERTIFICATE_VERIFY_FAILED in dev environment
            )
        return self._client

    async def close(self):
        """Close the HTTP client connection."""
        if self._client and not self._client.is_closed:
            await self._client.aclose()

    async def get_current_aqi(self, location_id: str) -> Dict[str, Any]:
        """
        Fetch current AQI data for a specific location.

        Args:
            location_id: IQAir location identifier

        Returns:
            dict: AQI reading with pollutant data

        Raises:
            IQAirAPIError: If API request fails
        """
        client = await self.get_client()

        try:
            response = await client.get(
                f"/v2/aqi/{location_id}",
                params={"units": "metric", "key": self.api_key},
            )
            response.raise_for_status()
            data = response.json()

            # Parse IQAir API response structure
            return self._parse_aqi_response(location_id, data)

        except httpx.HTTPStatusError as e:
            msg = self._extract_error_message(e)
            raise IQAirAPIError(msg, status_code=e.response.status_code)
        except httpx.RequestError as e:
            raise IQAirAPIError(f"Request failed: {str(e)}")

    async def get_nearest_city_aqi(self, lat: float, lon: float) -> Dict[str, Any]:
        """Fetch AQI for a location by coordinates."""
        client = await self.get_client()
        try:
            response = await client.get(
                "/v2/nearest_city",
                params={"lat": lat, "lon": lon, "key": self.api_key}
            )
            response.raise_for_status()
            data = response.json().get("data", {})
            location_id = f"{lat},{lon}"
            return self._parse_aqi_response(location_id, data)
        except httpx.HTTPStatusError as e:
            msg = self._extract_error_message(e)
            raise IQAirAPIError(msg, status_code=e.response.status_code)
        except httpx.RequestError as e:
            raise IQAirAPIError(f"Request failed: {str(e)}")

    async def get_city_aqi(self, city: str, state: str, country: str) -> Dict[str, Any]:
        """Fetch AQI for a specific city."""
        client = await self.get_client()
        try:
            response = await client.get(
                "/v2/city",
                params={"city": city, "state": state, "country": country, "key": self.api_key}
            )
            response.raise_for_status()
            data = response.json().get("data", {})
            location_id = f"{city},{state},{country}"
            return self._parse_aqi_response(location_id, data)
        except httpx.HTTPStatusError as e:
            msg = self._extract_error_message(e)
            raise IQAirAPIError(msg, status_code=e.response.status_code)
        except httpx.RequestError as e:
            raise IQAirAPIError(f"Request failed: {str(e)}")

    def _extract_error_message(self, e: httpx.HTTPStatusError) -> str:
        """Extract user-friendly error message from IQAir API response."""
        msg = f"IQAir API error: {e.response.status_code}"
        try:
            err_data = e.response.json()
            if "data" in err_data and isinstance(err_data["data"], dict) and "message" in err_data["data"]:
                msg = err_data["data"]["message"]
        except Exception:
            pass
        return msg

    def _parse_aqi_response(self, location_id: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Parse raw IQAir API response (data object) into standardized format."""
        city_name = data.get("city") or location_id
        
        current = data.get("current", {})
        pollution = current.get("pollution", {})
        
        return {
            "location_id": location_id,
            "location_name": city_name,
            "aqi_value": pollution.get("aqius", 0),
            "aqi_category": self._get_aqi_category(pollution.get("aqius", 0)),
            # Currently IQAir API free tier does not return PM2.5 or PM10 conc, just AQI
            # We derive PM2.5 based on US EPA formula roughly if needed, or leave None
            "pm25": None,
            "pm10": None,
            "timestamp": datetime.utcnow(),
        }

    def _get_aqi_category(self, aqi_value: int) -> str:
        """Convert numeric AQI to category string."""
        from app.models.aqi import AQICategory
        return AQICategory.from_aqi(aqi_value)


# Global service instance
iqair_service = IQAirService()
