import requests
from config import get_config
from logger import get_logger  # Import centralized logger

# Get logger instance
logger = get_logger(__name__)

def fetch_teams(teams_ids:list[str]=None):

    logger.info("Iniciando fetch de equipos.")
    teams=[]
    if teams_ids:
        logger.info(f"Filtrando equipos por IDs: {teams_ids}")
        for team_id in teams_ids:
            team = fetch_team(team_id)
            teams.append(team)
    else:
        teams = fetch_team()
    return teams
    
def fetch_team(team_id:str=None):
    logger.info("Iniciando fetch de equipos.")
    # Obtener configuración usando la función get_config
    config = get_config()

    # Extract the API key from the configuration
    api_key = config["api"]["rapidapi_key"]
    league = config["api"]["league"]
    season = config["api"]["season"]

    # Define the endpoint and headers
    url = f"https://v3.football.api-sports.io/teams?league={league}&season={season}"
    if team_id:
        url += f"&id={team_id}"
    
    headers = {
        "x-rapidapi-key": api_key
    }

    try:
        # Make the GET request
        response = requests.get(url, headers=headers)
        logger.info(f"Solicitud GET realizada a {url} con estado {response.status_code}.")

        # Return the response
        if response.status_code == 200:
            logger.info("Equipos obtenidos exitosamente desde la API.")
            data = response.json()
            return data['response']
        else:
            logger.error(f"Error en la solicitud: {response.status_code}, {response.text}")
            raise Exception(f"Error: {response.status_code}, {response.text}")
    except Exception as e:
        logger.error(f"Error al obtener equipos: {e}")
        raise
