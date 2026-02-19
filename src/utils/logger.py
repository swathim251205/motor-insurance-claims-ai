"""
Centralized logging configuration.
This ensures all parts of your application log consistently.
"""

import logging
import sys
from pathlib import Path
from src.config import LOGS_PATH, LOG_LEVEL

# Create logs directory
LOGS_PATH.mkdir(parents=True, exist_ok=True)

def setup_logger(name):
    """
    Create a logger with both console and file handlers.
    
    Args:
        name (str): Logger name (usually __name__)
    
    Returns:
        logging.Logger: Configured logger
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, LOG_LEVEL))
    
    # Formatter - what each log message looks like
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Console handler - print to terminal
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # File handler - write to log file
    log_file = LOGS_PATH / f"{name}.log"
    file_handler = logging.FileHandler(log_file)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    return logger

# Create logger for this module
logger = setup_logger(__name__)