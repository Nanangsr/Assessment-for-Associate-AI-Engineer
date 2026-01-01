import logging
import time
from typing import TypedDict, List, Dict, Any

from langgraph.graph import StateGraph, END

from app.core.embeddings import EmbeddingService
from app.core.storage import BaseDocumentStore 

logger = logging.getLogger(__name__)

class RagState(TypedDict):
    question: str
    context: List[str]
    answer: str

class RagWorkflow:
    """
    Mengelola logika Retrieval-Augmented Generation (RAG).
    
    Principles:
    1. Dependency Injection: Embedder & Store disuntikkan dari luar.
    2. Separation of Concerns: Workflow hanya mengatur alur, bukan koneksi DB.
    """
    
    def __init__(self, embedder: EmbeddingService, store: BaseDocumentStore):
        self.embedder = embedder
        self.store = store
        self.app = self._build_graph()
    
    def _retrieve(self, state: RagState) -> Dict[str, List[str]]:
        """Node 1: Mencari dokumen relevan."""
        query = state["question"]
        logger.info(f"Retrieving context for: {query}")
        
        # 1. Generate Vector
        query_vector = self.embedder.embed(query)
        
        # 2. Search di Store
        results = self.store.search(query_vector=query_vector, query_text=query)
        
        return {"context": results}
    
    def _answer(self, state: RagState) -> Dict[str, str]:
        """Node 2: Menjawab pertanyaan berdasarkan konteks."""
        context = state.get("context", [])
        
        # Logika "Dummy LLM" sesuai kode asli
        if context:
            snippet = context[0][:100]
            answer = f"I found this: '{snippet}...'"
        else:
            answer = "Sorry, I don't know."
        
        logger.info("Answer generated")
        return {"answer": answer}
    
    def _build_graph(self):
        """Merakit LangGraph."""
        workflow = StateGraph(RagState)
        
        workflow.add_node("retrieve", self._retrieve)
        workflow.add_node("answer", self._answer)
        
        workflow.set_entry_point("retrieve")
        workflow.add_edge("retrieve", "answer")
        workflow.add_edge("answer", END)
        
        return workflow.compile()

    def run(self, question: str) -> Dict[str, Any]:
        """
        Public Method untuk menjalankan workflow.
        Mengembalikan dict lengkap dengan metrik latency.
        """
        start_time = time.time()
        
        try:
            inputs = {"question": question}
            result = self.app.invoke(inputs)
            
            latency = round(time.time() - start_time, 3)
            
            return {
                "question": question,
                "answer": result["answer"],
                "context_used": result.get("context", []),
                "latency_sec": latency
            }
        except Exception as e:
            logger.error(f"Workflow failed: {e}")
            raise e