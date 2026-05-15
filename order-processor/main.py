import pika
import json
import uuid
import redis
from datetime import datetime
from sqlalchemy import create_engine, Column, String, Float, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from common.models import MarketOrder, TradeEvent
from common.config import settings

# Database setup
Base = declarative_base()

class Trade(Base):
    __tablename__ = 'trades'
    trade_id = Column(String, primary_key=True)
    order_id = Column(String)
    symbol = Column(String)
    price = Column(Float)
    quantity = Column(Float)
    side = Column(String)
    timestamp = Column(DateTime, default=datetime.utcnow)

engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)

# Redis setup
redis_client = redis.from_url(settings.REDIS_URL)

def process_order(ch, method, properties, body):
    order_data = json.loads(body)
    order = MarketOrder(**order_data)
    
    print(f"Processing order: {order.order_id} for {order.symbol}")
    
    # Simulate execution (simple pass-through for simulation)
    trade_id = str(uuid.uuid4())
    trade_event = TradeEvent(
        trade_id=trade_id,
        order_id=order.order_id,
        symbol=order.symbol,
        price=order.price or 0.0,
        quantity=order.quantity,
        side=order.side,
        timestamp=datetime.utcnow()
    )

    # Persist to Postgres
    db = SessionLocal()
    try:
        new_trade = Trade(
            trade_id=trade_event.trade_id,
            order_id=trade_event.order_id,
            symbol=trade_event.symbol,
            price=trade_event.price,
            quantity=trade_event.quantity,
            side=trade_event.side,
            timestamp=trade_event.timestamp
        )
        db.add(new_trade)
        db.commit()
    except Exception as e:
        print(f"Error saving to DB: {e}")
        db.rollback()
    finally:
        db.close()

    # Update Redis and Broadcast
    trade_json = trade_event.json()
    redis_client.set(f"last_trade:{order.symbol}", trade_json)
    redis_client.publish("market_trades", trade_json)

    ch.basic_ack(delivery_tag=method.delivery_tag)

def start_worker():
    params = pika.URLParameters(settings.RABBITMQ_URL)
    connection = pika.BlockingConnection(params)
    channel = connection.channel()

    channel.queue_declare(queue='market_orders')
    channel.basic_qos(prefetch_count=1)
    channel.basic_consume(queue='market_orders', on_message_callback=process_order)

    print("Order Processor started. Waiting for orders...")
    channel.start_consuming()

if __name__ == "__main__":
    start_worker()
