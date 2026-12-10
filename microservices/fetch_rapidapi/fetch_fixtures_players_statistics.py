import requests
from config import get_config
from logger import get_logger  # Import centralized logger

# Get logger instance
logger = get_logger(__name__)

def fetch_fixtures_players_statistics(fixture_id):
    logger.info(f"Iniciando fetch de estadísticas de jugadores para el fixture {fixture_id}.")
    # Obtener configuración usando la función get_config
    config = get_config()

    # Extract the API key from the configuration
    api_key = config["api"]["rapidapi_key"]

    # Define the endpoint and headers
    url = f"https://v3.football.api-sports.io/fixtures/players?fixture={fixture_id}"
    headers = {
        "x-rapidapi-key": api_key
    }

    try:
        # Make the GET request
        response = requests.get(url, headers=headers)
        logger.info(f"Solicitud GET realizada a {url} con estado {response.status_code}.")

        # Return the response
        if response.status_code == 200:
            logger.info("Estadísticas de jugadores obtenidas exitosamente desde la API.")
            data = response.json()
            return data['response']
        else:
            logger.error(f"Error en la solicitud: {response.status_code}, {response.text}")
            raise Exception(f"Error: {response.status_code}, {response.text}")
    except Exception as e:
        logger.error(f"Error al obtener estadísticas de jugadores: {e}")
        raise
