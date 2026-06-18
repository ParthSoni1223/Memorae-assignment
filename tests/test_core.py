import unittest
import pandas as pd
from data_processor import MemoraeProcessor
from retriever import MemoraeRetriever

class TestMemoraeCore(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.processor = MemoraeProcessor("memorae_mock_events.json")
        cls.df = cls.processor.get_as_dataframe()
        cls.scenario_time = "Monday, 2026-04-13T03:00:00Z"
        cls.retriever = MemoraeRetriever(cls.df, cls.scenario_time)

    def test_data_loading(self):
        """Regression: Ensure all 200 events are loaded and parsed."""
        self.assertEqual(len(self.df), 200)
        self.assertTrue(pd.api.types.is_datetime64_any_dtype(self.df['timestamp']))

    def test_scenario_filtering(self):
        """Regression: Ensure no future events leak into the retriever."""
        # The filter is applied at the UTC level
        max_ts = self.retriever.df['timestamp'].max()
        scenario_ts = self.retriever.scenario_time
        self.assertLessEqual(max_ts, scenario_ts, "Future events leaked into the retriever context!")

    def test_retrieval_structure(self):
        """Regression: Ensure candidates have required fields for the agent."""
        candidates = self.retriever.retrieve_candidates("test query", plan={}, k=100)
        self.assertGreater(len(candidates), 0)
        for c in candidates:
            self.assertIn('timestamp', c)
            self.assertIn('content', c)
            self.assertIn('source', c)

if __name__ == "__main__":
    unittest.main()
