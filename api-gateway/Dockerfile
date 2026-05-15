FROM python:3.11-slim

WORKDIR /app

COPY ./api-gateway/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY ./common /app/common
COPY ./api-gateway /app/api-gateway

ENV PYTHONPATH=/app

CMD ["python", "api-gateway/main.py"]
