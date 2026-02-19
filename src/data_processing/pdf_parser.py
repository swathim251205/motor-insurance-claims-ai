"""
Extract text and structured information from PDF documents.
Handles both searchable PDFs and scanned images.
"""

import os
from pathlib import Path
from typing import List, Dict, Tuple
import logging

import PyPDF2
from pdf2image import convert_from_path
import pytesseract
from PIL import Image
import re

# Setup logger
logger = logging.getLogger(__name__)

class PDFParser:
    """Parse PDF documents and extract text"""
    
    def __init__(self):
        """Initialize PDF parser"""
        self.logger = logger
    
    def extract_text_from_searchable_pdf(self, pdf_path: str) -> str:
        """
        Extract text from searchable PDF (digital PDF).
        
        Args:
            pdf_path (str): Path to PDF file
        
        Returns:
            str: Extracted text
        
        Why this method?
        - Fast and accurate for digital PDFs
        - Preserves text structure
        - Works on text-based PDFs
        """
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                
                # Extract text from each page
                for page_num in range(len(pdf_reader.pages)):
                    page = pdf_reader.pages[page_num]
                    text += f"\n--- Page {page_num + 1} ---\n"
                    text += page.extract_text()
                
                self.logger.info(f"Extracted text from {len(pdf_reader.pages)} pages")
                return text
        
        except Exception as e:
            self.logger.error(f"Error extracting text from {pdf_path}: {e}")
            return ""
    
    def extract_text_from_scanned_pdf(self, pdf_path: str) -> str:
        """
        Extract text from scanned PDF using OCR (Optical Character Recognition).
        
        Args:
            pdf_path (str): Path to PDF file
        
        Returns:
            str: Extracted text
        
        Why this method?
        - Handles scanned documents (images)
        - Uses Tesseract OCR engine
        - Slower but works for handwritten/scanned content
        """
        try:
            # Convert PDF pages to images
            images = convert_from_path(pdf_path, dpi=300)
            text = ""
            
            for page_num, image in enumerate(images):
                # Save temporary image
                temp_image_path = f"/tmp/page_{page_num}.png"
                image.save(temp_image_path, 'PNG')
                
                # Extract text using OCR
                page_text = pytesseract.image_to_string(image)
                text += f"\n--- Page {page_num + 1} ---\n"
                text += page_text
                
                # Clean up temp file
                if os.path.exists(temp_image_path):
                    os.remove(temp_image_path)
            
            self.logger.info(f"OCR extracted text from {len(images)} pages")
            return text
        
        except Exception as e:
            self.logger.error(f"Error with OCR on {pdf_path}: {e}")
            return ""
    
    def extract_text_adaptive(self, pdf_path: str) -> str:
        """
        Intelligently extract text using both methods.
        
        Logic:
        1. Try searchable PDF extraction first (fast)
        2. If result is too short/empty, try OCR (accurate for scanned docs)
        3. Return the best result
        
        Args:
            pdf_path (str): Path to PDF file
        
        Returns:
            str: Extracted text
        """
        # First, try regular text extraction
        text = self.extract_text_from_searchable_pdf(pdf_path)
        
        # If we didn't get much text, the PDF might be scanned
        # Try OCR as fallback
        if len(text.strip()) < 100:
            self.logger.info(f"Low text from searchable extraction, trying OCR...")
            ocr_text = self.extract_text_from_scanned_pdf(pdf_path)
            if len(ocr_text) > len(text):
                text = ocr_text
        
        return text
    
    def clean_extracted_text(self, text: str) -> str:
        """
        Clean and normalize extracted text.
        
        Fixes:
        - Extra whitespace and newlines
        - Special characters
        - Inconsistent formatting
        
        Args:
            text (str): Raw extracted text
        
        Returns:
            str: Cleaned text
        """
        # Remove extra whitespace
        text = re.sub(r'\n\s*\n', '\n', text)  # Multiple newlines → single newline
        text = re.sub(r' +', ' ', text)  # Multiple spaces → single space
        text = text.strip()
        
        return text
    
    def extract_metadata(self, pdf_path: str) -> Dict:
        """
        Extract metadata (title, author, creation date, etc.)
        
        Args:
            pdf_path (str): Path to PDF file
        
        Returns:
            Dict: Metadata information
        """
        metadata = {}
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                # Extract metadata
                if pdf_reader.metadata:
                    metadata = {
                        "title": pdf_reader.metadata.get("/Title", ""),
                        "author": pdf_reader.metadata.get("/Author", ""),
                        "subject": pdf_reader.metadata.get("/Subject", ""),
                        "created": str(pdf_reader.metadata.get("/CreationDate", "")),
                    }
                
                metadata["num_pages"] = len(pdf_reader.pages)
                metadata["file_size"] = os.path.getsize(pdf_path) / (1024 * 1024)  # MB
        
        except Exception as e:
            self.logger.warning(f"Could not extract metadata: {e}")
        
        return metadata
    
    def extract_claims_information(self, text: str) -> Dict:
        """
        Extract specific insurance claim information from text.
        Uses regex patterns to find common claim data.
        
        Args:
            text (str): Extracted document text
        
        Returns:
            Dict: Extracted claim information
        """
        info = {}
        
        # Claim ID pattern: CLM-2024-12345
        claim_id_match = re.search(r'CLM-\d{4}-\d+', text)
        info["claim_id"] = claim_id_match.group() if claim_id_match else "Not found"
        
        # Policy number pattern: POL1234567890
        policy_match = re.search(r'POL\d{10,}', text)
        info["policy_number"] = policy_match.group() if policy_match else "Not found"
        
        # Amount pattern: £5000 or $5000
        amount_match = re.search(r'[£$]\s?(\d+[,\d]*\.?\d*)', text)
        info["claim_amount"] = float(amount_match.group(1).replace(',', '')) if amount_match else None
        
        # Date patterns: YYYY-MM-DD or DD/MM/YYYY
        date_match = re.search(r'(\d{4}-\d{2}-\d{2}|\d{2}/\d{2}/\d{4})', text)
        info["incident_date"] = date_match.group() if date_match else "Not found"
        
        return info

# Practical usage function
def process_claim_document(pdf_path: str) -> Dict:
    """
    Complete workflow: parse PDF and extract claims information.
    
    Args:
        pdf_path (str): Path to claim document PDF
    
    Returns:
        Dict: Contains text, metadata, and extracted information
    """
    parser = PDFParser()
    
    print(f"Processing: {pdf_path}")
    
    # Extract text
    text = parser.extract_text_adaptive(pdf_path)
    text = parser.clean_extracted_text(text)
    
    # Extract metadata
    metadata = parser.extract_metadata(pdf_path)
    
    # Extract claims information
    claims_info = parser.extract_claims_information(text)
    
    result = {
        "file": pdf_path,
        "metadata": metadata,
        "extracted_text": text,
        "claims_information": claims_info
    }
    
    return result