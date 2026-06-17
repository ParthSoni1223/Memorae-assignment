import pandas as pd
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from typing import List, Dict
import os
import re

class MemoraeRetriever:
    """
    Production-Grade Hybrid Search Engine.
    Scales to 10k+ messages via Semantic Vector Search and Temporal Metadata.
    """
    def __init__(self, events_df: pd.DataFrame, scenario_time_str: str = "Monday, 2026-04-13T03:00:00Z"):
        clean_time = scenario_time_str.split(", ")[-1] if ", " in scenario_time_str else scenario_time_str
        self.scenario_time = pd.Timestamp(clean_time, tz='UTC')
        self.df = events_df[events_df['timestamp'] <= self.scenario_time].copy()
        
        self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        self.vector_store = self._build_vector_store()

    def _build_vector_store(self):
        texts = self.df['content'].tolist()
        metadatas = self.df[['timestamp', 'source']].astype(str).to_dict('records')
        return Chroma.from_texts(
            texts=texts,
            metadatas=metadatas,
            embedding=self.embeddings,
            collection_name="memorae_v_robust"
        )

    def retrieve_candidates(self, query: str, plan: Dict, k: int = 100):
        """
        STAGE 1: Scalable Recall with Dynamic Intent.
        Uses the Search Plan to filter 10k+ messages into the 'Right Context'.
        """
        # 1. Dynamic Domain Filter (Scales O(log N) with Metadata)
        where_filter = None
        priority = plan.get('signal_priority', '').lower()
        
        # Mapping high-level signal priority to source groups
        if "personal" in priority or "family" in priority:
            where_filter = {"source": {"$nin": ["slack", "email_work", "jira"]}}
        elif "project" in priority or "work" in priority:
            where_filter = {"source": {"$in": ["slack", "email_work", "jira", "calendar"]}}

        # 2. Semantic Search (Targeted Recall)
        semantic_docs = self.vector_store.similarity_search(
            query, 
            k=k - 30,
            filter=where_filter
        )
        
        # 3. Path 2: Entity-Boosted Recall (Keyword path)
        # For production (10k+), we'd use Whoosh or Elasticsearch here.
        entities = plan.get('entities', [])
        entity_matches = []
        if entities:
            # Simple simulation of a keyword index lookup
            entity_pattern = "|".join([re.escape(e) for e in entities])
            entity_df = self.df[self.df['content'].str.contains(entity_pattern, case=False, na=False)].tail(10)
            for _, row in entity_df.iterrows():
                entity_matches.append({"timestamp": str(row['timestamp']), "source": row['source'], "content": row['content']})

        # 4. Path 3: Temporal Recency (The 'Current' safety buffer)
        recent_df = self.df.sort_values(by='timestamp', ascending=False).head(20)
        
        candidates = []
        for d in semantic_docs:
            candidates.append({"timestamp": d.metadata['timestamp'], "source": d.metadata['source'], "content": d.page_content})
        
        candidates.extend(entity_matches)
        
        for _, row in recent_df.iterrows():
            candidates.append({"timestamp": str(row['timestamp']), "source": row['source'], "content": row['content']})

        # 5. Final Deduplication and Sorting
        unique = {c['content']: c for c in candidates}
        sorted_candidates = sorted(list(unique.values()), key=lambda x: x['timestamp'])
        return sorted_candidates

    def format_for_llm(self, signals: List[Dict]):
        return "\n---\n".join([f"[{s['timestamp']}] ({s['source']}): {s['content']}" for s in signals])
