"""
Configuration management for the project.
All settings in one place for easy management.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Get project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Project Settings
PROJECT_NAME = os.getenv("PROJECT_NAME", "Motor Insurance Claims AI")
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
DEBUG = os.getenv("DEBUG", "True") == "True"

# Paths (using Path for cross-platform compatibility)
DATA_PATH = BASE_DIR / os.getenv("DATA_PATH", "data")
MODELS_PATH = BASE_DIR / os.getenv("MODELS_PATH", "models")
LOGS_PATH = BASE_DIR / os.getenv("LOGS_PATH", "logs")

# Create directories if they don't exist
for path in [DATA_PATH, MODELS_PATH, LOGS_PATH]:
    path.mkdir(parents=True, exist_ok=True)

# API Configuration
API_HOST = os.getenv("API_HOST", "127.0.0.1")
API_PORT = int(os.getenv("API_PORT", "8000"))

# Model Configuration
MODEL_NAME = os.getenv("MODEL_NAME", "bert-base-uncased")
MAX_SEQUENCE_LENGTH = int(os.getenv("MAX_SEQUENCE_LENGTH", "512"))
BATCH_SIZE = int(os.getenv("BATCH_SIZE", "32"))

# Database
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./claims.db")

# Optional API Keys
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
HUGGINGFACE_TOKEN = os.getenv("HUGGINGFACE_TOKEN", "")

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

class Config:
    """Base configuration class"""
    pass

class DevelopmentConfig(Config):
    """Development environment settings"""
    DEBUG = True
    TESTING = False

class ProductionConfig(Config):
    """Production environment settings"""
    DEBUG = False
    TESTING = False

class TestingConfig(Config):
    """Testing environment settings"""
    DEBUG = True
    TESTING = True
    DATABASE_URL = "sqlite:///:memory:"  # Use in-memory DB for tests

# Select config based on environment
if ENVIRONMENT == "production":
    config = ProductionConfig()
elif ENVIRONMENT == "testing":
    config = TestingConfig()
else:
    config = DevelopmentConfig()