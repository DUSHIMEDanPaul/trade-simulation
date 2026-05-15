import pika
import json
import time
import uuid
import random
from datetime import datetime
from common.models import MarketOrder, OrderSide, OrderType
from common.config import settings

def get_rabbitmq_connection():
    params = pika.URLParameters(settings.RABBITMQ_URL)
    return pika.BlockingConnection(params)

def simulate_market():
    connection = get_rabbitmq_connection()
    channel = connection.channel()
    channel.queue_declare(queue='market_orders')

    symbols = ["AAPL", "GOOGL", "AMZN", "MSFT", "TSLA"]

    print("Market Engine started. Generating trades...")

    try:
        while True:
            symbol = random.choice(symbols)
            side = random.choice(list(OrderSide))
            quantity = random.randint(1, 100)
            price = round(random.uniform(100, 1500), 2)

            order = MarketOrder(
                order_id=str(uuid.uuid4()),
                symbol=symbol,
                side=side,
                order_type=OrderType.LIMIT,
                quantity=quantity,
                price=price,
                timestamp=datetime.utcnow()
            )

            channel.basic_publish(
                exchange='',
                routing_key='market_orders',
                body=order.json()
            )

            # print(f"Sent order: {order.order_id} for {symbol}")
            time.sleep(settings.MARKET_SIMULATION_INTERVAL)

    except KeyboardInterrupt:
        connection.close()

if __name__ == "__main__":
    simulate_market()
