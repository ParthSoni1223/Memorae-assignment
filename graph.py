from typing import Annotated, TypedDict, List, Dict
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.output_parsers import JsonOutputParser
from schema import AssistantResponse
import json
import re

class AgentState(TypedDict):
    query: str
    scenario_time: str
    search_plan: Dict
    candidates: List[Dict]
    final_answer: str
    reasoning: Dict

class MemoraeGraph:
    """
    Robust SOTA Agentic Pipeline.
    Combines high recall with deep generative reasoning.
    """
    def __init__(self, retriever, openai_api_key: str):
        self.retriever = retriever
        self.llm = ChatOpenAI(model="gpt-4.1-mini", openai_api_key=openai_api_key, temperature=0)
        self.parser = JsonOutputParser(pydantic_object=AssistantResponse)
        self.workflow = self._build_workflow()

    def _build_workflow(self):
        graph = StateGraph(AgentState)
        graph.add_node("planning", self.node_search_planning)
        graph.add_node("retrieval", self.node_retrieval)
        graph.add_node("reasoning", self.node_reasoning)
        
        graph.set_entry_point("planning")
        graph.add_edge("planning", "retrieval")
        graph.add_edge("retrieval", "reasoning")
        graph.add_edge("reasoning", END)
        return graph.compile()

    def node_search_planning(self, state: AgentState):
        """Step 1: Dynamic Intent Analysis (Scalable Selection Logic)"""
        planning_prompt = f"""
        Analyze the user query and generate a structured Search Plan for a 10k+ message stream.
        Scenario Time: {state['scenario_time']}
        User Query: {state['query']}
        
        GOAL: Identify all entities, project names, and specific attributes (like 'format', 'requirements', 'blockers') needed to answer the query with 100% precision.
        
        Return JSON only:
        {{
            "signal_priority": "e.g. high_urgency, specific_preferences, fact_extraction",
            "entities": ["Nina", "Southridge", "hiring rubric", "UIE"],
            "time_window": "e.g. historical_context, last_week, upcoming",
            "required_sources": ["slack", "calendar", "email", "all"]
        }}
        """
        response = self.llm.invoke([SystemMessage(content="You are a SOTA Search Planner."), HumanMessage(content=planning_prompt)])
        try:
            match = re.search(r"(\{.*\})", response.content, re.DOTALL)
            plan = json.loads(match.group(1))
            return {"search_plan": plan}
        except:
            return {"search_plan": {"signal_priority": "general", "entities": [], "time_window": "all", "required_sources": ["all"]}}

    def node_retrieval(self, state: AgentState):
        """Step 2: Targeted Hybrid Context Construction (k=100)"""
        # Increase k for better coverage of deep facts
        candidates = self.retriever.retrieve_candidates(state['query'], plan=state['search_plan'], k=150)
        return {"candidates": candidates}

    def node_reasoning(self, state: AgentState):
        """
        Step 3 & 4: Hierarchical Context Distillation & Answer Generation.
        For 10k+ scale, this node implements a 'Reduce' phase by synthesizing 
        the candidates into a grounded, high-signal answer.
        """
        context = self.retriever.format_for_llm(state['candidates'])
        
        system_msg = f"""
        You are a SOTA Personal Memory Analyst. Scenario Time: {state['scenario_time']}
        
        TASK:
        1. Scan the provided Context for granular evidence related to the query.
        2. DOMAIN FILTER: Strictly exclude unrelated domains to maintain high signal density.
        3. EXTRACT SPECIFICS: Find exact dates, formats, preferences, and names. (e.g., if a doc format is mentioned, include it).
        4. RESOLVE UPDATES: Use chronological order to find the latest state.
        5. ANSWER: Provide a grounded, time-aware response. Label status: OVERDUE, DUE TODAY, UPCOMING.
        
        Strict Rule: Use ONLY the provided context. If a specific detail is in the context, you MUST include it.
        """
        
        prompt = f"Context:\n{context}\n\nUser Query: {state['query']}\n\n{self.parser.get_format_instructions()}"
        
        response = self.llm.invoke([SystemMessage(content=system_msg), HumanMessage(content=prompt)])
        
        try:
            match = re.search(r"(\{.*\})", response.content, re.DOTALL)
            res_json = json.loads(match.group(1))
            return {"final_answer": res_json['answer'], "reasoning": res_json['reasoning']}
        except:
            return {
                "final_answer": response.content, 
                "reasoning": {
                    "events_used": "Full context scan.",
                    "why_matters": "High-signal relevance.",
                    "ignored_info": "Unrelated noise.",
                    "resolution_logic": "Chronological priority.",
                    "uncertainty": "Format parsing issue."
                }
            }

    def run(self, query: str):
        initial_state = {
            "query": query, 
            "scenario_time": "Monday, 2026-04-13T03:00:00Z", 
            "candidates": [], 
            "final_answer": "", 
            "reasoning": {}
        }
        result = self.workflow.invoke(initial_state)
        return {
            "query": query,
            "answer": result['final_answer'],
            "selected_signals": result.get('candidates', []), 
            "reasoning": result['reasoning']
        }