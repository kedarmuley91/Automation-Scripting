import logging
import os
from logging.handlers import RotatingFileHandler
from pathlib import Path

# Base log directory
BASE_DIR = Path(__file__).resolve().parent.parent
LOG_DIR = BASE_DIR / 'logs'

def setup_logger(name, log_file, level=logging.INFO):
    """Function setup as many loggers as you want"""
    
    if not LOG_DIR.exists():
        os.makedirs(LOG_DIR, exist_ok=True)
        
    log_path = LOG_DIR / log_file

    formatter = logging.Formatter('%(asctime)s %(levelname)s %(name)s : %(message)s')

    # File handler with rotation
    handler = RotatingFileHandler(log_path, maxBytes=5000000, backupCount=5)
    handler.setFormatter(formatter)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # Avoid duplicate handlers if logger is called multiple times
    if not logger.handlers:
        logger.addHandler(handler)
        logger.addHandler(console_handler)

    return logger
