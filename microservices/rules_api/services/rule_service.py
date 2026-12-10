"""
Reglas de puntaje de Onceo. Tienen que coincidir con la página Reglas
(frontend/src/app/rules/page.tsx).
"""

GOAL_POINTS = {"F": 4, "M": 6, "D": 9, "G": 12}
CLEAN_SHEET_POINTS = {"G": 3, "D": 2}
PENALTY_GOAL_POINTS = 3
AWAY_GOAL_POINTS = 2
PENALTY_SAVED_POINTS = 4
MAN_OF_THE_MATCH_POINTS = 4
CONCEDED_POINTS = 1
YELLOW_CARD_POINTS = 2
RED_CARD_POINTS = 4
PENALTY_MISSED_POINTS = 4


def calculate_match_scores(teams):
    """
    Calculate the score of every player in a match.

    :param teams: players' statistics by team: [home, away].
    :return: list of (player_id, scores).
    """
    best_rating = max(
        (rating_of(player["statistics"][0]) for team in teams for player in team["players"]),
        default=0,
    )

    results = []
    for index, team in enumerate(teams):
        clean_sheet = team_goals_conceded(team) == 0
        for player in team["players"]:
            stats = player["statistics"][0]
            # Si varios comparten la mejor calificación, todos son figura
            man_of_the_match = best_rating > 0 and rating_of(stats) == best_rating
            scores = apply_rule_to_player(stats, index == 1, clean_sheet, man_of_the_match)
            results.append((int(player["player"]["id"]), scores))
    return results


def apply_rule_to_player(stats, visitor=False, clean_sheet=False, man_of_the_match=False):
    """
    Calculate the score of a player in a match based on their statistics.
    """
    base_rating = rating_of(stats)
    scores = {
        "base_rating": base_rating,
        # El capitán duplica solo la calificación
        "captain_score": base_rating if stats["games"]["captain"] else 0,
        "man_of_the_match_score": MAN_OF_THE_MATCH_POINTS if man_of_the_match else 0,
        "goals_score": calculate_goals_score(stats, visitor),
        "clean_sheet_score": calculate_clean_sheet_score(stats, clean_sheet),
        "penalty_saved_score": calculate_penalty_saved_score(stats),
    }
    negative_points = calculate_negative_points(stats)
    total_score = round(sum(scores.values()) - negative_points, 2)

    return {**scores, "negative_points": negative_points, "total_score": total_score}


def rating_of(stats):
    return float(stats["games"]["rating"] or 0)


def team_goals_conceded(team):
    """
    La API informa los goles recibidos solo en los arqueros: en el resto siempre viene 0.
    """
    return sum(
        player["statistics"][0]["goals"]["conceded"] or 0
        for player in team["players"]
        if player["statistics"][0]["games"]["position"] == "G"
    )


def calculate_goals_score(stats, visitor=False):
    goals = stats["goals"]["total"] or 0
    score = goals * GOAL_POINTS.get(stats["games"]["position"], 0)
    score += (stats["penalty"]["scored"] or 0) * PENALTY_GOAL_POINTS
    if visitor:
        score += goals * AWAY_GOAL_POINTS
    return score


def calculate_clean_sheet_score(stats, clean_sheet):
    # Los suplentes que no entraron no suman
    if clean_sheet and stats["games"]["minutes"]:
        return CLEAN_SHEET_POINTS.get(stats["games"]["position"], 0)
    return 0


def calculate_penalty_saved_score(stats):
    if stats["games"]["position"] != "G":
        return 0
    return (stats["penalty"]["saved"] or 0) * PENALTY_SAVED_POINTS


def calculate_negative_points(stats):
    # Los goles en contra no se restan: la API no informa quién los hizo
    score = 0
    if stats["games"]["position"] == "G":
        score += (stats["goals"]["conceded"] or 0) * CONCEDED_POINTS
    score += (stats["cards"]["yellow"] or 0) * YELLOW_CARD_POINTS
    score += (stats["cards"]["red"] or 0) * RED_CARD_POINTS
    score += (stats["penalty"]["missed"] or 0) * PENALTY_MISSED_POINTS
    return score
