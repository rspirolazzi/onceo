# Imagen única para todos los servicios Python. SERVICE = carpeta a empaquetar.
FROM python:3.13-slim
ARG SERVICE
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
COPY ${SERVICE}/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY ${SERVICE}/ .
COPY service_config.py data_policy.py ./
COPY wait_for_rabbitmq.py /usr/local/bin/
ENTRYPOINT ["python", "/usr/local/bin/wait_for_rabbitmq.py"]
CMD ["python", "main.py"]
