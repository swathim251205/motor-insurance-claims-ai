"""
Complete RAG (Retrieval-Augmented Generation) pipeline.
Retrieves relevant documents and generates answers using LLM.
"""

from typing import List, Dict, Tuple
import logging
from src.ml_models.embeddings import EmbeddingModel
from src.ml_models.vector_store import VectorStore

logger = logging.getLogger(__name__)

class RAGPipeline:
    """
    End-to-end RAG system for insurance claim analysis.
    
    Workflow:
    1. User asks a question
    2. Retrieve relevant documents
    3. Combine with context
    4. Generate informed answer
    """
    
    def __init__(
        self,
        embedding_model: str = "all-MiniLM-L6-v2",
        db_path: str = "./data/vector_db"
    ):
        """
        Initialize RAG pipeline.
        
        Args:
            embedding_model (str): Embedding model name
            db_path (str): Vector database path
        """
        logger.info("Initializing RAG pipeline...")
        
        self.embedder = EmbeddingModel(embedding_model)
        self.vector_store = VectorStore(db_path)
        
        logger.info("RAG pipeline initialized")
    
    def add_documents(self, documents: List[Dict]) -> bool:
        """
        Add documents to RAG system.
        
        Args:
            documents (List[Dict]): Documents to index
        
        Returns:
            bool: Success
        """
        return self.vector_store.add_documents(documents)
    
    def retrieve_context(
        self,
        query: str,
        top_k: int = 3
    ) -> List[Dict]:
        """
        Retrieve relevant documents for query.
        
        Args:
            query (str): User question
            top_k (int): Number of documents to retrieve
        
        Returns:
            List[Dict]: Retrieved documents with context
        """
        results = self.vector_store.search(query, top_k=top_k)
        logger.info(f"Retrieved {len(results)} relevant documents")
        return results
    
    def generate_answer(
        self,
        query: str,
        context_docs: List[Dict]
    ) -> Dict:
        """
        Generate answer based on retrieved context.
        
        For now, uses rule-based approach.
        In production, would use LLM.
        
        Args:
            query (str): User question
            context_docs (List[Dict]): Retrieved documents
        
        Returns:
            Dict: Generated answer with explanation
        """
        # Combine context from documents
        context_text = "\n".join([
            f"Document {i+1}: {doc['text']}"
            for i, doc in enumerate(context_docs)
        ])
        
        # Simple rule-based analysis (in production, use LLM)
        answer = self._analyze_claim(context_text, query)
        
        return {
            "query": query,
            "answer": answer["conclusion"],
            "confidence": answer["confidence"],
            "source_documents": [doc["id"] for doc in context_docs],
            "reasoning": answer["reasoning"]
        }
    
    def _analyze_claim(self, context: str, query: str) -> Dict:
        """
        Analyze claim (simplified - would use LLM in production).
        
        Args:
            context (str): Combined document text
            query (str): User question
        
        Returns:
            Dict: Analysis result
        """
        # Check for fraud indicators
        fraud_indicators = [
            "conflicting",
            "inconsistent",
            "multiple claims",
            "previous claims",
            "missing documentation",
            "delayed reporting"
        ]
        
        fraud_found = sum(1 for indicator in fraud_indicators if indicator.lower() in context.lower())
        
        # Simple decision logic
        if fraud_found >= 2:
            conclusion = "⚠️  HIGH FRAUD RISK - Recommend further investigation"
            confidence = 0.7
            reasoning = f"Found {fraud_found} fraud indicators in documents"
        elif fraud_found == 1:
            conclusion = "⚠️  MEDIUM FRAUD RISK - Review required"
            confidence = 0.6
            reasoning = f"Found {fraud_found} potential fraud indicator"
        else:
            conclusion = "✓ LOW FRAUD RISK - Claim appears legitimate"
            confidence = 0.8
            reasoning = "No major red flags detected"
        
        return {
            "conclusion": conclusion,
            "confidence": confidence,
            "reasoning": reasoning
        }
    
    def process_query(self, query: str, top_k: int = 3) -> Dict:
        """
        Complete RAG workflow: query → retrieve → analyze → answer
        
        Args:
            query (str): User question
            top_k (int): Documents to retrieve
        
        Returns:
            Dict: Complete analysis result
        """
        logger.info(f"Processing query: {query}")
        
        # Step 1: Retrieve relevant documents
        context_docs = self.retrieve_context(query, top_k=top_k)
        
        # Step 2: Generate answer from context
        answer = self.generate_answer(query, context_docs)
        
        return answer

# Example usage and testing
if __name__ == "__main__":
    # Initialize RAG
    rag = RAGPipeline()
    
    # Sample documents
    documents = [
        {
            "id": "claim_fraud_001",
            "text": "Claimant reported accident but medical report shows no injuries. However, claims £20,000 for treatment. Three previous claims filed in 12 months. Police report shows conflicting statements from witnesses.",
            "metadata": {"type": "suspicious"}
        },
        {
            "id": "claim_normal_001",
            "text": "Standard motor vehicle accident. Police confirmed incident. Claimant hospitalized for two days. Medical costs £5,000. Repair estimate £8,000. Third party insurance at fault.",
            "metadata": {"type": "normal"}
        },
        {
            "id": "claim_normal_002",
            "text": "Minor fender bender in parking lot. Minimal damage to both vehicles. No injuries reported. Estimated repair: £2,500. Liability confirmed.",
            "metadata": {"type": "normal"}
        }
    ]
    
    # Add documents
    rag.add_documents(documents)
    
    # Test queries
    queries = [
        "Is there evidence of fraud?",
        "What are the injury costs?",
        "Has the claimant filed before?"
    ]
    
    print("="*70)
    print("RAG PIPELINE DEMO")
    print("="*70)
    
    for query in queries:
        print(f"\nQuery: {query}")
        print("-" * 70)
        
        result = rag.process_query(query, top_k=2)
        
        print(f"Answer: {result['answer']}")
        print(f"Confidence: {result['confidence']:.1%}")
        print(f"Reasoning: {result['reasoning']}")
        print(f"Sources: {', '.join(result['source_documents'])}")