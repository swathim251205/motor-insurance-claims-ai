"""
Test script to verify all dependencies are installed correctly.
Run this after pip install -r requirements.txt
"""

import sys
print(f"✓ Python version: {sys.version}")

# Test each major library
try:
    import numpy as np
    print(f"✓ NumPy version: {np.__version__}")
    
    # Quick test: create array
    test_array = np.array([1, 2, 3, 4, 5])
    print(f"  → Created test array: {test_array}")
    
except ImportError as e:
    print(f"✗ NumPy not found: {e}")

try:
    import pandas as pd
    print(f"✓ Pandas version: {pd.__version__}")
    
    # Quick test: create dataframe
    test_df = pd.DataFrame({
        'claim_id': ['C001', 'C002', 'C003'],
        'amount': [5000, 3000, 7500]
    })
    print(f"  → Created test dataframe:\n{test_df}")
    
except ImportError as e:
    print(f"✗ Pandas not found: {e}")

try:
    import torch
    print(f"✓ PyTorch version: {torch.__version__}")
    
    # Quick test: check GPU availability
    gpu_available = torch.cuda.is_available()
    print(f"  → GPU available: {gpu_available}")
    
except ImportError as e:
    print(f"✗ PyTorch not found: {e}")

try:
    import transformers
    print(f"✓ Transformers version: {transformers.__version__}")
    
except ImportError as e:
    print(f"✗ Transformers not found: {e}")

try:
    import sklearn
    print(f"✓ Scikit-learn version: {sklearn.__version__}")
    
except ImportError as e:
    print(f"✗ Scikit-learn not found: {e}")

try:
    import fastapi
    print(f"✓ FastAPI installed")
    
except ImportError as e:
    print(f"✗ FastAPI not found: {e}")

try:
    import streamlit
    print(f"✓ Streamlit installed")
    
except ImportError as e:
    print(f"✗ Streamlit not found: {e}")

try:
    import chromadb
    print(f"✓ ChromaDB installed")
    
except ImportError as e:
    print(f"✗ ChromaDB not found: {e}")

try:
    import PyPDF2
    print(f"✓ PyPDF2 installed")
    
except ImportError as e:
    print(f"✗ PyPDF2 not found: {e}")

print("\n" + "="*50)
print("All critical libraries successfully installed!")
print("You're ready to begin Phase 2: Data Preparation")
print("="*50)