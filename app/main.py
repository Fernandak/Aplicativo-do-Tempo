"""API do Tempo: previsao por cidade usando a Open-Meteo."""

import httpx
from fastapi import FastAPI, HTTPException, Query

from app.open_meteo import CityNotFound, OpenMeteoClient

app = FastAPI(
    title="API do Tempo",
    description="Previsao do tempo por cidade, com dados da Open-Meteo.",
    version="1.0.0",
)
client = OpenMeteoClient()


@app.get("/")
def root():
    return {
        "name": "API do Tempo",
        "docs": "/docs",
        "examples": [
            "/api/v1/weather?city=Sao Paulo&days=3",
            "/api/v1/cities/search?q=Natal",
        ],
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/api/v1/cities/search")
def search_cities(q: str = Query(min_length=2)):
    try:
        return {"results": client.search_cities(q)}
    except httpx.HTTPError:
        raise HTTPException(status_code=502, detail="Servico de clima indisponivel")


@app.get("/api/v1/weather")
def weather(city: str = Query(min_length=2), days: int = Query(default=3, ge=1, le=7)):
    try:
        return client.forecast(city, days=days)
    except CityNotFound:
        raise HTTPException(status_code=404, detail=f"Cidade nao encontrada: {city}")
    except httpx.HTTPError:
        raise HTTPException(status_code=502, detail="Servico de clima indisponivel")
