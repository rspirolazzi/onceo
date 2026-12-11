import aio_pika
from config import config, rabbitmq_credentials

class RabbitMQ:
    _connection = None

    @classmethod
    async def get_connection(cls):
        if cls._connection is None:
            cls._connection = await aio_pika.connect_robust(
                host=config["rabbitmq"]["host"],
                port=config["rabbitmq"]["port"],
                **rabbitmq_credentials()
            )
        return cls._connection

    @classmethod
    async def get_channel(cls):
        connection = await cls.get_connection()
        return await connection.channel()
