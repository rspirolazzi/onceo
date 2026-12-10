import aio_pika
from config import config

class RabbitMQ:
    _connection = None

    @classmethod
    async def get_connection(cls):
        if cls._connection is None:
            cls._connection = await aio_pika.connect_robust(
                host=config["rabbitmq"]["host"],
                port=config["rabbitmq"]["port"],
                login=config["rabbitmq"]["user"],
                password=config["rabbitmq"]["password"]
            )
        return cls._connection

    @classmethod
    async def get_channel(cls):
        connection = await cls.get_connection()
        return await connection.channel()
