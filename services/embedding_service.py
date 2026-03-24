from sentence_transformers import SentenceTransformer
from django.conf import settings

class EmbeddingService:
    _instance = None
    _model = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(EmbeddingService, cls).__new__(cls)
            cls._model = SentenceTransformer(settings.EMBEDDING_MODEL)
        return cls._instance
    
    def get_embedding(self, text: str):
        """
        Returns a single embedding for the provided text.
        """
        return self._model.encode(text)
        
    def get_embeddings(self, texts: list[str]):
        """
        Returns embeddings for a list of texts.
        """
        return self._model.encode(texts)

# Singleton instance
embedding_service = EmbeddingService()
