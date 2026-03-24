import os
import faiss
import numpy as np
from django.conf import settings
from api.models import DocumentChunk
from services.embedding_service import embedding_service

class VectorStore:
    def __init__(self):
        self.index_path = settings.VECTOR_DB_PATH
        # The all-MiniLM-L6-v2 model outputs 384-dimensional embeddings
        self.dimension = 384
        self._load_or_create_index()
        
    def _load_or_create_index(self):
        if os.path.exists(self.index_path):
            self.index = faiss.read_index(self.index_path)
        else:
            # IndexFlatL2 for inner product / L2 distance
            base_index = faiss.IndexFlatL2(self.dimension)
            # Need an IDMap to store custom IDs (which will map to our DB faiss_id)
            self.index = faiss.IndexIDMap(base_index)
            self._save_index()
            
    def _save_index(self):
        faiss.write_index(self.index, self.index_path)
        
    def add_chunks(self, document_id: str, chunks: list[str]):
        if not chunks:
            return
            
        embeddings = embedding_service.get_embeddings(chunks)
        
        # Save to SQLite and get sequential integer IDs
        ids = []
        for chunk in chunks:
            doc_chunk = DocumentChunk.objects.create(document_id=document_id, text=chunk)
            ids.append(doc_chunk.faiss_id)
            
        # Add to FAISS index
        ids_array = np.array(ids, dtype=np.int64)
        self.index.add_with_ids(embeddings, ids_array)
        self._save_index()
        
    def search(self, query: str, top_k: int = 10):
        # Allow searching even if index is empty
        if self.index.ntotal == 0:
            return []
            
        embedding = embedding_service.get_embedding(query)
        # Reshape to 2D array for FAISS
        embedding = np.array([embedding])
        
        distances, indices = self.index.search(embedding, top_k)
        
        results = []
        for i, faiss_id in enumerate(indices[0]):
            if faiss_id == -1: # FAISS returns -1 if not enough results
                continue
                
            try:
                doc_chunk = DocumentChunk.objects.get(faiss_id=faiss_id)
                # Convert L2 distance to a similarity score between 0 and 1
                # Lower L2 distance means higher similarity.
                # Just a simple heuristic for score:
                score = 1.0 / (1.0 + float(distances[0][i]))
                
                results.append({
                    "documentId": doc_chunk.document_id,
                    "text": doc_chunk.text,
                    "score": round(score, 4)
                })
            except DocumentChunk.DoesNotExist:
                pass
                
        return results
        
    def delete_document(self, document_id: str):
        # Get all chunk IDs for this document
        chunks = DocumentChunk.objects.filter(document_id=document_id)
        if not chunks.exists():
            return
            
        ids_to_remove = [chunk.faiss_id for chunk in chunks]
        
        # Remove from local database
        chunks.delete()
        
        # Remove from FAISS index
        ids_array = np.array(ids_to_remove, dtype=np.int64)
        self.index.remove_ids(ids_array)
        self._save_index()

vector_store = VectorStore()
