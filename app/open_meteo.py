"""Cliente da Open-Meteo: geocodificacao e previsao, sem chave de API."""

import httpx

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

WEATHER_CODES = {
    0: "Ceu limpo",
    1: "Predominantemente limpo",
    2: "Parcialmente nublado",
    3: "Nublado",
    45: "Nevoeiro",
    48: "Nevoeiro com geada",
    51: "Garoa leve",
    53: "Garoa moderada",
    55: "Garoa intensa",
    61: "Chuva leve",
    63: "Chuva moderada",
    65: "Chuva intensa",
    71: "Neve leve",
    73: "Neve moderada",
    75: "Neve intensa",
    80: "Pancadas leves",
    81: "Pancadas moderadas",
    82: "Pancadas violentas",
    95: "Trovoada",
    96: "Trovoada com granizo leve",
    99: "Trovoada com granizo intenso",
}


def describe(code: int | None) -> str:
    if code is None:
        return "Desconhecido"
    return WEATHER_CODES.get(code, f"Codigo {code}")


class CityNotFound(Exception):
    pass


class OpenMeteoClient:
    def __init__(self, transport: httpx.BaseTransport | None = None):
        self._client = httpx.Client(timeout=10.0, transport=transport, trust_env=False)

    def search_cities(self, query: str, count: int = 5) -> list[dict]:
        response = self._client.get(
            GEOCODING_URL,
            params={"name": query, "count": count, "language": "pt", "format": "json"},
        )
        response.raise_for_status()
        results = response.json().get("results") or []
        return [
            {
                "name": r["name"],
                "country": r.get("country"),
                "state": r.get("admin1"),
                "latitude": r["latitude"],
                "longitude": r["longitude"],
                "timezone": r.get("timezone"),
            }
            for r in results
        ]

    def forecast(self, city: str, days: int = 3) -> dict:
        cities = self.search_cities(city, count=1)
        if not cities:
            raise CityNotFound(city)
        place = cities[0]
        response = self._client.get(
            FORECAST_URL,
            params={
                "latitude": place["latitude"],
                "longitude": place["longitude"],
                "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m",
                "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max",
                "forecast_days": days,
                "timezone": "auto",
            },
        )
        response.raise_for_status()
        data = response.json()
        current = data.get("current") or {}
        daily = data.get("daily") or {}
        forecast_days = [
            {
                "date": date,
                "description": describe(code),
                "temp_max": temp_max,
                "temp_min": temp_min,
                "rain_probability_percent": rain,
            }
            for date, code, temp_max, temp_min, rain in zip(
                daily.get("time") or [],
                daily.get("weather_code") or [],
                daily.get("temperature_2m_max") or [],
                daily.get("temperature_2m_min") or [],
                daily.get("precipitation_probability_max") or [],
            )
        ]
        return {
            "city": place,
            "current": {
                "temperature_c": current.get("temperature_2m"),
                "feels_like_c": current.get("apparent_temperature"),
                "humidity_percent": current.get("relative_humidity_2m"),
                "wind_kmh": current.get("wind_speed_10m"),
                "description": describe(current.get("weather_code")),
            },
            "days": forecast_days,
            "source": "Open-Meteo",
        }
