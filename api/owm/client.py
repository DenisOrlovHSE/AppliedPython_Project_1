from typing import Literal
import requests

from .constants import OWM_API_URL
from .models import WeatherData


class OWMClient:

    def __init__(self):
        self.base_url = OWM_API_URL

    def get_weather(
        self,
        city: str,
        api_key: str,
        units: Literal["standard", "metric", "imperial"] = "metric"
    ) -> WeatherData | None:
        try:
            endpoint = f"{self.base_url}/weather"
            params = {
                "q": city,
                "appid": api_key,
                "units": units
            }
            response = requests.get(endpoint, params=params)
            response.raise_for_status()
            return WeatherData.model_validate(response.json())
        except Exception as e:
            print(f"Error fetching weather data: {e}")
            return None