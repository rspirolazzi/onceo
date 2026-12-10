import sys
from pathlib import Path

SERVICE_DIR = Path(__file__).resolve().parent
# service_config.py lives in microservices/. The Docker image copies it next to this file.
sys.path.append(str(SERVICE_DIR.parent))

from service_config import load_config, rabbitmq_credentials, require_env

config = load_config("my_team_api", SERVICE_DIR, required=("NEXTAUTH_SECRET",))


def get_config():
    return config
