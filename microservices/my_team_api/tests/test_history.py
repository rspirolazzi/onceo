"""From microservices/my_team_api: python -m unittest discover tests

Each team keeps what it scored in each match: rewritten from the same sources, never changed by later
changes of the team, and the source of the total (spec 006, FR-014 to FR-018 and FR-025).
"""
import unittest
from datetime import timedelta

from bson import ObjectId

from migrations import fill_history
from test_matchdays import DAY, MatchdaysBase, POINTS
from test_ownership import ANA, BRUNO, bearer

LATER = DAY + timedelta(days=30)


class HistoryTest(MatchdaysBase):
    def history(self, team):
        entries = self.run_async(self.db["team_match_points"].find({"team_id": ObjectId(team)}).to_list(None))
        return {e["fixture_id"]: e for e in entries}

    def test_one_document_per_team_and_match(self):
        team = self.ana_team()
        self.matchdays(ANA, team)
        history = self.history(team)
        self.assertEqual(sorted(history), [11, 13, 21, 22, 23])
        first = history[11]
        self.assertEqual((first["_id"], first["matchday"], first["total"]), (f"{team}:11", "Fecha 1", 5))
        # The bench is kept, without counting
        self.assertEqual(sorted((p["player_id"], p["starter"], p["points"]) for p in first["players"]), [(1, True, 5), (2, False, 3)])
        self.assertEqual((history[21]["total"], history[22]["total"], history[23]["total"]), (6, 0, 2))

    def test_the_total_is_the_sum_of_the_history_everywhere(self):
        team = self.ana_team()
        result = self.matchdays(ANA, team)
        listed = next(t for t in self.client.get("/teams", headers=bearer(ANA)).json() if t["_id"] == team)
        self.assertEqual(listed["points"], result["total"])
        self.assertEqual(sum(e["total"] for e in self.history(team).values()), result["total"])
        self.assertNotIn("lineups", listed)

    def test_later_changes_do_not_touch_it(self):
        team = self.ana_team()
        self.matchdays(ANA, team)
        before = self.history(team)
        self.change(ANA, team, DAY + timedelta(days=25), squad=[3], starters=[3])
        self.send_points("2024-04-02T00:00:00+00:00")
        after = self.history(team)
        strip = lambda h: {k: {f: v for f, v in e.items() if f != "updated_at"} for k, e in h.items()}
        self.assertEqual(strip(after), strip(before))

    def test_rebuilding_gives_the_same_history(self):
        team = self.ana_team()
        self.matchdays(ANA, team)
        strip = lambda h: {k: {f: v for f, v in e.items() if f != "updated_at"} for k, e in h.items()}
        before = strip(self.history(team))
        self.run_async(self.db["team_match_points"].delete_many({}))
        self.run_async(fill_history(self.db))
        self.assertEqual(strip(self.history(team)), before)
        self.run_async(fill_history(self.db))
        self.assertEqual(self.run_async(self.db["team_match_points"].count_documents({})), len(before))

    def test_a_corrected_statistic_changes_only_that_match(self):
        team = self.ana_team()
        self.matchdays(ANA, team)
        self.send_points("2024-04-02T00:00:00+00:00", {1: {**POINTS[1], 11: 9}})
        history = self.history(team)
        self.assertEqual((history[11]["total"], history[13]["total"]), (9, 7))

    def test_a_late_team_has_no_earlier_matches(self):
        team = self.new_team(BRUNO, "Equipo de Bruno", DAY + timedelta(days=3))
        self.change(BRUNO, team, DAY + timedelta(days=3), squad=[1], starters=[1])
        self.matchdays(BRUNO, team)
        # Only match 21: the others count with the lineup from before the team existed
        self.assertEqual(sorted(self.history(team)), [21])

    def test_deleting_the_team_or_the_account_deletes_its_history(self):
        team = self.ana_team()
        other = self.new_team(ANA, "Otro de Ana", DAY - timedelta(days=1))
        self.change(ANA, other, DAY - timedelta(days=1), squad=[1], starters=[1])
        self.matchdays(ANA, team)
        self.assertEqual(self.client.delete(f"/teams/{team}", headers=bearer(ANA)).status_code, 204)
        self.assertEqual(self.history(team), {})
        self.assertTrue(self.history(other))
        self.assertEqual(self.client.delete("/teams", headers=bearer(ANA)).status_code, 204)
        self.assertEqual(self.run_async(self.db["team_match_points"].count_documents({})), 0)

    def test_the_best_team_of_a_matchday(self):
        ana = self.ana_team()
        bruno = self.new_team(BRUNO, "Equipo de Bruno", DAY - timedelta(days=1))
        self.change(BRUNO, bruno, DAY - timedelta(days=1), squad=[2], starters=[2])
        shown = {team: {m["name"]: m["points"] for m in self.matchdays(user, team)["matchdays"]}
                 for user, team in ((ANA, ana), (BRUNO, bruno))}
        pipeline = [{"$match": {"matchday": "Fecha 1"}}, {"$group": {"_id": "$team_id", "points": {"$sum": "$total"}}},
                    {"$sort": {"points": -1}}]
        ranking = self.run_async(self.db["team_match_points"].aggregate(pipeline).to_list(None))
        self.assertEqual([(str(r["_id"]), r["points"]) for r in ranking],
                         sorted(((t, p["Fecha 1"]) for t, p in shown.items()), key=lambda x: -x[1]))


if __name__ == "__main__":
    unittest.main()
