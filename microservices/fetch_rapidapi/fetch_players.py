import requests
from config import get_config
from logger import get_logger  # Import centralized logger

# Get logger instance
logger = get_logger(__name__)

def fetch_players(team_id):
    logger.info("Iniciando fetch de jugadores.")
    # Obtener configuración usando la función get_config
    config = get_config()

    # Extract the API key from the configuration
    api_key = config["api"]["rapidapi_key"]
    season = config["api"]["season"]

    # Define the base endpoint and headers
    base_url = f"https://v3.football.api-sports.io/players"
    headers = {
        "x-rapidapi-key": api_key
    }

    all_players = []
    page = 1

    try:
        while True:
            # Make the GET request for the current page
            url = f"{base_url}?team={team_id}&season={season}&page={page}"
            response = requests.get(url, headers=headers)
            logger.info(f"Solicitud GET realizada a {url} con estado {response.status_code}.")

            if response.status_code == 200:
                data = response.json()
                all_players.extend(data['response'])  # Add players from the current page
                total_pages = data['paging']['total']

                logger.info(f"Página {page} procesada exitosamente. Total de páginas: {total_pages}.")

                # Break the loop if the last page is reached
                if page >= total_pages:
                    break

                page += 1  # Move to the next page
            else:
                logger.error(f"Error en la solicitud: {response.status_code}, {response.text}")
                raise Exception(f"Error: {response.status_code}, {response.text}")

        logger.info(f"Jugadores obtenidos exitosamente. Total de registros: {len(all_players)}.")
        return all_players
    except Exception as e:
        logger.error(f"Error al obtener jugadores: {e}")
        raise