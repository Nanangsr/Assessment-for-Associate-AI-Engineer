import uuid
import math
import logging
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct, VectorParams, Distance

from app.config import Settings
from app.core.exceptions import StorageError

logger = logging.getLogger(__name__)

#  1. THE INTERFACE
class BaseDocumentStore(ABC):
    @abstractmethod
    def add_document(self, text: str, vector: List[float]) -> str:
        pass

    @abstractmethod
    def search(self, query_vector: List[float], query_text: Optional[str] = None, limit: int = 2) -> List[str]:
        pass
    
    @abstractmethod
    def get_stats(self) -> Dict[str, Any]:
        pass

# 2. IN-MEMORY STORE (Dengan Matematika Vektor)
class InMemoryDocumentStore(BaseDocumentStore):
    def __init__(self):
        self._docs: List[Dict] = []
        logger.info("Initialized InMemoryDocumentStore")

    def _cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """
        Menghitung kemiripan dua vektor secara manual.
        Rumus: (A . B) / (||A|| * ||B||)
        """
        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        magnitude1 = math.sqrt(sum(a * a for a in vec1))
        magnitude2 = math.sqrt(sum(b * b for b in vec2))
        
        if magnitude1 == 0 or magnitude2 == 0:
            return 0.0
        return dot_product / (magnitude1 * magnitude2)

    def add_document(self, text: str, vector: List[float]) -> str:
        try:
            doc_id = str(uuid.uuid4())
            doc = {
                "id": doc_id,
                "text": text,
                "vector": vector
            }
            self._docs.append(doc)
            return doc_id
        except Exception as e:
            raise StorageError(f"Gagal menyimpan ke memory: {e}")

    def search(self, query_vector: List[float], query_text: Optional[str] = None, limit: int = 2) -> List[str]:
        if not self._docs:
            return []
            
        # Hitung skor kemiripan untuk semua dokumen
        scored_docs = []
        for doc in self._docs:
            score = self._cosine_similarity(query_vector, doc["vector"])
            scored_docs.append((score, doc["text"]))
            
        # Urutkan dari skor tertinggi (Descending)
        scored_docs.sort(key=lambda x: x[0], reverse=True)
        
        # Ambil teksnya saja sesuai limit
        return [item[1] for item in scored_docs[:limit]]

    def get_stats(self) -> Dict[str, Any]:
        return {
            "type": "In-Memory",
            "count": len(self._docs),
            "status": "Ready"
        }

# 3. QDRANT STORE (Strict IDs)
class QdrantDocumentStore(BaseDocumentStore):
    def __init__(self, settings: Settings):
        try:
            self.client = QdrantClient(settings.QDRANT_URL)
            self.collection_name = settings.QDRANT_COLLECTION
            self.client.recreate_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=settings.VECTOR_SIZE, 
                    distance=Distance.COSINE
                )
            )
        except Exception as e:
            raise StorageError(f"Qdrant connection failed: {e}")

    def add_document(self, text: str, vector: List[float]) -> str:
        try:
            doc_id = str(uuid.uuid4())
            self.client.upsert(
                collection_name=self.collection_name,
                points=[
                    PointStruct(
                        id=doc_id, 
                        vector=vector, 
                        payload={"text": text}
                    )
                ]
            )
            return doc_id
        except Exception as e:
            raise StorageError(f"Qdrant upsert failed: {e}")

    def search(self, query_vector: List[float], query_text: Optional[str] = None, limit: int = 2) -> List[str]:
        try:
            hits = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_vector,
                limit=limit
            )
            return [hit.payload["text"] for hit in hits]
        except Exception as e:
            raise StorageError(f"Qdrant search failed: {e}")

    def get_stats(self) -> Dict[str, Any]:
        try:
            info = self.client.get_collection(self.collection_name)
            return {
                "type": "Qdrant",
                "count": info.points_count,
                "status": "Connected"
            }
        except Exception as e:
            return {"type": "Qdrant", "status": "Error", "detail": str(e)}

# SINGLETON INSTANCE (Solusi Amnesia Data)
# Satu variabel global untuk menyimpan gudang memori
_memory_store_instance = InMemoryDocumentStore()

# FACTORY
def get_document_store(settings: Settings) -> BaseDocumentStore:
    """
    Factory Function dengan Singleton Pattern untuk Memory.
    """
    if settings.USE_QDRANT:
        try:
            return QdrantDocumentStore(settings)
        except StorageError as e:
            logger.warning(f"Qdrant unavailable: {e}. Fallback to SHARED Memory Store.")
            return _memory_store_instance
            
    # Default: Kembalikan instance global yang sama terus-menerus
    return _memory_store_instance