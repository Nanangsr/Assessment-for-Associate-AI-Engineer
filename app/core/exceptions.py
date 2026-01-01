class BaseRagError(Exception):
    """Base class untuk semua error di aplikasi RAG ini."""
    pass

class EmbeddingError(BaseRagError):
    """Error saat proses embedding gagal atau input tidak valid."""
    pass

class StorageError(BaseRagError):
    """Error saat operasi database (simpan/cari) gagal."""
    pass