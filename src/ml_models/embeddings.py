"""
Create embeddings (numerical vectors) from text.
Used for semantic search and similarity.
"""

import numpy as np
from typing import List, Tuple
import logging
from sentence_transformers import SentenceTransformer
import torch

logger = logging.getLogger(__name__)

class EmbeddingModel:
    """
    Generate embeddings for insurance claim text.
    Uses Sentence-BERT: fine-tuned for semantic similarity.
    """
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize embedding model.
        
        Args:
            model_name (str): Hugging Face model identifier
                - "all-MiniLM-L6-v2": Fast, 384-dim (recommended)
                - "all-mpnet-base-v2": Slower, 768-dim (better quality)
                - "all-roberta-large-v1": Slowest, 1024-dim (best quality)
        """
        self.model_name = model_name
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
        print(f"Loading embedding model: {model_name}")
        print(f"Using device: {self.device}")
        
        # Load pre-trained model
        self.model = SentenceTransformer(model_name, device=self.device)
        
        # Get embedding dimension
        self.embedding_dim = self.model.get_sentence_embedding_dimension()
        
        logger.info(f"Loaded {model_name} with {self.embedding_dim} dimensions")
    
    def embed_text(self, text: str) -> np.ndarray:
        """
        Convert single text to embedding.
        
        Args:
            text (str): Text to embed
        
        Returns:
            np.ndarray: Embedding vector (shape: embedding_dim)
        
        Why numpy array?
        - Standard format for vector databases
        - Easy to calculate distances
        - Compatible with ML libraries
        """
        # Sentence transformer returns list, get first element
        embedding = self.model.encode(text, convert_to_numpy=True)
        return embedding
    
    def embed_texts(self, texts: List[str], batch_size: int = 32) -> np.ndarray:
        """
        Convert multiple texts to embeddings.
        Efficient batch processing.
        
        Args:
            texts (List[str]): List of texts to embed
            batch_size (int): Process texts in batches (faster)
        
        Returns:
            np.ndarray: Embeddings (shape: len(texts) x embedding_dim)
        
        Why batch processing?
        - GPU can process multiple texts simultaneously
        - Much faster than one-by-one
        - Still fits in memory
        """
        print(f"Creating embeddings for {len(texts)} texts (batch size: {batch_size})...")
        
        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            convert_to_numpy=True,
            show_progress_bar=True
        )
        
        logger.info(f"Created {len(embeddings)} embeddings")
        return embeddings
    
    def calculate_similarity(
        self, 
        text1: str, 
        text2: str
    ) -> float:
        """
        Calculate semantic similarity between two texts.
        Higher = more similar (0 to 1)
        
        Args:
            text1 (str): First text
            text2 (str): Second text
        
        Returns:
            float: Similarity score (0-1)
        
        Example:
        text1 = "motor vehicle accident"
        text2 = "car crash"
        similarity = 0.89 (Very similar!)
        
        text3 = "what's the weather?"
        similarity = 0.12 (Very different)
        """
        # Get embeddings
        embedding1 = self.embed_text(text1)
        embedding2 = self.embed_text(text2)
        
        # Cosine similarity (dot product of normalized vectors)
        similarity = np.dot(embedding1, embedding2)
        
        return float(similarity)
    
    def find_similar_texts(
        self,
        query: str,
        candidates: List[str],
        top_k: int = 5
    ) -> List[Tuple[str, float]]:
        """
        Find most similar texts from candidates.
        
        Args:
            query (str): Query text to match
            candidates (List[str]): List of candidate texts
            top_k (int): Return top K results
        
        Returns:
            List[Tuple[str, float]]: List of (text, similarity_score)
        
        Real example:
        query = "Was there fraud in this claim?"
        candidates = ["Full claim document 1", "Full claim document 2", ...]
        Returns: Top 5 documents most relevant to the query
        """
        # Get query embedding
        query_embedding = self.embed_text(query)
        
        # Get candidate embeddings
        candidate_embeddings = self.embed_texts(candidates)
        
        # Calculate similarities (dot product)
        similarities = np.dot(candidate_embeddings, query_embedding)
        
        # Get top K indices
        top_indices = np.argsort(similarities)[-top_k:][::-1]
        
        # Return results with scores
        results = [
            (candidates[i], float(similarities[i])) 
            for i in top_indices
        ]
        
        return results

# Test the embedding model
if __name__ == "__main__":
    # Initialize
    embedder = EmbeddingModel()
    
    # Test 1: Single text
    print("\nTest 1: Embed single text")
    text = "Claimant was in a motor vehicle accident on the M25"
    embedding = embedder.embed_text(text)
    print(f"Embedding shape: {embedding.shape}")
    print(f"First 10 values: {embedding[:10]}")
    
    # Test 2: Similarity
    print("\nTest 2: Calculate similarity")
    text1 = "motor accident on highway"
    text2 = "vehicle collision on motorway"
    text3 = "what is the weather today"
    
    sim12 = embedder.calculate_similarity(text1, text2)
    sim13 = embedder.calculate_similarity(text1, text3)
    
    print(f"Similarity '{text1}' vs '{text2}': {sim12:.3f}")
    print(f"Similarity '{text1}' vs '{text3}': {sim13:.3f}")
    
    # Test 3: Find similar documents
    print("\nTest 3: Find similar documents")
    query = "Was there fraudulent activity?"
    documents = [
        "Medical report shows no injuries but claimant claims £25,000",
        "Police report: minimal damage to vehicles",
        "Weather was clear, good visibility",
        "Claimant had 3 previous claims in 12 months",
    ]
    
    results = embedder.find_similar_texts(query, documents, top_k=2)
    for doc, score in results:
        print(f"  {score:.3f} - {doc[:50]}...")