# Real-Time Event-Driven Market Simulation Platform

High-performance market simulation platform using FastAPI, RabbitMQ, Redis, and PostgreSQL.

## Services

1.  **Market Engine**: Generates simulated orders and publishes to RabbitMQ.
2.  **Order Processor**: Consumes orders, executes them, persists to Postgres, and updates Redis for real-time tracking.
3.  **API Gateway**: Provides REST API and WebSockets for live trade updates.

## How to Run

1.  **Start the stack**:
    ```bash
    docker-compose up --build
    ```

2.  **Access WebSockets**:
    Connect to `ws://localhost:8000/ws/trades` to see live trade events.

3.  **Management UIs**:
    - RabbitMQ Management: `http://localhost:15672` (guest/guest)
    - API Docs: `http://localhost:8000/docs`

## High-Throughput Design
- **Asynchronous IO**: FastAPI and Redis use async drivers to handle thousands of concurrent WebSocket connections.
- **Message Queuing**: RabbitMQ decouples order generation from execution, allowing for distributed scaling of workers.
- **In-Memory Cache**: Redis provides sub-millisecond access to the latest market state.
