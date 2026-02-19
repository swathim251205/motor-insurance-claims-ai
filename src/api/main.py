"""
FastAPI backend for insurance claims AI system.
Serves ML models through REST API endpoints.
"""

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import logging
import json
from pathlib import Path

from src.ml_models.rag_pipeline import RAGPipeline
from src.ml_models.classifier import ClaimClassifier
from src.data_processing.pdf_parser import PDFParser
from src.config import API_HOST, API_PORT, MODELS_PATH

# Setup logging
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Insurance Claims AI API",
    description="AI-powered motor insurance claims analysis",
    version="1.0.0"
)

# Enable CORS (Cross-Origin Resource Sharing)
# Allows frontend to communicate with backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize ML models at startup
logger.info("Initializing ML models...")
rag_pipeline = RAGPipeline()
classifier = ClaimClassifier()

try:
    classifier.load(str(MODELS_PATH / "claim_classifier.pkl"))
except:
    logger.warning("Pre-trained classifier not found, will use default")

pdf_parser = PDFParser()

# ============================================================================
# PYDANTIC MODELS (Data validation & documentation)
# ============================================================================

class ClaimData(BaseModel):
    """Insurance claim information"""
    claim_id: str
    policy_number: str
    claim_amount: float
    vehicle_year: int
    previous_claims: int = 0
    years_as_customer: int = 1
    clean_driving_record: bool = True
    injury_count: int = 0
    repair_cost: float = 0.0

class AnalysisRequest(BaseModel):
    """Request for claim analysis"""
    claim_id: str
    text: str
    metadata: Optional[dict] = None

class AnalysisResponse(BaseModel):
    """Response from analysis"""
    claim_id: str
    decision: str
    confidence: float
    fraud_risk: str
    reasoning: str

# ============================================================================
# HEALTH CHECK ENDPOINT
# ============================================================================

@app.get("/health")
async def health_check():
    """
    Check if API is running.
    Useful for monitoring and deployment checks.
    
    Returns:
        dict: Status information
    """
    return {
        "status": "healthy",
        "version": "1.0.0",
        "models_loaded": True
    }

# ============================================================================
# CLAIM ANALYSIS ENDPOINTS
# ============================================================================

@app.post("/analyze/claim")
async def analyze_claim(claim: ClaimData):
    """
    Analyze a single claim for fraud risk.
    
    This endpoint:
    1. Extracts features from claim data
    2. Runs ML classifier
    3. Returns decision and confidence
    
    Args:
        claim (ClaimData): Claim information
    
    Returns:
        dict: Analysis results with decision
    
    Example:
        POST /analyze/claim
        {
            "claim_id": "CLM001",
            "policy_number": "POL123",
            "claim_amount": 15000,
            ...
        }
    """
    try:
        logger.info(f"Analyzing claim {claim.claim_id}")
        
        # Prepare claim data
        claim_dict = {
            "claim_id": claim.claim_id,
            "claim_amount": claim.claim_amount,
            "vehicle_year": claim.vehicle_year,
            "previous_claims": claim.previous_claims,
            "years_as_customer": claim.years_as_customer,
            "clean_driving_record": claim.clean_driving_record,
            "injuries": {"number_injured": claim.injury_count},
            "damage": {"estimated_repair_cost": claim.repair_cost}
        }
        
        # Get model prediction
        prediction = classifier.predict(claim_dict)
        
        # Determine fraud risk
        if prediction["decision"] == "DENY":
            fraud_risk = "HIGH"
        elif prediction["decision"] == "REVIEW":
            fraud_risk = "MEDIUM"
        else:
            fraud_risk = "LOW"
        
        return {
            "claim_id": claim.claim_id,
            "decision": prediction["decision"],
            "confidence": prediction["confidence"],
            "fraud_risk": fraud_risk,
            "reasoning": "Decision based on claim characteristics and historical patterns",
            "probabilities": prediction["probabilities"]
        }
    
    except Exception as e:
        logger.error(f"Error analyzing claim: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ============================================================================
# DOCUMENT UPLOAD & PROCESSING
# ============================================================================

@app.post("/upload/pdf")
async def upload_pdf(file: UploadFile = File(...)):
    """
    Upload and process a PDF claim document.
    
    This endpoint:
    1. Receives PDF file
    2. Extracts text from PDF
    3. Indexes in vector database
    4. Returns extracted information
    
    Args:
        file (UploadFile): PDF file
    
    Returns:
        dict: Extracted claims information
    
    Example:
        POST /upload/pdf
        Body: multipart/form-data with file
    """
    try:
        # Validate file type
        if not file.filename.endswith('.pdf'):
            raise HTTPException(status_code=400, detail="File must be PDF")
        
        logger.info(f"Processing PDF: {file.filename}")
        
        # Save temporary file
        temp_path = Path(f"/tmp/{file.filename}")
        with open(temp_path, 'wb') as f:
            content = await file.read()
            f.write(content)
        
        # Extract text from PDF
        text = pdf_parser.extract_text_adaptive(str(temp_path))
        text_cleaned = pdf_parser.clean_extracted_text(text)
        
        # Extract structured information
        claims_info = pdf_parser.extract_claims_information(text_cleaned)
        
        # Add to vector store for RAG
        document = {
            "id": claims_info.get("claim_id", file.filename),
            "text": text_cleaned,
            "metadata": {
                "filename": file.filename,
                "source": "pdf_upload"
            }
        }
        rag_pipeline.add_documents([document])
        
        # Cleanup
        temp_path.unlink()
        
        return {
            "filename": file.filename,
            "extracted_text": text_cleaned[:500],  # First 500 chars
            "claims_information": claims_info,
            "indexed": True
        }
    
    except Exception as e:
        logger.error(f"Error processing PDF: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ============================================================================
# RAG QUERY ENDPOINT
# ============================================================================

@app.post("/query/rag")
async def rag_query(query: str, top_k: int = 3):
    """
    Query documents using RAG (Retrieval-Augmented Generation).
    
    This endpoint:
    1. Searches for relevant documents
    2. Analyzes them
    3. Returns insights with sources
    
    Args:
        query (str): Question about claims
        top_k (int): Number of documents to retrieve
    
    Returns:
        dict: Analysis result with document sources
    
    Example:
        POST /query/rag?query=fraud+indicators&top_k=3
    """
    try:
        logger.info(f"Processing RAG query: {query}")
        
        result = rag_pipeline.process_query(query, top_k=top_k)
        
        return {
            "query": query,
            "answer": result["answer"],
            "confidence": result["confidence"],
            "sources": result["source_documents"],
            "reasoning": result["reasoning"]
        }
    
    except Exception as e:
        logger.error(f"Error processing query: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ============================================================================
# BATCH PROCESSING
# ============================================================================

@app.post("/analyze/batch")
async def analyze_batch(claims: List[ClaimData]):
    """
    Analyze multiple claims at once.
    
    Useful for:
    - Processing large volumes
    - Batch decision making
    - End-of-day processing
    
    Args:
        claims (List[ClaimData]): List of claims
    
    Returns:
        List[dict]: Results for each claim
    """
    try:
        logger.info(f"Batch analyzing {len(claims)} claims")
        
        results = []
        for claim in claims:
            # Reuse single claim analysis
            result = await analyze_claim(claim)
            results.append(result)
        
        return {
            "total_processed": len(results),
            "results": results
        }
    
    except Exception as e:
        logger.error(f"Error in batch processing: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ============================================================================
# STATISTICS ENDPOINT
# ============================================================================

@app.get("/stats")
async def get_stats():
    """
    Get system statistics.
    
    Returns:
        dict: Vector store and model statistics
    """
    vector_stats = rag_pipeline.vector_store.get_collection_stats()
    
    return {
        "vector_store": vector_stats,
        "api_version": "1.0.0",
        "models_loaded": True
    }

# ============================================================================
# RUN LOCALLY FOR DEVELOPMENT
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    
    # Run: python -m uvicorn src.api.main:app --reload
    # Or use the code below:
    uvicorn.run(
        app,
        host=API_HOST,
        port=API_PORT,
        reload=True  # Auto-reload on code changes
    )