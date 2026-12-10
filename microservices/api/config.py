import os
import yaml

def apply_env_overrides(cfg):
    """Variables de entorno opcionales (las usa docker-compose). Sin ellas rige config.yml."""
    if os.getenv("MONGODB_URI"):
        cfg["mongodb"]["uri"] = os.environ["MONGODB_URI"]
    if os.getenv("RABBITMQ_HOST"):
        cfg["rabbitmq"]["host"] = os.environ["RABBITMQ_HOST"]
    return cfg

def load_config():
    with open("config.yml", "r") as file:
        return apply_env_overrides(yaml.safe_load(file))

config = load_config()
