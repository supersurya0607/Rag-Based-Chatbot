from typing import List
from sentence_transformers import SentenceTransformer
from backend.config import settings

class EmbeddingService:
    _instance = None
    _model = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(EmbeddingService, cls).__new__(cls)
        return cls._instance

    @property
    def model(self) -> SentenceTransformer:
        if self._model is None:
            model_name = settings.EMBEDDING_MODEL_NAME
            # Lazy loading model
            self._model = SentenceTransformer(model_name)
        return self._model

    def embed_texts(self, texts: List[str], is_query: bool = False) -> List[List[float]]:
        """
        Embeds a list of text strings into dense vector representations.
        Applies e5 instruction formatting if using an e5 model.
        """
        model_name = settings.EMBEDDING_MODEL_NAME.lower()
        processed_texts = []
        for text in texts:
            if "e5" in model_name:
                prefix = "query: " if is_query else "passage: "
                processed_texts.append(f"{prefix}{text}")
            else:
                processed_texts.append(text)

        embeddings = self.model.encode(
            processed_texts,
            batch_size=64,
            normalize_embeddings=True,
            show_progress_bar=False
        )
        return embeddings.tolist()

    def embed_query(self, query: str) -> List[float]:
        return self.embed_texts([query], is_query=True)[0]
