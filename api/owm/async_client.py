from typing import Literal
import aiohttp

from .constants import OWM_API_URL
from .models import WeatherData


class OWMAsyncClient:

    def __init__(self):
        self.base_url = OWM_API_URL

    async def get_weather(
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
            async with aiohttp.ClientSession() as session:
                async with session.get(endpoint, params=params) as response:
                    response.raise_for_status()
                    return WeatherData.model_validate(await response.json())
        except Exception as e:
            print(f"Error fetching weather data: {e}")
            return None