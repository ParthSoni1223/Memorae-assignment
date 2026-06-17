from typing import Optional, List, Dict
from pydantic import BaseModel, Field

class Reasoning(BaseModel):
    events_used: str = Field(description="List or summary of the specific events or clusters used to derive the answer.")
    why_matters: str = Field(description="Explanation of why these specific events were significant for this query.")
    ignored_info: str = Field(description="Explanation of which information was ignored or treated as low priority (e.g., social noise).")
    resolution_logic: str = Field(description="How contradictions, stale facts, or multiple updates were resolved (e.g., chronological priority).")
    uncertainty: str = Field(description="Description of any remaining gaps or uncertainties in the context.")

class AssistantResponse(BaseModel):
    answer: str = Field(description="The grounded, specific, and time-aware answer to the user query.")
    reasoning: Reasoning = Field(description="Structured reasoning explaining the assistant's decision-making process.")
