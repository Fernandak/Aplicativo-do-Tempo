import httpx
from fastapi.testclient import TestClient

import app.main as main
from app.open_meteo import OpenMeteoClient, describe


def fake_transport(request: httpx.Request) -> httpx.Response:
    if "geocoding" in str(request.url):
        if "Inexistente" in str(request.url):
            return httpx.Response(200, json={"results": []})
        return httpx.Response(200, json={"results": [{
            "name": "Natal", "country": "Brasil", "admin1": "Rio Grande do Norte",
            "latitude": -5.79, "longitude": -35.21,
            "timezone": "America/Fortaleza",
        }]})
    return httpx.Response(200, json={
        "current": {
            "temperature_2m": 29.5, "apparent_temperature": 33.1,
            "relative_humidity_2m": 70, "wind_speed_10m": 18.0,
            "weather_code": 2,
        },
        "daily": {
            "time": ["2026-12-30", "2026-12-31"],
            "weather_code": [2, 61],
            "temperature_2m_max": [31.0, 30.0],
            "temperature_2m_min": [24.0, 24.5],
            "precipitation_probability_max": [20, 80],
        },
    })


main.client = OpenMeteoClient(transport=httpx.MockTransport(fake_transport))
client = TestClient(main.app)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_weather_by_city():
    response = client.get("/api/v1/weather", params={"city": "Natal", "days": 2})
    assert response.status_code == 200
    data = response.json()
    assert data["city"]["name"] == "Natal"
    assert data["current"]["temperature_c"] == 29.5
    assert data["current"]["description"] == "Parcialmente nublado"
    assert data["days"][1]["description"] == "Chuva leve"
    assert data["days"][1]["rain_probability_percent"] == 80


def test_city_not_found():
    response = client.get("/api/v1/weather", params={"city": "Inexistente"})
    assert response.status_code == 404


def test_search_cities():
    response = client.get("/api/v1/cities/search", params={"q": "Natal"})
    assert response.json()["results"][0]["state"] == "Rio Grande do Norte"


def test_describe_unknown_code():
    assert describe(12345) == "Codigo 12345"
    assert describe(None) == "Desconhecido"
