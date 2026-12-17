import tempfile
import unittest
import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import app as webapp
from db import repository
from services.analytics import prepare
from services.pipeline import stream_csv


class PipelineTests(unittest.TestCase):
    def test_blank_cells_survive(self):
        path = Path(tempfile.mktemp(suffix=".csv"))
        path.write_text("observation_date,cpi,fedfunds,sp500\n2025-10-01,,4.09,6000\n")
        self.assertEqual(list(stream_csv(path)), [("2025-10-01", None, 4.09, 6000.0)])
        path.unlink()

    def test_analytics_preserves_gaps(self):
        frame = prepare([{"observation_date":"2025-09-01","cpi":100,"fedfunds":4},
                         {"observation_date":"2025-10-01","cpi":None,"fedfunds":3.9},
                         {"observation_date":"2025-11-01","cpi":102,"fedfunds":3.8}])
        self.assertTrue(frame.loc[1:, "cpi_mom_pct"].isna().all())
        self.assertAlmostEqual(frame.loc[1, "fedfunds_mom"], -.1)


class RepositoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "test.db"
        repository.init_db(self.db)

    def tearDown(self):
        self.tmp.cleanup()

    def test_starter_notes_seed_once(self):
        repository.seed_notes(self.db)
        repository.seed_notes(self.db)
        notes = repository.get_notes(self.db)
        self.assertEqual(len(notes), 4)
        self.assertEqual({note["category"] for note in notes},
                         {"Stocks", "Policy", "General Observations"})

    def test_insert_ignore_and_parameterized_notes(self):
        rows = [("2025-01-01", 100, 4, 5000), ("2025-01-01", 200, 5, 6000)]
        repository.save_rates(rows, self.db)
        self.assertEqual(repository.get_rates(path=self.db)[0]["cpi"], 100)
        repository.add_note("2025-01-01", "General", "it's a note", self.db)
        self.assertEqual(repository.get_notes(self.db)[0]["text"], "it's a note")


class RouteTests(unittest.TestCase):
    def setUp(self):
        webapp.app.config.update(TESTING=True)
        self.client = webapp.app.test_client()

    @patch.object(webapp, "init_db")
    @patch.object(webapp, "seed_notes")
    @patch.object(webapp, "save_rates")
    @patch.object(webapp, "get_rates", return_value=[])
    def test_bad_api_date(self, rates, save, notes, init):
        response = self.client.get("/api/v1/rates?start=nope")
        self.assertEqual(response.status_code, 400)

    @patch.object(webapp, "init_db")
    @patch.object(webapp, "seed_notes")
    @patch.object(webapp, "save_rates")
    @patch.object(webapp, "get_rates", return_value=[])
    def test_api_filter(self, rates, save, notes, init):
        response = self.client.get("/api/v1/rates?start=2025-01-01&end=2025-02-01")
        self.assertEqual(response.status_code, 200)
        rates.assert_called_with("2025-01-01", "2025-02-01")

    @patch.object(webapp, "init_db")
    @patch.object(webapp, "seed_notes")
    @patch.object(webapp, "save_rates")
    @patch.object(webapp, "get_rates", return_value=[])
    @patch.object(webapp, "add_note")
    def test_bad_note_and_valid_note(self, add, rates, save, notes, init):
        self.assertEqual(self.client.post("/notes", data={}).status_code, 400)
        response = self.client.post("/notes", data={"date":"2025-01-01",
            "category":"Stocks", "text":"market note"})
        self.assertEqual(response.status_code, 303)
        add.assert_called_once_with("2025-01-01", "Stocks", "market note")


if __name__ == "__main__":
    unittest.main()
