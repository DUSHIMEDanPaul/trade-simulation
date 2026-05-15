FROM python:3.11-slim

WORKDIR /app

COPY ./order-processor/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY ./common /app/common
COPY ./order-processor /app/order-processor

ENV PYTHONPATH=/app

CMD ["python", "order-processor/main.py"]
