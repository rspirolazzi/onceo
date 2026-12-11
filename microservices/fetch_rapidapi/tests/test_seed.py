"""The sample data load completes only what is missing and never counts a match twice."""
import contextlib
import io
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import rabbitmq
import seed_dummy


class FakeSystem:
    """Services that save a message as soon as it is published, unless they are down."""

    def __init__(self, **state):
        self.teams = self.league_players = self.my_team_players = self.fixtures = False
        self.scores = 0
        self.other_matches = False
        self.down = set()
        self.waiting = 0
        self.published = []
        self.deleted = 0
        self.clock = 0.0
        self.on_sleep = lambda: None
        self.__dict__.update(state)

    def publish(self, kind):
        def run(_):
            self.published.append(kind)
            if kind == "players":
                self.league_players = True
                self.my_team_players = self.my_team_players or "my_team_api" not in self.down
            elif kind == "statistics":
                self.scores += 10
            else:
                setattr(self, kind, True)
        return run

    def sleep(self, seconds):
        self.clock += seconds
        self.on_sleep()

    def delete_scores(self):
        self.deleted += 1
        self.scores = 0

    def data(self):
        return Mock(
            teams=[], players=[], fixtures=[], statistics=[], expected_scores=10,
            has_other_matches=lambda: self.other_matches,
            has_teams=lambda: self.teams,
            has_league_players=lambda: self.league_players,
            has_my_team_players=lambda: self.my_team_players,
            has_fixtures=lambda: self.fixtures,
            has_scores=lambda: self.scores >= 10,
            count_scores=lambda: self.scores,
            count_statistics=lambda: int(self.scores > 0),
            delete_scores=self.delete_scores,
        )


COMPLETE = dict(teams=True, league_players=True, my_team_players=True, fixtures=True, scores=10)


class SeedTest(unittest.TestCase):
    def run_seed(self, system, *arguments):
        self.output = io.StringIO()
        with patch.multiple(
            seed_dummy,
            MongoDB=Mock(),
            SampleData=lambda _: system.data(),
            publish_teams_to_rabbitmq=system.publish("teams"),
            publish_players_to_rabbitmq=system.publish("players"),
            publish_fixtures_to_rabbitmq=system.publish("fixtures"),
            publish_fixtures_players_statistics_to_rabbitmq=system.publish("statistics"),
            count_waiting=lambda _: system.waiting,
            time=Mock(time=lambda: system.clock, sleep=system.sleep),
        ), patch.object(sys, "argv", ["seed_dummy.py", *arguments]), contextlib.redirect_stdout(self.output):
            seed_dummy.main()

    def test_first_load_publishes_everything(self):
        system = FakeSystem()
        self.run_seed(system)
        self.assertEqual(system.published, ["teams", "players", "fixtures", "statistics"])
        self.assertIn("Carga completa", self.output.getvalue())

    def test_complete_load_publishes_nothing(self):
        system = FakeSystem(**COMPLETE)
        self.run_seed(system)
        self.assertEqual(system.published, [])
        self.assertIn("ya estaban cargados", self.output.getvalue())

    def test_missing_squad_players_are_added_without_touching_the_scores(self):
        system = FakeSystem(**{**COMPLETE, "my_team_players": False})
        self.run_seed(system)
        self.assertEqual(system.published, ["players"])
        self.assertEqual((system.scores, system.deleted), (10, 0))

    def test_service_down_fails_and_names_it(self):
        system = FakeSystem(down={"my_team_api"})
        with self.assertRaises(SystemExit) as caught:
            self.run_seed(system)
        self.assertIn("my_team_api no guardó los jugadores", str(caught.exception))
        self.assertNotIn("statistics", system.published)

        system.down.clear()
        self.run_seed(system)
        self.assertEqual(system.scores, 10)

    def test_running_calculation_is_awaited_and_not_published_again(self):
        system = FakeSystem(**{**COMPLETE, "scores": 4})
        system.on_sleep = lambda: setattr(system, "scores", min(system.scores + 1, 10))
        self.run_seed(system)
        self.assertEqual((system.published, system.scores, system.deleted), ([], 10, 0))

    def test_messages_still_waiting_are_not_published_again(self):
        system = FakeSystem(**{**COMPLETE, "scores": 0, "waiting": 5})
        with self.assertRaises(SystemExit) as caught:
            self.run_seed(system)
        self.assertIn("rules_api", str(caught.exception))
        self.assertEqual((system.published, system.deleted), ([], 0))

    def test_lost_calculation_starts_again_from_zero(self):
        system = FakeSystem(**{**COMPLETE, "scores": 4})
        self.run_seed(system)
        self.assertEqual((system.published, system.scores, system.deleted), (["statistics"], 10, 1))

    def test_real_data_is_not_mixed(self):
        system = FakeSystem(other_matches=True)
        self.run_seed(system)
        self.assertEqual(system.published, [])

    def test_recalculate(self):
        system = FakeSystem(**COMPLETE)
        self.run_seed(system, "--recalcular")
        self.assertEqual((system.published, system.scores, system.deleted), (["statistics"], 10, 1))
        self.assertRaises(SystemExit, self.run_seed, FakeSystem(), "--recalcular")


class SampleDataTest(unittest.TestCase):
    def test_reads_the_files(self):
        data = seed_dummy.SampleData({"onceo": Mock(), "my_onceo": Mock(), "rules_onceo": Mock()})
        self.assertEqual(len(data.team_ids), 28)
        self.assertEqual(len(data.fixture_ids), 204)
        self.assertEqual(len(data.statistics_ids), 111)
        self.assertEqual(data.expected_scores, 5071)


class PublishTest(unittest.TestCase):
    def test_messages_survive_a_restart(self):
        with patch.object(rabbitmq, "get_rabbitmq_connection") as connection:
            rabbitmq.publish_to_rabbitmq([{"id": 1}], "exchange", "key")
        publish = connection.return_value.channel.return_value.basic_publish
        self.assertEqual(publish.call_args.kwargs["properties"].delivery_mode, 2)


if __name__ == "__main__":
    unittest.main()
