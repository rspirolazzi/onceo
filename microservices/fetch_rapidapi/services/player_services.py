from mongo import get_database
from fetch_players import fetch_players
from logger import get_logger
from data_policy import strip

logger = get_logger(__name__)

def get_or_fetch_players(team_id):
    """
    Verifica si existen registros en la colección 'players' de MongoDB para un equipo específico.
    Si existen, los devuelve. Si no, realiza el fetch y los guarda.

    Args:
        team_id (int): ID del equipo para el cual obtener los jugadores.

    Returns:
        list: Lista de jugadores procesados.
    """
    db = get_database()
    players_collection = db['players']

    players = list(players_collection.find({"player.team_id": team_id}, {"_id": 0}))
    if players:
        logger.info(f"Registros encontrados en la colección 'players' para el equipo con ID {team_id}.")
    else:
        logger.info(f"No se encontraron registros en la colección 'players' para el equipo con ID {team_id}. Realizando fetch de jugadores.")
        players = strip(fetch_players(team_id))
        if players:
            for player in players:
                player['player']['team_id'] = team_id
            players_collection.insert_many(players)
            logger.info(f"Jugadores guardados exitosamente en la colección 'players' para el equipo con ID {team_id}.")
        else:
            logger.warning(f"No se obtuvieron jugadores durante el fetch para el equipo con ID {team_id}.")

    return players
