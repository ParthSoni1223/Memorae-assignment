import json
import pandas as pd
from typing import List, Optional

class MemoraeProcessor:
    """
    Pure Data Processor. 
    Loads the raw event stream and performs basic normalization.
    No manual labels or heuristics here to stay strictly compliant with constraints.
    """
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.raw_events = self._load_data()
        self.df = self._initial_process()

    def _load_data(self):
        with open(self.file_path, 'r') as f:
            return json.load(f)

    def _initial_process(self):
        df = pd.DataFrame(self.raw_events)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        return df

    def get_as_dataframe(self):
        return self.df
