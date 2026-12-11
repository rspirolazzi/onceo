from mongo import get_database
from fetch_teams import fetch_teams
from logger import get_logger
from data_policy import strip

logger = get_logger(__name__)

def get_or_fetch_teams(team_ids=None):
    """
    Verifica si existen registros en la colección 'teams' de MongoDB.
    Si existen, los devuelve. Si no, realiza el fetch y los guarda.

    Args:
        team_ids (list, optional): Lista de IDs de equipos a filtrar. Si es None, devuelve todos los equipos.

    Returns:
        list: Lista de equipos procesados.
    """
    db = get_database()
    teams_collection = db['teams']

    if teams_collection.count_documents({}) > 0:
        logger.info("Registros encontrados en la colección 'teams'. Obteniendo datos desde MongoDB.")
        query = {"team.id": {"$in": team_ids}} if team_ids else {}
        teams = list(teams_collection.find(query, {"_id": 0}))
    else:
        logger.info("No se encontraron registros en la colección 'teams'. Realizando fetch de equipos.")
        teams = strip(fetch_teams(team_ids))
        if teams:
            teams_collection.insert_many(teams)
            logger.info("Equipos guardados exitosamente en la colección 'teams'.")
        else:
            logger.warning("No se obtuvieron equipos durante el fetch.")

    return teams
