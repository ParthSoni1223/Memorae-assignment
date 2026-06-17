import unittest
import os
from graph import MemoraeGraph
from retriever import MemoraeRetriever
from data_processor import MemoraeProcessor
from dotenv import load_dotenv

class TestMemoraeIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        load_dotenv(override=True)
        cls.api_key = os.getenv("OPENAI_API_KEY")
        if not cls.api_key:
            raise unittest.SkipTest("OPENAI_API_KEY not set, skipping integration test.")
            
        cls.processor = MemoraeProcessor("memorae_mock_events.json")
        cls.retriever = MemoraeRetriever(cls.processor.get_as_dataframe())
        cls.assistant = MemoraeGraph(cls.retriever, cls.api_key)

    def test_end_to_end_response(self):
        """Regression: Verify the full pipeline produces a valid answer and reasoning."""
        query = "What should I focus on today?"
        res = self.assistant.run(query)
        
        self.assertIn('answer', res)
        self.assertIn('reasoning', res)
        self.assertGreater(len(res['answer']), 20, "Answer was too short, likely failed.")
        self.assertIn('why_selected', res['reasoning'], "Reasoning block missing details.")

if __name__ == "__main__":
    unittest.main()
