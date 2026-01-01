import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException

from app.config import Settings, settings
from app.models import QuestionRequest, QuestionResponse, DocumentRequest, DocumentResponse
from app.core.embeddings import EmbeddingService
from app.core.storage import BaseDocumentStore, get_document_store
from app.core.workflow import RagWorkflow
from app.core.exceptions import EmbeddingError, StorageError

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("api")

# DEPENDENCIES
def get_settings() -> Settings:
    return settings

def get_embedding_service() -> EmbeddingService:
    return EmbeddingService(vector_size=settings.VECTOR_SIZE)

def get_store(settings: Settings = Depends(get_settings)) -> BaseDocumentStore:
    return get_document_store(settings)

def get_workflow(
    embedder: EmbeddingService = Depends(get_embedding_service),
    store: BaseDocumentStore = Depends(get_store)
) -> RagWorkflow:
    return RagWorkflow(embedder=embedder, store=store)

# LIFECYCLE
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("🚀 Starting Learning RAG Demo (Ultimate Version)...")
    yield
    logger.info("🛑 Shutting down...")

app = FastAPI(title=settings.APP_TITLE, version="3.0.0", lifespan=lifespan)

# ENDPOINTS
@app.post("/ask", response_model=QuestionResponse)
async def ask_question(req: QuestionRequest, workflow: RagWorkflow = Depends(get_workflow)):
    try:
        return workflow.run(req.question)
    except EmbeddingError as e:
        raise HTTPException(status_code=400, detail=str(e)) # Bad Request (Input User salah)
    except StorageError as e:
        raise HTTPException(status_code=503, detail="Database sedang sibuk") # Service Unavailable
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")

@app.post("/add", response_model=DocumentResponse)
async def add_document(
    req: DocumentRequest,
    embedder: EmbeddingService = Depends(get_embedding_service),
    store: BaseDocumentStore = Depends(get_store)
):
    try:
        vector = embedder.embed(req.text)
        doc_id = store.add_document(text=req.text, vector=vector)
        return {"id": doc_id, "status": "added"}
    except EmbeddingError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except StorageError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        logger.error(f"Add error: {e}")
        raise HTTPException(status_code=500, detail="Gagal menyimpan dokumen")

@app.get("/status")
def status(store: BaseDocumentStore = Depends(get_store)):
    return {
        "app_status": "running",
        "storage_info": store.get_stats()
    }