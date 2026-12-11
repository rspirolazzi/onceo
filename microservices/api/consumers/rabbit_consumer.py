import pika
import json
import threading
from datetime import datetime
from mongodb import get_database
from config import config, rabbitmq_credentials
from logger import get_logger

logger = get_logger("rabbit_consumer")
db = get_database()

def callback(ch, method, properties, body):
    message = json.loads(body)
    current_time = datetime.utcnow()
    existing_record = db["gateway"].find_one({"code": message["code"]})
    if existing_record:
        message["updatedAt"] = current_time
        db["gateway"].update_one(
            {"code": message["code"]},
            {"$set": message}
        )
        logger.info(f"Message updated: {message}")
    else:
        message["createdAt"] = current_time
        message["updatedAt"] = current_time
        db["gateway"].insert_one(message)
        logger.info(f"Message saved: {message}")

def start_rabbit_consumer():
    def consume():
        credentials = rabbitmq_credentials()
        options = {"credentials": pika.PlainCredentials(credentials["login"], credentials["password"])} if credentials else {}
        connection = pika.BlockingConnection(pika.ConnectionParameters(host=config["rabbitmq"]["host"], **options))
        channel = connection.channel()
        channel.queue_declare(queue=config["rabbitmq"]["queue"])
        channel.queue_bind(exchange=config["rabbitmq"]["queue"], queue=config["rabbitmq"]["queue"], routing_key="")
        channel.basic_consume(queue=config["rabbitmq"]["queue"], on_message_callback=callback, auto_ack=True)
        logger.info("RabbitMQ consumer started")
        channel.start_consuming()
    
    # Ejecutar el consumidor en un hilo separado
    thread = threading.Thread(target=consume, daemon=True)
    thread.start()
