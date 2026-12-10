"""Entrypoint de Docker: espera a RabbitMQ y luego ejecuta el comando del servicio.

Los consumidores no reintentan la conexión inicial, y al reiniciar Docker
los contenedores arrancan sin respetar depends_on.
"""
import os
import socket
import sys
import time

host = os.getenv("RABBITMQ_HOST")
while host:
    try:
        socket.create_connection((host, 5672), timeout=3).close()
        break
    except OSError:
        print(f"Esperando a RabbitMQ en {host}:5672...", flush=True)
        time.sleep(2)

os.execvp(sys.argv[1], sys.argv[1:])
