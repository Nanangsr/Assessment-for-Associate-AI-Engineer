import random
from typing import List
from app.core.exceptions import EmbeddingError

class EmbeddingService:
    """
    Service untuk mengubah teks menjadi vektor.
    Update: Menambahkan validasi input yang ketat.
    """
    
    def __init__(self, vector_size: int = 128):
        self.vector_size = vector_size

    def embed(self, text: str) -> List[float]:
        # VALIDASI INPUT (Security) 
        if not isinstance(text, str):
            raise EmbeddingError(f"Input harus string, diterima: {type(text)}")
            
        if not text.strip():
            raise EmbeddingError("Input teks tidak boleh kosong.")
            
        if len(text) > 50_000:
            # Mencegah serangan DOS dengan input raksasa
            raise EmbeddingError(f"Teks terlalu panjang ({len(text)} chars). Maksimum 50,000.")

        # LOGIC
        try:
            random.seed(abs(hash(text)) % 10000)
            return [random.random() for _ in range(self.vector_size)]
        except Exception as e:
            raise EmbeddingError(f"Gagal generate embedding: {str(e)}")