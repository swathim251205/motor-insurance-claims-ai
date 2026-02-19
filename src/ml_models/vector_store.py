"""
Vector database for storing and retrieving document embeddings.
Uses ChromaDB - open source, lightweight vector database.
"""

import chromadb
from chromadb.config import Settings
from typing import List, Dict, Tuple
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

class VectorStore:
    """
    Vector database for semantic search.
    Stores embeddings and allows fast retrieval.
    """
    
    def __init__(self, db_path: str = "./data/vector_db"):
        """
        Initialize vector database.
        
        Args:
            db_path (str): Where to store the database
        """
        self.db_path = Path(db_path)
        self.db_path.mkdir(parents=True, exist_ok=True)
        
        # Initialize ChromaDB
        settings = Settings(
            chroma_db_impl="duckdb+parquet",
            persist_directory=str(self.db_path),
            anonymized_telemetry=False
        )
        
        self.client = chromadb.Client(settings)
        
        # Create collection (like a table in database)
        try:
            self.collection = self.client.get_or_create_collection(
                name="insurance_claims",
                metadata={"hnsw:space": "cosine"}  # Cosine distance metric
            )
            logger.info("Initialized vector store")
        except Exception as e:
            logger.error(f"Error initializing vector store: {e}")
            self.collection = None
    
    def add_documents(self, documents: List[Dict]) -> bool:
        """
        Add documents to vector database.
        ChromaDB automatically creates embeddings.
        
        Args:
            documents (List[Dict]): Documents with text and metadata
                Format: [
                    {
                        "id": "doc1",
                        "text": "Document content...",
                        "metadata": {"source": "claim001", "type": "report"}
                    },
                    ...
                ]
        
        Returns:
            bool: Success status
        """
        if not self.collection:
            logger.error("Collection not initialized")
            return False
        
        try:
            # Prepare data for ChromaDB
            ids = []
            texts = []
            metadatas = []
            
            for doc in documents:
                ids.append(doc["id"])
                texts.append(doc["text"])
                metadatas.append(doc.get("metadata", {}))
            
            # Add to collection
            self.collection.add(
                ids=ids,
                documents=texts,
                metadatas=metadatas
            )
            
            logger.info(f"Added {len(documents)} documents to vector store")
            return True
        
        except Exception as e:
            logger.error(f"Error adding documents: {e}")
            return False
    
    def search(self, query: str, top_k: int = 5) -> List[Dict]:
        """
        Search for similar documents.
        
        Args:
            query (str): Search query
            top_k (int): Number of results to return
        
        Returns:
            List[Dict]: Most similar documents with scores
            Format: [
                {
                    "id": "doc1",
                    "text": "...",
                    "metadata": {...},
                    "distance": 0.15
                },
                ...
            ]
        
        Real example:
        query = "Was there medical fraud?"
        Returns top 5 documents about medical fraud from claims
        """
        if not self.collection:
            logger.error("Collection not initialized")
            return []
        
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=top_k
            )
            
            # Format results
            formatted_results = []
            for i in range(len(results["ids"][0])):
                formatted_results.append({
                    "id": results["ids"][0][i],
                    "text": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                    "distance": results["distances"][0][i] if results["distances"] else 0
                })
            
            logger.info(f"Found {len(formatted_results)} results for query")
            return formatted_results
        
        except Exception as e:
            logger.error(f"Error searching: {e}")
            return []
    
    def get_collection_stats(self) -> Dict:
        """
        Get statistics about the collection.
        
        Returns:
            Dict: Collection information
        """
        if not self.collection:
            return {"error": "Collection not initialized"}
        
        count = self.collection.count()
        
        return {
            "collection_name": self.collection.name,
            "total_documents": count,
            "metadata_schema": self.collection.metadata
        }

# Test the vector store
if __name__ == "__main__":
    # Create vector store
    store = VectorStore()
    
    # Sample documents
    documents = [
        {
            "id": "claim_001",
            "text": "Claimant reported motor vehicle accident. Police report confirms collision. Damage estimated at £3,500.",
            "metadata": {"source": "claim001", "type": "summary"}
        },
        {
            "id": "claim_002",
            "text": "Medical report indicates no injuries sustained. However, claimant claims £15,000 for injury compensation.",
            "metadata": {"source": "claim002", "type": "medical"}
        },
        {
            "id": "claim_003",
            "text": "Third party at fault in collision. Insurance covers full repair cost. Settlement agreed at £5,200.",
            "metadata": {"source": "claim003", "type": "settlement"}
        }
    ]
    
    # Add documents
    store.add_documents(documents)
    
    # Search
    query = "Medical and injury claims"
    results = store.search(query, top_k=2)
    
    print(f"\nSearch query: {query}")
    for result in results:
        print(f"\n  ID: {result['id']}")
        print(f"  Score: {result['distance']:.3f}")
        print(f"  Text: {result['text'][:80]}...")
    
    # Stats
    stats = store.get_collection_stats()
    print(f"\nVector Store Stats:")
    print(f"  Total documents: {stats['total_documents']}")