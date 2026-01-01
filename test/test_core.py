import pytest
from app.core.embeddings import EmbeddingService
from app.core.storage import InMemoryDocumentStore
from app.core.workflow import RagWorkflow
from app.core.exceptions import EmbeddingError

# TEST 1: EMBEDDING SERVICE
def test_embedding_deterministic():
    """Memastikan teks yang sama menghasilkan vektor yang sama."""
    service = EmbeddingService(vector_size=10)
    vec1 = service.embed("hello")
    vec2 = service.embed("hello")
    assert vec1 == vec2

def test_embedding_validation():
    """Memastikan input kosong ditolak (Security Check)."""
    service = EmbeddingService()
    with pytest.raises(EmbeddingError):
        service.embed("") # Input kosong harus error
    
    with pytest.raises(EmbeddingError):
        service.embed("   ") # Input spasi doang harus error

# TEST 2: STORAGE (MATH CHECK)
def test_cosine_similarity_logic():
    """Memastikan rumus matematika vector search benar."""
    store = InMemoryDocumentStore()
    
    # Vektor A dan B identik (Sudut 0 derajat) -> Similarity harus 1.0
    vec_a = [1.0, 0.0]
    vec_b = [1.0, 0.0]
    score = store._cosine_similarity(vec_a, vec_b)
    assert score == 1.0

    # Vektor A dan B berlawanan (Orthogonal 90 derajat) -> Similarity harus 0.0
    vec_c = [0.0, 1.0]
    score_ortho = store._cosine_similarity(vec_a, vec_c)
    assert score_ortho == 0.0

def test_in_memory_search():
    """Integrasi: Simpan dokumen dan cari balik."""
    store = InMemoryDocumentStore()
    
    # Doc 1: "Apple" (Anggap vektornya [1, 0])
    store.add_document("Apple", [1.0, 0.0])
    
    # Doc 2: "Banana" (Anggap vektornya [0, 1])
    store.add_document("Banana", [0.0, 1.0])
    
    # Cari yang mirip "Apple" ([1, 0])
    results = store.search(query_vector=[1.0, 0.0], limit=1)
    
    assert len(results) == 1
    assert results[0] == "Apple" # Harus ketemu Apple, bukan Banana

# TEST 3: WORKFLOW (End-to-End)
def test_rag_workflow_run():
    """Memastikan otak aplikasi bisa jalan dari awal sampai akhir."""
    # Setup manual (Dependency Injection)
    embedder = EmbeddingService(vector_size=5)
    store = InMemoryDocumentStore()
    
    # Isi data dulu
    vector = embedder.embed("Python is great")
    store.add_document("Python is great", vector)
    
    # Jalanin workflow
    workflow = RagWorkflow(embedder, store)
    result = workflow.run("Python")
    
    assert result["question"] == "Python"
    assert "Python is great" in result["context_used"][0]
    assert "latency_sec" in result