"""Desde microservices/rules_api: python -m unittest discover tests"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from services.rule_service import calculate_match_scores


def player(player_id, position, rating="6.0", minutes=90, captain=False, goals=None, conceded=0,
           yellow=0, red=0, scored=0, missed=0, saved=None):
    return {
        "player": {"id": player_id},
        "statistics": [{
            "games": {"position": position, "rating": rating, "minutes": minutes, "captain": captain},
            "goals": {"total": goals, "conceded": conceded},
            "cards": {"yellow": yellow, "red": red},
            "penalty": {"scored": scored, "missed": missed, "saved": saved},
        }],
    }


# Se lleva la figura, para que no interfiera en los demás casos
STAR = player(99, "M", rating="10")


def totals(home, away=()):
    teams = [{"players": list(home)}, {"players": [*away, STAR]}]
    return {player_id: scores["total_score"] for player_id, scores in calculate_match_scores(teams)}


class RuleServiceTest(unittest.TestCase):
    def test_goals_by_position(self):
        conceded = player(5, "G", conceded=1)
        result = totals([conceded, *(player(i, p, goals=1) for i, p in enumerate("FMD"))])
        self.assertEqual([result[0], result[1], result[2]], [10, 12, 15])
        self.assertEqual(totals([player(1, "G", goals=1, conceded=1)])[1], 17)

    def test_penalty_and_away_goals_add_up(self):
        self.assertEqual(totals([], [player(1, "F", goals=1, scored=1)])[1], 6 + 4 + 3 + 2)

    def test_goalkeeper_loses_one_point_per_goal(self):
        self.assertEqual(totals([player(1, "G", conceded=3)])[1], 3)

    def test_clean_sheet(self):
        result = totals([player(1, "G"), player(2, "D"), player(3, "M")])
        self.assertEqual(result, {1: 9, 2: 8, 3: 6, 99: 14})

    def test_defender_has_no_clean_sheet_if_the_team_conceded(self):
        self.assertEqual(totals([player(1, "G", conceded=1), player(2, "D")])[2], 6)

    def test_unused_substitutes_get_nothing(self):
        bench = [player(i, p, rating=None, minutes=None) for i, p in ((2, "G"), (3, "D"))]
        result = totals([player(1, "G"), *bench])
        self.assertEqual((result[2], result[3]), (0, 0))

    def test_captain_doubles_only_the_rating(self):
        result = totals([player(1, "G", conceded=1), player(2, "F", rating="7.5", captain=True, goals=1, yellow=1)])
        self.assertEqual(result[2], 7.5 * 2 + 4 - 2)

    def test_man_of_the_match_is_shared_when_tied(self):
        result = totals([player(1, "F", rating="10"), player(2, "F", rating="9.9")])
        self.assertEqual((result[1], result[2], result[99]), (14, 9.9, 14))

    def test_no_man_of_the_match_without_ratings(self):
        teams = [{"players": [player(1, "F", rating=None)]}, {"players": []}]
        self.assertEqual(calculate_match_scores(teams)[0][1]["total_score"], 0)

    def test_cards_and_penalties(self):
        self.assertEqual(totals([player(1, "M", yellow=1, red=1, missed=1)])[1], 6 - 2 - 4 - 4)
        self.assertEqual(totals([player(1, "G", conceded=1, saved=1)])[1], 6 - 1 + 4)


if __name__ == "__main__":
    unittest.main()
