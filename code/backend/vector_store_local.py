import os
from typing import List
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document
import chromadb
from chromadb.config import Settings
import shutil

# Persist directory for ChromaDB
PERSIST_DIRECTORY = os.path.join(os.getcwd(), "data", "chroma_db")

# CACHE: Store embeddings and vector store globally to prevent re-initialization
_EMBEDDINGS_CACHE = None
_VECTOR_STORE_CACHE = None

def get_embeddings():
    """
    Get or create cached embeddings instance.
    This prevents re-loading the model on every request (HUGE speed boost).
    """
    global _EMBEDDINGS_CACHE
    if _EMBEDDINGS_CACHE is None:
        print("🔄 Initializing embeddings model (first time only)...")
        _EMBEDDINGS_CACHE = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )
        print("✅ Embeddings model ready!")
    return _EMBEDDINGS_CACHE

def get_vector_store():
    """
    Initializes and returns the Chroma vector store with FREE local embeddings.
    Uses sentence-transformers/all-MiniLM-L6-v2 (free, 384 dimensions).
    CACHED: Returns same instance on repeated calls.
    """
    global _VECTOR_STORE_CACHE
    
    # Return cached instance if available
    if _VECTOR_STORE_CACHE is not None:
        return _VECTOR_STORE_CACHE
    
    print("🔄 Initializing vector store (first time only)...")
    
    # Create directory if it doesn't exist (exist_ok prevents crash if it does)
    os.makedirs(PERSIST_DIRECTORY, exist_ok=True)
    
    # Use cached embeddings
    embeddings = get_embeddings()
    
    try:
        # Use PersistentClient for better Python 3.13 compatibility
        client = chromadb.PersistentClient(
            path=PERSIST_DIRECTORY,
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        vector_store = Chroma(
            client=client,
            embedding_function=embeddings,
            collection_name="hr_policy_documents"
        )
        
        # Cache it!
        _VECTOR_STORE_CACHE = vector_store
        print("✅ Vector store ready!")
        return vector_store
        
    except Exception as e:
        # If ChromaDB fails, try to reset it
        print(f"ChromaDB error: {e}")
        print("Attempting to reset ChromaDB...")
        if os.path.exists(PERSIST_DIRECTORY):
            shutil.rmtree(PERSIST_DIRECTORY)
            os.makedirs(PERSIST_DIRECTORY)
        
        # Try again with fresh database
        client = chromadb.PersistentClient(
            path=PERSIST_DIRECTORY,
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        vector_store = Chroma(
            client=client,
            embedding_function=embeddings,
            collection_name="hr_policy_documents"
        )
        
        # Cache it!
        _VECTOR_STORE_CACHE = vector_store
        print("✅ Vector store ready (after reset)!")
        return vector_store

def add_documents_to_store(documents: List[Document]):
    """
    Adds a list of documents to the vector store.
    """
    vector_store = get_vector_store()
    vector_store.add_documents(documents)
    # persist() is deprecated, the client auto-persists

def query_vector_store(query: str, k: int = 5) -> List[Document]:
    """
    Queries the vector store for relevant documents.
    """
    vector_store = get_vector_store()
    results = vector_store.similarity_search(query, k=k)
    return results

def delete_document_by_source(source_path: str):
    """
    Deletes all chunks associated with a specific source file.
    """
    vector_store = get_vector_store()
    
    # ChromaDB allows deleting by where clause on metadata
    # We need to access the underlying collection
    try:
        # Get the collection from the Chroma object
        collection = vector_store._collection
        
        # Delete where metadata 'source' matches the path
        collection.delete(where={"source": source_path})
        print(f"✅ Deleted document from vector store: {source_path}")
        return True
    except Exception as e:
        print(f"❌ Error deleting document: {e}")
        return False
