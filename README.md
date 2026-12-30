# API do Tempo

API de previsao do tempo por cidade, em Python com FastAPI, usando a
[Open-Meteo](https://open-meteo.com) como fonte: gratuita e sem chave.

## Como rodar

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Abra http://127.0.0.1:8000/docs para a documentacao interativa.

## Endpoints

- `GET /health` — saude da API
- `GET /api/v1/cities/search?q=Natal` — busca cidades pelo nome
- `GET /api/v1/weather?city=Natal&days=3` — tempo atual e previsao de
  1 a 7 dias: temperatura, sensacao, umidade, vento, descricao em
  portugues, maxima/minima e probabilidade de chuva

Cidade desconhecida retorna 404; falha da fonte retorna 502.

## Testes

```bash
pip install -r requirements-dev.txt
pytest
```

Os testes usam transporte simulado, sem rede.
