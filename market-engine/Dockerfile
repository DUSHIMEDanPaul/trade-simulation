FROM python:3.11-slim

WORKDIR /app

COPY ./market-engine/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY ./common /app/common
COPY ./market-engine /app/market-engine

ENV PYTHONPATH=/app

CMD ["python", "market-engine/main.py"]
